# ADR-021: Domain-scoped integrity, with the general record as prior

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-08 |
| Deciders | DLA architecture group |

## Context

Integrity is the trust facet for honesty and keeping commitments (Ontology chapter 4, section 4.3). The suite used it in two places, inconsistently:

- Trust-gated learning (ADR-014; Ontology section 4.9) discounts a source's ability in domain D by its integrity in the **general** domain: `ω_gate = ω(integrity, general) ⊗ ω(ability, D)`.
- Ontology section 4.3.1 says evidence is weighed by "ability in D; integrity (any domain) as a discount on testimony". But the confidence algorithm (Ontology section 3.5.1) discounted each item by **ability only**, so a highly able but untrustworthy source counted at full weight.

Holding integrity only in `general` also loses information people rely on. Rowan writes careful arguments but has twice cited papers that did not say what Rowan said they did (ADR-003, Context). That is a failing in academic writing in `trust-systems`, and it is not evidence that Rowan breaks commitments to the reading group. Conversely, a student who presents output they did not produce in a `java` tutorial has shown something about their conduct in tutorials, which bears only partly on what they say about a book they read. Integrity varies by setting, and the record should keep the setting.

The integrity of the sources a person relies on also matters, but only through what the person chose to stand behind. Inferring someone's honesty from who they associate with would be guilt by association. It would also be unfair to learners who sit in the same study group as a dishonest peer.

## Problem

In which domain is integrity held, how is it combined across domains and with others' opinions, and where does it apply?

## Options considered

**Option A: Integrity in `general` only, applied everywhere.** Keep every integrity relation in `general`, and add the missing integrity discount to the confidence algorithm. This is the smallest change. But it merges conduct in different settings, so a single domain-specific lapse lowers a source's weight in every subject.

**Option B: Domain-scoped integrity, with the general record as a weighted prior.** Record each integrity observation in the domain where it arose, and in `general` when it is not tied to a subject. The effective integrity in D sums the evidence:

- D's own evidence in full;
- the general record in full;
- each other domain's evidence weighted by its distance from D.

That opinion is fused with explicit recommendations and attestations. Vouching for something later shown fabricated is integrity evidence. Association is not. Integrity discounts every evidence item. A document's integrity comes from its own record and its authors' and publisher's. A reviewed publication discounts on doubt only, and an unreviewed document is weighed like its author's testimony.

**Option C: Domain-scoped integrity with a separate general baseline.** Keep a domain relation and an always-present general relation per source and fuse the two for every decision. Domain-specific conduct is still visible. But each domain observation must also be added to the baseline, or the baseline ignores most of the record, and adding it counts the observation twice when the two are fused.

**Option D: Option B plus integrity inferred from social neighbours.** Also pull a source's integrity towards that of the people they are closely connected to, weighted by tie strength. Gaps fill faster for newcomers. But it is guilt by association, it lets one dishonest member lower the standing of a whole study group, and it creates echo effects of the kind propagation rules forbid (Ontology section 4.6.4).

## Decision

The DLA adopts **option B** (Ontology chapter 4, sections 4.3.1, 4.4.1, 4.4.3, 4.5.1, 4.6.1 and 4.9; chapter 3, section 3.5.1).

- **Recording.** Each integrity observation is recorded once. It goes in the domain where it arose, or in `general` when it is not tied to a subject: a kept commitment, credit given in conversation.
- **Effective integrity.** For a source X and domain D:
  - `r = r(X, D) + r(X, general) + Σ t(D', D)·r(X, D')`, and likewise for `s`;
  - `t = 1/2` for domains within two concept-graph steps of D, and `1/4` for all others;
  - the result is converted to an opinion with `W = 2` and fused cumulatively with integrity propagated through recommender relations or attested by peers.
- **Unknown integrity.** For gating, an unknown source stays unknown, `(0, 0, 1)`, so it teaches the DLA nothing. For weighing testimony, a presumption of good faith, `(1/2, 0, 1/2)`, applies and is marked in the explanation record.
- **Vouching.** Endorsing a Claim or recommending a source that later proves fabricated is negative integrity evidence in the Claim's domain, with weight 1/2. Accurately attributed relaying is not vouching; when checked, it is positive integrity evidence.
- **No association.** Social connection alone is never integrity evidence.
- **Confidence.**
  - Testimony, from a person, a DLA or a Community, is discounted by `ω_I(source, D) ⊗ ω_A(source, D)`.
  - A reviewed publication (`editorial_control` `peer-reviewed` or `edited`) is discounted by `(1 − d_I, d_I, 0) ⊗ ω_A(source, D)`, where `d_I` is the disbelief in the Resource's effective integrity. That integrity combines the Resource's own record (retractions, fabricated or misattributed citations) with its authors' and publisher's integrity, each discounted by `(0.7, 0, 0.3)`. Doubt reduces a reviewed document's weight; mere lack of knowledge about its authors does not.
  - An unreviewed document (`none` or `unknown`) is weighed like its author's testimony, under the presumption of good faith when the author is unknown.
  - This rests on an assumption: that peer review and editorial control give a published document a baseline of integrity. The assumption is recorded, and is checkable through the integrity evidence that retractions and failed replications leave against venues. It is open question OQ-13 (ADD chapter 14).
  - The DLA's own observations take self-trust in the ability facet only, and an instrument (an exercise checker, a quiz engine, the isolated runner) takes its ability only.
- **Gating.** ADR-014's formula becomes `ω_gate = ω_I(X, D) ⊗ ω_A(X, D)`. ADR-014's other rules stand: belief mass rather than projected probability, the bootstrapping phase, coordination monitoring, freeze and rollback.

## Consequences

**Positive.** The confidence algorithm now does what the facet table always said: a brilliant source who fabricates citations is weighed by both their ability and their honesty. A domain-specific lapse affects mainly that domain. In the Ontology's example, Ben's `java` incident leaves Ben's integrity in `learning-science` at `(0.706, 0.059, 0.235)` rather than `(0.600, 0.200, 0.200)`. Sources whose record is all in `general` are unaffected, so existing gating values are unchanged.

**Trust.** Trust relations keep their key `(trustor, trustee, domain, facet)`. Integrity relations in domains other than `general` become common rather than rare. The weighted sums are computed at decision time and not stored (Ontology section 4.4.3), so transferred evidence cannot accumulate.

**Reasoning.** Confidence values change wherever testimony carries evidence, and wherever a document has integrity evidence against it. The worked example in Ontology section 3.5.2 moves from `(0.253, 0.030, 0.717)` to `(0.233, 0.018, 0.748)`; the blog post, now weighed like an unknown author's testimony, accounts for most of the change. In Volume 8, SCN-07 the Belief turns to `accept` after the fifth study rather than the fourth.

Full integrity discounting of reviewed documents was considered and rejected. It weighs each study three times over (integrity, ability, method). With integrity known only through a journal, SCN-07's five primary studies would reach `(0.647, 0.007, 0.346)` and never resolve a Gap they plainly answer.

**Events.** No new event types. `TrustObserved` already carries domain and facet. Its `cause_kind` gains the value `vouched-fabrication` (Volume 5, section 5.2).

**Privacy.** Integrity evidence in a domain is personal data like any other Trust relation. Excluding inference from association removes a route by which one person's conduct would become data about another.

**Performance.** Effective integrity needs a source's integrity relations across domains. A source has few of them, so the sum is a short scan of a relation list the trust projection already indexes by trustee.

**Implementation effort.** Moderate:
- the trust-service's integrity lookup, and the concept-graph distance check, which domain transfer already needs;
- the confidence step and its explanation record;
- the vouching rule in the trust evidence rules;
- recomputing the worked examples and the scenario values that use testimony.

**Negative.** The treatment of reviewed documents depends on the assumption that review confers a baseline of integrity, which the replication crisis in several fields gives reason to question. If it proves wrong for a venue, the venue's integrity record corrects it, but only after failures are recorded. Explanation records grow, since each item now lists two facets and, where it applies, the presumption of good faith. Policy authors must say in which domain an integrity observation arises, which takes judgement at the boundary between `general` and a subject.

**Neutral.** Benevolence stays in `general`; nothing in the suite yet needs it per domain. Disclosure decisions use integrity and benevolence in `general` (Ontology section 4.3.1).

## Rejected alternatives

**Option A** was rejected because it records a lapse in one setting as a lapse everywhere. It would be reconsidered only if domain-level integrity evidence turned out too sparse to matter in practice.

**Option C** was rejected because it either ignores most of the record or counts each domain observation twice. Option B's weighted sum keeps the general record's role as a prior without either fault.

**Option D** was rejected because inference from association is unfair to the people it touches and spreads one person's misconduct through a network. It would be reconsidered only for modelled trust between other parties (Ontology section 4.5.4), never for the DLA's own weighting, and only with a further ADR.

## Compliance

1. **Recorded once.** A schema check confirms that every integrity `TrustObserved` names exactly one domain. A replay test confirms that no observation contributes to two integrity relations.
2. **Effective integrity.** A unit test reproduces the Ontology's Ben example: `(3/5, 1/5, 1/5)` in `java` and `(12/17, 1/17, 4/17)` in `learning-science`.
3. **Confidence uses both facets.** A unit test reproduces Ontology section 3.5.2, `(0.233, 0.018, 0.748)`, and its explanation record lists the integrity, ability and method discount for each item.
4. **Presumption only for weighing testimony.** A test confirms that a person with no integrity evidence gets `(1/2, 0, 1/2)` in confidence computation and `g = 0` in gating.
5. **Reviewed documents on doubt only.** A test confirms that a peer-reviewed document with no integrity evidence against it is weighed by its ability alone, that a retraction for misconduct scales its contribution by `1 − d_I`, and that an unreviewed document by an unknown author is weighed under the presumption of good faith.
6. **No association.** Code review and a grep of the trust evidence rules confirm that no rule derives integrity evidence for X from another party's integrity, except through recommender relations, attestations or X's own vouching.

## Related

- **Principles:** AP3 (trust is first-class), AP2 (claims, not facts).
- **Requirements areas:** TRU, EPI, PRV (gating).
- **ADRs:** ADR-003 (faceted contextual trust: refines where integrity is held), ADR-014 (trust-gated learning: replaces its gating formula's integrity term), ADR-012 (subjective-logic opinions).
- **Anti-patterns:** ANTI-04 (trust collapse: a single global score).
