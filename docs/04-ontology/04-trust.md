# Chapter 4: Trust

This chapter defines how the DLA represents trust: the Trust relation, its domains and facets, how trust is derived (directly, by propagation, by attestation or by assignment), how it changes, and how every trust value is explained. ADD chapter 7 describes the runtime that maintains trust; Rationale chapter 6 explains why trust is designed this way.

## 4.1 Trust is a relation, not a property

The DLA never stores "how trustworthy X is". It stores how far a particular trustor trusts a particular trustee, in a particular domain, in a particular respect, on particular evidence. This follows the four properties the distributed embedding calculus of trust sets out for any representation of trust:

- **Subjectivity**: the same history can warrant different trust for different trustors, so trust belongs to the (trustor, trustee) pair, not to the trustee.
- **Dynamicity**: trust changes as interactions occur.
- **Context-dependence**: "trust in one domain (code review) does not transfer automatically to another (financial cosigning) between the same two parties."
- **Asymmetry**: "A's trust in B need not equal B's trust in A", so relations are directed.

A single global score per entity violates all four. It is forbidden (ANTI-04, ADR-003).

## 4.2 The Trust relation

| Field | Type | Meaning |
|-------|------|---------|
| `trustor` | entity id | Who trusts. Usually the DLA itself; may be a person or community whose trust the DLA models. |
| `trustee` | entity id | Who or what is trusted. |
| `domain` | concept or role id | The context of the trust (section 4.4). |
| `facet` | enum | `ability`, `integrity`, `benevolence` (section 4.3). |
| `opinion` | Opinion | Current trust opinion. |
| `evidence_r`, `evidence_s` | rationals ≥ 0 | Positive and negative evidence weights (quantised, Chapter 1 section 1.5.6). |
| `derivation` | enum | `direct`, `propagated`, `attested`, `assigned` (section 4.6). |
| `basis` | list of event ids | The events the current value rests on (bounded to the most recent N; full history in the log). |
| `last_decayed_at` | timestamp | When decay was last applied. |
| `last_reviewed_at` | timestamp | When the trust-service last reviewed it. |
| `policy_version` | string | Which trust policy parameters apply. |
| `explanation` | explanation record id | How the current opinion was computed. |

The relation is identified by its key `(trustor, trustee, domain, facet)`. There is at most one active Trust relation per key per derivation; when a direct and a propagated relation exist for the same key, the effective trust used in decisions is their cumulative fusion, with the direct relation's evidence never double counted with propagated evidence derived from it (section 4.6.4).

## 4.3 Facets

Trust has several aspects. Following Mayer, Davis and Schoorman's integrative model, the DLA distinguishes three facets:

- **ability**: competence in the domain. "Sam knows Java well." Used to weigh a source's Claims and evidence in the domain.
- **integrity**: honesty and keeping commitments. "Ben gives credit for others' work; Ben does what they say they will." Used to weigh testimony generally, to decide whether to rely on someone's commitments, and in federation. The folksonomological reification work's attribution example is integrity evidence: when Bob credits Amanda, observers gain a tendency to trust "Bob's behaviour in his explorer role, in that if he attributes Amanda, he is likely to attribute me."
- **benevolence**: acting in the trustor's interest. "This peer DLA shares what helps my learners rather than what promotes its own community." Used mainly for disclosure decisions and federation.

The facets are distinct because they fail independently. A brilliant source who fabricates citations has high ability trust and low integrity trust, and the DLA should weigh their reasoning while checking their references. A well-meaning novice has high benevolence, high integrity and low ability. Collapsing facets would make these cases indistinguishable.

### 4.3.1 Which facet is used where

| Decision | Facet(s) used |
|----------|---------------|
| Weighing Evidence from a source for a Claim in domain D | ability in D; integrity (any domain) as a discount on testimony |
| Trust-gated learning weight (section 4.9) | ability in D and integrity |
| Disclosure of personal data to a party | integrity and benevolence (general domain) |
| Relying on a party to complete an agreed action | integrity |
| Accepting a peer DLA's attestation | ability in the attested domain, integrity of the peer |
| Propagation through an intermediary | the intermediary's ability as a recommender in D (section 4.6.2) |

When a decision uses two facets, the opinions are combined by discounting (the integrity opinion discounts the ability-weighted contribution), not averaged, because a source with no integrity contributes nothing reliable however able.

## 4.4 Domains

A trust domain is a Concept or a Role. Domains are drawn from the concept graph (Chapter 2, section 2.1.4.1), so they inherit its structure: `java` is narrower than `programming-languages`, which is narrower than `software-engineering`.

### 4.4.1 The general domain

The root Concept `general` stands for "any domain". Integrity and benevolence relations are usually held in the general domain, because honesty and goodwill transfer across subjects much more than competence does. Ability relations in the general domain are discouraged: they are the first step towards a global score. The trust-service accepts them only when evidence genuinely spans many domains, and uses them only as a last-resort fallback with a heavy discount.

### 4.4.2 Domain transfer

When the DLA needs trust in trustee X in domain D and holds no relation for that key, it may derive an estimate from relations in related domains:

- **Narrower → broader.** Trust in X in `java` suggests some trust in `programming-languages`, discounted by the transfer factor for `broader` (default: the source opinion is discounted by the opinion `(0.6, 0, 0.4)`).
- **Broader → narrower.** Trust in X in `software-engineering` suggests some trust in `java`, discounted by `(0.5, 0, 0.5)`. Breadth predicts specific competence less well than specific competence predicts breadth.
- **Related.** Discounted by `(0.3, 0, 0.7)`.
- **Contrasts_with or unrelated.** No transfer.

Transfer factors are policy, and each transferred value is marked as such in its explanation record. Transfer never chains beyond two concept-graph steps. Transferred estimates are used for decisions but not stored as Trust relations, so they cannot accumulate into apparent evidence.

**Example.** The DLA trusts Sam in `java`, ability, at `(0.80, 0.05, 0.15)`. Asked to weigh Sam's Claim about Kotlin (a `related` language), it discounts `(0.80, 0.05, 0.15)` by `(0.3, 0, 0.7)`: `b = 0.3·0.80 = 0.24`, `d = 0.3·0.05 = 0.015`, `u = 0 + 0.7 + 0.3·0.15 = 0.745`. Sam's Kotlin Claim is weighed mildly positively and with high uncertainty, which is about right for a Java expert talking about a neighbouring language.

## 4.5 Trustee kinds

Trust applies to more than people. The six "dimensions" of trust named in earlier DLA material (source, method, domain, relationship, community and self trust) are not six separate numbers. They are categories of Trust relation, distinguished by the kind of trustee and the way the trust is derived:

| Category | Trustee kind | Typical facet | Derivation | Example |
|----------|-------------|---------------|-----------|---------|
| Source trust | Person, Resource, Organisation, DLA | ability | direct | The DLA's trust in the *Java Language Specification* on Java semantics. |
| Method trust | Method | ability | direct (from outcome tracking) | The DLA's trust in "peer discussion" as a method for resolving definitional disputes in a CoP. |
| Domain trust | (any) | (any) | (the domain field) | Not a separate relation: every relation is domain-scoped. |
| Relationship trust | Person, DLA | integrity, benevolence | direct, from interaction history | The DLA's trust in Ben's integrity after a year of tutorials. |
| Community trust | Community | ability, integrity | direct, propagated | The DLA's trust in the first-year programming study group's consensus on common errors. |
| Self trust | the DLA itself | ability | direct (from self-prediction checks) | The DLA's trust in its own judgement of learner readiness. |

### 4.5.1 Trust in Resources and their authors

A Resource and its authors are separate trustees. Trust in a Resource in domain D is derived from evidence about the Resource itself (its Claims checked against other evidence) and, by propagation, from trust in its authors and publisher. The propagation rule is: author trust contributes to Resource trust as a recommender relation (section 4.6.2), discounted by `(0.7, 0, 0.3)`. Resource evidence feeds back into author trust only through `TrustObserved` events from explicit checks (a Claim from the Resource found wrong is negative ability evidence for the Resource, and weaker negative evidence for its authors).

### 4.5.2 Trust in Methods

Methods accumulate trust from investigation outcomes (Chapter 5, section 5.4.3). When evidence obtained by a Method is later corroborated, the Method receives positive evidence in the domain; when it is later refuted, negative evidence. Method trust lets the discovery-service prefer methods that have worked in a domain, and lets confidence computation weigh a result by how it was obtained.

### 4.5.3 Trust in Communities

A Community can be trusted as a collective source, in domains where its members' consensus has proved reliable. Community trust is distinct from trust in the members: a community can be more reliable than its average member (the wisdom-of-the-crowd effect), or less (when suggestion-driven convergence narrows its view, as the folksonomological reification work warns of tag suggestions). Community trust is derived directly from checking community-converged Claims against independent evidence, and by propagation from members' trust weighted by participation.

### 4.5.4 Modelled trust between other parties

The DLA can model trust it does not itself hold: how far Ama trusts Ben's explanations, how far a community trusts its moderator. Such relations have the other party as trustor and are inferred from observed behaviour (whose advice someone follows, whose posts they re-share with credit). They are `personal` and are used for community modelling and for supporting learners (suggesting who to ask), never for the DLA's own evidence weighting.

## 4.6 Derivations

### 4.6.1 Direct trust

Direct trust is computed from the trustor's own interaction history with the trustee, recorded as `TrustObserved` events. Each `TrustObserved` event records one outcome:

| Field | Meaning |
|-------|---------|
| `trustor`, `trustee`, `domain`, `facet` | The key the outcome bears on. |
| `outcome` | `positive` or `negative`. |
| `weight` | Raw weight (default 1). |
| `cause` | The event that produced the outcome: a corroborated or refuted Claim, an honoured or broken commitment, a credited or uncredited re-share, a checked self-prediction. |
| `activity` | The Activity in which it arose. |

The trust-service applies it by accumulation with asymmetric weights (Chapter 1, section 1.5.1): `r += α·weight` for positive, `s += β·weight` for negative, defaults `α = 1`, `β = 2`, after first applying any pending decay (section 1.5.2). It then recomputes the opinion, writes an explanation record and emits `TrustRevised`.

**Worked example.** The DLA starts with no history of a new peer DLA, `dla.ben-01`, in domain `java`, ability: `r = 0`, `s = 0`, opinion `(0, 0, 1)`. Over two months, eight Claims it shares are corroborated and one is refuted. With `α = 1`, `β = 2`: `r = 8`, `s = 2`, opinion `b = 8/12 ≈ 0.667`, `d = 2/12 ≈ 0.167`, `u = 2/12 ≈ 0.167`. Had the asymmetry not been applied (`β = 1`), the opinion would be `(0.727, 0.091, 0.182)`. One refutation costs as much as two corroborations, which is the explicit, recorded policy that trust is slow to build and quick to damage.

### 4.6.2 Propagated trust

When the DLA has no direct history with trustee C in domain D, it may estimate trust through intermediaries it does trust. Propagation distinguishes two kinds of trust in the intermediary:

- **Functional trust**: trust in B's ability in D. "B knows Java."
- **Recommender trust**: trust in B as a judge of others in D. "B's opinions of who knows Java are reliable."

These differ. An excellent programmer can be a poor judge of others' programming. Recommender trust is held as a Trust relation whose domain is the Role `recommender` scoped by the Concept D (written `recommender:java`). In the absence of a recommender relation, the DLA uses the intermediary's functional trust in D discounted by `(0.7, 0, 0.3)`.

The propagated estimate of A's trust in C via path A → B₁ → ... → Bₖ → C is:

```
ω_AC = ω_AB₁(rec) ⊗ ω_B₁B₂(rec) ⊗ ... ⊗ ω_BₖC(func)
```

where `⊗` is the discount operator (Chapter 1, section 1.5.3), every hop is a recommender relation except the last, which is the final intermediary's functional trust in C. In addition, each intermediary beyond the first (that is, each hop beyond the first two) applies a path-length discount by the opinion `(λ, 0, 1−λ)` with `λ = 0.8` by default, because longer chains carry more chance of drift and misreporting than the opinions alone capture.

Constraints:

- **Maximum path length** 3 hops by default.
- **Domain consistency**: every hop's relation must be in D or transferable to D (section 4.4.2); transfer discounts compound.
- **Facet consistency**: propagation runs within one facet.
- **No cycles**; no path may pass through the trustee.

### 4.6.3 Combining paths

Several paths may connect A to C. Paths are combined as follows:

1. Find all simple paths up to the maximum length, keeping the best (highest projected probability) path through each first-hop intermediary.
2. Group paths that share any intermediary. Within a group, keep only the best path: paths through a shared intermediary are not independent, and fusing them would count that intermediary's view more than once.
3. Fuse the best paths of different groups cumulatively.

**Worked example.** The DLA wants trust in Dara (a student it has not met) as a peer explainer in `recursion`. Paths:

- Path 1: DLA → Sam (recommender:recursion `(0.80, 0.05, 0.15)`) → Dara (Sam's functional trust `(0.70, 0.10, 0.20)`). Discount: `b = 0.56`, `d = 0.08`, `u = 0.05 + 0.15 + 0.80·0.20 = 0.36`. The path has a single intermediary, so no path-length discount applies: `(0.56, 0.08, 0.36)`.
- Path 2: DLA → Ama (recommender `(0.50, 0.10, 0.40)`) → Dara (Ama's functional trust `(0.80, 0.0, 0.20)`). Discount: `b = 0.40`, `d = 0`, `u = 0.10 + 0.40 + 0.50·0.20 = 0.60`: `(0.40, 0, 0.60)`.

The paths share no intermediary, so they fuse cumulatively. In evidence space (`W = 2`): path 1 → `r = 2·0.56/0.36 ≈ 3.11`, `s ≈ 0.44`; path 2 → `r ≈ 1.33`, `s = 0`. Sum `r ≈ 4.44`, `s ≈ 0.44`; opinion `b ≈ 4.44/6.89 ≈ 0.645`, `d ≈ 0.065`, `u ≈ 0.290`. The explanation record lists both paths with every intermediate opinion.

### 4.6.4 Propagation and direct evidence

Propagated relations are recomputed, not accumulated: each recomputation replaces the previous propagated value (`TrustPropagated` event). When the DLA later gains direct evidence about C, the direct relation and the propagated estimate are fused for decisions, and as direct evidence grows the propagated estimate's influence falls automatically because its uncertainty is higher. Propagated estimates are never fed back as evidence into the intermediaries' relations. That would let trust echo around the network.

### 4.6.5 Attested trust

A peer DLA, an organisation or a person may issue an attestation: a signed statement that it trusts C in D to some degree, or that C holds a credential (completed a module, holds a professional registration). Attestations enter as `AttestationIssued` events (from federation, Volume 7) and are treated as recommender evidence, discounted by the DLA's recommender trust in the attester. Revocations (`AttestationRevoked`) remove their contribution and trigger recomputation. The calculus notes that revocations and formal attestations are the high-stakes events that justify an append-only, verifiable record; the event log, with Ed25519 signatures on federated attestations, provides it.

### 4.6.6 Assigned trust

During bootstrapping, a human reviewer or the DLA's owner may assign initial trust: high ability trust in the module's set textbook, integrity trust in the teaching team, recommender trust in a known colleague's DLA. Assigned trust is recorded by `TrustAssigned` events with an explicit opinion, which must have `u ≥ 0.1` (no assignment can make a relation nearly dogmatic), and an attributable assigner. Assigned trust is converted to equivalent evidence weights and then decays and accumulates like direct trust, so later experience can confirm or overturn it. Assignment addresses the cold-start problem the calculus identifies ("a new entity with no interaction history has no meaningful embedding yet") by letting trust be bootstrapped from credentials and human judgement, explicitly and auditably.

## 4.7 Review

The trust-service reviews Trust relations on a schedule set by the agenda-service and whenever triggering events occur:

- **Scheduled review** applies pending decay and recomputes propagated relations whose inputs have changed. Default: relations used in a decision in the last 30 days are reviewed weekly; others monthly.
- **Triggered review** follows `EvidenceRejected` with an integrity cause, `ContradictionResolved` with `one_rejected` (the losing side's claimants receive ability evidence), `AttestationRevoked`, and any `TrustRevised` that moves a relation used in propagation by more than 0.1 in projected probability.

Review emits `TrustReviewed` (decay applied, no new evidence) or `TrustRevised` (opinion changed by new evidence or recomputation). Large drops in trust are flagged to the reflection-service, which looks for Claims that relied on the source and schedules their confidence for recomputation, so that a discredited source's influence is withdrawn from the knowledge model promptly (Volume 8, SCN-06).

## 4.8 Self-trust

The DLA holds Trust relations about itself, with trustor and trustee both the self entity, facet `ability`, in each domain where it makes Claims or decisions: judging learner understanding in a topic, extracting Claims from documents of a type, choosing methods for a kind of Gap, predicting its own explanation success. Self-trust is direct, derived from self-prediction checks and from the fate of its own Claims (corroborated or refuted).

Self-trust is used in three ways:

1. The DLA's own Claims are weighed by it, like any claimant's (Chapter 3, section 3.2.5).
2. It decides when to escalate. Low self-trust in a domain, combined with a consequential decision, is one of the conditions under which the model broker escalates to a stronger model or a human (ADD chapter 10).
3. It is reported in the self model, so that the DLA can tell a learner "I am often wrong about how ready students are for this assessment; check with your tutor", based on evidence about its own record.

## 4.9 Trust-gated learning

Any update learned from repeated exposure is weighted by trust in its sources (ADR-014). The rule protects the DLA against coordinated manipulation of the kind that defeated Microsoft's Tay in 2016, where unweighted learning from repeated input was flooded by coordinated users within hours.

The gating weight for a contribution from source X in domain D is the **belief mass** of the integrity-discounted ability trust:

```
ω_gate = ω_DLA→X(integrity, general) ⊗ ω_DLA→X(ability, D)
g(X, D) = b(ω_gate)
```

Belief mass, not projected probability, is used deliberately. An unknown source has opinions `(0, 0, 1; 0.5)` in both facets, so `ω_gate = (0, 0, 1)` and `g = 0`: a source with no history contributes nothing to learned updates until it has earned some committed positive evidence, however many times it repeats itself. Projected probability would give the same unknown source `0.5`, which would let a flood of new accounts outweigh a few established ones. A long-standing, reliable source with integrity `(0.90, 0.02, 0.08)` and ability `(0.80, 0.05, 0.15)` gets `g = 0.72`. Its contributions are recorded in full either way: gating limits what the DLA *learns* from a contribution, not whether the contribution is recorded and attributed.

Gating applies to:

- acceptance of Claims proposed from conversation into operational or foundational classification,
- counting label usages towards new Concepts and Roles (Chapter 2, section 2.1.4.2): each usage counts `g` rather than 1,
- community vocabulary and norm detection (Chapter 6),
- any compiled response rules (ADD chapter 10).

In addition, the reflection-service watches for coordination signatures: many low-trust sources contributing the same or similar content within a short window, sudden shifts in topic or sentiment of contributions, new sources clustering on one Claim. A detected signature freezes gated learning in the affected domain pending human review: the reflection-service emits `FreezeRequested`, and the audit-service applies it (`LearningFrozen`, scope = domain) at once when policy permits automatic freezes, as it does by default for open channels, without stopping the DLA from responding (ADD chapter 11).

## 4.10 Experiential embeddings (later extension)

The distributed embedding calculus of trust represents each directed relationship by a learned experiential embedding and estimates trust for pairs with no direct history from embedding similarity: `T(A, B) = f(sim(E_A, E_B))`. Version 1 of the DLA does not use embeddings, for three reasons the calculus itself identifies: embeddings need interaction volume the DLA will not have early on (cold start), learned similarity functions are hard to explain to affected people (interpretability), and an adversary who can generate cheap favourable interactions can manipulate their own embedding (adversarial manipulation). The evidence-count representation above is explainable at every step and degrades gracefully with little data (ADR-012).

The data model is designed so that embeddings can be added without disturbing it. Every `TrustObserved` event already records the trustor, trustee, domain, facet, outcome, cause and activity: the interaction history an embedding would be learned from. An embedding-based estimator would be one more derivation (`embedded`), producing estimates for keys with no direct or propagated relation, with its explanation record listing the nearest neighbours whose histories most influenced the estimate. It would be fused with other derivations like any other source, and would be subject to the same gating and review. Its introduction is an open question (ADD chapter 14) and needs an ADR of its own.
