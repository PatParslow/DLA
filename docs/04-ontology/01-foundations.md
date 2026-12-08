# Chapter 1: Foundations

This chapter defines the modelling conventions every other chapter of the Ontology relies on: what a model element is, the fields every element carries, how elements are identified and revised, how uncertainty is represented, and the small set of operators used to compute with uncertainty. Later chapters define particular kinds (Claim, Trust, Goal and so on) by extending what is defined here.

## 1.1 What the ontology is for

The DLA's central hypothesis is that cognition consists mainly of maintaining models (ADR-001). An ontology is the vocabulary those models are built from: the kinds of thing that can be represented, the relationships between them, and the rules governing how they change. The DLA's ontology has three jobs.

**It fixes what can be represented.** If the ontology has no kind for "a gap in knowledge", the DLA cannot represent ignorance, and so cannot be curious about it or plan to reduce it (AP4). Each kind in this ontology exists because some capability of the DLA depends on it. Chapter sections explain which.

**It fixes how things change.** Every kind has a lifecycle (Chapter 7) and every change is an event (Volume 5). The ontology therefore determines what the event log can say, and so what the DLA can remember, explain and replay.

**It makes the DLA's knowledge inspectable.** People and other DLAs must be able to ask why the DLA holds a position, how much it trusts a source and in what domain, or what it thinks a learner understands. Because every element is typed, attributed and explained, those questions have structured answers rather than reconstructed narratives.

### 1.1.1 A single ontology with a reified folksonomological layer

The folksonomological reification work described two ways to combine many people's knowledge. One represents each person's knowledge as a separate ontology and tries to connect them, which loses the fuzziness of individual knowledge, strands shared knowledge behind incompatible identifiers and retains redundancy. The other stores knowledge in a single ontology that can represent even divergent views, and connects it to individuals through reifications in a folksonomic layer. The second allows diversity and makes emergent behaviour in the body of knowledge open to study.

The DLA takes the second approach, and this is the most important structural decision in the ontology.

- There is **one concept graph** per DLA (Concepts and the Relationships between them, Chapter 2). It is not anyone's official view. It is the shared space in which views are expressed.
- Every proposition about the world is a **Claim** attributed to a claimant (Chapter 3). Different people's divergent views are different Claims, side by side, not competing writes to one record.
- Every position anyone holds on a Claim is a **Stance** (Chapter 3). The DLA's own positions are Stances like anyone else's, distinguished only by their holder.
- **Trust** (Chapter 4) and **Participation** (Chapter 6) connect the claimants and stance-holders to each other and to communities.

The reified layer is the set of attributed Claims, Stances, Relationships and Trust relations. Meaning emerges from it: a Concept means what the Claims about it, the people who use it, and the communities that converge on it make it mean. Rationale chapter 5 develops this argument; this ontology is its implementation.

### 1.1.2 Consequences of the single-ontology decision

- **Storage:** there is no per-user copy of knowledge. A learner's view of a topic is the set of Stances that learner holds on shared Claims, plus Claims the learner made.
- **Disagreement is representable without loss.** Two communities that use "agile" differently produce different Claims about the Concept `agile`, each attributed, each with its own supporting community. The DLA can say "practitioners in community X use the term this way; community Y uses it that way" without forcing a merge.
- **Contradiction becomes structural.** Because divergent Claims share Concepts, rules can detect when Claims cannot all be accepted together (Chapter 3, section 3.6).
- **Federation can share by reference.** Two DLAs exchanging Claims can align Concepts by content hash and label rather than reconciling whole ontologies (Volume 7).
- **Privacy needs care.** Because everyone's Claims and Stances sit in one graph, disclosure has to be enforced per element (ADD chapter 11), not per file or per store.

## 1.2 The model element

A **model element** is any instance of an ontology kind. Every model element carries the base fields in Table 1.1. Kind-specific fields are added by later chapters.

**Table 1.1: Base fields of every model element.**

| Field | Type | Meaning |
|-------|------|---------|
| `id` | identifier | `<dla-id>/<kind>/<seq>`, see section 1.3. Immutable. |
| `kind` | enum | The element kind (`claim`, `trust`, `goal`, ...). Immutable. |
| `revision` | integer ≥ 1 | Incremented by every state-change event that modifies the element. |
| `state` | enum | Lifecycle state, from the kind's state machine (Chapter 7). |
| `created_by_event` | event id | The event that created the element. Immutable. |
| `last_event` | event id | The most recent event that modified the element. |
| `created_at` | timestamp | When the creating event occurred (milliseconds since the Unix epoch). |
| `updated_at` | timestamp | When `last_event` occurred. |
| `actor` | entity id | The entity on whose behalf the element was created (a person, the DLA itself, a peer DLA). |
| `provenance` | Provenance | Where the element came from (section 1.6). |
| `labels` | list of strings | Free-form, attributed tags, the folksonomic vocabulary attached to the element (section 1.7). |
| `disclosure` | DisclosureClass | Default disclosure class for the element (section 1.8). |
| `content_hash` | hex string or null | SHA-256 of the kind's normalised form, where the kind defines one. |

Elements never exist outside the event log. An element is created by exactly one event and modified only by events. Its current field values are a projection: the result of applying every event about it, in log order (ADD chapter 6). This has three direct consequences.

1. **Any element's history can be reconstructed exactly**, by filtering the log for events whose subjects include its identifier.
2. **Any element's past state can be recovered**, by replaying up to a chosen sequence number. Learner model views can show "what the DLA thought you understood in October".
3. **No element can be changed silently.** A change without an event is a defect, detectable by replaying the log and comparing the result with the live projection (DLA-EVT requirements).

### 1.2.1 Elements versus models

A **model** (the self model, a learner model, a community model, the trust model) is not itself a model element. It is a named, owned view over many elements: for example, the learner model for Ama is the set of Claims whose subject is Ama, the Stances Ama holds, the Goals Ama owns, the Participation relations involving Ama, and so on. Chapter 6 defines each model as a query over elements plus the derived values that the owning service computes. Treating models as views rather than as containers means one element can belong to several models: the Claim "Ama understands recursion" is part of Ama's learner model, part of the knowledge model for recursion, and evidence in the first-year programming community model.

## 1.3 Identifiers

An element identifier has the form `<dla-id>/<kind>/<seq>` (conventions, section 2.1). The `<seq>` component is the sequence number of the event that created the element. Identifiers are deterministic, unique within the DLA, and globally unique once qualified by the DLA identifier.

### 1.3.1 Why identifiers derive from sequence numbers

PatLang's `random_bytes` could produce random UUIDs, but they would make replay non-deterministic (ADR-015): replaying the same log would produce different identifiers, and every reference between elements would have to be stored rather than recomputed. Deriving identifiers from the sequencer's numbering gives determinism for free, and makes every identifier a pointer into the log at the moment of the element's creation.

### 1.3.2 Proposals and identifiers

A proposal event (ADD chapter 6) does not create an element, so it allocates no element identifier. When the owning service accepts a proposal, the acceptance event creates the element and its sequence number becomes the element's identifier. The element's provenance records the proposal's event identifier, so the path from (for example) a language-model extraction to an accepted Claim is always traceable.

### 1.3.3 Identifiers from other DLAs

An element received through federation keeps its original identifier (`dla.reading-cop-01/claim/0000052211`) as `origin_id`, and is given a local identifier when the receiving DLA records it. Local reasoning always uses local identifiers; `origin_id` supports de-duplication and back-references (Volume 7).

### 1.3.4 Content hashes

Where a kind defines a normalised form, the element's `content_hash` is the SHA-256 of that form, in lower-case hex. PatLang's `sha256` package provides `sha256_string_hex`. Normalised forms are defined per kind; for example, a structured Claim's normalised form is its predicate and canonically ordered argument identifiers (Chapter 3, section 3.2.4). Two elements with the same content hash describe the same content, but may differ in attribution, evidence and confidence, so they are not merged automatically. A content hash match produces a proposal to relate or merge, which the owning service decides.

## 1.4 Opinions: representing uncertainty

The DLA never represents a proposition as simply true or false, and never represents trust as a single number. Both confidence in Claims and trust in entities are **opinions** in the sense of subjective logic (Jøsang, 2001, 2016).

### 1.4.1 Definition

An opinion is a tuple `ω = (b, d, u; a)` where:

- `b` (belief) is the mass of evidence in favour,
- `d` (disbelief) is the mass of evidence against,
- `u` (uncertainty) is the mass not committed either way,
- `b, d, u ∈ [0, 1]` and `b + d + u = 1`,
- `a ∈ (0, 1)` is the base rate: the prior probability that applies in the absence of evidence.

The **projected probability** of an opinion is `P(ω) = b + a·u`. It is the single number to use when one is genuinely needed, for example to rank candidates. It is never stored in place of the opinion.

This is the same structure as the trust vector `T = [T_positive, T_negative, T_uncertainty]` of the distributed embedding calculus of trust, with the base rate added. The calculus explains why the third component matters: "a relationship with no interaction history and a relationship with a long history of exactly balanced positive and negative outcomes both have low net trust, but they call for very different handling: the first needs cautious probing, the second needs closer scrutiny." The same holds for Claims: a Claim nobody has examined and a Claim with strong evidence on both sides should prompt different discovery actions (Chapter 5).

### 1.4.2 Opinions from evidence counts

Most opinions in the DLA are computed from counts of evidence. Given a positive evidence weight `r ≥ 0` and a negative evidence weight `s ≥ 0`, and a prior weight `W > 0`:

```
b = r / (r + s + W)
d = s / (r + s + W)
u = W / (r + s + W)
```

The default prior weight is `W = 2`, which corresponds to a uniform prior when `a = 0.5` (the Beta reputation system's mapping: Jøsang and Ismail, 2002). Conversely, an opinion with `u > 0` maps back to evidence weights:

```
r = W·b / u
s = W·d / u
```

The two directions together let the DLA move between opinions (for reasoning and explanation) and evidence weights (for accumulation and decay), which is how most of the operators below are implemented.

**Worked example.** A learner, Ben, has answered four questions on Java interfaces correctly and one incorrectly. With each answer counted as one unit of evidence, `r = 4`, `s = 1`, `W = 2`:

```
b = 4/7 ≈ 0.571    d = 1/7 ≈ 0.143    u = 2/7 ≈ 0.286    P = 4/7 + 0.5·2/7 = 5/7 ≈ 0.714
```

After twenty correct answers and five incorrect, `r = 20`, `s = 5`: `b = 20/27 ≈ 0.741`, `d = 5/27 ≈ 0.185`, `u = 2/27 ≈ 0.074`. The projected probability barely changes (≈ 0.778), but uncertainty has fallen from 0.286 to 0.074. A system storing only a probability would not know that the second estimate rests on five times the evidence.

### 1.4.3 No dogmatic opinions

An opinion with `u = 0` is called dogmatic: no further evidence can move it. **The DLA never holds a dogmatic opinion.** Every stored opinion has `u > 0`, because every opinion is derived from finite evidence with `W > 0`, or assigned with an explicit non-zero uncertainty during bootstrapping. This is the formal expression of AP2's "no claim is exempt": even a foundational Claim keeps some uncommitted mass, so a sufficiently strong body of contrary evidence can always register.

Consequence for implementation: any operator that could produce `u = 0` (for example, fusing two opinions that both have `u` very close to zero) is guarded, and stored evidence weights are bounded (section 1.5.6).

### 1.4.4 Exact arithmetic

Opinions are computed with exact rational arithmetic (ADR-018). PatLang divides integers to rationals natively, so `4 / 7` is the exact rational 4/7, not a float. The requirement is determinism: replaying the same log on any machine must produce identical opinions, identical rankings and therefore identical decisions. Floating-point results can differ between platforms and evaluation orders; rationals cannot.

Exact arithmetic has a cost: repeated multiplication and fusion grow numerators and denominators. Section 1.5.6 bounds that growth by deterministic quantisation of stored evidence weights.

## 1.5 Operators on opinions

The DLA uses a small, fixed set of operators. Each is specified here once; the ADD (chapter 7) describes where each is used and Volume 6 gives the PatLang implementation.

### 1.5.1 Evidence accumulation

New evidence adds to existing evidence weights:

```
r' = r + Δr
s' = s + Δs
```

Asymmetric weighting implements the principle that trust should be slow to build and quick to damage (from the calculus's update rule `dT/dt = α·E_positive − β·E_negative − γ·T_uncertainty`, with `β > α`). For trust evidence, a positive outcome contributes `Δr = α` and a negative outcome `Δs = β`. Defaults: `α = 1`, `β = 2`. The weights are policy, held in the policy store and recorded in every explanation record, so the asymmetry is explicit and tunable rather than buried in code.

For Claim evidence, each Evidence element carries its own strength (Chapter 3, section 3.4.3), already discounted by trust in its source; accumulation then adds those discounted weights.

### 1.5.2 Decay

Evidence ages. Old interactions say less about current trustworthiness than recent ones, and a learner's performance a year ago says less about their current understanding than last week's. Decay moves an opinion back towards uncertainty by scaling evidence weights:

```
r' = r · k^n
s' = s · k^n
```

where `k ∈ (0, 1]` is a rational per-period retention factor and `n` is the whole number of decay periods elapsed since the weights were last decayed. Using an integer exponent keeps the result rational, and so exact. As `r` and `s` shrink, `u = W/(r+s+W)` grows: the opinion becomes less certain without changing its direction.

Decay parameters depend on what is decaying. Defaults:

| Opinion | Period | `k` | Half-life (approx.) |
|---------|--------|-----|---------------------|
| Trust, ability facet | 1 day | 0.998 | about 1 year |
| Trust, integrity facet | 1 day | 0.999 | about 2 years |
| Learner competence Claim | 1 day | 0.995 | about 4.5 months |
| Operational Claim confidence, `standard` class | 1 day | 0.998 | about 1 year |
| Operational Claim confidence, `volatile` class | 1 day | 0.99 | about 10 weeks |
| Foundational Claim confidence | none | 1 | no decay; reviewed instead |
| Ephemeral Claim | not decayed; expires (Chapter 7) | | |

Operational Claims carry a **decay class**, set by policy for each predicate or domain and recorded on the Claim (`decay_class`):

- **`volatile`**, for knowledge that changes as activities move on: schedules and timetables, current assignments, project status, tool and library versions, the state of a community (cohesion, Community-of-Practice status, norms in use), and the DLA's own capability Claims, which change whenever its models, prompts or policies do.
- **`standard`**, the default for every other operational Claim: findings, explanations and facts about a subject that have not been consolidated. At this rate a well-supported finding keeps its support for months. The stability review can then observe it holding steady and propose consolidation (Chapter 7, section 7.9.4).

With the `volatile` rate as the only rate, an established result that had not been consolidated would lose half its evidence every ten weeks, and could never show the steady confidence that stability requires.

This is the discrete realisation of the calculus's `−γ·T_uncertainty` term. Decay is applied lazily (when an opinion is next read for a decision, or during scheduled reviews) and always by an event (`TrustReviewed`, `ConfidenceUpdated`), so it is replayable.

### 1.5.3 Discounting (transitivity)

When entity A forms an opinion about X from what B says about X, A's opinion must be weakened according to A's trust in B. With A's trust in B written `ω_AB = (b₁, d₁, u₁; a₁)` and B's opinion about X written `ω_BX = (b₂, d₂, u₂; a₂)`, the discounted opinion is:

```
b = b₁ · b₂
d = b₁ · d₂
u = d₁ + u₁ + b₁ · u₂
a = a₂
```

This is subjective logic's uncertainty-favouring discount operator. Its behaviour is what the calculus asks of transitive trust: "trust degrades across hops rather than passing through unchanged, and an intermediary's own untrustworthiness should suppress, not just relay, what they vouch for." If A distrusts B (`d₁` high), B's testimony becomes mostly uncertainty for A: it neither supports nor refutes X. If A fully trusted B (`b₁ = 1`, impossible in practice since `u₁ > 0`), A would adopt B's opinion unchanged.

**Worked example.** The DLA's trust in Rowan in the domain `trust-systems`, ability facet, is `(0.80, 0.05, 0.15)`. Rowan asserts a Claim with their own confidence `(0.70, 0.10, 0.20)`. The DLA's discounted opinion is `b = 0.80·0.70 = 0.56`, `d = 0.80·0.10 = 0.08`, `u = 0.05 + 0.15 + 0.80·0.20 = 0.36`. The DLA takes Rowan's view seriously but holds it with more uncertainty than Rowan does.

Discounting is used in two places: when evidence from a source contributes to a Claim's confidence (Chapter 3, section 3.5), and along each hop of trust propagation (Chapter 4, section 4.6).

### 1.5.4 Cumulative fusion (independent sources)

Two opinions about the same thing, based on independent evidence, combine by adding their evidence. In opinion form, for `ω₁ = (b₁, d₁, u₁)` and `ω₂ = (b₂, d₂, u₂)` with `κ = u₁ + u₂ − u₁·u₂ > 0`:

```
b = (b₁·u₂ + b₂·u₁) / κ
d = (d₁·u₂ + d₂·u₁) / κ
u = (u₁·u₂) / κ
```

This is equivalent to converting both to evidence weights (section 1.4.2), adding them, and converting back. The reference implementation works in evidence space because it is simpler and makes the weighted aggregation of the calculus (`T_total = Σ wᵢ·Tᵢ`) a weighted sum of evidence: `r = Σ wᵢ·rᵢ`, `s = Σ wᵢ·sᵢ`.

Base rates are combined as the average of the inputs' base rates, weighted by their certainty (`1 − u`); when all inputs share a base rate, it is kept.

### 1.5.5 Averaging fusion (dependent sources)

When two opinions may rest on the same underlying evidence (two articles that cite the same study, two learners who copied the same solution), adding their evidence would count it twice. Averaging fusion is used instead:

```
b = (b₁·u₂ + b₂·u₁) / (u₁ + u₂)
d = (d₁·u₂ + d₂·u₁) / (u₁ + u₂)
u = (2·u₁·u₂) / (u₁ + u₂)
```

Whether two items are independent is itself a judgement, recorded in the explanation record with the rule that made it. The test is whether they **rest on the same finding**, not whether their authors read the same literature. Two evidence items on a Claim are placed in the same independence group when any of these holds:

1. **Same source.** They share a source (claimant), or they are two excerpts of one Resource.
2. **One rests on the other.** One item's `grounds` (Chapter 3, section 3.4), meaning the studies, datasets or Resources it cites as its basis for this Claim, include the other item's source. A blog post that cites a review for the Claim rests on the review.
3. **Shared grounds.** Their `grounds` overlap: two reviews that both base the Claim on the same experiment, two reports of one dataset.
4. **Recorded influence.** They are connected by an `influence` or `derived_from` Relationship (Chapter 2).
5. **Repetition.** They repeat identical evidence within one Activity (Chapter 3, section 3.4.3), or one echoes the DLA's own suggestion (ADD chapter 7, section 7.6.1).

Citing common literature for other purposes does not make two items dependent. Almost any two papers in a field share some references, and treating that as dependence would place nearly all literature in one group, so that independent studies could never add up.

Grounds are recorded when the evidence is extracted. A **primary** item reports its source's own data or observation (an experiment, a measurement, a learner's answer) and rests on nothing else unless its grounds say so. A **secondary** item (a review, a textbook passage, a blog post, relayed testimony) rests on what it cites. When a secondary item's grounds could not be extracted, it is placed in a group shared with every other secondary item on the same Claim whose grounds are likewise unknown. The conservative default thus applies where it is needed, to secondary material of unknown basis, and not to primary reports.

### 1.5.6 Quantisation of stored evidence weights

Exact rational arithmetic grows: decaying a weight by `0.998` every day for a year produces a fraction with hundreds of digits. To keep sizes bounded while preserving determinism, **stored evidence weights are quantised** to multiples of 1/1,000,000 after every update, using round-half-to-even. Opinions are always recomputed from quantised weights.

Quantisation is deterministic, so replay is still exact: the same events produce the same quantised weights on every machine. The resolution (one millionth of a unit of evidence) is far below anything that could change a decision. Stored weights are also bounded above by `r + s ≤ 10⁶` per opinion, enforced by proportional scaling, which keeps `u ≥ 2/(10⁶ + 2)` and so guarantees that no opinion becomes dogmatic.

### 1.5.7 Comparing opinions

Decisions sometimes need an ordering ("which source is most trusted in this domain?"). The DLA orders opinions by projected probability, breaking ties by lower uncertainty. It never thresholds on projected probability alone for consequential decisions: policies that gate actions on trust (disclosure, trust-gated learning) state conditions on `b`, `d` and `u` separately, for example "`b ≥ 0.6` and `u ≤ 0.3`", so that a well-evidenced moderate opinion and a barely evidenced hopeful one are not confused.

## 1.6 Provenance

Every element carries a Provenance record (Table 1.2). Provenance answers the questions "where did this come from?" and "what was it based on?" without having to replay the log. The log remains authoritative: provenance is a denormalised summary maintained by the owning service.

**Table 1.2: Provenance.**

| Field | Type | Meaning |
|-------|------|---------|
| `origin` | enum | `observed` (from an observation event), `proposed` (accepted from a proposal), `derived` (computed by a rule or operator), `assigned` (set during bootstrapping or by a human reviewer), `federated` (received from a peer DLA). |
| `source_events` | list of event ids | The events the element was created from: the observation, the proposal, the inputs to a derivation. |
| `sources` | list of entity ids | The entities whose contributions the element rests on (claimants, evidence sources, communities). |
| `methods` | list of method ids | The Methods that produced its evidence, where applicable. |
| `model_calls` | list of event ids | `ModelCallCompleted` events for every language-model call involved. Empty means no language model was involved. |
| `origin_id` | identifier or null | For federated elements, the identifier at the originating DLA. |
| `explanation` | explanation record id or null | For derived values, the explanation record (section 1.9). |

The `model_calls` field matters for AP8. Any element touched by a language model can be found by a single query, and the reviewer can see exactly which prompt contract and model produced it.

## 1.7 Labels: the folksonomic vocabulary

Every element may carry labels: free-form strings attached by people, by the DLA or by peer DLAs. Labels are how folksonomic vocabulary enters the model. They are intentionally loose; "oop", "object-orientation" and "objects" may all appear. Labels are themselves attributed: a label assignment is recorded as a `labelled` Relationship from the labeller to the element, with the label text, so the DLA can study who labels what, how, and in what role (the Classifier and Editor roles of the folksonomological reification work).

Labels are not Concepts. When a label is used consistently enough, by enough participants, to stand for a stable idea, the community-service or model-service proposes a Concept for it, with the label occurrences as evidence (Chapter 2, section 2.1.4.2). That transition, from folksonomic label to reified Concept, is the folksonomological reification process made operational.

## 1.8 Disclosure classes

Every element has a default disclosure class, which policy rules refine per recipient (ADD chapter 11, Volume 7).

| Class | Meaning | Typical elements |
|-------|---------|------------------|
| `public` | May be shared with anyone, including peer DLAs, under general federation policy. | Claims about published resources; Concepts; Methods. |
| `community` | May be shared with members of the communities the element is associated with. | Community vocabulary; participation in open communities. |
| `personal` | Concerns an identifiable person; shared only with that person and under explicit grants. | Learner model elements; Trust relations whose trustee is a person; Stances held by a person. |
| `sensitive` | Personal data of a special category or high harm potential; never shared externally without explicit consent and reviewer approval. | Health or wellbeing disclosures; safeguarding concerns. |
| `internal` | The DLA's operational state; shared with auditors, not with peers. | Agenda items; model call logs; policy state. |

The class is set when an element is created, from rules over its kind, subject and source, and can be raised (never silently lowered) by later events. Lowering a class requires a `DisclosureGranted` event attributable to someone with authority (the data subject, for `personal`).

## 1.9 Explanation records

Every value the DLA computes rather than observes (a Claim's confidence, a Trust opinion, a Participation mode, a Community detection) has an explanation record. An explanation record states:

| Field | Meaning |
|-------|---------|
| `id` | Identifier (kind `explanation`, sequence of the event that produced it). |
| `value_of` | The element and field explained, for example `dla.pat-01/trust/0000003310#opinion`. |
| `operator` | The operator or rule applied (`evidence_counts`, `discount`, `cumulative_fusion`, a rule name). |
| `parameters` | Policy parameters used (`W`, `α`, `β`, `k`, path-length limit), with the policy version. |
| `inputs` | The input values, each with the element or event it came from. |
| `result` | The computed value. |
| `notes` | Judgements made, such as treating two sources as dependent, with the rule that decided it. |

Explanation records are what make AP3 ("trust must always be interpretable") testable. A reviewer, a learner looking at their open learner model, or a peer DLA negotiating trust can ask for the explanation of any computed value and receive a structured answer whose every input can itself be explained, down to observed events. The interpretability limitation the calculus identifies for learned embeddings ("a learned similarity function over high-dimensional embeddings is harder to explain to an affected party than a rule-based reputation score") is the main reason version 1 uses evidence counts and explicit operators (ADR-012).

## 1.10 Time

Every event has two timestamps: `occurred_at` (when the thing happened, as reported by the producer) and `recorded_at` (when the sequencer appended it). Both are milliseconds since the Unix epoch from the host clock (PatLang's `clock_ms`). Ordering is always by sequence number, never by timestamp; timestamps are for decay, expiry, scheduling and human-readable history.

Elements with temporal validity (Relationships, Participation, Claims about changing states such as "Ama is enrolled in module X") carry `valid_from` and optional `valid_to` fields. A Claim that was true and is no longer true is not retired: its validity interval is closed. Retirement means the DLA no longer considers the Claim worth reasoning with at all (Chapter 7).

## 1.11 Summary of invariants

The following invariants hold for every element at every point in the log. The reference implementation checks them as contracts in the owning services and as replay checks in the test suite.

1. Every element was created by exactly one event, and its identifier encodes that event's sequence number.
2. Every change to an element is an event owned by the element's owning service.
3. Every opinion has `b + d + u = 1` and `u > 0`.
4. Every Claim has a claimant; every Stance has a holder; every Trust relation has a trustor, trustee, domain and facet.
5. Every computed value has an explanation record.
6. Every element touched by a language model lists the model calls in its provenance.
7. A disclosure class is never lowered without a `DisclosureGranted` event.
8. Replaying the log from the beginning, or from any snapshot, reproduces the live projection exactly.
