# ADR-012: Subjective-logic opinions in version 1; experiential embeddings later

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

The DLA represents two kinds of uncertain quantity everywhere: confidence in Claims (how well the evidence supports "Ama understands recursion") and trust in entities (how far the DLA relies on Sam's judgement about Java). It also derives other uncertain values from these: a Goal's progress, a Participation mode's support, a Community's cohesion, a Gap's salience. Whatever representation is chosen will be stored on thousands of elements, computed by every epistemic service, explained to learners and reviewers, and exchanged with peer DLAs. It is one of the most consequential choices in the design.

The representation must distinguish ignorance from conflict. A Claim nobody has examined and a Claim with strong evidence on both sides both have a middling probability of being true, but they call for different responses: the first for an investigation that gathers evidence, the second for one that discriminates between the sides. The calculus of trust makes the same point about relationships: "a relationship with no interaction history and a relationship with a long history of exactly balanced positive and negative outcomes both have low net trust, but they call for very different handling: the first needs cautious probing, the second needs closer scrutiny." It also asks that trust degrade across hops, that independent signals combine, that evidence age, and that trust be slow to build and quick to damage.

A worked case shows why a single probability is not enough. Ben answers four questions on Java interfaces correctly and one incorrectly. Later, they have answered twenty correctly and five incorrectly. The projected probability of competence barely moves (from 5/7 to 7/9, about 0.714 to 0.778), but the second estimate rests on five times the evidence. A system that stores only a probability cannot tell these apart, and so cannot decide that the first warrants another probe and the second does not.

The calculus proposes experiential embeddings for trust: learned vectors per directed relationship, with trust for unconnected pairs estimated from embedding similarity. It names three open problems with them: cold start, interpretability and adversarial manipulation. Subjective logic (Jøsang, 2001, 2016) offers an alternative with the required properties and a closed set of operators, and its mapping to Beta-distributed evidence counts (Jøsang and Ismail, 2002) connects opinions directly to counted outcomes.

## Problem

How are confidence, trust and other uncertain values represented and computed in version 1 of the DLA, and how is the door kept open for richer learned representations later?

## Options considered

**Option A: point probabilities.** Each uncertain value is a number in `[0, 1]`, updated by Bayesian or heuristic rules. This is simple, universally understood, cheap to store and easy to threshold and display.

**Option B: Beta distributions or evidence counts without an opinion layer.** Each value is a pair of counts `(r, s)` (or Beta parameters), updated by adding outcomes. This keeps the amount of evidence, supports decay by scaling counts, and is the basis of the Beta reputation system.

**Option C: subjective-logic opinions over evidence counts.** Each value is an opinion `(b, d, u; a)` with `b + d + u = 1`, computed from evidence weights with prior weight `W = 2` (`b = r/(r+s+W)`, `d = s/(r+s+W)`, `u = W/(r+s+W)`), and a fixed set of operators: accumulation with asymmetric weights, decay, discounting, cumulative fusion, averaging fusion, quantisation and comparison by projected probability `b + a·u`.

**Option D: experiential embeddings from the start.** Trust (and possibly confidence) is represented by learned vectors, with a learned function mapping similarity to a trust vector, as the calculus proposes. This captures context and subjectivity richly and can estimate trust between parties with no direct history from their positions in the wider graph.

## Decision

The DLA adopts **option C for version 1**, and defers option D to a later extension that requires its own ADR.

1. **Opinions everywhere.** Confidence, trust, goal progress, participation support, community cohesion and every other uncertain value are opinions as defined in [Ontology chapter 1, section 1.4](../04-ontology/01-foundations.md). The trust vector `[positive, negative, uncertainty]` of the calculus is `(b, d, u)`.
2. **Evidence counts underneath.** Opinions are computed from stored evidence weights `r` and `s` with `W = 2`; operators that accumulate or decay work in evidence space and convert back.
3. **The fixed operator set** of [Ontology chapter 1, section 1.5](../04-ontology/01-foundations.md): accumulation (trust evidence `α = 1` positive, `β = 2` negative), decay by a rational retention factor per period with an integer exponent, uncertainty-favouring discount, cumulative fusion for independent sources, averaging fusion for dependent ones (dependence judged conservatively and recorded), quantisation of stored weights to multiples of 1/1,000,000 with `r + s ≤ 10⁶`, and comparison by projected probability with ties broken by lower uncertainty.
4. **No dogmatic opinions.** Every stored opinion has `u > 0`; assigned opinions need `u ≥ 0.1`.
5. **Decisions state conditions on `b`, `d` and `u` separately**, never on projected probability alone for consequential decisions ([Ontology chapter 1, section 1.5.7](../04-ontology/01-foundations.md)).
6. **Every computed opinion has an explanation record** listing operator, parameters, inputs and their source events.
7. **Embeddings later.** The data model keeps every `TrustObserved` event with trustor, trustee, domain, facet, outcome, cause and activity, which is the interaction history an embedding would be learned from. An embedding-based estimator would be one more derivation (`embedded`), fused with others and subject to the same gating and review ([Ontology chapter 4, section 4.10](../04-ontology/04-trust.md)). Its introduction is an open question in [ADD chapter 14](../02-architecture/14-risks-gaps-open-questions.md).

The Ben example, computed in PatLang with exact rationals:

```patlang
make a function called opinion takes r, s returns o
  let t = r + s + 2
  return [r / t, s / t, 2 / t]
end

make a function called projected takes o, a returns p
  return o[0] + a * o[2]
end

let early = opinion(4, 1)
let later = opinion(20, 5)
print(early)
print(projected(early, 1/2))
print(later)
print(projected(later, 1/2))
```

Output, from `v2_interp.exe`:

```
[4/7, 1/7, 2/7]
5/7
[20/27, 5/27, 2/27]
7/9
```

Uncertainty falls from 2/7 (about 0.286) to 2/27 (about 0.074) while the projected probability moves only from 5/7 to 7/9. The opinion carries the difference; a point probability would not.

## Consequences

**Positive.** Ignorance and conflict are distinct: `(0, 0, 1)` and `(0.45, 0.45, 0.1)` have the same projected probability at `a = 0.5` and lead to different Gap kinds (`low-confidence` versus `contested`) and different Methods. Trust degrades across hops and an intermediary's distrust suppresses rather than relays (discounting). The blog post that cites a review does not double the review's support (averaging fusion). Trust-gated learning can use belief mass so that a source with no history contributes nothing, however often it repeats itself (ADR-014). Every value is explainable in terms of counted evidence, which a learner can follow ("four of five recursive exercises correct, weighted by ...").

**Storage.** Each opinion stores evidence weights (two quantised rationals) and a base rate, plus a pointer to its explanation record. This is more than a float but small; the explanation records dominate.

**Events.** Changes are recorded as `ConfidenceUpdated`, `TrustRevised` and `TrustReviewed` events carrying the new evidence weights, so replay reproduces opinions exactly. Lazy decay means a `TrustReviewed` event is emitted when decay is applied, so decay is replayable rather than a function of wall-clock time at read.

**Trust.** The asymmetry `β > α` and the decay rates are recorded policy parameters rather than buried constants, as the calculus asks.

**Federation.** Opinions can be exchanged with their evidence basis and discounted by the receiver's trust in the sender. Two DLAs with the same operators and parameters compute the same results.

**Reasoning.** The operators are closed-form and cheap. The difficult judgement is independence (cumulative versus averaging fusion); the conservative default (treat sources as dependent when they share a claimant, a cited Resource, or an `influence` or `derived_from` relationship) costs some evidence weight in exchange for not double counting.

**Performance.** Exact rationals grow with repeated decay and fusion; quantisation bounds stored sizes (ADR-018). Opinion arithmetic is not a bottleneck compared with propagation search and replay.

**Implementation effort.** Developers must learn subjective logic's operators and the reasons for each. Policy authors must write conditions on three components rather than one threshold.

**Negative.** Subjective-logic opinions do not capture the rich contextual similarity embeddings could: trust for a stranger is estimated only through explicit paths and domain transfer, so a newcomer with no paths stays at full uncertainty until direct evidence arrives. Some patterns in interaction history (timing, sequence) are invisible to counts.

**Neutral.** The data model leaves room for experiential embeddings: an embedding-derived trust estimate would enter as a further derivation with its own explanation record, fused with the others and gated in the same way ([Ontology chapter 4, section 4.10](../04-ontology/04-trust.md)). Adopting it later is an extension, not a migration, and this decision does not prejudge whether it will prove worth adopting.

## Rejected alternatives

**Option A** was rejected because it cannot distinguish thin from substantial evidence, or ignorance from conflict, which are the distinctions discovery and trust gating depend on. Updates to point probabilities need ad hoc learning rates, and their combination across sources has no principled treatment of dependence.

**Option B** was rejected as the visible representation, though it is retained underneath. Counts alone do not provide the discount operator for transitive trust or a natural explanation vocabulary of belief, disbelief and uncertainty; option C adds these at no cost because opinions and counts convert exactly.

**Option D** was rejected for version 1 for the three reasons the calculus itself gives. Cold start: a new DLA with one owner and a module's learners has too little interaction volume to learn useful embeddings. Interpretability: a learned similarity function is hard to explain to a learner contesting their model or to a reviewer, and AP3 requires every trust value to be interpretable. Adversarial manipulation: cheap favourable interactions can shape an embedding directly, a stronger attack than gaming counted evidence. The calculus states the conditions under which embeddings earn their complexity: enough interaction volume, context-sensitivity worth more than simplicity, and tolerance for probabilistic rather than fully explainable decisions. A mature DLA in a large federation might meet them; a new one does not.

## Compliance

1. **Invariant check.** Every stored opinion satisfies `b + d + u = 1` exactly and `u > 0` (invariant 3, [Ontology chapter 1, section 1.11](../04-ontology/01-foundations.md)); a replay test asserts this over all elements.
2. **No bare probabilities.** Schema lint rejects any uncertain-value field typed as a single number where the Ontology specifies an Opinion.
3. **Operator conformance.** Unit tests reproduce the Ontology's worked examples exactly: Ben `(4/7, 1/7, 2/7)`; the DLA's trust in Rowan discounting Rowan's opinion to `(0.56, 0.08, 0.36)`; the Dara propagation example.
4. **Decision conditions.** Policy review rejects consequential rules that threshold only on projected probability.
5. **Embedding readiness.** A schema check confirms `TrustObserved` events carry key, outcome, weight, cause and activity.

## Related

- **Principles:** AP3, AP4, AP2.
- **Requirements areas:** EPI, TRU, AUD, FED.
- **ADRs:** ADR-003 (trust structure), ADR-018 (exact arithmetic), ADR-014 (belief-mass gating), ADR-006 (Gap kinds from opinion shape).
- **Anti-patterns:** ANTI-04 trust collapse, ANTI-02 vector-store centrism, ANTI-09 facts without revision.
