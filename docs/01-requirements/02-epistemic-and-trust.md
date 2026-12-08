# Chapter 2: Epistemic and Trust Requirements

This chapter specifies the DLA's epistemic core: how it records what is said (Claims), who holds which positions (Stances and Beliefs), what bears on a Claim (Evidence), how well supported a Claim is (confidence), how knowledge is classified and migrates between classes, and how conflicts are detected and resolved (area EPI). It then specifies trust: its representation, update, decay, propagation, review, explanation and use (area TRU). Together these are what distinguish the DLA from a store of facts or a retrieval index, and they are built first among the cognitive capabilities: claims and confidence in phase P1, trust and Beliefs in phase P2.

Requirement format, priorities, phases, verification methods, exit-gate labels and the conventions for acceptance scenarios are explained in the volume's README. Every requirement of priority Must has at least one scenario. Scenarios belonging to one area form one feature file; the area's feature header, with its Background, is given at the start of the area.

## 2.1 Area EPI: Claims, stances, evidence, confidence, classification and contradiction

### 2.1.1 Scope and approach

The DLA does not store facts. It stores Claims, reified propositions attributed to a claimant, with evidence, provenance, a computed confidence opinion and a classification (Ontology chapter 3; AP2; ADR-002). Positions on Claims are Stances, and the DLA's own positions are Beliefs. Confidence is a subjective-logic opinion computed from Evidence by a fixed algorithm (Ontology chapter 3, section 3.5) over exact rationals (ADR-018). Contradictions are first-class elements, never silently resolved (ADR-006).

The requirements in this area fall into five groups. EPI-001 to EPI-008 fix what a Claim and a Stance are and what the model-service must check before recording one. EPI-009 states the belief policy. EPI-010 to EPI-017 fix how Evidence is recorded and how confidence is computed from it, including the treatment of dependent sources, unknown sources, rejected evidence and the DLA's own echoed suggestions. EPI-018 to EPI-021 fix classification and migration. EPI-022 to EPI-027 cover contradictions, revision and the lifecycle, and EPI-028 how operational confidence decays by class.

Two properties run through the area. First, everything is attributed and nothing is overwritten: a change in knowledge is a new Claim, a revised confidence or a changed Stance, and the old state remains in the log. Second, every computed value is reproducible: given the same events, the same confidence results on any machine, which is what makes the explanation records trustworthy and the acceptance scenarios exact. The worked example of Ontology chapter 3, section 3.5.2 (the spaced-practice Claim) is used throughout as a regression fixture, because its expected value, `(0.233, 0.018, 0.748)`, was computed by hand from the algorithm and has been recomputed independently.

Most requirements are owned by the model-service. Beliefs and contradiction detection are owned by the reflection-service, and learners' Stances by the identity-service; the requirements name the service where ownership matters for verification.

**Feature header for area EPI.**

```gherkin
Feature: DLA-EPI Claims, stances, evidence, confidence, classification and contradiction

  Background:
    Given a DLA instance "dla.pat-01" started from the fixture log "genesis"
    And the policy parameters are the defaults of the Ontology
    And the fixture "trust-base" has assigned the trust opinions it lists
```

### DLA-EPI-001: Every Claim has a claimant

**Statement.** The model-service SHALL record a Claim only if the proposal names a claimant that resolves to an existing entity (a Person, Resource, Organisation, Community or DLA, including the DLA itself), and SHALL reject any Claim proposal without one with `ProposalRejected` naming the failed check `attribution`.

**Rationale.** Attribution is what lets trust weigh a Claim, lets the DLA represent disagreement without loss, and lets a learner or reviewer ask "who said so?". An unattributed proposition is a fact by another name (ANTI-08).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC1.
**Sources:** Ontology 3.2, 1.11; ADD 6.7.1, 5.5.1; AP2; ADR-002; ANTI-08. **Interfaces:** `ClaimProposed`, `ClaimRecorded`, `ProposalRejected`; EVT-ENV-10, EVT-ENV-12. **Scenarios:** SCN-01, SCN-02.

```gherkin
  @DLA-EPI-001 @P1 @negative
  Scenario: A Claim proposal without a claimant is rejected and nothing is recorded
    Given the perception-gateway publishes a "ClaimProposed" with text "Java classes support single inheritance only." and no claimant
    When the model-service validates the proposal
    Then the log contains a "ProposalRejected" caused by that proposal with failed check "attribution"
    And the log contains no "ClaimRecorded" caused by that proposal
```

### DLA-EPI-002: No facts and no exemption from revision

**Statement.** The DLA SHALL hold every proposition about the world, including its own policy parameters and values, as a Claim with a claimant, a confidence opinion and a classification. No projection SHALL contain a store of unattributed propositions, and no element SHALL carry a field or flag that exempts it from review, revision, demotion or retirement.

**Rationale.** A fact table or an exemption flag is how a system drifts back into treating some knowledge as beyond question, which the architecture forbids for foundational knowledge too (AP2, ANTI-09). Policy parameters as Claims also make every value that depends on them explainable.

**Priority:** Must. **Phase:** P1. **Verification:** Inspection and test. **Gate:** —.
**Sources:** Ontology 3.1, 7.9.1; ADD 3 (AP2), 5.3.3; ADR-002; ANTI-09. **Interfaces:** `ClaimRecorded`, `ClaimClassified`. **Scenarios:** SCN-05.

```gherkin
  @DLA-EPI-002 @P1
  Scenario: Policy parameters are Claims with claimants and non-dogmatic opinions
    Given the DLA "dla.pat-01" has replayed the fixture log "genesis"
    When the policy parameter "trust.beta" is looked up in the model-service projection
    Then it is a Claim with claimant "the DLA's designers" and classification "foundational"
    And its confidence opinion has u greater than 0
    And no element in any projection has a field named "exempt", "fact" or "ground_truth"
```

### DLA-EPI-003: Opinions are well formed and never dogmatic

**Statement.** Every opinion the DLA stores or publishes SHALL satisfy `b + d + u = 1` exactly, `u > 0` and `0 < a < 1`, computed with exact rational arithmetic. Stored evidence weights SHALL be quantised to multiples of 1/1,000,000 with round-half-to-even after every update, and SHALL be scaled proportionally so that `r + s ≤ 1,000,000`, which keeps `u ≥ 2/1,000,002`.

**Rationale.** A dogmatic opinion (`u = 0`) cannot be moved by evidence, contradicting AP2. Exact arithmetic is what makes replay on two machines produce identical opinions (ADR-018); quantisation bounds the size of the rationals without losing determinism (Ontology chapter 1, section 1.5.6).

**Priority:** Must. **Phase:** P0. **Verification:** Test. **Gate:** P0-AC1.
**Sources:** Ontology 1.4.1, 1.4.3, 1.4.4, 1.5.6; ADD 4.2.3; ADR-018, ADR-012. **Interfaces:** EVT-TYP-04, EVT-TYP-05, EVT-TYP-06. **Scenarios:** —.

```gherkin
  @DLA-EPI-003 @P0 @negative
  Scenario: The sequencer rejects a dogmatic opinion
    Given the model-service publishes a "ConfidenceUpdated" whose opinion is "(1, 0, 0; 1/2)"
    When the event-service validates the envelope
    Then the message is moved to the rejection topic with reason "payload_invalid"
    And the log contains no "ConfidenceUpdated" with that producer event key

  @DLA-EPI-003 @P0
  Scenario: Evidence weights are bounded so the opinion keeps uncertainty
    Given a Claim whose stored evidence weights are r "600000" and s "0"
    When supporting evidence of weight "600000" is accumulated
    Then the stored evidence weights are r "1000000" and s "0"
    And the confidence uncertainty is exactly "2/1000002"
```

### DLA-EPI-004: Propositions have a text form and a checked structured form

**Statement.** Every Claim SHALL carry a text form of its proposition with a language tag. A structured form (predicate, arguments, polarity) SHALL be optional; when present, the model-service SHALL check that the predicate is registered in the predicate catalogue, that the arity matches and that each argument has the declared type, and SHALL reject the whole proposal (reason `kind_rule_failed`) if any check fails. Adding a structured form to an existing Claim SHALL be recorded by `ClaimRevised`.

**Rationale.** Requiring structure would reject legitimate knowledge or tempt a language model to invent structure; accepting unchecked structure would corrupt rule-based inference and contradiction detection (Ontology chapter 3, section 3.2.1).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 3.2.1, 3.2.4; ADD 5.5.1, 5.9. **Interfaces:** `ClaimProposed`, `ClaimRevised`, `ProposalRejected`; EVT-TYP-10. **Scenarios:** SCN-02.

```gherkin
  @DLA-EPI-004 @P1 @negative
  Scenario: A structured form with an unregistered predicate invalidates the proposal
    Given the predicate catalogue does not contain "is_fast"
    When a "ClaimProposed" arrives with text "ArrayList is fast." and structured form "is_fast(concept/arraylist)"
    Then the log contains a "ProposalRejected" with reason "kind_rule_failed"

  @DLA-EPI-004 @P1
  Scenario: A text-only Claim is recorded and later gains a structured form
    Given a "ClaimProposed" with text "Java classes support single inheritance only." and claimant "resource/java-language-specification"
    When the model-service accepts it
    And a later proposal supplies the structured form "supports_inheritance(concept/java-class, single)"
    Then the Claim is revised by a "ClaimRevised" event and keeps its identifier
```

### DLA-EPI-005: Modality is recorded and constrains weighing

**Statement.** Every Claim SHALL carry one modality from `assertion`, `hypothesis`, `prediction`, `definition`, `norm` and `report`. Claims whose provenance lists a language-model call that generated (rather than extracted) the proposition SHALL be recorded with modality `hypothesis` and the DLA as claimant. Self-predictions SHALL have modality `prediction`.

**Rationale.** Modality changes how a Claim is weighed and reviewed. A hypothesis generated by a language model is a candidate for investigation, never an assertion (AP8; Ontology chapter 3, section 3.2.2).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 3.2.2; ADD 10.3; AP8; ADR-009. **Interfaces:** `ClaimProposed`, `ClaimRecorded`. **Scenarios:** SCN-02, SCN-05.

```gherkin
  @DLA-EPI-005 @P4
  Scenario: A generated hypothesis is recorded as a hypothesis of the DLA
    Given the discovery-service requested hypothesis generation for the Gap "low-confidence: spaced practice"
    And the model broker returned the proposition "Interleaving topics improves retention over blocked practice."
    When the model-service records the resulting Claim
    Then the Claim has modality "hypothesis" and claimant "dla.pat-01/dla/0000000001"
    And its provenance lists the "ModelCallCompleted" event
```

### DLA-EPI-006: Every Claim has a domain, and uncertain assignment is explained

**Statement.** The model-service SHALL assign a domain (a Concept or Role) to every Claim when it is accepted: from the predicate's declared domain argument for structured Claims; from a validated proposal for text-only Claims; otherwise as the most specific common ancestor of the Claim's subject Concepts, recording the uncertainty of the assignment in the explanation record.

**Rationale.** The domain decides which Trust relation weighs the claimant, so the DLA can weigh Sam highly on Java and not at all on employment law (Ontology chapter 3, section 3.2.3). A Claim without a domain could only be weighed by general trust, which is the first step to a global score.

**Priority:** Should. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 3.2.3, 4.4; ADD 5.5.1; AP3. **Interfaces:** `ClaimRecorded`. **Scenarios:** SCN-02.

### DLA-EPI-007: Same content, different claimants: linked, never merged

**Statement.** The model-service SHALL compute a content hash for every Claim from its normalised form (Ontology chapter 3, section 3.2.4). Two Claims with the same content hash and different claimants SHALL be recorded as separate Claims linked by a `same_as` Relationship, and SHALL NOT be merged automatically.

**Rationale.** Attribution is the point. Five learners asserting the same misconception are five Claims, which is exactly what tells the DLA that the misconception is shared (Ontology chapter 1, section 1.3.4).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 1.3.4, 3.2.4, 2.4; ADD 5.5.1; AP2. **Interfaces:** `ClaimRecorded`, `RelationshipChanged`. **Scenarios:** SCN-01, SCN-03.

```gherkin
  @DLA-EPI-007 @P1 @negative
  Scenario: Two claimants asserting the same proposition give two linked Claims
    Given "Ben" has asserted "copies_on_assignment(concept/java-object-variable)" in a tutorial
    When "Chen" asserts "copies_on_assignment(concept/java-object-variable)" in another tutorial
    Then the model-service records a second Claim with claimant "Chen"
    And the two Claims have the same content hash
    And a "same_as" Relationship links their propositions
    And no Claim has both "Ben" and "Chen" as claimant
```

### DLA-EPI-008: Stances are separate from Claims

**Statement.** The DLA SHALL represent positions on Claims as Stances with a holder, a Claim, a position (`accept`, `reject` or `suspend`), an opinion, a rationale and an `inferred` flag. A Claim SHALL be able to have any number of Stances with different holders and positions at once. The DLA's own Stances SHALL have the self element as holder and be recorded by `BeliefCreated` and `BeliefRevised`; learners' Stances SHALL be recorded by the identity-service.

**Rationale.** Without separate Stances the DLA cannot represent a source asserting something it rejects, a learner holding a misconception, or two communities in disagreement (Ontology chapter 3, section 3.3.1).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P5-AC1.
**Sources:** Ontology 3.3, 3.3.1, 6.3.2; ADD 5.6.2, 5.6.3, 6.11.1; ADR-002. **Interfaces:** `StanceProposed`, `StanceRecorded`, `BeliefCreated`. **Scenarios:** SCN-01.

```gherkin
  @DLA-EPI-008 @P2
  Scenario: A misconception is one Claim with opposed Stances
    Given "Ben" asserted "copies_on_assignment(concept/java-object-variable)" in a tutorial
    And the DLA accepts "holds_reference(concept/java-object-variable)" with confidence "(0.92, 0.01, 0.07)"
    When the reflection-service applies the belief policy
    Then the log contains a "BeliefCreated" with holder "dla.pat-01/dla/0000000001" and position "reject" on Ben's Claim
    And the identity-service has recorded a Stance with holder "Ben" and position "accept" on the same Claim
```

### DLA-EPI-009: Beliefs follow the belief policy with hysteresis

**Statement.** The reflection-service SHALL set the DLA's Belief on a Claim to `accept` when its confidence has `b ≥ 0.7` and `u ≤ 0.25`, to `reject` when `d ≥ 0.7` and `u ≤ 0.25`, and otherwise to `suspend`, re-evaluating on every `ConfidenceUpdated` that crosses a threshold and on contradiction events. A Belief at `accept` SHALL revert to `suspend` only when `b < 0.65` or `u > 0.3`. Each Belief event SHALL cite the confidence event, the thresholds and any contradiction involved.

**Rationale.** Beliefs, not raw confidence, govern what the DLA presents as its own view. Hysteresis stops the Belief flapping when confidence hovers near a threshold (ADD chapter 7, section 7.5). The thresholds are policy (ADD chapter 14, OQ-03).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P1-AC1.
**Sources:** Ontology 3.3.2; ADD 7.5, 7.3.5; ADR-002. **Interfaces:** `ConfidenceUpdated`, `BeliefCreated`, `BeliefRevised`. **Scenarios:** SCN-01, SCN-07.

```gherkin
  @DLA-EPI-009 @P2
  Scenario: Ama's recursion Claim moves the Belief from suspend to accept
    Given the Claim "understands(person/ama, concept/recursion)" has confidence "(0.62, 0.08, 0.30)"
    And the DLA's Belief on it is "suspend"
    When a "ConfidenceUpdated" sets its confidence to "(0.71, 0.07, 0.22)"
    Then the log contains a "BeliefRevised" from "suspend" to "accept" citing that "ConfidenceUpdated"

  @DLA-EPI-009 @P2
  Scenario: Hysteresis keeps an accepted Belief until confidence falls far enough
    Given the DLA's Belief on "understands(person/ama, concept/recursion)" is "accept"
    When a "ConfidenceUpdated" sets its confidence to "(0.68, 0.07, 0.25)"
    Then no "BeliefRevised" is emitted for that Claim
    When a "ConfidenceUpdated" sets its confidence to "(0.64, 0.07, 0.29)"
    Then the log contains a "BeliefRevised" from "accept" to "suspend"
```

### DLA-EPI-010: Evidence is complete and weighted by kind and context

**Statement.** Every Evidence element SHALL record its kind, the Claim it bears on, its direction (`supports`, `refutes` or `qualifies`), its source, its Method, the Activity in which it arose, a content reference, a raw weight, an independence group and a status. The default raw weights SHALL be those of Ontology chapter 3, Table 3.1, adjusted by the modifiers of section 3.4.3 (×0.5 for open-book or collaborative assessment; ×1.5 for supervised, individual, live explanation; ×0.5 for self-report on competence; ×1.5 for self-report on interests, goals and preferences). Every weight and modifier used SHALL appear in the confidence explanation record with the policy version.

**Rationale.** Evidence needs context to be weighed: the same correct answer means less in an open-book quiz than in a live explanation to a peer (Ontology chapter 2, section 2.3.1).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC4.
**Sources:** Ontology 3.4, 3.4.1, 3.4.3, 2.3.1; ADD 7.3.5. **Interfaces:** `EvidenceProposed`, `EvidenceAttached`; EVT-TYP-13, EVT-TYP-15. **Scenarios:** SCN-01, SCN-07.

```gherkin
  @DLA-EPI-010 @P1
  Scenario: A live probe of Ama's recursion gets the supervised-explanation modifier
    Given the Activity "tutorial" for "Ama" is supervised, individual and live
    When the discovery-service proposes "observation" evidence supporting "understands(person/ama, concept/recursion)" from method "probe-learner"
    Then the model-service attaches the Evidence with raw weight "3/2"
    And the confidence explanation record lists the modifier "supervised-live x3/2" and the policy version
```

### DLA-EPI-011: Confidence is computed by the specified algorithm

**Statement.** The model-service SHALL compute each Claim's confidence by the algorithm of Ontology chapter 3, section 3.5.1: per-item evidence opinions with `W = 2`; discount by trust in the source (ability in the Claim's domain, discounted by effective integrity in that domain: in full for testimony and unreviewed documents, on doubt only for reviewed publications; self-trust alone for the DLA's own observations); discount by trust in the Method; averaging fusion within independence groups and cumulative fusion across them; combination with the Claim's base rate; quantisation; and an explanation record listing every item, discount, fusion and parameter. It SHALL recompute whenever Evidence is attached or rejected, when a relevant Trust relation changes beyond the recomputation threshold, and on scheduled review, emitting `ConfidenceUpdated` when the opinion changes beyond the emission threshold. The value SHALL be the same after the DLA is stopped and restarted.

**Rationale.** A fixed, reproducible algorithm is what makes confidence explainable and testable, and what lets learners and reviewers trust the explanation they are shown.

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P0-AC1, P1-AC1.
**Sources:** Ontology 3.5.1, 3.5.2, 1.5.3, 1.5.4, 1.5.5, 4.4.3, 4.5.1; ADD 7.3.2, 7.3.4; ADR-012, ADR-018, ADR-021. **Interfaces:** `EvidenceAttached`, `ConfidenceUpdated`; EVT-TYP-15, EVT-TYP-16. **Scenarios:** SCN-07, SCN-02.

```gherkin
  @DLA-EPI-011 @P1
  Scenario: The spaced-practice worked example is reproduced exactly
    Given the DLA "dla.pat-01" has replayed the fixture log "spaced-practice"
    When the confidence of "Spaced practice improves retention compared with massed practice" is read
    Then it is "(0.233, 0.018, 0.748; 0.5)" to three decimal places
    And its explanation record lists evidence items "e1", "e2", "e3" and "e4" with their integrity, ability and method discounts
    And the explanation record states that "e1" and "e2" share an independence group

  @DLA-EPI-011 @P1
  Scenario: Confidence survives a restart unchanged
    Given the DLA "dla.pat-01" has replayed the fixture log "spaced-practice"
    When every service is stopped and restarted from the latest snapshot
    Then the confidence of "Spaced practice improves retention compared with massed practice" is byte-identical to its value before the restart
```

### DLA-EPI-012: Dependent sources are not double counted

**Statement.** Evidence items on a Claim SHALL be placed in the same independence group, and fused by averaging fusion, when they rest on the same finding, by the rules of Ontology chapter 1, section 1.5.5: they share a source or Resource; one item's `grounds` include the other's source; their `grounds` overlap; they are connected by an `influence` or `derived_from` Relationship; they repeat identical evidence within one Activity; or one echoes the DLA's own suggestion. Secondary items whose grounds are unknown SHALL share a group with each other. Sharing citations for other purposes SHALL NOT make items dependent. The grouping decision and the rule that made it SHALL be recorded in the explanation record.

**Rationale.** A blog post that cites a review article is not independent support; counting both cumulatively would let repetition masquerade as corroboration (Ontology chapter 1, section 1.5.5).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 1.5.5, 3.4, 3.4.3, 3.5.2; ADD 7.6.1, 7.8. **Interfaces:** `ConfidenceUpdated`. **Scenarios:** SCN-07, SCN-06.

```gherkin
  @DLA-EPI-012 @P1 @negative
  Scenario: A blog post citing a review does not double the review's support
    Given the Claim "Spaced practice improves retention compared with massed practice" has evidence "e1" from review "R1"
    When evidence "e2" from blog "R2", which cites "R1", is attached
    Then "e1" and "e2" are fused by averaging into the group opinion "(0.143, 0, 0.857)"
    And the group's contribution is not the cumulative fusion of "e1" and "e2"
    And the explanation record names the rule "one rests on the other"

  @DLA-EPI-012 @P1
  Scenario: Studies that share background references remain independent
    Given two primary studies "S1" and "S2" of spacing, from different research groups, report their own experiments on the spaced-practice Claim
    And both cite the textbook "T9" in their introductions but not as grounds for their findings
    When their evidence items are attached
    Then they are placed in different independence groups and fuse cumulatively

  @DLA-EPI-012 @P1
  Scenario: Secondary items of unknown basis are grouped together
    Given two blog posts support the spaced-practice Claim and neither cites its basis
    When their evidence items are attached with grounds "unknown"
    Then they share one independence group and fuse by averaging
```

### DLA-EPI-013: Evidence from unknown sources contributes only uncertainty

**Statement.** When the model-service holds no Trust relation for an evidence item's source in the Claim's domain and no domain transfer applies, it SHALL discount the item by the default opinion `(0, 0, 1; 0.5)`, so that the item adds no belief or disbelief mass to the Claim.

**Rationale.** An unknown source has earned no weight. Using a projected probability of 0.5 instead would let a flood of unknown sources outweigh a few established ones (Ontology chapter 4, section 4.9).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P2-AC2.
**Sources:** Ontology 3.5.1 (step 3), 4.4.2; ADD 7.4.5. **Interfaces:** `EvidenceAttached`, `ConfidenceUpdated`. **Scenarios:** SCN-06.

```gherkin
  @DLA-EPI-013 @P2 @negative
  Scenario: Sam's remark outside any trusted domain leaves the Claim vacuous
    Given the DLA trusts "Sam" in domain "java" facet "ability" at "(0.80, 0.05, 0.15)"
    And "employment-law" is unrelated to "java" in the concept graph
    When "Sam" asserts "Students on placement are entitled to paid holiday." in a tutorial
    Then the recorded Claim has domain "employment-law"
    And its confidence is "(0, 0, 1; 0.5)"
```

### DLA-EPI-014: Rejected evidence contributes nothing and is traced

**Statement.** When Evidence is rejected, the model-service SHALL emit `EvidenceRejected` with a reason, keep the item in the Claim's history, exclude it from every later confidence computation, and recompute the Claim's confidence. If the reason implicates the source's integrity (fabrication or misattribution), a `TrustObserved` with negative outcome, facet `integrity`, the Claim's domain and weight 2 SHALL be emitted for the source, naming the rejection as its cause.

**Rationale.** Rejection must undo the evidence's influence and must also teach the DLA something about the source (Ontology chapter 3, section 3.4.2; ADD chapter 7, Table in section 7.4.2).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P2-AC5.
**Sources:** Ontology 3.4.2, 4.6.1; ADD 7.4.2, 7.3.2. **Interfaces:** `EvidenceRejected`, `ConfidenceUpdated`, `TrustObserved`. **Scenarios:** SCN-06.

```gherkin
  @DLA-EPI-014 @P2
  Scenario: A fabricated quotation is rejected and damages the source's integrity trust
    Given evidence "e7" from source "forum-user-17" supports a Claim in domain "learning-science" with a quotation attributed to "R1"
    When a reviewer rejects "e7" with reason "misattribution"
    Then the log contains an "EvidenceRejected" for "e7"
    And a "ConfidenceUpdated" for the Claim computed without "e7"
    And a "TrustObserved" for "forum-user-17" with outcome "negative", facet "integrity", domain "learning-science" and weight "2"
```

### DLA-EPI-015: Recomputation is prompt and proportionate

**Statement.** On a Trust change, the model-service SHOULD recompute immediately every Claim whose evidence depends on the changed relation when the relation's projected probability moved by at least the recomputation threshold (default 0.02) or its uncertainty by at least 0.02, and otherwise mark those Claims stale for their next review. It SHOULD emit `ConfidenceUpdated` only when some component changes by at least the emission threshold (default 0.005), folding smaller changes into the next emission.

**Rationale.** Thresholds trade freshness against event volume; without them a busy trust model would generate a storm of insignificant confidence events (ADD chapter 7, section 7.3.2).

**Priority:** Should. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** ADD 7.3.1, 7.3.2, 7.8. **Interfaces:** `TrustRevised`, `TrustPropagated`, `ConfidenceUpdated`. **Scenarios:** SCN-06.

### DLA-EPI-016: Inferred Claims are never stronger than their weakest premise

**Statement.** Evidence of kind `inference` SHALL have a raw weight equal to the minimum of its premises' weights. When a premise's confidence changes, the dependent inferred Claims SHOULD be recomputed through the dependency index, with cascades bounded by a depth limit (default 5) and by the emission threshold.

**Rationale.** Inference must inherit uncertainty rather than launder it into certainty (Ontology chapter 3, Table 3.1), and unbounded cascades would make a single change ripple through the whole model.

**Priority:** Should. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 3.4.1; ADD 7.3.1, 7.3.2. **Interfaces:** `ConfidenceUpdated`. **Scenarios:** —.

### DLA-EPI-017: The DLA's own suggestions echoed back are not corroboration

**Statement.** The model-service SHALL follow each new evidence item's causation chain through the log and, if it reaches a `ResponseDelivered` whose plan contained the same Claim, SHALL place the item in the same independence group as the DLA's own evidence for that Claim. Such an item SHALL NOT produce positive `TrustObserved` corroboration evidence for the person who repeated it.

**Rationale.** Otherwise the DLA's suggestions would inflate its own confidence and inflate trust in whoever echoed them (ADD chapter 7, section 7.6.1). Echoes without a recorded causal link are left to concentration monitoring (DLA-REF-012).

**Priority:** Must. **Phase:** P4. **Verification:** Test. **Gate:** —.
**Sources:** ADD 7.6.1, 8.4.2; Ontology 1.5.5. **Interfaces:** `ResponseDelivered`, `EvidenceAttached`, `TrustObserved`. **Scenarios:** SCN-03.

```gherkin
  @DLA-EPI-017 @P4 @negative
  Scenario: Dara repeating the DLA's explanation is an echo, not support
    Given the DLA delivered a response to "Dara" whose plan asserted "holds_reference(concept/java-object-variable)"
    When "Dara" states the same proposition in a reply caused by that response
    Then the new evidence item is in the DLA's own independence group for that Claim
    And no positive "TrustObserved" is emitted for "Dara" caused by that evidence
```

### DLA-EPI-018: Every Claim is classified, and ephemeral Claims expire

**Statement.** The model-service SHALL give every Claim a classification of `foundational`, `operational` or `ephemeral` when it is recorded. An ephemeral Claim SHALL expire at its `expires_at` (default 24 hours after creation or the end of its Activity, whichever is later) unless promoted, by `ClaimRetired` with reason `expired`; it SHALL NOT support inference outside its Activity and SHALL NOT be shared in federation.

**Rationale.** Classification bounds what a Claim may support and how long it lives, which is the main control on growth and the first defence against conversational manipulation (Ontology chapter 7, section 7.9).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P2-AC6.
**Sources:** Ontology 7.9, 7.9.3, 7.2; ADD 7.2, 8.1.1; ANTI-11. **Interfaces:** `ClaimRecorded`, `ClaimClassified`, `ClaimRetired`. **Scenarios:** SCN-06.

```gherkin
  @DLA-EPI-018 @P1
  Scenario: An unpromoted ephemeral Claim expires after 24 hours
    Given "Ben" said "I am confused about the equals method." at "2027-01-11T10:00Z" in a conversation that ended at "10:20Z"
    And the resulting Claim was recorded as "ephemeral"
    When the simulated clock reaches "2027-01-12T10:00Z" with no promotion
    Then the log contains a "ClaimRetired" for that Claim with reason "expired"
```

### DLA-EPI-019: Promotion from ephemeral requires relevance and trusted support

**Statement.** The model-service SHALL promote an ephemeral Claim to operational only when an adopted Goal references it, evidence for it arrives from another Activity, or the person it concerns confirms it; and, where the Claim came from open input, only when the claimant's trust-gating weight (DLA-SAF-005) meets the promotion threshold (default 0.3). The promotion event SHALL record the condition met and the gating weight with its explanation.

**Rationale.** Only what is corroborated or comes from trusted sources should outlive the conversation in which it was said (Ontology chapter 7, section 7.9.4).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P2-AC6.
**Sources:** Ontology 7.9.4, 4.9; ADD 7.6; ADR-014; ANTI-14. **Interfaces:** `ClaimClassified`. **Scenarios:** SCN-06, SCN-01.

```gherkin
  @DLA-EPI-019 @P2 @negative
  Scenario: Repetition by an untrusted claimant does not promote a Claim
    Given an ephemeral Claim asserted by "forum-user-31" whose gating weight in its domain is "0"
    When "forum-user-31" asserts the same proposition nine more times in one hour
    Then the Claim remains "ephemeral"
    And the log contains no "ClaimClassified" promoting it
```

### DLA-EPI-020: Consolidation into foundational knowledge is demanding and supervised

**Statement.** A Claim SHALL become foundational only when its confidence has `b ≥ 0.85` and `u ≤ 0.1`, it rests on multiple independent sources, and it has either been stable for the policy period or been approved by a reviewer. During the first year of a DLA's operation every consolidation SHALL require a recorded reviewer approval (`ReviewerDecisionRecorded`); afterwards consolidation MAY proceed automatically, with a reviewer able to reverse it.

**Rationale.** Foundational Claims support extensive reasoning and are not decayed, so entry must be hard and, early on, overseen (Ontology chapter 7, sections 7.9.1 and 7.9.4).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 7.9.1, 7.9.4; ADD 5.6.2, 8.4.2; ADR-014. **Interfaces:** `ClaimClassificationProposed`, `ClaimClassified`, `ReviewerDecisionRecorded`. **Scenarios:** SCN-05.

```gherkin
  @DLA-EPI-020 @P3 @negative
  Scenario: Consolidation in the first year waits for the reviewer
    Given the DLA has operated for "4" months
    And the Claim "In Java, object variables hold references." has confidence "(0.90, 0.01, 0.09)" from three independent sources
    When the reflection-service proposes consolidation to "foundational"
    Then no "ClaimClassified" to "foundational" is emitted until a "ReviewerDecisionRecorded" approves it
```

### DLA-EPI-021: Foundational knowledge stays reviewable and demotable

**Statement.** Foundational Claims SHALL be reviewed at least annually and whenever contrary evidence is attached, SHALL be demoted to operational following substantial contrary evidence, a scope-split resolution or a reviewer's decision, and SHALL be retired only through demotion and then retirement.

**Rationale.** No Claim is exempt (AP2, ANTI-09). The history of a principle that turned out to need qualification is part of what the DLA knows.

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 7.9.1, 7.9.4, 3.6.4; ADD 8.4.3; AP2; ANTI-09. **Interfaces:** `ClaimClassificationProposed`, `ClaimClassified`, `ContradictionResolved`. **Scenarios:** SCN-05.

```gherkin
  @DLA-EPI-021 @P3
  Scenario: A foundational textbook Claim is demoted after a scope split
    Given the foundational Claim "Java interfaces cannot contain method implementations." with claimant "resource/oop-textbook"
    When the Java Language Specification yields a Claim about default methods since Java 8
    And the reflection-service resolves the contradiction by "scope_split"
    Then the textbook Claim is revised to apply before Java 8
    And the log contains a "ClaimClassified" demoting it to "operational"
```

### DLA-EPI-022: Contradictions are detected by rule, incrementally and in sweeps

**Statement.** The reflection-service SHALL detect contradictions of the types `direct`, `exclusive`, `inferential`, `stance-claim`, `stance-stance`, `prediction-outcome` and `temporal`, by rules in the contradiction store using each predicate's contradiction specification, incrementally on every `ClaimRecorded`, `ClaimRevised`, `StanceRecorded` and `BeliefCreated` among Claims with `b ≥ 0.2`, and in full during the nightly sweep. Contradictions between text-only Claims SHALL be confirmed or rejected against structured evidence after a `ContradictionProposed` from the model broker, never recorded on the language model's judgement alone.

**Rationale.** Represented conflict is the input to discovery and reflection (AP4, ADR-006); a language model's judgement is a hypothesis (AP8).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 3.6, 3.6.1, 3.6.2; ADD 5.6.2, 8.4.1, 8.4.2; ADR-006. **Interfaces:** `ContradictionProposed`, `ContradictionDetected`. **Scenarios:** SCN-01, SCN-02, SCN-07.

```gherkin
  @DLA-EPI-022 @P2
  Scenario: Exclusive predicates produce a Contradiction
    Given the predicate "supports_inheritance" is declared "exclusive" on argument 2
    And a Claim "supports_inheritance(concept/java-class, single)" with confidence "(0.88, 0.02, 0.10)"
    When a Claim "supports_inheritance(concept/java-class, multiple)" from "forum-user-4" is recorded with confidence "(0.25, 0.05, 0.70)"
    Then the log contains a "ContradictionDetected" of type "exclusive" with both Claims as members
```

### DLA-EPI-023: Contradictions are resolved explicitly, never deleted

**Statement.** Contradictions SHALL be resolved only by `ContradictionResolved` with one of `one_rejected`, `scope_split`, `both_suspended`, `reformulated` or `accepted_as_disagreement`, and a rationale citing evidence, Claims or a reviewer decision. No contradiction SHALL be removed from the model, and no Claim SHALL be overwritten by a later Claim on the same proposition (no last-write-wins). A resolution of `one_rejected` SHALL produce negative ability `TrustObserved` for the claimant of the rejected Claim in its domain.

**Rationale.** Silent resolution destroys the record of disagreement and the trust evidence it carries (AP4, ADR-006).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P2-AC5.
**Sources:** Ontology 3.6.4, 4.7; ADD 7.4.2, 6.11.3; AP4; ADR-006. **Interfaces:** `ContradictionResolved`, `TrustObserved`. **Scenarios:** SCN-06, SCN-07.

```gherkin
  @DLA-EPI-023 @P2 @negative
  Scenario: A later Claim does not overwrite an earlier one
    Given the Claim "supports_inheritance(concept/java-class, single)" from "resource/java-language-specification"
    When a later Claim "supports_inheritance(concept/java-class, multiple)" from "forum-user-4" is recorded
    Then both Claims remain active
    And the open Contradiction between them is visible in the knowledge model

  @DLA-EPI-023 @P2
  Scenario: Rejecting one side yields trust evidence about its claimant
    Given the open Contradiction between the specification's Claim and "forum-user-4"'s Claim
    When the reflection-service resolves it as "one_rejected" against "forum-user-4"'s Claim
    Then the log contains a "TrustObserved" for "forum-user-4" with outcome "negative", facet "ability" and domain "java"
```

### DLA-EPI-024: Contradiction severity orders the work

**Statement.** The reflection-service SHOULD compute each Contradiction's severity as `min(P(member₁), P(member₂)) × centrality`, where `P` is projected probability and centrality is the capped fraction of active Goals, open Investigations and learner models referencing the members, and SHOULD schedule contradictions involving foundational Claims for immediate review.

**Rationale.** A conflict between weak, unused Claims matters little; one in foundational knowledge used across many learner models matters a great deal (Ontology chapter 3, section 3.6.3).

**Priority:** Should. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 3.6.3, 7.9.1; ADD 8.4.2. **Interfaces:** `ContradictionDetected`. **Scenarios:** SCN-07.

### DLA-EPI-025: Learners' misconceptions are not resolved by overriding them

**Statement.** A stance-claim Contradiction involving a learner's Stance SHALL remain open in the learner model until the learner's Stance changes or evidence persuades the DLA that its own position was wrong. The DLA SHALL NOT revise or withdraw a learner's Stance in order to resolve such a contradiction.

**Rationale.** The misconception is the learner's; it is a learning opportunity, and overriding it would misrepresent the learner's model (Ontology chapter 3, section 3.6.4; ADR-017).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC1.
**Sources:** Ontology 3.6.4, 6.3.2; ADD 9.2.3; ADR-017. **Interfaces:** `ContradictionDetected`, `StanceRevised`, `ContradictionResolved`. **Scenarios:** SCN-01.

```gherkin
  @DLA-EPI-025 @P5 @negative
  Scenario: Ben's misconception stays open until Ben's Stance changes
    Given an open stance-claim Contradiction between Ben's accepted Stance on "copies_on_assignment(concept/java-object-variable)" and the DLA's accepted Claim "holds_reference(concept/java-object-variable)"
    When the nightly reflection sweep runs
    Then the Contradiction remains open
    And no "StanceRevised" for Ben's Stance is emitted by any service except on evidence from Ben
```

### DLA-EPI-026: Revision changes form; supersession changes substance

**Statement.** A change to a Claim's wording, structured form or scope qualifier that leaves its substance unchanged SHOULD be recorded by `ClaimRevised` on the same Claim. A change in substance SHALL be a new Claim whose `supersedes` names the old one. A Claim about a changing state that stops holding SHOULD have its validity interval closed rather than be retired.

**Rationale.** History must show what was claimed and when it held; retirement means the DLA no longer considers a Claim worth reasoning with, which is different from "no longer true" (Ontology chapter 1, section 1.10).

**Priority:** Should. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 7.2, 1.10, 3.2; ADD 6.1. **Interfaces:** `ClaimRevised`, `ClaimRecorded`; EVT-TYP-17. **Scenarios:** SCN-01.

### DLA-EPI-027: Claims change state only by valid lifecycle transitions

**Statement.** The model-service SHALL move a Claim between the states `proposed`, `active`, `contested`, `stable`, `retired` and `expired` only by the transitions of Ontology chapter 7, Figure 7.1, each caused by exactly one event from the owning service, and SHALL reject with `ProposalRejected` any proposal that would require another transition.

**Rationale.** A closed state machine makes every element's history interpretable and every invalid change detectable (Ontology chapter 7, section 7.1).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 7.1, 7.2; ADD 6.7.1. **Interfaces:** `ProposalRejected`, `ClaimRetired`. **Scenarios:** —.

```gherkin
  @DLA-EPI-027 @P1 @negative
  Scenario: An expired Claim cannot be given new evidence
    Given an ephemeral Claim that has been retired with reason "expired"
    When an "EvidenceProposed" supporting it arrives
    Then the log contains a "ProposalRejected" with failed check "references"
```

### DLA-EPI-028: Operational confidence decays at its class's rate

**Statement.** The model-service SHALL decay the evidence weights of each operational Claim at the rate of its `decay_class`: `standard`, 0.998 a day, by default; `volatile`, 0.99 a day, for the predicates and domains policy marks as volatile. Policy SHALL mark as volatile at least timetables and schedules, current assignments, project status, tool and library versions, community state, and the DLA's capability Claims about itself. Foundational Claims SHALL NOT be decayed. Ephemeral Claims SHALL expire rather than decay.

**Rationale.** A single fast rate would make established, unconsolidated knowledge lose half its support every ten weeks, and would prevent it ever showing the steady confidence that stability and consolidation require (Ontology chapter 1, section 1.5.2; chapter 7, section 7.9).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 1.5.2, 3.2, 7.9.2. **Interfaces:** `ClaimClassified`, `ConfidenceUpdated`. **Scenarios:** SCN-07, SCN-02, SCN-03, SCN-05.

```gherkin
  @DLA-EPI-028 @P1
  Scenario: A finding keeps its support for months; a timetable entry does not
    Given an operational Claim in "learning-science" of decay class "standard" with evidence weights r "6" and s "0"
    And an operational Claim about a lab timetable of decay class "volatile" with evidence weights r "6" and s "0"
    When both are reviewed after "70" days without new evidence
    Then the first has r above "5.2"
    And the second has r below "3.0"
```

## 2.2 Area TRU: Trust

### 2.2.1 Scope and approach

Trust in the DLA is a directed relation from a trustor to a trustee, scoped by a domain (a Concept or a Role) and a facet (ability, integrity or benevolence), holding a subjective-logic opinion computed from evidence, with a derivation and an explanation record (Ontology chapter 4; AP3; ADR-003). There is no global trust score. Trust applies to people, Resources, Methods, Communities, Organisations, peer DLAs and the DLA itself.

The requirements fall into four groups. TRU-001 to TRU-005 fix the representation and how direct trust is updated and decayed. TRU-006 to TRU-013 fix derived trust: propagation through recommenders, domain transfer, the query interface, assignment during bootstrapping and attestation. TRU-014 to TRU-020 fix the properties that keep trust contextual and explainable and the special categories (self, method, resource, community, modelled trust between others). TRU-021 to TRU-025 fix review, the withdrawal of a discredited source's influence, and the separation of trust from confidence. TRU-026 fixes how integrity is held per domain and combined (ADR-021).

The phase P2 exit gate is written into this area. Its six criteria (P2-AC1 to P2-AC6) are: every trust value's explanation recomputes to the same value; domain specificity; asymmetry (one refutation offsets two corroborations); the propagation worked example, without double counting through a shared intermediary; withdrawal of a discredited source's influence from exactly the Claims that depended on it; and a flood of zero-history claimants leaving a Claim ephemeral. The last is in area SAF (DLA-SAF-008) because it is a safety property, but it is tested with the trust-service.

Numbers in the scenarios are the Ontology's: the asymmetry example with `dla.ben-01` (eight corroborations and one refutation giving `(0.667, 0.167, 0.167)`), Rowan's discount `(0.56, 0.08, 0.36)`, the Dara propagation `(0.645, 0.065, 0.290)`, the Kotlin transfer `(0.24, 0.015, 0.745)` and the gating weight 0.72. One new example, a year of decay of the `dla.ben-01` relation, was computed for this volume: with `k = 0.998` per day, 365 days multiply both weights by `0.998^365 ≈ 0.4816`, so `r = 8` and `s = 2` become about `3.852` and `0.963`, giving `(0.565, 0.141, 0.293)`.

**Feature header for area TRU.**

```gherkin
Feature: DLA-TRU Trust representation, update, propagation, review and explanation

  Background:
    Given a DLA instance "dla.pat-01" started from the fixture log "trust-base"
    And the policy parameters are the defaults of the Ontology
    And the trust policy has alpha "1", beta "2", prior weight "2", path-length factor "4/5" and maximum path length "3"
```

### DLA-TRU-001: Trust relations are keyed, evidenced and explained

**Statement.** The trust-service SHALL represent trust only as Trust relations identified by `(trustor, trustee, domain, facet)`, each holding an opinion, quantised evidence weights `r` and `s`, a derivation (`direct`, `propagated`, `attested` or `assigned`), the events it rests on, decay and review timestamps, the policy version and an explanation record; and SHALL hold at most one active relation per key per derivation.

**Rationale.** Subjectivity, dynamicity, context-dependence and asymmetry all require trust to belong to a directed pair in a context, not to an entity (Ontology chapter 4, section 4.1).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P2-AC1.
**Sources:** Ontology 4.1, 4.2; ADD 5.5.2; AP3; ADR-003. **Interfaces:** `TrustRevised`; EVT-TYP-05, EVT-TYP-15. **Scenarios:** SCN-06.

```gherkin
  @DLA-TRU-001 @P2
  Scenario: Trust in Ben's DLA is directed and keyed by domain and facet
    Given the DLA has recorded trust in "dla.ben-01" in domain "java" facet "ability"
    When trust in "dla.ben-01" in domain "java" facet "integrity" is queried
    Then the answer is not derived from the "ability" relation
    And the "ability" relation's opinion equals the opinion computed from its evidence weights with prior weight "2"
```

### DLA-TRU-002: The three facets are kept distinct and used as specified

**Statement.** The trust-service SHALL maintain the facets `ability`, `integrity` and `benevolence` as separate relations, and decisions SHALL use them as in Ontology chapter 4, section 4.3.1: ability in the domain (discounted by effective integrity in the domain) for weighing evidence; ability and effective integrity in the domain for gating; integrity and benevolence for disclosure to a party; integrity for relying on commitments. Where a decision uses two facets, their opinions SHALL be combined by discounting, never by averaging.

**Rationale.** Facets fail independently: a brilliant source who fabricates citations has high ability and low integrity, and collapsing facets would make that case invisible.

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 4.3, 4.3.1; ADD 7.6, 11.3.3. **Interfaces:** `TrustRevised`. **Scenarios:** SCN-06, SCN-04.

```gherkin
  @DLA-TRU-002 @P2
  Scenario: High ability with low integrity gives a low gating weight
    Given the DLA trusts "forum-user-9" in domain "java" facet "ability" at "(0.80, 0.05, 0.15)"
    And the DLA trusts "forum-user-9" in domain "general" facet "integrity" at "(0.20, 0.60, 0.20)"
    When the gating weight for "forum-user-9" in "java" is computed
    Then it equals "4/25"
    And the explanation record shows the integrity opinion discounting the ability opinion
```

### DLA-TRU-003: Direct trust accumulates asymmetrically

**Statement.** On each `TrustObserved`, the trust-service SHALL, after applying pending decay, add `α·weight` to `r` for a positive outcome or `β·weight` to `s` for a negative outcome (defaults `α = 1`, `β = 2`), quantise, recompute the opinion with `W = 2`, write an explanation record citing the cause event and parameters, and emit `TrustRevised`.

**Rationale.** Trust should be slow to build and quick to damage, as an explicit, recorded and tunable policy (Ontology chapter 1, section 1.5.1; the calculus of trust's update rule).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P2-AC3.
**Sources:** Ontology 1.5.1, 4.6.1; ADD 7.4.1; ADR-003, ADR-012. **Interfaces:** `TrustObserved`, `TrustRevised`. **Scenarios:** SCN-06, SCN-04.

```gherkin
  @DLA-TRU-003 @P2
  Scenario: Eight corroborations and one refutation of dla.ben-01's Claims
    Given the DLA has no trust history for "dla.ben-01" in domain "java" facet "ability"
    When "8" positive and "1" negative "TrustObserved" events for that key are applied
    Then the relation's evidence weights are r "8" and s "2"
    And its opinion is "(0.667, 0.167, 0.167)" to three decimal places

  @DLA-TRU-003 @P2
  Scenario: One refutation offsets two corroborations
    Given the DLA has no trust history for "Chen" in domain "recursion" facet "ability"
    When "2" positive and "1" negative "TrustObserved" events for that key are applied
    Then the relation's opinion has b equal to d
```

### DLA-TRU-004: Trust decays deterministically towards uncertainty

**Statement.** The trust-service SHALL decay a relation's evidence weights by `k^n`, where `k` is the facet's per-period retention factor (defaults: ability 0.998 per day, integrity 0.999 per day) and `n` the whole number of periods since `last_decayed_at`, computed from the triggering event's `occurred_at` and never from the wall clock at processing time. Decay SHALL be applied lazily (before accumulation, on query for a decision, or on review) and always by an event (`TrustRevised` or `TrustReviewed`), so that it is replayable.

**Rationale.** Old evidence says less about current trustworthiness; using event time keeps replay deterministic (ADD chapter 7, section 7.4.1; risk R11).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P1-AC2.
**Sources:** Ontology 1.5.2, 4.7; ADD 7.4.1, 7.4.4; ADR-018. **Interfaces:** `TrustReviewed`, `TrustRevised`. **Scenarios:** SCN-04, SCN-05.

```gherkin
  @DLA-TRU-004 @P2
  Scenario: A year without evidence moves dla.ben-01's trust towards uncertainty
    Given the DLA's trust in "dla.ben-01" in "java" facet "ability" has evidence weights r "8" and s "2" decayed at day "0"
    When a trust review dispatched with occurred_at day "365" applies decay
    Then the log contains a "TrustReviewed" for that relation
    And its opinion is "(0.565, 0.141, 0.293)" to three decimal places
    And replaying the log on another machine gives a byte-identical relation
```

### DLA-TRU-005: Trust evidence is generated by rules from outcomes

**Statement.** The DLA SHALL generate `TrustObserved` events only from the outcome rules of ADD chapter 7, section 7.4.2 (corroboration and refutation of Claims, rejected evidence, attributed and unattributed re-sharing, honoured and broken commitments, method outcomes, self-prediction checks, peer corroboration and disclosure conduct), each naming its cause event and Activity. Trust SHALL NOT be set by entering a value, except by assignment under DLA-TRU-012.

**Rationale.** Trust that is generated from recorded outcomes is traceable and auditable; entered trust is an opinion without evidence.

**Priority:** Must. **Phase:** P2. **Verification:** Test and inspection. **Gate:** P2-AC1.
**Sources:** Ontology 4.6.1, 2.2.3; ADD 7.4.2. **Interfaces:** `TrustObserved`. **Scenarios:** SCN-03, SCN-06.

```gherkin
  @DLA-TRU-005 @P2
  Scenario: A credited re-share produces two trust observations
    Given "Amanda" posted a link to paper "R" in study group "S"
    When "Bob" re-shares "R" to group "T" crediting "Amanda"
    Then the log contains a positive "TrustObserved" for "Bob" facet "integrity" domain "general"
    And a positive "TrustObserved" for "Amanda" facet "ability" domain "explorer"
    And each names the re-share event as its cause
```

### DLA-TRU-006: Propagation discounts along paths and does not double count

**Statement.** The trust-service SHALL compute propagated trust from trustor A to trustee C by discounting along each simple path of at most three hops (recommender trust on every hop but the last, functional trust on the last; functional trust discounted by `(0.7, 0, 0.3)` where no recommender relation exists), applying the path-length discount `(λ, 0, 1−λ)` with `λ = 0.8` for each intermediary beyond the first, within one facet and the same or a transferable domain, without cycles. It SHALL keep the best path per first-hop intermediary, keep only the best path among paths sharing any intermediary, fuse the remaining paths cumulatively, and list every path in the explanation record.

**Rationale.** Trust must degrade across hops, and an intermediary's view must not be counted twice because it appears on two paths (Ontology chapter 4, sections 4.6.2 and 4.6.3).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P2-AC4.
**Sources:** Ontology 4.6.2, 4.6.3, 1.5.3, 1.5.4; ADD 7.4.3. **Interfaces:** `TrustPropagated`. **Scenarios:** SCN-01, SCN-03.

```gherkin
  @DLA-TRU-006 @P2
  Scenario: Trust in Dara as a peer explainer is propagated through Sam and Ama
    Given the DLA's recommender trust in "Sam" for "recursion" is "(0.80, 0.05, 0.15)" and Sam's functional trust in "Dara" is "(0.70, 0.10, 0.20)"
    And the DLA's recommender trust in "Ama" for "recursion" is "(0.50, 0.10, 0.40)" and Ama's functional trust in "Dara" is "(0.80, 0, 0.20)"
    When trust in "Dara" in "recursion" facet "ability" is propagated
    Then the log contains a "TrustPropagated" with opinion "(0.645, 0.065, 0.290)" to three decimal places
    And its explanation record lists both paths with their intermediate opinions

  @DLA-TRU-006 @P2 @negative
  Scenario: Two paths through the same intermediary count once
    Given paths "DLA to Sam to Dara" and "DLA to Sam to Ama to Dara" both exist in "recursion"
    When trust in "Dara" is propagated
    Then only the better of the two paths through "Sam" contributes
    And the explanation record notes the excluded path and the shared intermediary "Sam"
```

### DLA-TRU-007: Propagation is on demand, cached and bounded

**Statement.** The trust-service SHOULD propagate trust only for keys a decision needs that lack a direct relation or whose direct relation has `u > 0.8`; SHOULD cache results by key and invalidate an entry when any relation on any of its paths changes; and SHALL bound each search by keeping the top `k` recommenders per node by projected probability (default `k = 10`) when the out-degree exceeds `k`, noting any pruning in the explanation record.

**Rationale.** Computing trust for all pairs is quadratic and almost entirely wasted; pruning bounds a query at `k³` paths (ADD chapter 7, section 7.4.3).

**Priority:** Should. **Phase:** P2. **Verification:** Test and analysis. **Gate:** —.
**Sources:** ADD 7.4.3, 7.8; Ontology 6.5. **Interfaces:** `TrustPropagated`. **Scenarios:** —.

### DLA-TRU-008: Propagated and direct trust are fused without feedback

**Statement.** Propagated relations SHALL be recomputed and replaced, never accumulated, and SHALL NOT be fed back as evidence into the intermediaries' relations. When a direct and a propagated relation exist for one key, decisions SHALL use their cumulative fusion, excluding from the propagated estimate any evidence derived from the direct relation.

**Rationale.** Feedback would let trust echo around the network and grow without evidence (Ontology chapter 4, section 4.6.4).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P2-AC4.
**Sources:** Ontology 4.2, 4.6.4; ADD 7.4.5. **Interfaces:** `TrustPropagated`, `TrustRevised`. **Scenarios:** SCN-06.

```gherkin
  @DLA-TRU-008 @P2 @negative
  Scenario: Propagating trust in Dara leaves Sam's relations unchanged
    Given the DLA's recommender trust in "Sam" for "recursion" has evidence weights r "16" and s "1"
    When trust in "Dara" is propagated through "Sam" ten times
    Then the evidence weights of the DLA's trust in "Sam" are still r "16" and s "1"
```

### DLA-TRU-009: Domain transfer is discounted, bounded and never stored

**Statement.** When no relation exists for a key, the trust-service SHALL estimate trust from related domains by discounting with the transfer factors (narrower to broader `(0.6, 0, 0.4)`; broader to narrower `(0.5, 0, 0.5)`; related `(0.3, 0, 0.7)`; no transfer across `contrasts_with` or unrelated domains), over at most two concept-graph steps, mark the value as transferred in its explanation, and SHALL NOT store transferred estimates as Trust relations.

**Rationale.** Some transfer is right (a Java expert knows something about Kotlin); storing it would let estimates accumulate into apparent evidence (Ontology chapter 4, section 4.4.2).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P2-AC2.
**Sources:** Ontology 4.4, 4.4.2; ADD 7.4.5; AP3. **Interfaces:** — (query). **Scenarios:** SCN-02.

```gherkin
  @DLA-TRU-009 @P2
  Scenario: Sam's Java trust transfers weakly to Kotlin
    Given the DLA trusts "Sam" in "java" facet "ability" at "(0.80, 0.05, 0.15)"
    And "kotlin" is "related" to "java"
    When trust in "Sam" in "kotlin" facet "ability" is queried
    Then the answer is "(0.24, 0.015, 0.745)" with derivation "transferred"
    And no Trust relation for "Sam" in "kotlin" exists afterwards
```

### DLA-TRU-010: General-domain ability trust is a last resort

**Statement.** The trust-service SHOULD accept an ability relation in the `general` domain only when its evidence spans many domains, and SHOULD use such a relation only after direct, propagated and transferred estimates have failed, with a heavy discount recorded in the explanation.

**Rationale.** General ability trust is the first step towards a global score (Ontology chapter 4, section 4.4.1).

**Priority:** Should. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 4.4.1; ANTI-04. **Interfaces:** `TrustRevised`. **Scenarios:** —.

### DLA-TRU-011: The trust query interface resolves in a fixed order

**Statement.** The trust-service SHALL answer `trust(trustor, trustee, domain, facet, purpose)` with an opinion, its derivation, the sequence number it is consistent with and its explanation, resolving in this order: fuse direct and cached propagated relations for the exact key; otherwise propagate; otherwise apply domain transfer; otherwise return `(0, 0, 1; 0.5)`. It SHALL log the purpose of every query, and a service basing a decision on the answer SHALL record it in `provenance.reads`.

**Rationale.** A fixed order makes answers reproducible; recorded reads keep decisions that used synchronous queries replayable (EVT-TYP-08).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P2-AC1.
**Sources:** ADD 7.4.5, 6.6, 7.3.3. **Interfaces:** EVT-TYP-08. **Scenarios:** SCN-02.

```gherkin
  @DLA-TRU-011 @P2
  Scenario: An unknown trustee gets the vacuous opinion and the read is recorded
    Given the DLA holds no relation, path or transferable domain for "forum-user-50" in "java"
    When the model-service queries trust in "forum-user-50" in "java" facet "ability" for purpose "confidence"
    Then the answer is "(0, 0, 1; 0.5)" with derivation "default"
    And the resulting "ConfidenceUpdated" lists the query in "provenance.reads" with its "as_of" sequence number
```

### DLA-TRU-012: Assigned trust is attributable and never near-dogmatic

**Statement.** The trust-service SHALL record assigned trust only from a `TrustAssignmentProposed` attributable to the owner or a reviewer, with an explicit opinion having `u ≥ 0.1`, emitting `TrustAssigned`; it SHALL reject assignments with `u < 0.1`. Assigned opinions SHALL be converted to equivalent evidence weights (`r = W·b/u`, `s = W·d/u`) and thereafter decay and accumulate like direct trust.

**Rationale.** Assignment solves cold start explicitly and auditably, and must leave room for experience to overturn it (Ontology chapter 4, section 4.6.6).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 4.6.6, 1.4.2; ADD 11.5.1; ADR-014. **Interfaces:** `TrustAssignmentProposed`, `TrustAssigned`, `ProposalRejected`. **Scenarios:** SCN-06.

```gherkin
  @DLA-TRU-012 @P2 @negative
  Scenario: A near-dogmatic assignment is refused
    When the reviewer proposes assigned trust in "resource/oop-textbook" in "java" facet "ability" of "(0.95, 0, 0.05)"
    Then the log contains a "ProposalRejected" for that assignment
    And no "TrustAssigned" is emitted

  @DLA-TRU-012 @P2
  Scenario: An accepted assignment becomes evidence that experience can overturn
    When the reviewer proposes assigned trust in "resource/oop-textbook" in "java" facet "ability" of "(0.70, 0.10, 0.20)"
    Then the log contains a "TrustAssigned" with evidence weights r "7" and s "1"
```

### DLA-TRU-013: Attested trust is recommender evidence and revocable

**Statement.** The trust-service SHALL treat an attestation from a peer DLA, organisation or person as recommender evidence discounted by the DLA's recommender trust in the attester, and on `AttestationRevoked` SHALL remove its contribution and recompute every relation and dependent value that used it.

**Rationale.** Attestations bootstrap trust across ownership boundaries; revocation is a high-stakes event whose effect must be complete (Ontology chapter 4, section 4.6.5).

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** P7-AC3.
**Sources:** Ontology 4.6.5; ADD 5.5.2, 13.9; Volume 7, chapter 2, section 2.7. **Interfaces:** `AttestationIssued`, `AttestationRevoked`, `TrustPropagated`. **Scenarios:** SCN-04.

```gherkin
  @DLA-TRU-013 @P7
  Scenario: Revoking an attestation removes its influence
    Given "dla.reading-cop-01" attested trust in "Ama" as "peer explainer" in "reading-groups"
    And the DLA's trust in "Ama" in that role rests partly on the attestation
    When "dla.reading-cop-01" revokes the attestation
    Then the DLA recomputes the relation without the attestation's contribution
    And the explanation record no longer cites the attestation
```

### DLA-TRU-014: There is no global trust score

**Statement.** No projection, interface or decision SHALL use a single trust or reputation value per entity. Every use of trust SHALL name a domain and a facet, and every trust value used in a decision SHALL be traceable to a Trust relation or a recorded derivation.

**Rationale.** A global score violates subjectivity, context-dependence and asymmetry at once (ANTI-04; ADR-003). Conventions cite this requirement as the model of how a requirement and a decision record are cited together.

**Priority:** Must. **Phase:** P2. **Verification:** Inspection and test. **Gate:** P2-AC2.
**Sources:** Ontology 4.1; ADD 3 (AP3); ADR-003; ANTI-04. **Interfaces:** — . **Scenarios:** SCN-06.

```gherkin
  @DLA-TRU-014 @P2 @negative
  Scenario: No service holds a per-entity reputation field
    Given every service's projection schema
    When the schemas are searched for fields "reputation", "trust_score" or "global_trust"
    Then none is found
    And every trust query in the policy decision journal names a domain and a facet
```

### DLA-TRU-015: Every trust value is explained and recomputable

**Statement.** Every trust opinion the trust-service records or returns SHALL have an explanation record listing its operator, parameters with policy version, inputs (each with the event or element it came from) and result; recomputing the value from the listed inputs and parameters SHALL reproduce it exactly, and the explanation chain SHALL terminate in observed events or assignments.

**Rationale.** Trust that cannot be explained cannot be contested, audited or negotiated (AP3; Ontology chapter 1, section 1.9).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P2-AC1.
**Sources:** Ontology 1.9, 4.2; ADD 7.3.4, 7.4.1; AP3. **Interfaces:** EVT-TYP-15, EVT-TYP-16. **Scenarios:** SCN-06, SCN-04.

```gherkin
  @DLA-TRU-015 @P2
  Scenario: Recomputing a trust value from its explanation gives the same value
    Given the DLA "dla.pat-01" has replayed the fixture log "trust-history"
    When each Trust relation's explanation record is used to recompute its opinion
    Then every recomputed opinion equals the recorded opinion exactly
    And every explanation chain terminates in observation events or "TrustAssigned" events
```

### DLA-TRU-016: Self-trust is earned from the DLA's own record

**Statement.** The trust-service SHALL hold self-trust relations (trustor and trustee the self element, facet `ability`) per domain in which the DLA makes Claims or decisions, derived directly from self-prediction checks and from the fate of the DLA's own Claims. Self-trust SHALL weigh the DLA's own Claims, SHALL be an input to escalation, and SHALL be reported in the self model.

**Rationale.** The DLA's fallibility about itself must be part of the model for reflection to mean anything (Ontology chapter 4, section 4.8; Rationale chapter 8).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC1.
**Sources:** Ontology 4.8, 3.2.5, 6.2.2; ADD 8.4.4, 10.8. **Interfaces:** `SelfPredictionChecked`, `TrustObserved`, `TrustRevised`. **Scenarios:** SCN-05.

```gherkin
  @DLA-TRU-016 @P5
  Scenario: Fourteen checked predictions set self-trust in judging readiness
    Given the DLA has no self-trust history in "judging-readiness"
    When "14" self-predictions in "judging-readiness" are checked, "11" correct and "3" wrong
    Then the self-trust relation has evidence weights r "11" and s "6"
    And its opinion is "(0.579, 0.316, 0.105)" to three decimal places
```

### DLA-TRU-017: Method trust is earned from investigation outcomes

**Statement.** The trust-service SHALL hold trust in each Method per domain, updated from `TrustObserved` events the discovery-service emits when investigations complete, and confidence computation SHALL discount evidence by the trust in the Method that produced it.

**Rationale.** How something was found out matters as much as who said it; method trust is what lets the DLA get better at choosing how to investigate (AP5; Ontology chapter 4, section 4.5.2).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC3.
**Sources:** Ontology 4.5.2, 5.4.3, 3.5.1; ADD 8.3.4; AP5; ADR-007. **Interfaces:** `TrustObserved`, `InvestigationCompleted`. **Scenarios:** SCN-07, SCN-02.

```gherkin
  @DLA-TRU-017 @P3
  Scenario: A method whose evidence pointed the right way gains trust
    Given an investigation of the spaced-practice Gap used "literature-review" and "desk-study"
    When the investigation completes with the Gap resolved in the direction their evidence supported
    Then the log contains positive "TrustObserved" events for "literature-review" and "desk-study" in "learning-science"
```

### DLA-TRU-018: Resources and their authors are trusted separately

**Statement.** The trust-service SHOULD hold trust in a Resource and trust in its authors as separate relations, with author trust contributing to Resource trust as recommender evidence discounted by `(0.7, 0, 0.3)`, and Resource outcomes feeding author trust only through explicit `TrustObserved` events.

**Rationale.** A good author can write a poor chapter, and a Resource's track record is its own (Ontology chapter 4, section 4.5.1).

**Priority:** Should. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 4.5.1, 2.1.5. **Interfaces:** `TrustObserved`, `TrustPropagated`. **Scenarios:** SCN-02.

### DLA-TRU-019: Community trust is distinct from trust in members

**Statement.** The trust-service MAY hold trust in a Community as a collective source in domains where its consensus has been checked against independent evidence, distinct from trust in its members.

**Rationale.** A community can be more or less reliable than its average member (Ontology chapter 4, section 4.5.3).

**Priority:** Could. **Phase:** P6. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 4.5.3. **Interfaces:** `TrustObserved`. **Scenarios:** SCN-03.

### DLA-TRU-020: Modelled trust between others is personal and not used for weighing

**Statement.** Trust relations whose trustor is not the DLA (modelled trust between other parties) SHOULD be recorded with `personal` disclosure, used only for community modelling and for suggesting whom a learner might ask, and SHALL NOT be used in the DLA's own evidence weighting.

**Rationale.** How far Ama trusts Ben is useful to know but is Ama's judgement, not evidence the DLA has (Ontology chapter 4, section 4.5.4).

**Priority:** Should. **Phase:** P6. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 4.5.4, 1.8. **Interfaces:** `TrustRevised`. **Scenarios:** SCN-03.

### DLA-TRU-021: Trust is reviewed on schedule and on triggers

**Statement.** The trust-service SHALL review relations used in a decision in the last 30 days at least weekly and others at least monthly, applying decay and refreshing propagations whose inputs changed, and SHALL also review on `EvidenceRejected` with an integrity cause, `ContradictionResolved` with `one_rejected`, `AttestationRevoked`, and any `TrustRevised` that moves a relation used in propagation by more than 0.1 in projected probability. Relations whose uncertainty has grown large on keys that matter to active decisions SHALL be reported for the discovery-service to consider as gaps.

**Rationale.** Trust must stay current where it is used, without reviewing everything all the time (Ontology chapter 4, section 4.7).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P3-AC2.
**Sources:** Ontology 4.7; ADD 7.4.4, 8.1.1. **Interfaces:** `TrustReviewed`, `TrustRevised`. **Scenarios:** SCN-05.

```gherkin
  @DLA-TRU-021 @P2
  Scenario: A recently used relation is reviewed weekly
    Given the DLA used its trust in "Sam" in "java" for a decision on day "10"
    When "8" days of simulated time pass with no new evidence about "Sam"
    Then the agenda has dispatched a "trust-review" covering that relation
    And the log contains a "TrustReviewed" for it
```

### DLA-TRU-022: A discredited source's influence is withdrawn, and only its influence

**Statement.** When a relation's projected probability drops by more than the alert threshold (default 0.15), `TrustRevised` SHALL carry the `significant_drop` flag; the model-service SHALL recompute the confidence of every active Claim with evidence from that source in that domain, and SHALL NOT change the confidence of any Claim without such evidence. The reflection-service SHALL re-evaluate Beliefs depending on the recomputed Claims.

**Rationale.** One refutation must propagate, with explanation, to everything the source influenced, and no further (ADD chapter 6, section 6.11.3; Volume 8, SCN-06).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P2-AC5.
**Sources:** Ontology 4.7; ADD 6.11.3, 7.3.1, 7.4.1, 7.8. **Interfaces:** `TrustRevised`, `ConfidenceUpdated`, `BeliefRevised`. **Scenarios:** SCN-06.

```gherkin
  @DLA-TRU-022 @P2
  Scenario: Discrediting the blog changes only Claims that cite it
    Given the DLA "dla.pat-01" has replayed the fixture log "spaced-practice"
    And "12" other Claims in "learning-science" have no evidence from blog "R2"
    When "R2"'s ability trust in "learning-science" drops from "(0.30, 0.20, 0.50)" to "(0.05, 0.60, 0.35)"
    Then the "TrustRevised" carries the "significant_drop" flag
    And a "ConfidenceUpdated" is emitted for the spaced-practice Claim
    And no "ConfidenceUpdated" is emitted for any of the "12" other Claims
```

### DLA-TRU-023: Trust and confidence are separate values

**Statement.** The DLA SHALL store, compute, explain and review trust in sources and confidence in Claims as separate values; no Claim's confidence SHALL be copied from its claimant's trust, and no trust relation SHALL be updated from a Claim's confidence except through a `TrustObserved` event caused by an epistemic outcome.

**Rationale.** A well-supported Claim can come from an untrusted source, and a trusted colleague can make a poorly supported remark (Ontology chapter 3, section 3.5.3).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 3.5.3; ADD 3 (AP3); ADR-003. **Interfaces:** `ConfidenceUpdated`, `TrustRevised`. **Scenarios:** SCN-02.

```gherkin
  @DLA-TRU-023 @P2
  Scenario: Raising a claimant's trust does not set the Claim's confidence to it
    Given the DLA's trust in "Rowan" in "trust-systems" facet "ability" is "(0.80, 0.05, 0.15)"
    And Rowan asserts a Claim with their own confidence "(0.70, 0.10, 0.20)"
    When the model-service computes the evidence item's contribution
    Then the discounted opinion is "(0.56, 0.08, 0.36)"
    And the Claim's confidence is computed from all its evidence, not copied from either opinion
```

### DLA-TRU-024: Negative trust is kept

**Statement.** The trust-service SHOULD archive a relation (`TrustReviewed` with `archived: true`) only when its trustee no longer exists for the DLA or the relation has very little evidence and has gone unused beyond its retention period, and SHALL NOT archive or retire a relation because its opinion is negative.

**Rationale.** A strongly negative relation is valuable knowledge (Ontology chapter 7, section 7.5).

**Priority:** Should. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 7.5, 7.10. **Interfaces:** `TrustReviewed`. **Scenarios:** SCN-06.

### DLA-TRU-025: High trust in one domain does not leak into unrelated domains

**Statement.** A source's trust in one domain SHALL affect the confidence of its Claims in another domain only through the domain-transfer rules of DLA-TRU-009 and, for testimony, through the integrity discount; it SHALL NOT raise confidence in an unrelated domain.

**Rationale.** Context-dependence is the property that makes trust useful; this is the P2 exit criterion "domain specificity" (ADD chapter 13, section 13.4).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P2-AC2.
**Sources:** Ontology 4.1, 4.4.2; ADD 13.4; AP3; ADR-003. **Interfaces:** `ConfidenceUpdated`. **Scenarios:** SCN-02.

```gherkin
  @DLA-TRU-025 @P2 @negative
  Scenario: Sam's Java standing does not support Sam's claims about employment law
    Given the DLA trusts "Sam" in "java" facet "ability" at "(0.80, 0.05, 0.15)" and in "general" facet "integrity" at "(0.85, 0.02, 0.13)"
    When "Sam" asserts a Claim in domain "employment-law", which is unrelated to "java"
    Then the evidence item's contribution after the source discount has b "0" and d "0"
    And the Claim's confidence has b no greater than it had before Sam's evidence was attached
```

### DLA-TRU-026: Integrity is held per domain and combined into effective integrity

**Statement.** The trust-service SHALL record each integrity observation once: in the domain where the conduct occurred, or in `general` when the conduct is not tied to a subject. The effective integrity of a source X in domain D SHALL be computed from evidence weights. D's own evidence and the `general` record count in full; each other domain's evidence is weighted by 1/2 if it lies within two concept-graph steps of D and by 1/4 otherwise. The resulting opinion (`W = 2`) is fused cumulatively with integrity propagated through recommender relations or attested by peers. With no integrity evidence at all, the effective integrity SHALL be `(0, 0, 1)` for gating and the presumption of good faith `(1/2, 0, 1/2)` for weighing testimony. Endorsing a Claim, or recommending a source, that is later shown fabricated SHALL be negative integrity evidence for the endorser in the Claim's domain, with weight 1/2. No rule SHALL derive integrity evidence about X from the conduct of parties X is merely connected to.

**Rationale.** A person can be scrupulous in one setting and careless in another, and inferring honesty from association is unfair and spreads one person's misconduct through a network (Ontology chapter 4, sections 4.4.1, 4.4.3 and 4.6.1; ADR-021).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 4.4.1, 4.4.3, 4.5.1, 4.6.1, 4.9; ADD 7.4.2, 7.4.5; ADR-021, ADR-003. **Interfaces:** `TrustObserved`, `TrustRevised`; SVC-TRU-01. **Scenarios:** —.

```gherkin
  @DLA-TRU-026 @P2
  Scenario: A lapse in one domain weighs mainly on that domain
    Given the DLA has six positive integrity observations of "Ben" in domain "general"
    And one negative integrity observation of "Ben" in domain "java"
    When the effective integrity of "Ben" is computed in "java" and in "learning-science"
    Then it is "(3/5, 1/5, 1/5)" in "java"
    And it is "(12/17, 1/17, 4/17)" in "learning-science"

  @DLA-TRU-026 @P2
  Scenario: Vouching for a fabrication is integrity evidence against the voucher
    Given "Chen" asserted without attribution a Claim in domain "java" that "forum-user-17" had made
    When the Claim is rejected with reason "fabrication"
    Then the log contains a negative "TrustObserved" for "Chen" with facet "integrity", domain "java" and weight "1/2"

  @DLA-TRU-026 @P2 @negative
  Scenario: Association alone is not integrity evidence
    Given "Dara" is in a Community with "forum-user-17"
    And "forum-user-17" has negative integrity evidence in domain "java"
    When the effective integrity of "Dara" in "java" is computed
    Then it is "(0, 0, 1)" for gating and the explanation record cites no evidence about "forum-user-17"

  @DLA-TRU-026 @P2
  Scenario: A source with no integrity record is presumed in good faith only for weighing testimony
    Given the DLA has no integrity evidence about "forum-user-77" and trusts its ability in "java" at "(0.60, 0.10, 0.30)"
    When its testimony is weighed and its gating weight is computed in "java"
    Then its source trust for weighing is "(0.30, 0.05, 0.65)"
    And its gating weight is "0"
```
