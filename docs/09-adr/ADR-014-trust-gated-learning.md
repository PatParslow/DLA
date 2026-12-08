# ADR-014: Trust-gated learning, bootstrapping, and human freeze/rollback

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

The DLA learns from what it is told. Claims proposed from conversation can be accepted into its knowledge model; label usages accumulate into new Concepts and Roles; community vocabulary and norms are detected from repeated behaviour; compiled response rules may be derived from repeated exchanges. Every one of these mechanisms turns repeated exposure into lasting change. That is what makes the DLA useful over years, and it is also what makes it vulnerable.

The precedent is documented. Microsoft's Tay chatbot was launched in 2016 with a mechanism that learned from repeated user input; coordinated users flooded it with inflammatory content within hours, and it was withdrawn roughly sixteen hours after launch (bibliography, "Precedent"). The modelling-the-self work draws the lesson precisely: the failure "was not a technical malfunction. It was a compilation mechanism — repeated exposure updating a rule base — with no distinction between legitimate and adversarial repetition." Its answer is not to remove the mechanism but to gate it: weight learning by the interlocutor's trust, establish a vetted baseline before open exposure, monitor learning for anomalies, and give a human the ability to halt learning without halting responses and to roll back to a checkpoint. It also states the limit of the answer: trust gating mitigates accidental corruption of a good-faith instance; it does not constrain a deliberately malicious implementer.

The DLA's exposure is smaller than Tay's but real. A DLA observing an open study-group channel, a reading community or a federation of peer DLAs receives contributions from sources it has never met. A group of students could, as a joke or in earnest, repeatedly assert in tutorials that Java passes objects by reference in a way that implies the caller's variable can be rebound, until a naive system adopted it. A bot network could post the same claim from forty new accounts. A peer DLA could be compromised. Without gating, frequency would substitute for credibility.

Two further facts shape the design. First, an event-sourced log (ADR-004) records everything, so learning can be separated from recording: the DLA can record and attribute every contribution in full while limiting how much any of it changes the models. Second, a new DLA has no trust history, so pure trust gating would let it learn nothing at all; some baseline must be established deliberately.

## Problem

How does the DLA protect its models from being reshaped by coordinated, low-credibility or adversarial input, while still learning from the people and communities it works with, and how can a human contain and reverse corruption if it happens?

## Options considered

**Option A: learn from everything, filter content.** Accept proposals from any source, relying on content filters (toxicity, policy violations) and the language model's judgement to exclude bad input. This maximises learning speed and coverage and needs no trust machinery.

**Option B: human approval of all learning.** Every proposed change to knowledge or trust from open input waits for a human reviewer's approval. This gives the strongest protection against manipulation and complete human oversight.

**Option C: no learning from open input.** The DLA learns only from curated sources (set texts, its owner, vetted colleagues) and treats open input as conversation only. This is simple and safe.

**Option D: trust-gated learning with mandatory bootstrapping, anomaly detection and human freeze and rollback.** Learned updates are weighted by a gating function of the source's trust. A curated bootstrapping phase establishes a baseline before open exposure. The reflection-service watches for coordination signatures. A human reviewer can freeze learning (globally or per domain) without stopping responses, and roll back to a checkpoint.

## Decision

The DLA adopts **option D**.

**Gating.** For a contribution from source X in domain D, the gating weight is the belief mass of the integrity-discounted ability trust ([Ontology chapter 4, section 4.9](../04-ontology/04-trust.md)):

```
ω_gate = ω_DLA→X(integrity, general) ⊗ ω_DLA→X(ability, D)
g(X, D) = b(ω_gate)
```

Belief mass is used, not projected probability, so an unknown source with opinions `(0, 0, 1; 0.5)` has `g = 0` and contributes nothing to learned updates however often it repeats itself. Gating applies to acceptance of Claims proposed from conversation into operational or foundational classification, to promotion of ephemeral Claims ([Ontology chapter 7, section 7.9.4](../04-ontology/07-lifecycles-and-knowledge-types.md)), to counting label usages towards new Concepts and Roles (each usage counts `g`, not 1), to community vocabulary and norm detection, and to any compiled response rules. Gating limits what the DLA learns from a contribution, never whether the contribution is recorded and attributed.

**Bootstrapping.** A curated bootstrapping phase is mandatory before any exposure to open or unvetted input: assigned trust (`TrustAssigned`, `u ≥ 0.1`, attributable assigner) in set texts, the teaching team and known colleagues; vetted initial Claims; and initial self-model content. For the first year, consolidation of Claims to foundational status needs reviewer approval.

**Anomaly detection.** The reflection-service watches for coordination signatures: many low-trust sources contributing the same or similar content within a short window, sudden shifts in topic or sentiment, new sources clustering on one Claim. A detected signature freezes gated learning in the affected domain pending human review.

**Freeze.** `LearningFrozen` carries a scope (global, a domain, a set of sources or a set of element kinds). While it is active, the event-service still sequences in-scope proposals into the log but diverts them at fan-out to the held topic `dla.<service>.held` instead of the owner's inbox, so they are recorded but not applied; observations, responses and non-learning maintenance continue ([ADD chapter 6, section 6.7.2](../02-architecture/06-event-architecture.md)). On `LearningUnfrozen` the reviewer releases or discards the held proposals, selectively if needed. A human reviewer can freeze at any time from the audit-service console ([ADD chapter 11, section 11.5.3](../02-architecture/11-security-privacy-safety-audit.md)).

**Rollback.** A human reviewer can roll back to a snapshot at sequence `s` with exclusion rules (by source, producer, correlation identifier or sequence range). `RollbackPerformed` records the snapshot and the rules; every service restores its projections from the snapshot and replays the later events, skipping the excluded ones and re-deriving the consequences of the rest. Rollback never deletes events: the excluded events stay in the log, marked by the record that excludes them ([ADD chapter 6, section 6.9.2](../02-architecture/06-event-architecture.md)). Claims that rested only on excluded contributions disappear from the projections; Claims with independent support keep it.

**Instrumentation.** Every service is instrumented through the signals lifecycle before any deployment beyond isolated testing, and the reviewer can inspect trust state for any interlocutor and recent learning history at any time.

The gating arithmetic for a flood, computed in PatLang:

```patlang
make a function called discount takes ab, bx returns o
  return [ab[0] * bx[0], ab[0] * bx[1], ab[1] + ab[2] + ab[0] * bx[2]]
end

make a function called gate takes integrity, ability returns g
  return discount(integrity, ability)[0]
end

let unknown = [0, 1 - 1, 1]
let g_new = gate(unknown, unknown)
let g_old = gate([9/10, 2/100, 8/100], [8/10, 5/100, 15/100])
print(g_new)
print(g_old)

let flood = 0
let i = 0
while i < 500 do
  let flood = flood + g_new
  let i = i + 1
end
let established = 3 * g_old
print(flood)
print(established)
```

Output, from `v2_interp.exe`:

```
0
18/25
0
54/25
```

Five hundred statements from fresh accounts carry total weight 0; three statements from a long-standing source with integrity `(0.90, 0.02, 0.08)` and ability `(0.80, 0.05, 0.15)` carry 54/25 (2.16). Under projected probability, each unknown source would have counted 0.5 and the flood would have weighed 250.

## Consequences

**Positive.** A coordinated flood from new or low-trust sources is recorded, attributed and visible to the reviewer, but changes nothing in the knowledge model: its Claims stay ephemeral and expire. Established sources continue to teach the DLA. If something does get through, the reviewer can contain it (freeze) without an outage and reverse it (rollback) with the history kept for analysis. Volume 8, SCN-06, follows a coordinated low-trust flood and a trusted source turning out wrong.

**Storage and events.** Gated contributions are still stored in full. Freeze and rollback add substrate events; rollback also requires checkpoints at useful intervals, which costs snapshot storage.

**Trust.** Trust becomes load-bearing for safety, so errors in trust have safety consequences. Assigned bootstrap trust must be attributable and conservative.

**Privacy.** None beyond the existing treatment of contributions as personal data where they concern people.

**Interaction.** Newcomers' contributions are heard and recorded but do not immediately change what the DLA accepts. A learner who teaches the DLA something correct may find it holds the Claim only ephemerally until corroborated or until the learner's trust has grown. The DLA can say so: "I've noted that; I'll treat it as provisional until I can check it."

**Federation.** Peer DLAs are sources like any other: their contributions are gated by the DLA's trust in them, and a compromised peer is contained by freezing learning from it.

**Reasoning.** Gating sits in the acceptance path of every proposal from open input. Coordination detection adds a windowed analysis over proposals.

**Performance.** Small per proposal; coordination detection is periodic.

**Implementation effort.** Gating, bootstrap tooling, anomaly rules, freeze scopes, checkpointing and rollback with projection rebuild, plus reviewer console functions. Instrumentation coverage is release-blocking, equal in priority to features.

**Negative.** Learning from genuinely new, correct sources is slow; a DLA in a fast-moving community will lag its newest contributors. A determined adversary who first earns trust slowly can still do damage; gating raises the cost of attack, it does not eliminate it. Freeze stops legitimate learning in the frozen scope too.

**Neutral.** Gating changes how far a contribution moves the model, not whether it is heard. Every proposal is recorded, attributed and retrievable whatever its gate weight, so the reviewer and later analysis can see exactly what was said and by whom, including contributions that had no effect.

## Rejected alternatives

**Option A** was rejected because content filters judge what is said, not who is saying it or how often; a coordinated campaign asserting plausible falsehoods passes every content filter. It reproduces the Tay failure: frequency standing in for credibility.

**Option B** was rejected because a human cannot review every proposed change in a DLA that processes dozens of tutorials a week; approval would become rubber-stamping, which is worse than a principled automatic rule. Human review is reserved for consolidation in the first year, anomalies, freezes and rollbacks.

**Option C** was rejected because learning from learners and communities is central to the DLA (AP11): a learner's testimony about their own goals, a community's emerging vocabulary, a colleague's correction. Option C would make the DLA's models stale and its community modelling impossible.

## Compliance

1. **Unknown sources contribute nothing.** A test proposes the same Claim from 500 new sources and confirms it remains ephemeral and no Concept or norm threshold is reached.
2. **Gate formula.** Unit tests reproduce `g = 0` for unknown sources and `g = 18/25` for the worked example.
3. **Recording is not gated.** The same test confirms every contribution is recorded and attributed.
4. **No open exposure before bootstrap.** Deployment checks refuse to enable open-input channels until a bootstrap completion record exists.
5. **Freeze preserves responses.** A test freezes learning and confirms that responses continue, that in-scope proposals are sequenced into the log and appear on the held topic, and that no knowledge- or trust-changing state events result from them until release.
6. **Rollback.** A test injects a corrupting episode, rolls back to the prior snapshot excluding the episode's correlation identifier, and confirms projections equal a replay of the log without the excluded events, with those events still present in the log.
7. **Instrumentation.** Every service answers `status`; a missing signals interface blocks release.

## Related

- **Principles:** AP3, AP9, AP11.
- **Requirements areas:** SAF, TRU, AUD, EVT, COM.
- **ADRs:** ADR-003, ADR-012 (belief mass), ADR-004 (checkpoints and history), ADR-008 (gated vocabulary), ADR-013.
- **Anti-patterns:** ANTI-14 ungated learning, ANTI-12 transparency/audit conflation, ANTI-04 trust collapse.

## Notes since acceptance

*2026-12-08.* The integrity term of the gating formula is replaced by ADR-021: `ω_gate = ω_I(X, D) ⊗ ω_A(X, D)`, with effective integrity in the domain rather than the general relation. For sources whose integrity record is all in `general`, the value is unchanged. The rest of this decision stands.
