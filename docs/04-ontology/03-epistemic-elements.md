# Chapter 3: Epistemic Elements

This chapter defines how the DLA represents knowledge and its support: the Claim (a reified, attributed proposition), the Stance (a holder's position on a Claim, including the DLA's own Beliefs), Evidence (what bears on a Claim), Confidence (how well supported a Claim is) and Contradiction (Claims or Stances that cannot all be accepted).

**Figure 3.1: Epistemic elements and their relationships.**

```mermaid
classDiagram
    class Claim {
      proposition
      claimant
      subjects
      domain
      confidence : Opinion
      classification
    }
    class Stance {
      holder
      claim
      position
      opinion : Opinion
      rationale
    }
    class Evidence {
      evidence_kind
      bears
      source
      method
      activity
      strength : Opinion
    }
    class Contradiction {
      members
      conflict_type
      detected_by_rule
    }
    Claim "1" <-- "*" Evidence : bears on
    Claim "1" <-- "*" Stance : position on
    Contradiction "*" --> "2..*" Claim : between
    Contradiction "*" --> "*" Stance : between
    Claim --> Entity : claimant
    Stance --> Entity : holder
    Evidence --> Entity : source
    Evidence --> Method : method
    Evidence --> Activity : arose in
```

A Claim is what is said; a Stance is who accepts or rejects it; Evidence is what bears on it; a Contradiction records that some Claims or Stances cannot all stand. Confidence is a computed attribute of a Claim, not a separate element, but it has an explanation record like every computed value. The rest of the chapter takes each in turn.

## 3.1 Why the DLA stores Claims, not facts

A fact store records that something is true. A claim store records that someone asserted something, on some basis, with some degree of support. The DLA stores only Claims (AP2, ADR-002). The consequences are wide, and each shapes later parts of the design:

- **Storage.** Two people's incompatible assertions coexist as two Claims. Nothing is overwritten when a view changes; a new Claim or a revised confidence is recorded instead.
- **Trust.** Because every Claim has a claimant, the trust the DLA has in that claimant, in the Claim's domain, can weigh the Claim (section 3.5). A fact has no claimant to weigh.
- **Interaction.** The DLA can say "the module handbook states X; two students in the study group dispute it; my confidence is moderate", instead of asserting X as settled.
- **Versioning.** Changes to knowledge are events on Claims, so the history of what the DLA thought, and why it changed, is complete.
- **Federation.** Sharing a Claim shares its attribution and evidence. A receiving DLA weighs it by its own trust in the claimant, rather than inheriting another DLA's conclusions as facts.
- **Reasoning.** Inference uses Claims with their confidence, so conclusions inherit uncertainty instead of laundering it into certainty.
- **Discovery.** Low-confidence and contested Claims are visible as such, so they become Gaps (Chapter 5) instead of hiding inside a fact base as if settled.

Even the DLA's foundational assumptions, such as its trust policy parameters or a mathematical principle, are Claims with claimants (the DLA's designers, a textbook, a proof) and opinions with non-zero uncertainty (Chapter 1, section 1.4.3).

## 3.2 Claim

A **Claim** is a reified proposition. It extends the base element with:

| Field | Type | Meaning |
|-------|------|---------|
| `proposition` | Proposition | What is claimed (section 3.2.1). |
| `claimant` | entity id | Who asserted it. Required. |
| `subjects` | list of element ids | The entities and Concepts it is about. The model-service also indexes these as `about` links in its projection, derived from this field; they are not separate Relationship elements and have no identifiers of their own. |
| `domain` | concept or role id | The domain in which the claimant's trust is relevant (section 3.2.3). |
| `modality` | enum | `assertion`, `hypothesis`, `prediction`, `definition`, `norm`, `report` (section 3.2.2). |
| `confidence` | Opinion | Computed from evidence (section 3.5). |
| `classification` | enum | `foundational`, `operational`, `ephemeral` (Chapter 7). |
| `decay_class` | enum | For operational Claims: `standard` (default) or `volatile`, setting the decay rate (Chapter 1, section 1.5.2). Set by policy for the Claim's predicate or domain. |
| `valid_from`, `valid_to` | timestamps | When the proposition holds, for time-bounded propositions. |
| `supersedes` | claim id or null | A Claim this one refines or replaces (same claimant). |
| `evidence` | list of evidence ids | Maintained index of Evidence bearing on it. |
| `expires_at` | timestamp or null | For ephemeral Claims. |

### 3.2.1 Propositions

A proposition has two forms, and every Claim carries at least the text form.

**Text form.** The proposition as natural language, with a language tag: `{"text": "Java classes support single inheritance only.", "lang": "en"}`. The text form is what people read and what language models produce.

**Structured form.** A predicate with arguments, suitable for the logic rule stores: `{"predicate": "supports_inheritance", "args": ["concept/java-class", "single"], "polarity": true}`. Arguments are element identifiers or literal values. Polarity `false` expresses a negated proposition without needing a separate negated predicate.

The structured form is optional because not everything people say can be usefully structured, and forcing structure would either reject legitimate knowledge or encourage a language model to invent spurious structure. Claims with only a text form can still be attributed, evidenced, trusted, contested and retrieved; they simply take no part in rule-based inference or rule-based contradiction detection until someone (a person, or the model-service from a validated proposal) supplies a structured form, which is recorded as a `ClaimRevised` event.

Predicates are registered in the claims rule store's predicate catalogue, each with an arity, argument types and a contradiction specification (section 3.6.2). The catalogue grows as the DLA's domains grow; adding a predicate is a `ClaimRevised`-free operation recorded by `SchemaVersionRegistered`.

#### 3.2.1.1 Examples

| Text | Structured | Claimant | Domain |
|------|-----------|----------|--------|
| "Java classes support single inheritance only." | `supports_inheritance(java-class, single)` | resource: *Java Language Specification* | `java` |
| "Ama understands recursion." | `understands(person/ama, concept/recursion)` | the DLA (from assessment evidence) | `recursion` |
| "Rowan is interested in trust systems." | `interested_in(person/rowan, concept/trust-systems)` | Rowan (self-report) | `trust-systems` |
| "Assigning one object variable to another copies the object." | `copies_on_assignment(java-object-variable)` | Ben (said in tutorial) | `object-reference-semantics` |
| "Spaced practice improves retention over massed practice." | `improves(spaced-practice, retention, massed-practice)` | resource: a review article | `learning-science` |

The fourth row is a misconception. It is still recorded as a Claim, because Ben did assert it. The DLA's rejection of it is a Stance (section 3.3), and Ben's acceptance of it is another Stance. Recording it this way, rather than discarding it as false, is what lets the learner model represent the misconception precisely and the DLA plan how to address it (Chapter 6).

### 3.2.2 Modality

Modality distinguishes kinds of propositional commitment, which changes how a Claim is weighed and reviewed:

- **assertion**: the claimant states the proposition holds.
- **hypothesis**: the claimant proposes it for investigation. Hypotheses generated by language models (ADD chapter 10) always enter with this modality.
- **prediction**: a statement about a future observation, checkable when the time comes. Self-predictions (Chapter 6) are Claims with this modality.
- **definition**: characterises a Concept. Definition Claims are not true or false in the ordinary sense; their confidence expresses how far the definition is accepted in the claimant's community.
- **norm**: a rule of conduct ("submissions must be the student's own work"; "this community expects a minimal reproducible example with a question"). Norms are the `rules` of Activities.
- **report**: the claimant reports an observation ("the test suite failed on Tuesday"). Reports are often the content of observation-based Evidence.

### 3.2.3 Domain

Every Claim has a domain: the Concept (or Role) in which the claimant's competence matters for this Claim. "Java classes support single inheritance only" has domain `java`; "Ama understands recursion", asserted by a lecturer, has domain `recursion` combined with the role `assessor`. The domain decides which Trust relation weighs the claimant (Chapter 4), so the DLA can weigh a lecturer highly on Java and not at all on employment law.

Domain assignment happens when a Claim is accepted. For structured Claims it follows from the predicate's declared domain argument. For text-only Claims it is proposed by the perception-gateway (via the model broker) and validated against the concept graph; if no domain can be assigned with adequate confidence, the Claim's domain is the most specific common ancestor of its subject Concepts, and the uncertainty is recorded in the explanation record.

### 3.2.4 Normalised form and content hash

A structured Claim's normalised form is `predicate(arg₁, ..., argₙ, polarity)` with argument identifiers in canonical form (local identifiers resolved through `same_as` to the lowest-numbered equivalent). A text-only Claim's normalised form is its text after Unicode normalisation (NFC), case folding and whitespace collapse. The content hash is the SHA-256 of the normalised form.

Two Claims with the same content hash and different claimants are different Claims: that difference is the point of attribution. They are linked by a `same_as` Relationship between their propositions, which lets the DLA see at once that, for example, five independent claimants assert the same thing.

### 3.2.5 Claims made by the DLA itself

When the DLA concludes something (by inference, by aggregating evidence about a learner, by completing an investigation), it records a Claim with itself as claimant. Its own Claims are weighed by its self-trust in the domain (Chapter 4, section 4.8), so a DLA that has repeatedly been wrong about, say, learners' readiness for assessment will weigh its own readiness Claims less. This makes the DLA's fallibility about itself part of the model, which is a precondition for meaningful reflection (Rationale chapter 8).

## 3.3 Stance and Belief

A **Stance** is a holder's position on a Claim.

| Field | Type | Meaning |
|-------|------|---------|
| `holder` | entity id | Who holds the position. |
| `claim` | claim id | The Claim it is a position on. |
| `position` | enum | `accept`, `reject`, `suspend`. |
| `opinion` | Opinion | The holder's degree of commitment, as far as the DLA can tell. |
| `rationale` | list of element ids | What the position rests on: Evidence, other Claims, a Contradiction resolution. |
| `inferred` | boolean | True if the DLA inferred the stance rather than the holder stating it. |
| `since` | timestamp | When the position was taken. |

A **Belief** is a Stance whose holder is the DLA itself. `BeliefCreated` and `BeliefRevised` events are Stance events with holder `<dla-id>/dla/0000000001`.

### 3.3.1 Why separate Stances from Claims

The DLA must represent at least four distinct situations that a single truth value per proposition collapses:

1. A source asserts P, and the DLA accepts P.
2. A source asserts P, and the DLA rejects P (a misconception, an outdated document).
3. A learner accepts P, and the DLA rejects it (the learner holds a misconception).
4. Two communities take opposite positions on P, and the DLA suspends judgement.

With Claims and Stances separate, each is direct: one Claim, several Stances with different holders and positions. With facts only, situations 2 to 4 cannot be represented at all.

The separation also clarifies what a learner model is. The DLA's model of what Ama understands is partly Claims the DLA makes about Ama ("Ama understands recursion", with evidence) and partly Stances the DLA attributes to Ama ("Ama accepts that recursion always needs a base case", inferred from their explanations). The first describes competence; the second describes Ama's own model of the world. Teaching acts on the second.

### 3.3.2 Relationship between confidence and the DLA's Belief

Confidence is computed from evidence (section 3.5). The DLA's Belief about a Claim is a decision taken in the light of that confidence, of related Claims and of policy. The reflection-service, which owns the DLA's Stances, applies the belief policy:

| Condition on the Claim's confidence | Default Belief position |
|---|---|
| `b ≥ 0.7` and `u ≤ 0.25` | accept |
| `d ≥ 0.7` and `u ≤ 0.25` | reject |
| otherwise | suspend |

The thresholds are policy and are recorded in each Belief's rationale. Belief positions are re-evaluated whenever confidence crosses a threshold (`ConfidenceUpdated` triggers the reflection-service), and also when a Contradiction involving the Claim is detected or resolved.

Keeping confidence and Belief separate means the DLA can hold a Claim with moderately strong evidence in suspension because it conflicts with a better-supported Claim, and can explain exactly that.

### 3.3.3 Inferred stances of other people

Stances of other people are recorded only when they state a position, or when the DLA infers one from their behaviour with adequate evidence. Inferred stances are flagged `inferred = true`, carry the evidence for the inference, and have `personal` disclosure. Learners can see every inferred stance in their open learner model and contest it (ADR-017). A contest is recorded as testimony Evidence against the inferred stance, weighted by the DLA's trust in the learner's self-knowledge in that domain, and typically revises or withdraws the stance.

## 3.4 Evidence

**Evidence** is anything that bears on a Claim.

| Field | Type | Meaning |
|-------|------|---------|
| `evidence_kind` | enum | Table 3.1. |
| `bears` | claim id | The Claim it bears on. |
| `direction` | enum | `supports`, `refutes`, `qualifies`. |
| `source` | entity id | Who or what produced it. |
| `method` | method id | The Method by which it was obtained. |
| `activity` | activity id | The Activity in which it arose. |
| `content` | reference | Excerpt reference, observation event, measurement value, conversation turn. |
| `raw_weight` | rational ≥ 0 | Evidence weight before discounting (section 3.4.3). |
| `strength` | Opinion | The evidence's contribution after discounting (section 3.5). |
| `grounds` | list of element ids | The studies, datasets or Resources the item cites as its basis for this Claim; empty for a primary item that reports its own data. Recorded at extraction; `unknown` when a secondary item's basis could not be determined. |
| `primary` | boolean | True when the source reports its own data or observation (an experiment, a measurement, a learner's answer); false for reviews, textbook passages, blog posts and relayed testimony. |
| `independence_group` | string | Evidence items in the same group are treated as dependent; the rules are in Chapter 1, section 1.5.5. |
| `status` | enum | `accepted`, `rejected`, `superseded`. |
| `rejection_reason` | text + element ids | When rejected. |

### 3.4.1 Evidence kinds

**Table 3.1: Evidence kinds and default raw weights.**

| Kind | Example | Default raw weight | Notes |
|------|---------|--------------------|-------|
| `observation` | The DLA watched Ama trace a linked list correctly in a live exercise. | 1 | Direct, in-context. |
| `measurement` | A test suite reports 47 of 50 tests passing. | 1 per independent measurement | Instrumented. |
| `experiment` | A controlled comparison the DLA ran or recorded. | 3 | Higher, because designed to discriminate. |
| `document` | A passage in a textbook asserts the proposition. | 1 | Weight then discounted by trust in the Resource. |
| `conversation` | Ben states the proposition in a tutorial. | 1 | Testimony in context. |
| `testimony` | A person or DLA reports, outside an observed activity. | 1 | |
| `benchmark` | A standardised task result. | 2 | |
| `inference` | Derived by a rule from other accepted Claims. | min(inputs' weights) | Never stronger than its weakest premise. |
| `simulation` | A model run produced the outcome. | 1 | Discounted by trust in the simulation Method. |
| `self-prediction-check` | A self-prediction was checked against what happened. | 1 | Evidence about the DLA's own capability. |

Raw weights are policy, not physics. They express prior judgements about how much a single item of each kind should move confidence, and they are recorded with the policy version in every explanation record so they can be audited and revised.

### 3.4.2 Rejected evidence

Evidence can be rejected: the excerpt does not say what was claimed, the observation was of a different learner, the measurement came from a broken instrument, the source turned out to be fabricated. Rejection is an event (`EvidenceRejected`) with a reason. Rejected evidence stays in the log and in the Claim's history, but contributes nothing to confidence. Rejecting evidence triggers recomputation of the Claim's confidence and, if the rejection reason implicates the source's integrity, a `TrustObserved` event with negative evidence for that source (Chapter 4).

### 3.4.3 Raw weight modifiers

Before discounting by trust, the raw weight is adjusted for context, using the Activity's attributes:

- **Assessment conditions.** Evidence from open-book or collaborative assessment of an individual's understanding is weighted ×0.5; from supervised, individual, live explanation ×1.5.
- **Recency within an Activity.** Repeated identical evidence within one Activity (the same answer given three times in one session) shares one independence group and fuses by averaging, not accumulation.
- **Self-report.** A person's testimony about their own understanding is weighted ×0.5 for competence Claims, reflecting the known unreliability of self-assessment, but ×1.5 for Claims about their own interests, goals and preferences, where they are the best authority.

All modifiers are rules in the policy store and appear in explanation records.

## 3.5 Confidence

**Confidence** is the DLA's opinion about how well a Claim is supported, computed from accepted Evidence.

### 3.5.1 Algorithm

For a Claim `C` with domain `D`:

1. **Collect** accepted Evidence items `e₁ ... eₙ` bearing on `C`.
2. **Per item, form a base opinion.** Item `eᵢ` with adjusted raw weight `wᵢ` and direction `supports` contributes evidence weights `(r = wᵢ, s = 0)`; `refutes` contributes `(0, wᵢ)`; `qualifies` contributes `(wᵢ/2, wᵢ/2)`, reflecting that a qualification both partly supports and partly undercuts an unqualified proposition. Convert to an opinion with `W = 2`.
3. **Discount by source trust.** Discount the item's opinion by the source's trust in domain `D`: its ability in `D`, discounted by its effective integrity in `D` (`ω_I ⊗ ω_A`, Chapter 4, sections 4.3.1 and 4.4.3). For ability, if no Trust relation exists, use the domain-transfer rule (Chapter 4, section 4.4.2), and failing that the default opinion for unknown sources `(0, 0, 1; 0.5)`, which reduces the item to pure uncertainty. For integrity, if the source is a person, a DLA or a Community and the DLA holds no integrity evidence about it in any domain, apply the presumption of good faith `(1/2, 0, 1/2)` (section 4.4.3). If the source is a reviewed document (`editorial_control` `peer-reviewed` or `edited`), discount on doubt only: use `(1 − d_I, d_I, 0)`, where `d_I` is the disbelief in the Resource's effective integrity, which is derived from its own record and its authors' and publisher's. An unreviewed document is weighed like its author's testimony (Chapter 4, section 4.5.1). When the source is the DLA itself (its own observations and inferences), only self-trust in the ability facet applies (Chapter 4, section 4.8): integrity concerns honesty towards others, and has no meaning for the DLA's record of what it observed. The same holds for an instrument, meaning software or a device whose output is recorded directly, such as an exercise checker, a quiz engine or the isolated runner. It has no conduct to be honest or dishonest about; its reliability is its ability, and the integrity of whoever configured it is a matter for its maintainers' trust, not the item's.
4. **Discount by method trust.** Discount the result by the DLA's trust in `eᵢ.method` in domain `D`. Methods are trusted entities too (Chapter 5).
5. **Fuse.** Within each independence group, combine items by averaging fusion. Across groups, combine by cumulative fusion.
6. **Include the prior.** The fused evidence is combined with the Claim's base rate, which defaults to 0.5 and may be set per predicate (rare events have lower base rates).
7. **Quantise and store.** Quantise evidence weights (Chapter 1, section 1.5.6), store the opinion as the Claim's `confidence`, and write an explanation record listing every item, every discount, every fusion and every policy parameter.

The model-service performs this computation whenever Evidence is attached or rejected, whenever a relevant Trust relation is revised by more than a policy threshold, and on scheduled review. Each recomputation that changes the opinion emits `ConfidenceUpdated`.

### 3.5.2 Worked example

Claim: "Spaced practice improves retention compared with massed practice", domain `learning-science`, base rate 0.5. Evidence:

| Item | Kind | Source | Direction | Raw | Source ability (learning-science) | Source integrity (learning-science) | Method trust |
|------|------|--------|-----------|-----|-----------------------------------|-------------------------------------|--------------|
| e1 | document | Review article R1 (peer-reviewed) | supports | 1 | (0.85, 0.05, 0.10) | no evidence against (`d_I = 0`) | literature review (0.80, 0.05, 0.15) |
| e2 | document | Blog post R2 that cites R1 (unreviewed) | supports | 1 | (0.30, 0.20, 0.50) | author unknown: presumption (0.5, 0, 0.5) | literature review |
| e3 | conversation | Sam (lecturer) | supports | 1 | (0.70, 0.05, 0.25) | (0.90, 0.02, 0.08) | testimony (0.60, 0.10, 0.30) |
| e4 | conversation | Eli (student) | refutes | 1 | (0.20, 0.10, 0.70) | (0.60, 0.05, 0.35) | testimony |

R1 is peer-reviewed, so its integrity discounts on doubt only, and nothing is recorded against it. R2 is an unreviewed blog post whose author the DLA does not know, so it is weighed like a stranger's testimony, under the presumption of good faith. Sam's integrity is a long record of kept commitments and Eli's a few tutorials' worth, both in `general`, so both count in full in `learning-science` (Chapter 4, section 4.4.3).

Step 2: each item with weight 1 gives `(1/3, 0, 2/3)` if supporting or `(0, 1/3, 2/3)` if refuting.

Step 3, e1: R1 has no integrity doubt, so the source trust is its ability. Discount `(1/3, 0, 2/3)` by `(0.85, 0.05, 0.10)`: `b = 0.85·0.333 = 0.283`, `d = 0`, `u = 0.05 + 0.10 + 0.85·0.667 = 0.717`.
Step 4, e1: discount by method `(0.80, 0.05, 0.15)`: `b = 0.80·0.283 = 0.227`, `d = 0`, `u = 0.773`.

Step 3, e3: Sam's source trust is their ability discounted by their integrity, `(0.90, 0.02, 0.08) ⊗ (0.70, 0.05, 0.25)`: `b = 0.90·0.70 = 0.630`, `d = 0.90·0.05 = 0.045`, `u = 0.02 + 0.08 + 0.90·0.25 = 0.325`. Eli's, likewise, is `(0.120, 0.060, 0.820)`.

Carrying out the remaining steps gives approximately: e2 `(0.040, 0, 0.960)` (source trust `(0.150, 0.100, 0.750)`), e3 `(0.126, 0, 0.874)`, e4 `(0, 0.024, 0.976)`.

Step 5: e2 cites R1, so e1 and e2 share an independence group and fuse by averaging: approximately `(0.143, 0, 0.857)`. The groups {e1, e2}, {e3}, {e4} then fuse cumulatively. Converting to evidence weights with `W = 2` (`r = 2b/u`): {e1,e2} ≈ (0.335, 0), {e3} ≈ (0.288, 0), {e4} ≈ (0, 0.049). Sum: `r ≈ 0.623`, `s ≈ 0.049`. Back to an opinion: `b ≈ 0.623/2.672 ≈ 0.233`, `d ≈ 0.018`, `u ≈ 0.748`.

The result says: the evidence so far leans clearly in favour, the refutation from a weakly trusted source barely registers, and uncertainty is high because four pieces of testimony and secondary literature are not much evidence. Integrity lowers the conversational items and the blog post: Sam's support counts for 0.126 rather than the 0.140 their ability alone would give, Eli's refutation for 0.024 rather than 0.040, and the blog's support for 0.040 rather than 0.080. Had R1 been retracted for misconduct, its integrity disbelief would remove most of e1 and, through the shared group, much of e2. The belief policy (section 3.3.2) leaves the DLA's Belief at `suspend`. The high uncertainty on a Claim relevant to the DLA's own teaching practice makes it a candidate Gap (Chapter 5): the discovery-service may propose reading the primary studies, which would add `experiment`-kind evidence with raw weight 3.

Note what did not happen: the blog post did not double the support of the review it cites; the student's disagreement was neither ignored nor allowed to outweigh the lecturer; and the DLA did not round "leans in favour" up to "true".

### 3.5.3 Confidence is not trust

Confidence concerns the support for a Claim; trust concerns the reliability of a source or method in a domain. A well-supported Claim can come from an untrusted source (the evidence was independent of the source's say-so), and a trusted colleague can make a poorly supported Claim (a passing remark outside their evidence). The algorithm keeps them separate: trust weighs each item of evidence, and confidence is the fused result. The two are stored separately, explained separately and reviewed on different schedules (Rationale chapter 6, ADR-003).

## 3.6 Contradiction

A **Contradiction** records that a set of Claims or Stances cannot all be accepted together.

| Field | Type | Meaning |
|-------|------|---------|
| `members` | list of claim/stance ids | The conflicting elements (at least two). |
| `conflict_type` | enum | Section 3.6.1. |
| `detected_by_rule` | rule name | The rule that detected it. |
| `severity` | rational in [0, 1] | How much the conflict matters (section 3.6.3). |
| `resolution` | enum or null | `one_rejected`, `scope_split`, `both_suspended`, `reformulated`, `accepted_as_disagreement`. |
| `resolution_rationale` | element ids | Evidence, Claims or reviewer decisions behind the resolution. |
| `gap` | gap id | The Gap the Contradiction gave rise to. |

### 3.6.1 Conflict types

- **direct**: two Claims with the same structured proposition and opposite polarity.
- **exclusive**: two Claims whose predicates the catalogue declares mutually exclusive (`supports_inheritance(java-class, single)` vs `supports_inheritance(java-class, multiple)`).
- **inferential**: accepting both Claims, plus accepted rules, derives a direct conflict.
- **stance-claim**: a person's accepted Stance conflicts with a Claim the DLA accepts with high confidence. This is the structural signature of a learner misconception.
- **stance-stance**: two people's Stances conflict. Significant for communities: persistent stance-stance conflicts between groups can indicate distinct consensual realities (Chapter 6).
- **prediction-outcome**: a prediction-modality Claim conflicts with a later report Claim. For self-predictions, this is how the DLA learns it misjudged itself.
- **temporal**: Claims about the same state with overlapping validity intervals and incompatible values.

### 3.6.2 Detection

Detection is rule-based, in the claims rule store. Each predicate in the catalogue declares its contradiction specification: which other predicates (or the same predicate with opposite polarity or different values in a functional argument) it excludes. For example:

```
exclusive(supports_inheritance, arg2)    % only one value of arg 2 per arg 1
functional(enrolled_in, arg1, valid)     % one module enrolment per period
```

The reflection-service runs detection rules incrementally on every `ClaimRecorded`, `ClaimRevised`, `StanceRecorded` and `BeliefCreated`, considering only Claims with confidence above a minimum relevance threshold (default `b ≥ 0.2`), and in a full sweep during scheduled reviews. Text-only Claims are compared by the model broker only when a candidate pair is found by shared subjects and domain; the language model's judgement enters as a `ContradictionProposed` proposal at hypothesis strength, which the reflection-service confirms (emitting `ContradictionDetected`) or rejects against the structured evidence available.

### 3.6.3 Severity

Severity combines how strongly the members are supported and how much depends on them:

```
severity = min(P(member₁), P(member₂)) × centrality
```

where `P` is projected probability and `centrality` (in [0, 1]) is the fraction of active Goals, open Investigations and learner models that reference the members, capped at 1. A contradiction between two weakly supported Claims nobody uses has low severity. A contradiction in foundational knowledge used across many learner models has high severity and is scheduled for immediate review.

### 3.6.4 Resolution

Contradictions are resolved, never silently deleted. Resolution options:

- **one_rejected**: the evidence decisively favours one side; the DLA's Belief rejects the other.
- **scope_split**: both hold, in different scopes ("Java interfaces cannot have method bodies" holds before Java 8; default methods exist from Java 8). The Claims are revised to carry validity intervals or scope qualifiers.
- **both_suspended**: neither can yet be preferred; the Gap remains open and may drive an Investigation.
- **reformulated**: the conflict came from an ambiguity; Claims are revised with sharper propositions or split Concepts.
- **accepted_as_disagreement**: a genuine, persistent disagreement between communities or people that the DLA represents rather than adjudicates, typically for definitions and norms.

Every resolution is an event (`ContradictionResolved`) with its rationale. Stance-claim contradictions involving a learner are not "resolved" by the DLA overriding the learner. They remain open in the learner model as a learning opportunity and close when the learner's Stance changes, or when evidence persuades the DLA that its own position was wrong.
