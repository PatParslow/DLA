# ADR-018: Exact rational arithmetic for opinions

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

Opinions are everywhere in the DLA (ADR-012): every Claim's confidence, every Trust relation, every goal's progress, every Participation mode's support. They are computed by accumulation, decay, discounting and fusion, and they drive decisions: the belief policy accepts a Claim when `b ≥ 0.7` and `u ≤ 0.25`; trust gating admits a contribution in proportion to belief mass; the planner divides a Method's cost by the projected probability of its trust; candidates are ranked by projected probability with ties broken by lower uncertainty.

ADR-004 makes the event log the system of record and every model a projection rebuilt by replay. Replay is used to verify the live system (discard projections, rebuild, compare), to recover past states for learners and reviewers, to roll back after a poisoning episode, and to rebuild after code fixes. For any of this to work, replaying the same events must produce exactly the same opinions, on the same machine tomorrow and on a different machine next year. If it does not, a verification replay reports spurious divergence, a rollback re-derives slightly different Beliefs, and a learner's "what did the DLA think in October" view disagrees with what the DLA actually told them in October.

Floating-point arithmetic does not guarantee this. Addition is not associative in binary floating point: `0.1 + 0.2 + 0.3` and `0.3 + 0.2 + 0.1` can differ in the last bit. Fusing evidence from several sources in a different order, or on a platform with different intermediate precision or fused multiply-add behaviour, can change a result slightly. Slight changes matter at thresholds: an opinion with `b` computed as 0.69999999 rather than 0.7 is suspended rather than accepted, and the DLA tells a learner something different. Rankings with near-ties can flip.

PatLang's numbers keep exact values: ints overflow to bigints, and dividing two ints gives a rational when the result is not whole (`6 / 4` is `3/2`, `type_of(6 / 4)` is `rational`). Floats exist but are a separate type (PatLang TUTORIAL, "Values and expressions").

## Problem

What number representation is used for opinions and the evidence weights and parameters they are computed from, so that replay is deterministic across machines and time?

## Options considered

**Option A: IEEE 754 double-precision floats.** Fast, compact, universal, supported by every library; the precision (about 15 significant digits) far exceeds anything that could matter for trust and confidence.

**Option B: fixed-point integers.** Opinions are stored as integers scaled by a fixed factor (for example millionths). Arithmetic is deterministic and sizes are bounded. Division and multiplication need explicit rounding rules.

**Option C: exact rationals with deterministic quantisation of stored weights.** All opinion arithmetic uses exact rationals. Stored evidence weights are quantised to multiples of 1/1,000,000 after every update with round-half-to-even, and bounded by `r + s ≤ 10⁶` by proportional scaling. Opinions are always recomputed from quantised weights.

## Decision

The DLA adopts **option C** (conventions, section 4; [Ontology chapter 1, sections 1.4.4 and 1.5.6](../04-ontology/01-foundations.md)).

- Evidence weights, opinion components, base rates, policy parameters (`W`, `α`, `β`, decay factors `k`, transfer and path-length discounts, thresholds) and derived quantities such as salience and priority are integers or rationals. Floats are not used in any value that is stored, compared in a decision, or recorded in an explanation record.
- Decay uses a rational per-period factor raised to an integer number of periods, so it stays rational.
- Stored evidence weights are quantised to multiples of 1/1,000,000 with round-half-to-even after every update; `r + s` is bounded by 10⁶, which keeps `u ≥ 2/(10⁶ + 2)`.
- Documents display opinions as decimals rounded to three places for readability; the stored and computed values remain exact.

The difference, in PatLang:

```patlang
make a function called opinion takes r, s returns o
  let w = 2
  let t = r + s + w
  return [r / t, s / t, w / t]
end

make a function called discount takes ab, bx returns o
  let b = ab[0] * bx[0]
  let d = ab[0] * bx[1]
  let u = ab[1] + ab[2] + ab[0] * bx[2]
  return [b, d, u]
end

let ben = opinion(4, 1)
print(ben)
print(ben[0] + ben[1] + ben[2])
let peer = opinion(8, 2)
print(peer)
let d = discount(peer, opinion(1, 0))
print(d)
print(d[0] + d[1] + d[2])
print((1/10 + 2/10 + 3/10) == (3/10 + 2/10 + 1/10))
print((0.1 + 0.2 + 0.3) == (0.3 + 0.2 + 0.1))
```

Output, from `v2_interp.exe`:

```
[4/7, 1/7, 2/7]
1
[2/3, 1/6, 1/6]
[2/9, 0, 7/9]
1
true
false
```

The opinions sum to exactly 1 after discounting, and the rational sums agree in either order. The same sums in floats disagree: the last line prints `false`.

## Consequences

**Positive.** Replay is bit-for-bit reproducible: every opinion, threshold decision and ranking is identical on every machine, which makes verification replay meaningful (any divergence is a real defect, never rounding noise) and makes rollback and history views exact. The invariant `b + d + u = 1` holds exactly and can be checked with `==`. Explanation records can be recomputed and compared exactly by learners' tools, reviewers and peer DLAs.

**Storage.** Rationals take more space than floats; quantisation keeps stored weights to bounded denominators (at most 1,000,000) and bounded numerators, so the cost is a few tens of bytes per weight. Serialisation formats (event payloads, snapshots) must carry rationals exactly, as numerator and denominator strings, never as decimal approximations.

**Events.** Events that change opinions carry quantised weights, so replay need not recompute decay histories to get the same values.

**Trust and federation.** Two DLAs using the same parameters compute identical results from the same evidence, which simplifies trust negotiation and attestation checking. Peers implemented in other languages must use exact rationals too, or accept that their recomputations will differ slightly.

**Reasoning.** Intermediate results within one computation (a fusion over many items, a propagation over three hops) are exact and may have large denominators before quantisation; this is bounded because quantisation applies to every stored result.

**Performance.** Rational arithmetic is slower than float arithmetic, especially with bigint numerators and denominators. Opinion computation is not the DLA's bottleneck, but propagation and full replay perform many operations and must be benchmarked at increasing sizes. Unquantised long chains of decay (multiplying by 499/500 daily for a year) would grow denominators to nearly a thousand digits (500 to the power 365 has 986); quantisation exists to prevent that.

**Implementation effort.** Small in PatLang, where integer division already yields rationals. The discipline is to keep float literals and float-producing functions (`sqrt`, float division) out of opinion code, and to write all policy parameters as rationals (`499/500`, not `0.998`).

**Negative.** Quantisation is itself a deliberate approximation: weights below one millionth of a unit of evidence vanish. The resolution is far below anything that could change a decision, and because it is deterministic it does not threaten replay.

**Neutral.** Presentation is unaffected: values are shown to people as rounded decimals ("about 0.78"), with the exact rational available on request and in explanation records. The decision governs computation and storage, not display.

## Rejected alternatives

**Option A** was rejected because float results can differ with evaluation order and platform, and such differences change threshold decisions and rankings. Determinism is a requirement, and floats cannot meet it without constraining every computation's order and every platform's floating-point mode, which is harder to guarantee than using exact numbers.

**Option B** was rejected because fixed-point arithmetic requires a rounding decision after every multiplication and division, and the discount and fusion operators involve several of each; the accumulated rounding makes results depend on the order of operations and makes `b + d + u = 1` hold only approximately. Option C rounds only stored weights, once per update, with one rule.

## Compliance

1. **Type check.** A replay test asserts that every stored opinion component and evidence weight has `type_of` `int`, `bigint` or `rational`, never `float`.
2. **Sum invariant.** Every stored opinion satisfies `b + d + u == 1` exactly.
3. **Cross-machine replay.** The replay test suite runs on two machines (or the interpreter and a compiled build) and compares projection hashes; they must be identical.
4. **Lint.** Grep opinion and policy code for float literals (a digit, a point, a digit) and float-producing functions; each occurrence must be outside decision paths or fails review.
5. **Quantisation.** A test decays a weight daily for 365 periods and confirms the stored denominator divides 1,000,000.

## Related

- **Principles:** AP9, AP3, AP6.
- **Requirements areas:** EVT, EPI, TRU, PER.
- **ADRs:** ADR-012 (opinions), ADR-004 (replay), ADR-015 (deterministic identifiers), ADR-011 (PatLang rationals).
- **Anti-patterns:** ANTI-09 facts without revision (no dogmatic opinions), ANTI-04 trust collapse.
