# ADR-002: Claims, not facts: attributed claims with separate stances

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

A knowledge store must decide what its basic unit says. The conventional choice is the fact: a row, a triple or a document chunk asserting that something is so. Facts are compact, easy to query and easy to reason with. They are also silent on three questions the DLA must answer every day: who said this, on what basis, and how sure should anyone be?

The DLA's world is full of conflicting assertions from sources of uneven reliability. The module handbook says the second assignment is due on 14 March; a student in the study group says it was extended. The *Java Language Specification* says object variables hold references; Ben said in a tutorial that assigning one object variable to another copies the object. A review article reports that spaced practice improves retention; a blog post that cites the same review says the same thing, and a student says it made no difference to them. A lecturer's view on Java deserves weight; the same lecturer's view on employment law deserves much less.

The DLA must also represent positions that differ from its own. Teaching depends on knowing what the learner believes, including what they believe wrongly. A learner who holds the copy-on-assignment misconception is not a data-quality problem to be cleaned up; that belief is the most important thing in their learner model, because teaching acts on it. Two communities may use "agile" in incompatible ways, and the DLA may have no business deciding which is right. And the DLA itself is fallible: its own conclusions about a learner's readiness for assessment have been wrong before, and that record should weigh them.

The folksonomological reification work drew a related distinction between representing each person's knowledge as a separate ontology and storing knowledge in a single ontology that can represent divergent views, linked to individuals through a reified layer. The second keeps disagreement visible and lets meaning emerge from many contributions ([Ontology chapter 1, section 1.1.1](../04-ontology/01-foundations.md); Rationale chapter 5). It requires that every contribution carry its contributor.

Finally, the belief-revision tradition (Alchourrón, Gärdenfors and Makinson, 1985; Doyle, 1979) shows that a system which revises what it holds needs to know why it holds it. A truth maintenance system records justifications so that withdrawing a premise withdraws what rested on it. A fact store without justifications can only overwrite.

## Problem

What is the basic unit of knowledge in the DLA, and how are the positions that different holders (including the DLA itself) take towards that knowledge represented?

## Options considered

**Option A: a fact store with metadata.** Knowledge is stored as facts (subject, predicate, object), each with optional metadata fields: source, timestamp, a confidence score. Conflicting facts are resolved on write, by recency or by source priority. This is the simplest option, fits standard triple stores and graph databases, and gives fast queries ("what is true of X?"). Metadata gives some provenance without changing the model.

**Option B: per-holder knowledge bases.** Each person, community and the DLA itself has its own knowledge base of facts. Ama's knowledge base contains what Ama believes; the DLA's contains what the DLA believes. Disagreement is represented by difference between knowledge bases. This gives every holder a clean, consistent view and makes the learner model simply "Ama's knowledge base". It matches how personal knowledge managers work.

**Option C: attributed Claims with a single confidence, no separate stances.** Every proposition is a Claim with a claimant, evidence and confidence. The DLA's view of the Claim is its confidence. Other holders' views are represented as further Claims about them ("Ben believes that assignment copies objects"). This keeps attribution and evidence while avoiding a second element kind.

**Option D: attributed Claims plus separate Stances.** A Claim is a reified proposition with a claimant, evidence, provenance, a computed confidence, a classification and a revision history. A Stance is a holder's position on a Claim: accept, reject or suspend, with an opinion and a rationale. The DLA's own Stances are its Beliefs. Confidence (how well the evidence supports the Claim) and Belief (what the DLA decides to accept) are distinct.

## Decision

The DLA adopts **option D**.

- **Every proposition the DLA records is a Claim** ([Ontology chapter 3, section 3.2](../04-ontology/03-epistemic-elements.md)). A Claim has a `proposition` (text form always; structured form where available), a required `claimant`, `subjects`, a `domain` that decides which Trust relation weighs the claimant, a `modality` (assertion, hypothesis, prediction, definition, norm, report), a computed `confidence` opinion, a `classification`, and an evidence index. No other element kind holds propositional knowledge. Even foundational assumptions, including the DLA's own trust policy, are Claims with claimants and non-zero uncertainty ([Ontology chapter 3, section 3.1](../04-ontology/03-epistemic-elements.md)).
- **Every position on a Claim is a Stance** ([Ontology chapter 3, section 3.3](../04-ontology/03-epistemic-elements.md)): `holder`, `claim`, `position`, `opinion`, `rationale`, `inferred`, `since`. A Belief is a Stance whose holder is the DLA's self element `<dla-id>/dla/0000000001`; `BeliefCreated` and `BeliefRevised` are Stance events with that holder.
- **Ownership is split** as the canonical service list fixes: model-service owns Claims and Evidence; reflection-service owns the DLA's Beliefs; identity-service owns the Stances of learners as part of their learner models.
- **Confidence and Belief are separate computations.** Confidence is computed from evidence by the algorithm in [Ontology chapter 3, section 3.5](../04-ontology/03-epistemic-elements.md) and [ADD chapter 7](../02-architecture/07-epistemic-and-trust-runtime.md). The Belief position is decided by the reflection-service's belief policy from confidence, related Claims and Contradictions (default: accept when `b ≥ 0.7` and `u ≤ 0.25`; reject when `d ≥ 0.7` and `u ≤ 0.25`; otherwise suspend).
- **Content-equal Claims from different claimants stay distinct**, linked by `same_as` between their propositions, so that "five independent claimants assert this" is visible ([Ontology chapter 3, section 3.2.4](../04-ontology/03-epistemic-elements.md)).

## Consequences

**Positive.** The four situations a single truth value cannot represent are all direct: a source asserts P and the DLA accepts it; a source asserts P and the DLA rejects it; a learner accepts P and the DLA rejects it; two communities take opposite positions and the DLA suspends judgement. Ben's misconception is one Claim (claimant Ben, domain `object-reference-semantics`), Ben's accepting Stance, and the DLA's rejecting Belief. Teaching can target the Stance; a later Stance revision from accept to reject is direct evidence of learning ([Ontology chapter 7, section 7.3](../04-ontology/07-lifecycles-and-knowledge-types.md)).

**Storage.** Nothing is overwritten. A changed view produces a new Claim, a new Evidence item, a revised confidence or a revised Stance. Storage is larger than a fact store's: each proposition costs a Claim element, an `about` Relationship per subject, at least one Evidence element, an explanation record for its confidence, and Stances for each holder whose position is known. For the spaced-practice example in the Ontology, one proposition carries four Evidence items, four discount computations and one fused confidence. Retention and compaction rules bound this growth (ANTI-11).

**Events.** The proposal and acceptance flow (`ClaimProposed` then `ClaimRecorded`, `StanceProposed` then `StanceRecorded` or `BeliefCreated`) doubles the event count for every new proposition compared with direct writes. In return, every rejection is recorded with a reason (`ProposalRejected`), which is itself useful evidence about sources.

**Trust.** Because every Claim has a claimant and a domain, trust can weigh it: evidence from a source is discounted by the DLA's trust in that source, in the Claim's domain, before fusion. Without attribution there is nothing to weigh (ANTI-08). This decision is therefore a precondition of ADR-003.

**Privacy.** Claims about a person and Stances held by a person are `personal` by default ([Ontology chapter 1, section 1.8](../04-ontology/01-foundations.md)). Because everyone's Claims sit in one graph, disclosure must be enforced per element, not per store; a query for Claims whose subject or claimant is Ama finds everything erasure must remove.

**Interaction.** The DLA speaks in attributed terms: "the module handbook states the deadline is 14 March; two students in the study group say it was extended; I have not been able to confirm the extension." It does not assert contested matters as settled. Phrasing that preserves attribution is a constraint on the interaction-service's prompt contracts ([ADD chapter 10](../02-architecture/10-language-model-integration.md)).

**Federation.** Sharing a Claim shares its claimant and evidence. A receiving DLA weighs it by its own trust in the claimant instead of importing another DLA's conclusion as fact (Volume 7).

**Reasoning.** Inference uses Claims with their confidence, so conclusions inherit uncertainty: an `inference` Evidence item is never stronger than its weakest premise ([Ontology chapter 3, Table 3.1](../04-ontology/03-epistemic-elements.md)). Rule-based contradiction detection needs structured propositions; text-only Claims take part only once a structured form is supplied by `ClaimRevised`. Queries become more expensive: "what does the DLA accept about Java inheritance?" is a join of Claims, confidence and Beliefs, not a lookup.

**Implementation effort.** Two element kinds where a fact store has one, a belief policy, a predicate catalogue with contradiction specifications, and per-holder ownership rules. Developers used to fact stores will repeatedly be tempted to add a shortcut "is_true" field; code review has to resist it.

**Negative.** Every proposition costs several elements and at least two events where a fact store would write one row, and every question about what the DLA knows becomes a join over Claims, confidence and Stances. Text-only Claims stay outside rule-based contradiction detection until a structured form is supplied, so for a time the knowledge model holds propositions it cannot reason over. The vocabulary is harder to teach: reviewers and policy authors must keep "the DLA accepts P", "Ben asserts P" and "P has confidence `(0.80, 0.05, 0.15)`" apart, and the interaction-service has to present that distinction to learners without overwhelming them.

**Neutral.** A fact-like view can still be computed for display ("the DLA currently accepts these Claims about X"), as a projection. It is never stored as the system of record.

## Rejected alternatives

**Option A** was rejected because metadata on facts is optional, gets dropped, and does not participate in reasoning. Conflict resolution on write discards one side of every disagreement, so the DLA could never represent that Ben holds a misconception, and could never recover the losing side if the winner later proved wrong. A single confidence score on a fact cannot distinguish "the evidence is weak" from "the DLA is unsure whether to believe it", which are different conditions with different remedies. Option A is the fastest route to ANTI-08 and ANTI-09.

**Option B** was rejected for the reasons the folksonomological reification work gives against multiple ontologies: it loses shared structure behind incompatible identifiers, multiplies redundant copies, and makes the relationships between holders' views (the point of interest) a matter of diffing stores. It also makes Claims made by one person about another (a lecturer's assessment of Ama) awkward: whose knowledge base holds them? And it gives the DLA's own knowledge base no principled way to weigh what it imports from others.

**Option C** was rejected because collapsing the DLA's position into confidence conflates evidence with decision. The DLA must be able to hold a Claim with moderately strong evidence in suspension because it conflicts with a better-supported Claim, and explain exactly that ([Ontology chapter 3, section 3.3.2](../04-ontology/03-epistemic-elements.md)). Representing others' positions as Claims about them ("Ben believes P") pushes stance information into proposition text where it cannot be queried uniformly, and makes contradiction detection between a learner's position and the DLA's accepted Claims a special case instead of the stance-claim conflict type.

## Compliance

1. **No unattributed propositions.** A schema check on every `ClaimRecorded` rejects a missing or unresolvable `claimant`, and a replay check asserts invariant 4 of [Ontology chapter 1, section 1.11](../04-ontology/01-foundations.md): every Claim has a claimant, every Stance a holder.
2. **No truth fields.** Code review and a schema lint reject any field named like `is_true`, `fact`, `verified` or `correct` on any element kind; the Ontology defines none.
3. **Stance ownership.** A log scan confirms that `BeliefCreated`/`BeliefRevised` come only from reflection-service and that learner `StanceRecorded`/`StanceRevised` come only from identity-service.
4. **Disagreement round-trip.** A test records Claim P from source S1, the negated Claim from S2, a learner Stance accepting P, and checks that all three elements and a Contradiction exist after replay, and that neither Claim was overwritten.
5. **Belief follows policy.** A property test generates confidences around the policy thresholds and checks that the Belief position and its recorded rationale match the policy version in force.
6. **Foundational Claims stay Claims.** A query over foundational Claims confirms each has a claimant, evidence and `u > 0`.

## Related

- **Principles:** AP2 (claims, not facts), AP3, AP7.
- **Requirements areas:** EPI, IDN, PRV, FED.
- **ADRs:** ADR-003 (trust weighs claimants), ADR-006 (contradictions between Claims and Stances), ADR-012 (opinions as the representation of confidence), ADR-017 (learner Stances are open to the learner).
- **Anti-patterns:** ANTI-08 unattributed knowledge, ANTI-09 facts without revision, ANTI-02 vector-store centrism.
