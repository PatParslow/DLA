# ADR-003: Trust as a first-class, contextual, faceted opinion (no global scalar)

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

Almost every decision the DLA takes depends on trust. When it computes confidence in a Claim, each item of evidence is weighed by how far the DLA trusts the source and the method that produced it. When it decides whether to learn from a conversation, the speaker's standing decides how much the conversation counts (ADR-014). When it decides whether to share a learner's progress with a peer DLA, it needs to know whether that peer will act in the learner's interest. When it propagates an estimate of a stranger's competence, it relies on its trust in intermediaries as judges of others. When it decides whether to escalate a question to a stronger language model or a human, its trust in its own judgement in that domain is the deciding input.

These decisions call on different things. Sam, the lecturer, knows Java very well and has said nothing reliable about employment law. Rowan, a researcher, writes careful arguments but has twice cited papers that did not say what Rowan claimed: high competence, doubtful citation practice. Ben is a well-meaning novice who always credits others' work: high integrity, low ability in most of the module's domains. A peer DLA operated by a reading group shares useful material but has, on occasion, promoted its own community's resources over better ones: good ability, weaker benevolence. A textbook is excellent on Java 8 and silent on later language features.

The distributed embedding calculus of trust sets out four properties any representation of trust must respect: subjectivity (trust belongs to a trustor–trustee pair), dynamicity (it changes with interaction), context-dependence (trust in code review does not transfer to financial cosigning) and asymmetry (A's trust in B is not B's trust in A). It also separates positive evidence, negative evidence and uncertainty, because "a relationship with no interaction history and a relationship with a long history of exactly balanced positive and negative outcomes both have low net trust, but they call for very different handling". Mayer, Davis and Schoorman's integrative model (1995) distinguishes ability, integrity and benevolence as separate grounds for trust, and these fail independently.

The conventional engineering answer is a reputation score: one number per entity, perhaps per platform. It is simple, cheap, easy to display and easy to threshold. It is also the representation the calculus was written to replace.

## Problem

How does the DLA represent trust: as a property of an entity or as a relation; as a number or as something richer; globally or scoped to contexts and aspects; and how is each trust value justified?

## Options considered

**Option A: a global reputation scalar per entity.** Each entity has one trust score in `[0, 1]`, updated by positive and negative outcomes. It is simple to compute, store, explain at a glance ("Sam: 0.86") and use in thresholds. Most deployed reputation systems work this way, and it needs no domain model.

**Option B: domain-scoped scalars.** Each (entity, domain) pair has a score. This captures the difference between Sam on Java and Sam on employment law while keeping arithmetic and display simple. It is a common refinement of option A and handles the most obvious failure.

**Option C: learned experiential embeddings.** Each directed relationship is represented by a learned vector of its interaction history and context, as in the calculus; trust between parties with no history is estimated from embedding similarity. This captures subjectivity and context in full, generalises to pairs with no direct history, and scales with interaction volume.

**Option D: a first-class Trust relation keyed by trustor, trustee, domain and facet, holding a subjective-logic opinion derived from evidence counts, with a derivation type and an explanation record.** Trust is a model element with its own lifecycle. Its key is `(trustor, trustee, domain, facet)`; the domain is a Concept or Role from the concept graph; the facet is ability, integrity or benevolence; the value is an opinion `(b, d, u; a)`; the derivation is direct, propagated, attested or assigned; and every value has an explanation record.

## Decision

The DLA adopts **option D**, as specified in [Ontology chapter 4](../04-ontology/04-trust.md) and realised at run time by the trust-service ([ADD chapter 7](../02-architecture/07-epistemic-and-trust-runtime.md)).

1. **Trust is a relation, never a property.** There is at most one active Trust relation per key per derivation. There is no field, table or cache holding "how trustworthy X is" in general.
2. **Domain is mandatory.** Domains are Concepts or Roles, so they inherit the concept graph's structure. Domain transfer is allowed only by explicit rules with discounts (narrower to broader `(0.6, 0, 0.4)`, broader to narrower `(0.5, 0, 0.5)`, related `(0.3, 0, 0.7)`, at most two concept-graph steps), and transferred estimates are never stored as relations ([Ontology chapter 4, section 4.4.2](../04-ontology/04-trust.md)).
3. **Facets are distinct.** Ability is used to weigh a source's Claims in a domain; integrity discounts testimony and governs reliance on commitments; benevolence governs disclosure and federation. Where a decision needs two facets they are combined by discounting, not averaging, because a source with no integrity contributes nothing reliable however able ([Ontology chapter 4, section 4.3.1](../04-ontology/04-trust.md)). Ability relations in the root domain `general` are accepted only when evidence spans many domains, and are used only as a last-resort fallback.
4. **Values are opinions from evidence.** Direct trust accumulates `TrustObserved` outcomes with asymmetric weights (`α = 1` for positive, `β = 2` for negative) and decays towards uncertainty over time (ADR-012, ADR-018).
5. **Derivations are explicit.** Direct, propagated (discounted along recommender paths, maximum three hops, path-length discount `λ = 0.8`), attested (signed statements discounted by recommender trust in the attester) and assigned (bootstrap, with `u ≥ 0.1`) relations are distinguished, and propagated estimates are never fed back as evidence.
6. **Every trust value is explained.** Each `TrustRevised`, `TrustPropagated`, `TrustReviewed` and `TrustAssigned` writes an explanation record naming operator, parameters with policy version, inputs and the events they came from ([Ontology chapter 1, section 1.9](../04-ontology/01-foundations.md)).
7. **Trust is separate from confidence.** Trust concerns sources and relationships; confidence concerns the support for a Claim. They are computed, stored and reviewed separately ([Ontology chapter 3, section 3.5.3](../04-ontology/03-epistemic-elements.md)).

## Consequences

**Positive.** The cases in the Context section are each representable. Sam's Claim about Kotlin is weighed by transfer from `java`: `(0.80, 0.05, 0.15)` discounted by `(0.3, 0, 0.7)` gives `(0.24, 0.015, 0.745)`, mildly positive with high uncertainty. Sam's Claim about employment law finds no relation and no transfer path, so the unknown-source default `(0, 0, 1)` reduces it to pure uncertainty. Rowan's arguments are weighed by high ability trust while the integrity discount on their citations prompts checking. Ben's testimony is discounted for ability but their attributions earn integrity evidence. A peer DLA's weak benevolence restricts disclosure without affecting how its Claims are weighed. A refutation costs as much as two corroborations, and the explanation record says so.

**Storage.** The number of potential relations is the product of trustors, trustees, domains and three facets. In practice relations are created only when evidence or assignment exists, so storage grows with interaction, not with the product. A DLA with 200 people, 40 Resources and 300 active Concepts holds perhaps a few thousand relations after a year; each carries evidence weights, a bounded basis list and an explanation record pointer.

**Events.** Every trust-relevant outcome is a `TrustObserved` event with key, outcome, weight, cause and activity. Reviews emit `TrustReviewed`; changes emit `TrustRevised`; recomputation of propagated estimates emits `TrustPropagated`. Large drops are flagged to the reflection-service, which schedules recomputation of confidence for Claims that relied on the source (Volume 8, SCN-06).

**Trust.** Trust becomes interpretable at every step: a learner, reviewer or peer can ask why the DLA trusts a source in a domain and receive paths, counts and parameters, each traceable to observed events. This is what AP3 demands.

**Privacy.** Trust relations whose trustee is a person are `personal`. Modelled trust between other parties (how far Ama trusts Ben) is used for community modelling and suggesting whom to ask, never for evidence weighting, and is disclosed only under grants ([Ontology chapter 4, section 4.5.4](../04-ontology/04-trust.md)). Trust never implies access (AP7): a highly trusted peer still sees only what disclosure grants allow.

**Interaction.** The DLA can tell a learner "I weigh the set textbook heavily on Java semantics, but I have little evidence about it on Java 21 features", and can tell its owner "I am often wrong about learners' readiness for this assessment" from self-trust ([Ontology chapter 4, section 4.8](../04-ontology/04-trust.md)).

**Federation.** Directed, domain-scoped, faceted relations are what trust negotiation between DLAs needs: a peer is trusted for its ability in a domain and its integrity and benevolence generally, and attestations it signs are discounted by recommender trust in it (Volume 7).

**Reasoning.** Propagation is a bounded graph search per key: all simple paths up to three hops within one facet and compatible domains, best path per first-hop intermediary, paths sharing intermediaries collapsed, groups fused cumulatively. The propagation cache must be invalidated when any relation on a cached path changes.

**Performance.** Propagation is the most expensive trust operation. With a three-hop limit and a sparse recommender graph it stays tractable on a workstation, but its cost must be benchmarked at increasing graph sizes before release ([ADD chapter 14](../02-architecture/14-risks-gaps-open-questions.md) records the scaling risk).

**Implementation effort.** Considerably more than a scalar: domain graph, transfer rules, three facets, four derivations, explanation records, review scheduling. Developers will be tempted to add a convenience "overall trust" for dashboards; it must remain a display computation that is never stored or used in decisions.

**Negative.** Decision rules become harder to write: thresholds must be stated on `b`, `d` and `u` separately and on the right facet and domain. Policy authors need training to avoid writing the equivalent of a global score through the `general` domain.

**Neutral.** A single number can still be displayed where a person wants one, for example the projected probability of ability trust in the domain under discussion, provided it is computed on demand from the relation and labelled with its facet and domain. The decision constrains what is stored and what decisions use, not what a dashboard may show.

## Rejected alternatives

**Option A** was rejected because it violates all four properties of the calculus at once. It cannot distinguish Sam on Java from Sam on employment law, the brilliant fabricator from the honest novice, or a stranger from an entity with balanced history. It is also the representation most easily manipulated: one score per entity can be raised by many cheap positive interactions in an easy domain and then spent in a hard one. ANTI-04 names this failure.

**Option B** was rejected because domain alone does not separate the grounds of trust. A domain-scoped scalar still merges ability with integrity, so Rowan's careful reasoning and unreliable citations average into a middling score that describes neither. A scalar also loses uncertainty: a new contact with no history and a long-standing contact with mixed history receive the same number.

**Option C** was rejected for version 1, not permanently. The calculus itself names three limits: cold start (a new entity has no meaningful embedding), interpretability (a learned similarity function is hard to explain to an affected person) and adversarial manipulation (cheap favourable interactions can shape one's own embedding). A new DLA serving one lecturer and a module's students has little interaction volume, must explain trust to learners, and must resist coordinated manipulation. Option D keeps every `TrustObserved` event with key, outcome, cause and activity, so an embedding-based derivation can be added later without changing the data model (ADR-012; [Ontology chapter 4, section 4.10](../04-ontology/04-trust.md)).

## Compliance

1. **No global scores.** A schema lint fails on any stored field or table keyed only by entity whose value is a trust number. A grep for identifiers such as `reputation`, `trust_score` or `overall_trust` outside display code fails the review.
2. **Key completeness.** Every `TrustRevised`, `TrustObserved`, `TrustAssigned` and `TrustPropagated` event validates with non-null trustor, trustee, domain and facet (invariant 4, [Ontology chapter 1, section 1.11](../04-ontology/01-foundations.md)).
3. **Explanation coverage.** For every active Trust relation, the explanation record exists and its inputs resolve to events in the log; a replay test recomputes each opinion from its explanation inputs and compares exactly.
4. **Facet separation.** Unit tests construct a source with high ability and low integrity and confirm that its testimony is discounted while its ability-weighted contribution is not inflated by averaging.
5. **Transfer is not stored.** A test requests trust for a key with no relation, confirms a transferred estimate is used, and confirms no new Trust relation exists afterwards.
6. **Asymmetry is in force.** A test applying eight positive and one negative outcome to an empty relation expects `(2/3, 1/6, 1/6)` exactly under default policy.
7. **No echo.** A test confirms that no `TrustObserved` event has a `TrustPropagated` event as its cause.

## Related

- **Principles:** AP3 (trust is first-class), AP7 (trust never implies access), AP9.
- **Requirements areas:** TRU, EPI, PRV, FED, AUD.
- **ADRs:** ADR-002 (claimants to weigh), ADR-012 (opinions and the deferral of embeddings), ADR-014 (trust gates learning), ADR-018 (exact arithmetic for trust values).
- **Anti-patterns:** ANTI-04 trust collapse, ANTI-08 unattributed knowledge, ANTI-14 ungated learning.

## Notes since acceptance

*2026-12-08.* ADR-021 refines where integrity is held. Integrity is recorded in the domain where conduct occurred, with the `general` record as prior, and combined into effective integrity per domain. It now discounts testimony in the confidence algorithm, as this record's decision item 3 intended. Where this record speaks of integrity held "generally", read effective integrity.
