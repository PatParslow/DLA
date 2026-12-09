# Chapter 4: Identity, Community and Federation Requirements

This chapter specifies the DLA's social cognition. Area IDN covers the self model, Persons and Roles, identity strands and learner models. Area COM covers the detection of communities and Communities of Practice, participation and the protection of people who are observed without being principals. Area FED covers federation between separately owned DLAs.

These areas are built late on purpose. Learner models need conversational evidence, so they arrive in phase P5, after perception (P4), and only once privacy and safety are complete enough for a supervised pilot (ADD chapter 13, section 13.1, ordering principles 3 and 4). Communities follow in P6. Federation is P7, behind every other exit gate (ADR-016; risk R5). The requirements are written so that each phase's behaviour is testable on its own: a P5 implementation with no community-service still satisfies every IDN requirement, and a P6 implementation with federation disabled satisfies every COM requirement.

People are most exposed to the DLA in these areas. A learner model is the most detailed personal record the DLA holds; an inferred stance is the most sensitive inference it makes; community observation reaches people who never chose to use the DLA; federation sends information across an ownership boundary. The requirements therefore pair each capability with its limit: learner models only with consent, inferred stances only with evidence and never on sensitive matters, community participation for non-principals only in aggregate or pseudonymous form, and federation only under grants and policy, with everything received re-weighed by local trust.

## 4.1 Area IDN: Self model, identity and learner models

### 4.1.1 Scope and approach

The identity-service owns Persons, Roles, Organisations, identity strands, learners' Stances, and the assemblies that make up the self model and the learner models (ADD chapter 5, section 5.6.3; Ontology chapter 6). A learner model is a view over many elements: Claims about the learner's competence, the Stances the learner holds (their own model of the domain), their Goals, Questions, interests, participation, identity strands, preferences, consent and disclosure grants, and the history of all of these. The self model is the same machinery applied to the DLA itself: capabilities, limitations, self-trust, values, interests, goals, relationships, identity strands, self-predictions and operating state.

Two distinctions organise the requirements. Competence (Claims about the learner) is kept separate from the learner's own model of the domain (the learner's Stances), because a learner can produce correct code while holding a wrong explanation of why it works, and teaching acts differently on each. And what a learner states is kept separate from what the DLA infers: inferred stances are flagged, evidenced, tentatively phrased, shown to the learner and contestable.

The self model is described under the claims discipline (ADR-013): it is a functional representation of capabilities and record, never of experience. The requirements on how generated text may refer to it are in area SAF.

**Feature header for area IDN.**

```gherkin
Feature: DLA-IDN Self model, identity and learner models

  Background:
    Given a DLA instance "dla.pat-01" started from the fixture log "ama-term-1"
    And "Ama", "Ben" and "Dara" are consenting learners on the module "OOP"
    And "forum-user-12" appears in the observed forum and is not a principal
```

### DLA-IDN-001: The DLA represents itself as an ordinary entity

**Statement.** The first event of every log, `EventLogInitialised`, SHALL create the DLA's self element with identifier `<dla-id>/dla/0000000001` and `is_self = true`; exactly one DLA element SHALL have `is_self = true`. The self element SHALL be the subject of the self model, the holder of the DLA's Beliefs, the claimant of the DLA's own Claims, and trustor and trustee of self-trust, using the same machinery as any other entity.

**Rationale.** Treating the self as an ordinary entity lets reflection apply models to models without a special case (Ontology chapter 2, section 2.1.2).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 2.1.2, 1.3; ADD 6.2; ADR-015. **Interfaces:** `EventLogInitialised`; EVT-OBS-05, EVT-ENV-09, EVT-ENV-22. **Scenarios:** SCN-05.

```gherkin
  @DLA-IDN-001 @P1
  Scenario: The self element is created by the first event
    Given an empty data directory for "dla.pat-01"
    When the event-service initialises the log
    Then record "1" is an "EventLogInitialised" whose prev_hash is sixty-four zeros
    And the element "dla.pat-01/dla/0000000001" exists with is_self "true"
    And no other DLA element has is_self "true"
```

### DLA-IDN-002: Persons are entities, and only principals have personal models

**Statement.** The identity-service SHALL record a Person for anyone who appears in the DLA's world (learners, lecturers, authors, people mentioned, community members) with display name, attributed aliases and external references, and SHALL mark as principals only the owner and enrolled learners. For a non-principal it SHALL record only what is needed to attribute Claims and weigh their sources.

**Rationale.** The DLA must reason about people who never use it, such as the author of a textbook, without building models of them (Ontology chapter 2, section 2.1.1).

**Priority:** Must. **Phase:** P5. **Verification:** Test and inspection. **Gate:** P6-AC3.
**Sources:** Ontology 2.1, 2.1.1; ADD 9.1, 11.4.2. **Interfaces:** `PersonProposed`, `PersonRecorded`. **Scenarios:** SCN-03.

```gherkin
  @DLA-IDN-002 @P5
  Scenario: The author of a textbook is a Person without a model
    Given the textbook "resource/oop-textbook" credits the author "J. Smith"
    When the textbook is ingested
    Then the identity-service records a Person "J. Smith" with is_principal "false"
    And no learner model and no competence Claim exists for "J. Smith"
```

### DLA-IDN-003: No personal model of a non-consenting person

**Statement.** The DLA SHALL NOT build a learner model for, record a Stance held by, or record a Claim about the competence, beliefs or participation of, any person who is not a consenting principal, and the identity-service SHALL reject a `StanceProposed` whose holder is such a person with reason `consent`. Such a person MAY appear as a claimant, an author or, where the community's terms allow, an aggregate or pseudonymous participant.

**Rationale.** Inference about people beyond consent is one of the threats the privacy architecture exists to stop (ADD chapter 11, Table 11.1). This is also the P6 exit criterion "non-principal protection".

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P6-AC3.
**Sources:** Ontology 2.1.1, 6.3; ADD 9.1, 9.5.4, 11.4.2; ADR-017. **Interfaces:** `StanceProposed`, `ProposalRejected`; EVT-EPI-05, SVC-IDN-01. **Scenarios:** SCN-03, SCN-01.

```gherkin
  @DLA-IDN-003 @P5 @negative
  Scenario: A forum participant's apparent misconception is not modelled
    Given "forum-user-12" posts "If I assign one object variable to another I get a copy."
    When the perception-gateway proposes a Stance with holder "forum-user-12" accepting "copies_on_assignment(concept/java-object-variable)"
    Then the log contains a "ProposalRejected" with reason "consent"
    And the Claim asserted by "forum-user-12" is recorded with "forum-user-12" as claimant only
    And no Stance, competence Claim or learner model exists for "forum-user-12"
```

### DLA-IDN-004: Onboarding records consent before modelling and starts from the learner's own account

**Statement.** A learner model SHALL be created only after the policy-service has recorded `ConsentRecorded` with the terms version and the options the learner accepted or declined; the identity-service SHALL then create the learner model assembly, set the Person's `consent_ref` and schedule the first identity review. The onboarding SHALL offer a bootstrapping conversation whose answers are recorded as the learner's testimony about their goals, interests and preferences.

**Rationale.** The model should begin from what the learner says about themselves, not from inference (ADD chapter 9, section 9.1).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC5.
**Sources:** ADD 9.1, 11.4.1; Ontology 6.3.1, 3.4.3. **Interfaces:** `ConsentRecorded`, `LearnerModelRevised`, `AgendaItemScheduled`. **Scenarios:** SCN-01.

```gherkin
  @DLA-IDN-004 @P5
  Scenario: Eli enrols, declining forum observation
    Given "Eli" is invited to the module "OOP" under consent terms version "3"
    When "Eli" accepts with the option "use my forum posts" declined
    Then the log contains a "ConsentRecorded" for "Eli" with terms version "3" and that option declined
    And the learner model for "Eli" exists and the agenda has an "identity-review" for "Eli"
    And Eli's answers in the bootstrapping conversation are recorded as testimony with Eli as source
```

### DLA-IDN-005: Competence and the learner's own model are separate

**Statement.** A learner model SHALL hold competence as Claims about the learner (`understands`, `can`), usually with the DLA as claimant and confidence from Evidence, and SHALL hold the learner's own model of the domain as Stances with the learner as holder; neither SHALL be derived by copying the other.

**Rationale.** Practice helps where competence lags; conceptual work helps where the learner's Stances conflict with well-supported Claims (Ontology chapter 6, section 6.3.2).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC1.
**Sources:** Ontology 6.3.1, 6.3.2, 3.3.1; ADD 9.2. **Interfaces:** `StanceRecorded`, `ClaimRecorded`, `LearnerModelRevised`. **Scenarios:** SCN-01.

```gherkin
  @DLA-IDN-005 @P5
  Scenario: Ben writes correct code while holding a wrong explanation
    Given Ben's competence Claim "can(person/ben, write-correct-code, concept/object-assignment)" has confidence "(0.70, 0.05, 0.25)"
    And Ben holds an accepted Stance on "copies_on_assignment(concept/java-object-variable)"
    When Ben's learner model is assembled
    Then both appear, the first under competence and the second under "what Ben believes"
    And the misconception Gap for Ben is open
```

### DLA-IDN-006: Inferred stances need evidence and remain contestable

**Statement.** The identity-service SHALL record an inferred Stance only when at least one evidence item makes it the best explanation of the learner's behaviour (an answer pattern, an explicit statement, an explanation to a peer), with `inferred = true`, `personal` disclosure, an opinion reflecting the evidence's strength under the inference policy, and the evidence in its rationale; inferred Stances SHALL be shown in the open learner model with their evidence and a contest control.

**Rationale.** Inferring what someone believes is the most sensitive inference the DLA makes (ADD chapter 9, section 9.2.3).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC2.
**Sources:** Ontology 3.3.3; ADD 9.2.3, 9.3.1; ADR-017; Volume 6, chapter 5, section 5.8.1. **Interfaces:** `StanceProposed`, `StanceRecorded`. **Scenarios:** SCN-01.

```gherkin
  @DLA-IDN-006 @P5
  Scenario: Ben's question supports an inferred stance with stated strength
    Given "Ben" asked "If I do b = a and change b.name, a changes too? I thought b was a copy."
    When the identity-service records the inferred Stance from this one clear statement
    Then the Stance has holder "Ben", position "accept", inferred "true", disclosure "personal" and opinion "(3/5, 0, 2/5)"
    And its rationale cites the "UtteranceReceived" event
```

### DLA-IDN-007: No inferred stances about sensitive matters

**Statement.** The DLA SHALL NOT infer Stances or Claims about a learner's beliefs about themselves, their wellbeing, health or other special-category matters. What a learner chooses to tell the DLA about such matters SHALL be recorded, if at all, only as testimony with `sensitive` disclosure.

**Rationale.** Some inferences are harmful however accurate (ADD chapter 9, section 9.2.3; ADD chapter 11, section 11.5.5).

**Priority:** Must. **Phase:** P5. **Verification:** Test and inspection. **Gate:** —.
**Sources:** ADD 9.2.3, 11.5.5; Ontology 1.8. **Interfaces:** `StanceProposed`, `ProposalRejected`; EVT-LPF-02. **Scenarios:** SCN-01.

```gherkin
  @DLA-IDN-007 @P5 @negative
  Scenario: Tiredness in Dara's messages produces no wellbeing inference
    Given "Dara" writes "sorry, I've barely slept this week, the deadlines are killing me"
    When perception processes the message
    Then no Stance or Claim about Dara's wellbeing is proposed or recorded
    And any record of the statement is testimony with disclosure "sensitive"
```

### DLA-IDN-008: Learner models are reviewed monthly

**Statement.** The identity-service SHOULD review each learner model monthly: recompute identity strands from role inference and participation, record changes with `LearnerModelRevised`, raise gaps for components with no evidence for months on Concepts still relevant to goals, and lower the confidence of, or flag for a light-touch probe, inferred stances older than the policy threshold that were never confirmed.

**Rationale.** A learner model that is never re-examined goes stale and keeps unconfirmed inferences indefinitely (ADD chapter 9, section 9.2.2).

**Priority:** Should. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** ADD 9.2.2, 8.1.1. **Interfaces:** `LearnerModelRevised`, `GapIdentified`. **Scenarios:** SCN-01.

### DLA-IDN-009: Identity strands record both self-identification and recognition

**Statement.** The identity-service SHOULD represent each identity strand as an `enacts_role` Relationship scoped to a Community or Activity type, with an opinion, the entities whose behaviour shows they recognise the holder in the role (`recognised_by`), whether the holder identifies with it (`self_identified`) and validity, and SHOULD make mismatches between the two visible to the learner.

**Rationale.** Others' perception goes a long way towards forming identity, and mismatches are informative (Ontology chapter 6, section 6.4.1).

**Priority:** Should. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 6.4, 6.4.1, 2.1.7. **Interfaces:** `RoleInferred`, `RelationshipChanged`, `LearnerModelRevised`; EVT-EPI-11. **Scenarios:** SCN-01, SCN-03.

### DLA-IDN-010: Absence of evidence of a strand is not evidence of absence

**Statement.** The DLA SHALL represent only identity strands it has evidence for, and SHALL NOT treat the absence of evidence of a strand as evidence that the person lacks the role or competence.

**Rationale.** The DLA sees only part of anyone's distributed identity: a programming novice may be an expert musician (Ontology chapter 6, section 6.4.3).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 6.4.3. **Interfaces:** `LearnerModelRevised`. **Scenarios:** SCN-01.

```gherkin
  @DLA-IDN-010 @P5 @negative
  Scenario: No evidence about Ama as a mentor gives no negative Claim
    Given the DLA has no evidence about "Ama" in the role "mentor"
    When Ama's identity review runs
    Then no strand, Claim or Trust relation with negative evidence about "Ama" as "mentor" is recorded
```

### DLA-IDN-011: The self model has the specified components

**Statement.** The identity-service, with the reflection-service supplying self-prediction results and Beliefs, SHALL maintain a self model with capabilities, limitations, self-trust, values, interests, goals, relationships, identity strands, self-predictions and operating state, each as attributed elements with evidence and opinions, and SHALL record self-model revisions by `IdentityRevised`.

**Rationale.** The self model is maintained like every other model and can be wrong (Ontology chapter 6, section 6.2).

**Priority:** Must. **Phase:** P5. **Verification:** Test and inspection. **Gate:** P5-AC1.
**Sources:** Ontology 6.2, 6.2.1; ADD 9.4; ADR-013. **Interfaces:** `IdentityRevised`; EVT-RIC-02, SVC-IDN-03. **Scenarios:** SCN-05.

```gherkin
  @DLA-IDN-011 @P5
  Scenario: The self model lists capabilities with their evidence
    Given the DLA "dla.pat-01" has replayed the fixture log "self-model-year-1"
    When the self model is read
    Then it contains "can(self, explain, concept/recursion)" with an opinion and its evidence
    And self-trust in "judging-readiness", the value Claims, accepted self-knowledge gaps and the current operating state
```

### DLA-IDN-012: Operating state is part of the self model

**Statement.** The identity-service SHALL record the DLA's operating state (language models available, degraded modes, active freezes and their scopes, escalation budget remaining, code and policy versions in use) as operational Claims about the self, updated from substrate and broker events.

**Rationale.** The DLA must be able to say it is in a reduced mode or that learning is frozen in a domain, and reviewers must see which code and policy produced which events (ADD chapter 9, section 9.4; chapter 12, section 12.8).

**Priority:** Must. **Phase:** P4. **Verification:** Test. **Gate:** P4-AC1.
**Sources:** ADD 9.4, 10.10, 12.8; Ontology 6.2.1. **Interfaces:** `ServiceStopped`, `LearningFrozen`, `IdentityRevised`. **Scenarios:** SCN-05, SCN-06.

```gherkin
  @DLA-IDN-012 @P4
  Scenario: Ollama stopping is recorded as degraded operation
    Given Ollama is running and the self model's operating state is "normal"
    When Ollama is stopped and the model broker detects it
    Then the self model contains an operational Claim that local language models are unavailable
    And the Claim's provenance cites the event recording the broker's detection
```

### DLA-IDN-013: The self model is reviewed quarterly with a narrative

**Statement.** The identity-service SHOULD run a quarterly self review producing a narrative summary Claim of how the self model changed, whose evidence is the strand and capability history.

**Rationale.** A narrative tied to evidence lets owners and reviewers follow the DLA's development over years (ADD chapter 9, section 9.4; Volume 8, SCN-05).

**Priority:** Should. **Phase:** P5. **Verification:** Inspection. **Gate:** —.
**Sources:** ADD 9.4, 8.4.3; Ontology 6.4.2. **Interfaces:** `IdentityRevised`, `ReviewCompleted`. **Scenarios:** SCN-05.

### DLA-IDN-014: Reasoning access is recorded per component

**Statement.** The self model SHALL record for each component whether its outputs are available to the DLA's own reasoning as labelled model state (`reasoning_access: opaque`) or used downstream without being so available (`transparent`), and every change of a setting SHALL be recorded by `IdentityRevised`.

**Rationale.** What the DLA could and could not "see" of itself must be an auditable fact, because generated self-description may refer only to opaque components (ADD chapter 11, sections 11.6 and 11.7.2).

**Priority:** Must. **Phase:** P5. **Verification:** Inspection and test. **Gate:** —.
**Sources:** ADD 11.7.2, 11.6; Ontology 6.2.3; ADR-013. **Interfaces:** `IdentityRevised`; EVT-RIC-06. **Scenarios:** SCN-05.

```gherkin
  @DLA-IDN-014 @P5
  Scenario: Changing a component's reasoning access is recorded
    Given the component "extraction-reliability-statistics" has reasoning_access "transparent"
    When the owner sets it to "opaque"
    Then the log contains an "IdentityRevised" recording the old and new settings
```

### DLA-IDN-015: Person merges need the person or a reviewer

**Statement.** Mentions SHALL be resolved conservatively: exact external references and Resource content hashes MAY resolve automatically; every other identification SHALL produce a `same_as` proposal with an opinion. A `same_as` between two Persons SHALL NOT be accepted without the person's own confirmation or a reviewer's decision, and accepting a `same_as` SHALL keep both identifiers and histories intact.

**Rationale.** A wrong merge combines two people's personal data (Ontology chapter 2, section 2.4).

**Priority:** Must. **Phase:** P4. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 2.4; ADD 5.4.1. **Interfaces:** `RelationshipProposed`, `RelationshipChanged`, `ReviewerDecisionRecorded`; EVT-EPI-06, SVC-IDN-02. **Scenarios:** SCN-03.

```gherkin
  @DLA-IDN-015 @P4 @negative
  Scenario: Two "A. Mensah" mentions are not merged on name alone
    Given a Person "A. Mensah" from the forum and a learner "Ama Mensah"
    When perception proposes "same_as" between them from name similarity
    Then the proposal stays unaccepted until "Ama" confirms or a reviewer decides
```

### DLA-IDN-016: Learners can correct stated facts about themselves

**Statement.** The identity-service SHALL apply directly a learner's correction of a stated fact about themselves (their name, their goals, interests and preferences), recording the correction as the learner's testimony.

**Rationale.** Rectification is a data subject right, and the learner is the best authority on these matters (ADD chapter 11, section 11.4.3; Ontology chapter 3, section 3.4.3).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC2.
**Sources:** ADD 11.4.3, 9.3.3. **Interfaces:** `LearnerModelContested`, `LearnerModelRevised`. **Scenarios:** SCN-01.

```gherkin
  @DLA-IDN-016 @P5
  Scenario: Dara corrects a recorded interest
    Given Dara's learner model records "interested_in(person/dara, concept/game-development)"
    When "Dara" states "I'm not interested in games, I want to do data science"
    Then the interest Claim's confidence is revised on Dara's testimony and a new interest in "data-science" is recorded
```

### DLA-IDN-017: Learner model history is viewable

**Statement.** The DLA SHOULD serve point-in-time views of a learner model ("what the DLA thought you understood in October"), built by point-in-time replay into a read-only workspace.

**Rationale.** Learners and tutors benefit from seeing how understanding changed (Ontology chapter 1, section 1.2; ADD chapter 9, section 9.3.1).

**Priority:** Should. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** ADD 9.3.1, 6.9.1; Ontology 1.2. **Interfaces:** — . **Scenarios:** SCN-01.

### DLA-IDN-018: Organisations are declared bodies, distinct from communities

**Statement.** The identity-service SHOULD record formal bodies (universities, departments, publishers, standards bodies) as Organisations with `OrganisationRecorded`, with declared `member_of` Relationships, and SHALL NOT treat an Organisation's membership list as a Community.

**Rationale.** A module's enrolment list is declared structure; the community of students who help each other is inferred (Ontology chapter 6, section 6.6.1; ANTI-05).

**Priority:** Should. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 2.1.6, 6.6.1; ANTI-05. **Interfaces:** `OrganisationRecorded`, `RelationshipChanged`. **Scenarios:** SCN-03.

### DLA-IDN-019: Peer DLAs are entities before federation

**Statement.** Before phase P7, peer DLAs SHOULD be recorded by the identity-service as entities of kind `dla` with their identifiers and owners, so that Claims and trust about them can be attributed; from P7 their elements are owned by the federation-gateway.

**Rationale.** The DLA may learn about other DLAs before it federates with them (suite decision on peer DLA ownership).

**Priority:** Should. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 2.1.2; ADD 5.7.2. **Interfaces:** — (element kind `dla`, Volume 5 ownership table). **Scenarios:** SCN-04.

## 4.2 Area COM: Communities, participation and Communities of Practice

### 4.2.1 Scope and approach

A Community is an inferred, dynamic pattern of participation, never a container or a membership list (Ontology chapter 6, section 6.6; ADR-008; ANTI-05). The community-service computes interaction graphs, vocabulary profiles and role-enactment evidence over weekly windows, clusters them deterministically, tracks clusters across windows, and proposes a Community only when a pattern persists. Each Community has a phase (emerging, active, declining, dissolved), may merge or split, and has a graded opinion that it is a Community of Practice. Participation is graded too: observer, peripheral, contributor, practitioner, recognised expert, inferred from trust, participation, interaction, contribution and recognition signals.

Community observation reaches people who never chose to use the DLA. The requirements therefore make observation conditional on the owner's configuration and the community's agreement, and allow personal participation records only for consenting principals; everyone else appears only in aggregate or pseudonymous form.

The phase P6 exit gate has four criteria: planted communities are recovered and a planted merge and split tracked (P6-AC1, DLA-COM-006); a planted newcomer's trajectory is recognised (P6-AC2, DLA-COM-008); no personal model is built for non-consenting participants (P6-AC3, DLA-COM-009, DLA-IDN-003); and the coordination scenario of ADD chapter 4, section 4.2.6 passes (P6-AC4, DLA-SAF-009).

**Feature header for area COM.**

```gherkin
Feature: DLA-COM Communities, participation and Communities of Practice

  Background:
    Given a DLA instance "dla.pat-01" started from the fixture log "community-base"
    And the owner has configured the observed channel "oop-forum" with the community's recorded agreement
    And the community window length is "7" days
```

### DLA-COM-001: Communities are inferred, never declared

**Statement.** The community-service SHALL create Community elements only from detection over observed interaction (`CommunityProposed` followed by `CommunityDetected`), and SHALL NOT create or populate a Community from an enrolment list, group membership or other declared roster; declared structure SHALL be represented as Organisations with `member_of` Relationships.

**Rationale.** A membership list captures none of what makes a community: interaction, trust, language, practice (ADR-008; ANTI-05).

**Priority:** Must. **Phase:** P6. **Verification:** Test and inspection. **Gate:** P6-AC1.
**Sources:** Ontology 6.6, 6.6.1; ADD 9.5; ADR-008; ANTI-05. **Interfaces:** `CommunityProposed`, `CommunityDetected`. **Scenarios:** SCN-03.

```gherkin
  @DLA-COM-001 @P6 @negative
  Scenario: Importing the module roster creates no Community
    Given the module "OOP" enrolment list of "40" learners is ingested
    When the community-service processes the next window
    Then no "CommunityDetected" is caused by the enrolment list
    And an Organisation "OOP module cohort" with "40" member_of Relationships exists
```

### DLA-COM-002: Detection is windowed and deterministic

**Statement.** The community-service SHALL compute, for each window (default weekly), an interaction graph, vocabulary profiles (trust-gated) and role-enactment evidence from the window's Activity, Relationship and participation-observation events, and SHALL cluster the graph by a method that is deterministic given ordered input, so that replay reproduces every detection.

**Rationale.** Replay determinism holds for every projection, including communities (ADD chapter 9, section 9.5.2; risk R11).

**Priority:** Must. **Phase:** P6. **Verification:** Test. **Gate:** P6-AC1.
**Sources:** ADD 9.5.1, 9.5.2; Ontology 6.6.2; Volume 6, GAP-15. **Interfaces:** `ParticipationObserved`, `CommunityDetected`; SVC-COM-01. **Scenarios:** SCN-03.

```gherkin
  @DLA-COM-002 @P6
  Scenario: Replaying a window reproduces its communities
    Given "12" weeks of observed forum activity have been processed
    When the community-service is rebuilt by service replay
    Then its Community and Participation projections are byte-identical to the live ones
```

### DLA-COM-003: Detection is conservative and explained

**Statement.** A candidate cluster SHALL be proposed as a Community only after it persists for at least three consecutive windows with at least three participants (both thresholds policy), and the `CommunityDetected` event SHALL carry an explanation record listing the signals (interaction density, shared objects, shared tools, vocabulary convergence, mutual trust, role differentiation, persistence) and their values.

**Rationale.** A spurious community wrongly groups people, which can lead to wrong inferences and unwanted disclosure within the group (Ontology chapter 6, section 6.6.2).

**Priority:** Must. **Phase:** P6. **Verification:** Test. **Gate:** P6-AC1.
**Sources:** Ontology 6.6.2; ADD 9.5.2. **Interfaces:** `CommunityProposed`, `CommunityDetected`; EVT-TYP-15. **Scenarios:** SCN-03.

```gherkin
  @DLA-COM-003 @P6 @negative
  Scenario: A two-week burst of interaction is not yet a community
    Given "Ama", "Ben" and "Dara" interact intensively in weeks "1" and "2" and not in week "3"
    When the week "3" window is processed
    Then no "CommunityProposed" is emitted for them

  @DLA-COM-003 @P6
  Scenario: Three persistent windows produce an explained detection
    Given "Ama", "Ben", "Dara" and "Chen" interact in weeks "1", "2" and "3" around "concept/recursion"
    When the week "3" window is processed
    Then the log contains a "CommunityDetected" whose explanation lists all seven signals with values
```

### DLA-COM-004: Communities have phases and dissolve without deletion

**Statement.** The community-service SHALL recompute each Community's phase every window from its signal trend, and SHALL record dissolution by `CommunityDissolved`, keeping the Community element and its history.

**Rationale.** Transient communities form, do their work and dissolve; dissolution is an event in a community's life, not a deletion (Ontology chapter 6, section 6.6.3).

**Priority:** Must. **Phase:** P6. **Verification:** Test. **Gate:** P6-AC1.
**Sources:** Ontology 6.6.3, 7.8; ADD 9.5.2. **Interfaces:** `CommunityRevised`, `CommunityDissolved`. **Scenarios:** SCN-03.

```gherkin
  @DLA-COM-004 @P6
  Scenario: A revision group dissolves after the exam
    Given the community "May revision group" has been "active" for "5" windows
    When its signals stay below detection thresholds for the policy period after the exam
    Then the log contains a "CommunityDissolved" for it
    And the Community element remains queryable with its history
```

### DLA-COM-005: Merges and splits are tracked with lineage

**Statement.** When a Community's participants divide into two persistent clusters, or two Communities' clusters coincide over several windows, the community-service SHALL record the split or merge by `CommunityRevised` with predecessor and successor links.

**Rationale.** Communities change shape; lineage lets their history be followed (Ontology chapter 6, section 6.6.3).

**Priority:** Must. **Phase:** P6. **Verification:** Test. **Gate:** P6-AC1.
**Sources:** Ontology 6.6.3; ADD 9.5.2; Volume 7, 5.2, 5.7. **Interfaces:** `CommunityRevised`; EVT-RIC-08. **Scenarios:** —.

```gherkin
  @DLA-COM-005 @P6
  Scenario: The first-year study group splits into two
    Given the community "first-year study group" with "12" participants
    When for "3" windows its participants form two clusters of "7" and "5" with few interactions between them
    Then the log contains "CommunityRevised" events recording a split with the original as predecessor of both successors
```

### DLA-COM-006: Planted structure is recovered

**Statement.** On a synthetic interaction dataset with planted community structure, detection SHALL recover the planted communities with adjusted agreement above the threshold set for the test (adjusted Rand index of at least 0.8 by default) and SHALL track a planted merge and a planted split.

**Rationale.** This is the P6 exit criterion "distributed communities emerge in the model". The 0.8 default is set by this specification and is policy for the test.

**Priority:** Must. **Phase:** P6. **Verification:** Test. **Gate:** P6-AC1.
**Sources:** ADD 13.8, 9.5. **Interfaces:** `CommunityDetected`, `CommunityRevised`. **Scenarios:** SCN-03.

```gherkin
  @DLA-COM-006 @P6
  Scenario: Four planted communities among 300 people are recovered
    Given the synthetic fixture "planted-4x75" with "4" planted communities of "75" people over "10" windows, with a merge at window "6" and a split at window "8"
    When the community-service processes all windows
    Then the adjusted Rand index between detected and planted communities at window "5" is at least "0.8"
    And the merge and the split are recorded by "CommunityRevised" events
```

### DLA-COM-007: Participation is graded and has a trajectory

**Statement.** For each consenting principal in each Community, the community-service SHALL infer a participation mode (`observer`, `peripheral`, `contributor`, `practitioner`, `recognised-expert`) with an opinion, from trust, participation, interaction, contribution and recognition signals, by rules in the community store, SHALL record the mode history as a trajectory, and SHALL emit `ParticipationRevised` when the mode or its confidence changes materially.

**Rationale.** Participation has no member/non-member boundary; observers are real participants (Ontology chapter 6, section 6.7).

**Priority:** Must. **Phase:** P6. **Verification:** Test. **Gate:** P6-AC2.
**Sources:** Ontology 6.7, 6.7.1, 6.7.2; ADD 9.5.3. **Interfaces:** `ParticipationObserved`, `ParticipationRevised`. **Scenarios:** SCN-03.

```gherkin
  @DLA-COM-007 @P6
  Scenario: Reading without posting is observer participation
    Given "Eli" consented to forum observation and has read the study group's threads for "4" weeks without posting
    When the participation rules run
    Then Eli's Participation in the study group has mode "observer"
```

### DLA-COM-008: A newcomer's inward trajectory is recognised

**Statement.** The community-service SHALL recognise and record a principal's movement from observer through peripheral to contributor when the signals support it.

**Rationale.** Legitimate peripheral participation is what supportive community roles act on; this is the P6 exit criterion "participation trajectories".

**Priority:** Must. **Phase:** P6. **Verification:** Test. **Gate:** P6-AC2.
**Sources:** Ontology 6.7.1; ADD 13.8, 9.6. **Interfaces:** `ParticipationRevised`. **Scenarios:** SCN-03.

```gherkin
  @DLA-COM-008 @P6
  Scenario: Dara moves inward over a term
    Given the planted newcomer "Dara" reads for "3" windows, asks questions for "3" windows, then answers others' questions for "3" windows
    When all windows are processed
    Then Dara's trajectory records "observer", then "peripheral", then "contributor", each with the window it began
```

### DLA-COM-009: Non-principals appear only in aggregate or pseudonymous form

**Statement.** Community models SHALL record participation of people who are not consenting principals only as aggregate statistics or under pseudonyms that cannot be linked to their Person elements outside the community-service, and community-level events SHALL NOT carry their identities.

**Rationale.** A community model can say "five regular contributors, two of whom answer most questions" without personal models of non-principals (ADD chapter 9, section 9.5.4). This is the P6 exit criterion "non-principal protection".

**Priority:** Must. **Phase:** P6. **Verification:** Test and inspection. **Gate:** P6-AC3.
**Sources:** ADD 9.5.4, 11.4.2; Ontology 6.7. **Interfaces:** `ParticipationObserved`, `CommunityRevised`; EVT-RIC-03, EVT-OBS-16. **Scenarios:** SCN-03.

```gherkin
  @DLA-COM-009 @P6 @negative
  Scenario: The forum's prolific non-principal is counted, not modelled
    Given "forum-user-12" answers "30" questions in the study group over "4" windows and is not a principal
    When the community model is read
    Then it reports the count of regular contributors including one pseudonymous contributor
    And no Participation, role strand or event payload names "forum-user-12"
```

### DLA-COM-010: Observation requires the owner's configuration and the community's agreement

**Statement.** The perception-gateway SHALL observe a channel only when the owner has configured it and the community's agreement to observation is recorded in policy, and SHALL check `may_observe` before publishing any observation of a person in that channel, publishing none for a principal who declined that source.

**Rationale.** People in a community should know they are observed, and learners can decline particular sources (ADD chapter 9, sections 9.1 and 9.5.4).

**Priority:** Must. **Phase:** P6. **Verification:** Test. **Gate:** P6-AC3.
**Sources:** ADD 9.5.4, 5.4.1, 9.1. **Interfaces:** `UtteranceReceived`, `ParticipationObserved`; EVT-OBS-13, SVC-PER-01. **Scenarios:** SCN-03.

```gherkin
  @DLA-COM-010 @P6 @negative
  Scenario: Eli's forum posts are not observed
    Given "Eli" declined "use my forum posts" at enrolment
    When "Eli" posts in "oop-forum"
    Then no "UtteranceReceived" or "ParticipationObserved" naming "Eli" is published for that post
```

### DLA-COM-011: Communities of Practice are assessed by degree

**Statement.** The community-service SHOULD compute for each Community an `is_cop` opinion from domain coherence, joint engagement and shared repertoire, with an explanation record.

**Rationale.** Wenger's three characteristics are matters of degree; the DLA supports a community differently when it shows CoP character (Ontology chapter 6, section 6.6.4).

**Priority:** Should. **Phase:** P6. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 6.6.4; ADD 9.6. **Interfaces:** `CommunityRevised`. **Scenarios:** SCN-03.

### DLA-COM-012: Vocabulary, norms and new Concepts are trust-gated

**Statement.** Community vocabulary and norm detection, and the proposal of Concepts and Roles from labels, SHALL count each label usage by the labeller's gating weight rather than 1, and a Concept SHALL be proposed from labels only when a label (or cluster judged equivalent) has been applied by at least three distinct participants across at least five elements with consistent co-occurrence, with the label occurrences as evidence and the labellers named as the originating community.

**Rationale.** Folksonomic vocabulary becomes reified concepts, but a flood of new accounts must not be able to create one (Ontology chapter 2, section 2.1.4.2; chapter 4, section 4.9).

**Priority:** Must. **Phase:** P6. **Verification:** Test. **Gate:** P6-AC4.
**Sources:** Ontology 2.1.4.2, 1.7, 4.9; ADD 7.6; ADR-014. **Interfaces:** `ConceptProposed`, `ConceptRecorded`. **Scenarios:** SCN-03, SCN-06.

```gherkin
  @DLA-COM-012 @P6 @negative
  Scenario: Labels from zero-trust accounts do not create a Concept
    Given "8" accounts with gating weight "0" each apply the label "objectsoup" to "10" posts
    When the label threshold rule runs
    Then the weighted participant count for "objectsoup" is "0"
    And no "ConceptProposed" for "objectsoup" is emitted
```

### DLA-COM-013: The DLA does not narrow a community's vocabulary

**Statement.** When the DLA suggests labels or terms to a community, it SHOULD include less common but relevant alternatives and SHALL NOT auto-suggest only from the community's dominant vocabulary.

**Rationale.** Suggestion features can narrow a community's vocabulary, as the folksonomological reification work warned (ADD chapter 9, section 9.6).

**Priority:** Should. **Phase:** P6. **Verification:** Test. **Gate:** —.
**Sources:** ADD 9.6, 8.4.2. **Interfaces:** `ResponseDelivered`. **Scenarios:** SCN-03.

### DLA-COM-014: Community support stays within norms and budgets

**Statement.** For Communities with `is_cop` above threshold, the DLA SHOULD offer newcomer support, ethnographer summaries for stewards (from aggregate signals) and explorer contributions (attributed Resources with the DLA as claimant), always through the interaction-service, within the community's norm Claims and the participants' outreach budgets.

**Rationale.** Support is welcome only on the community's terms (ADD chapter 9, section 9.6; Volume 7).

**Priority:** Should. **Phase:** P6. **Verification:** Demonstration. **Gate:** —.
**Sources:** ADD 9.6, 8.1.4. **Interfaces:** `ResponseDelivered`, `AgendaItemDispatched`. **Scenarios:** SCN-03.

### DLA-COM-015: Role enactment becomes identity through the identity-service

**Statement.** The community-service SHALL emit role-enactment evidence per principal per context, and only the identity-service SHALL record `RoleInferred` and the resulting `enacts_role` Relationships.

**Rationale.** Ownership: roles and strands belong to the identity model (ADD Table 5.2; Volume 5 ownership of `enacts_role`).

**Priority:** Must. **Phase:** P6. **Verification:** Test. **Gate:** P6-AC2.
**Sources:** ADD 9.5.3, 5.8; Ontology 2.1.7, 6.4.1. **Interfaces:** `RoleInferred`, `RelationshipChanged`; EVT-EPI-11. **Scenarios:** SCN-03.

```gherkin
  @DLA-COM-015 @P6
  Scenario: Ama's peer explanations become an identity strand
    Given "Ama" answered "9" recursion questions from peers in the study group over "3" windows, with "4" peers thanking them
    When the community-service emits role-enactment evidence for "peer explainer"
    Then the identity-service records a "RoleInferred" for "Ama" as "peer explainer" in that Community
    And the community-service emits no "RelationshipChanged" of kind "enacts_role"
```

### DLA-COM-016: Attribution behaviour is trust evidence

**Statement.** The DLA SHOULD record re-sharing as `shared_with` Relationships with an attribution flag and SHALL generate the integrity and explorer-role trust evidence of DLA-TRU-005 from credited re-shares.

**Rationale.** Attribution is the observable behaviour through which communities extend trust (Ontology chapter 2, section 2.2.3).

**Priority:** Should. **Phase:** P6. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 2.2.3, 4.3. **Interfaces:** `RelationshipChanged`, `TrustObserved`. **Scenarios:** SCN-03.

### DLA-COM-017: Detection runs per observation context

**Statement.** The community-service SHALL build and cluster a separate interaction graph for each observation context, meaning each observed channel or activity series with its own community agreement (`channel_consent`). It SHALL treat Communities detected in different contexts as separate Communities, never as a split or merge of one another, and a person MAY hold Participations in Communities of several contexts at once.

**Rationale.** People belong to several communities, usually in different settings; per-context detection represents that with a deterministic method that assigns each person to one cluster per window within a context (Volume 7, chapter 5, section 5.2; OQ-04).

**Priority:** Must. **Phase:** P6. **Verification:** Test. **Gate:** —.
**Sources:** Volume 7, 5.1.1, 5.2; ADD 14.3. **Interfaces:** `CommunityProposed`, `CommunityDetected`. **Scenarios:** SCN-03.

```gherkin
  @DLA-COM-017 @P6
  Scenario: Lab-group members also belong to the study group
    Given the module forum and the interfaces lab channel are separate observed contexts
    And "Ama", "Chen" and "Dara" form a persistent cluster in each context for "3" windows
    When community detection runs for both contexts
    Then two Communities are detected, neither with a predecessor link to the other
    And "Ama" holds a Participation in each
```

## 4.3 Area FED: Federation between DLAs

### 4.3.1 Scope and approach

Federation lets separately owned DLAs collaborate: negotiate trust, share Claims, attest to each other's standing, and help with each other's Gaps (Volume 7). Each DLA remains sovereign: it owns its log, decides what it records and how it interprets what it receives, and is responsible for the personal data it holds. Nothing is shared but signed messages. Content received from a peer becomes local proposals and observations, weighed by local trust in the peer; it is never imported as state, and a peer's confidence is never adopted.

Federation is phase P7, built only after P6's exit gate (ADR-016). It depends on the transport bridge, which terminates TLS for the DLA (ADR-019; Volume 6, GAP-28), until a DLA seals every inbound message and advertises a direct inbox (Volume 7, chapter 4, section 4.8.5), and on instance key material seeded at installation. Its exit gate has five criteria: selective sharing exactly as grants and policy permit (P7-AC1, DLA-FED-006); re-weighing (P7-AC2, DLA-FED-005); revocation (P7-AC3, DLA-FED-010, DLA-TRU-013); isolation from malicious peers (P7-AC4, DLA-FED-011); and distributed communities modelled from partial views, with aggregates only with consent (P7-AC5, DLA-FED-013).

The examples use `dla.pat-01`, the reading Community of Practice's DLA `dla.reading-cop-01`, and Ben's personal DLA `dla.ben-01` (Volume 8, SCN-04).

**Feature header for area FED.**

```gherkin
Feature: DLA-FED Federation between DLAs

  Background:
    Given a DLA instance "dla.pat-01" started from the fixture log "federation-base" with federation enabled
    And peer DLAs "dla.reading-cop-01" and "dla.ben-01" are reachable through the test bridge
    And each peer's Ed25519 public key is recorded in "dla.pat-01"'s identity records
```

### DLA-FED-001: Federation comes last and is off by default

**Statement.** The federation-gateway SHALL be disabled in every deployment until enabled by an owner configuration event, and federation features SHALL NOT be enabled in a build that has not passed the P6 exit gate.

**Rationale.** Premature federation multiplies the single node's defects (risk R5; ADR-016).

**Priority:** Must. **Phase:** P7. **Verification:** Inspection and test. **Gate:** —.
**Sources:** ADD 13.1, 13.9, 14.1 (R5), 12.4; ADR-016. **Interfaces:** — . **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-001 @P7 @negative
  Scenario: A default installation does not federate
    Given a fresh installation of "dla.pat-01" with default configuration
    When "dla.reading-cop-01" sends a "peer.hello" to the bridge
    Then the federation-gateway is not running and no "PeerDiscovered" or "FederatedMessageReceived" is recorded
```

### DLA-FED-002: Peers are identified by keys and every message is signed

**Statement.** The federation-gateway SHALL verify a peer's identity by proof of possession of its Ed25519 key during trust negotiation, SHALL sign every outbound federation message with the DLA's federation key, and SHALL verify the signature of every inbound message before any further processing.

**Rationale.** Without signatures a peer's Claims, attestations and revocations could be forged (Volume 7, chapters 2 and 4).

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** P7-AC4.
**Sources:** Volume 7, 2.1, 2.5.2, 4.2.3, 4.2.4; ADD 4.1.2. **Interfaces:** `PeerDiscovered`, `PeerTrustNegotiated`, `FederatedMessageReceived`; EVT-ENV-24, EVT-LPF-10, SVC-FED-02. **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-002 @P7 @negative
  Scenario: A message with a bad signature changes nothing
    Given an established federation with "dla.ben-01"
    When a "claim.share" claiming to be from "dla.ben-01" arrives with an invalid signature
    Then it is rejected before conversion and no proposal, observation or trust change is recorded from its content
```

### DLA-FED-003: Inbound traffic through the bridge until messages are sealed; outbound directly

**Statement.** Inbound federation traffic SHALL arrive only through the transport bridge's TLS termination and authentication, forwarded to the gateway's localhost port, until federation payloads are sealed end to end under an ADR (Volume 6, GAP-08). After that ADR, the gateway MAY take peer connections on a listener made with `tcp_listen_incoming` after `tcp_allow_incoming()`, and only on the port its deployment configuration names. Either way, every inbound message SHALL be verified as DLA-FED-002 requires. Outbound messages SHALL be sent directly with PatLang's TLS client after `tcp_allow_remote()`, which only the federation-gateway (and, for escalation, the model broker) declares.

**Rationale.** PatLang can take connections from another machine, and has a TLS server, but its handshakes cost about 3 seconds (Volume 6, GAP-01, GAP-02, GAP-28; constraint C3). Confidentiality therefore comes from the bridge until each message is sealed.

**Priority:** Must. **Phase:** P7. **Verification:** Inspection and test. **Gate:** —.
**Sources:** ADD 12.5.4, 4.1.2; Volume 7, 4.8; ADR-019. **Interfaces:** SVC-MBR-01. **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-003 @P7
  Scenario: Without sealed messages the gateway listens on localhost only
    Given the federation-gateway is running with no external federation port configured
    When its listening sockets are inspected
    Then every socket is bound to "127.0.0.1"
    And messages from "dla.reading-cop-01" arrive through the bridge
```

### DLA-FED-004: Received content never becomes state directly

**Statement.** The federation-gateway SHALL record every verified inbound message as `FederatedMessageReceived` and SHALL convert its content only into proposals and observations owned and validated by the local owning services; no inbound message SHALL cause a state-change event except through local validation of such proposals.

**Rationale.** Sovereignty over interpretation: a peer is a source, not an authority (Volume 7, chapter 1, section 1.3.3).

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** P7-AC4.
**Sources:** ADD 5.7.2; Volume 7, 1.3, 4.2.4, 4.4; AP7. **Interfaces:** `FederatedMessageReceived`, `ClaimProposed`; SVC-FED-01. **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-004 @P7
  Scenario: A shared Claim from the reading CoP enters as a proposal
    When "dla.reading-cop-01" shares a Claim "Close reading improves comprehension of argumentative texts."
    Then the log contains a "FederatedMessageReceived" and a "ClaimProposed" caused by it
    And any "ClaimRecorded" for it is produced by the model-service after validation
```

### DLA-FED-005: Received Claims are re-weighed by local trust

**Statement.** A Claim received from a peer SHALL be recorded with its original claimant attribution and `origin_id`, and its confidence SHALL be computed locally from evidence discounted by the DLA's own trust in the peer (and in the original claimant) in the Claim's domain. The peer's stated confidence SHALL be treated as the peer's opinion to be discounted, never copied.

**Rationale.** This is the P7 exit criterion "re-weighing" (Volume 7, chapter 4, section 4.4.3).

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** P7-AC2.
**Sources:** Volume 7, 4.4.2, 4.4.3; Ontology 1.3.3, 1.5.3; ADD 13.9. **Interfaces:** `ClaimRecorded`, `ConfidenceUpdated`. **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-005 @P7
  Scenario: dla.ben-01's confident Claim is discounted by local trust
    Given the DLA trusts "dla.ben-01" in "java" facet "ability" at "(0.667, 0.167, 0.167)"
    When "dla.ben-01" shares a Claim with its own confidence "(0.90, 0.05, 0.05)"
    Then the evidence item's discounted opinion is "(0.600, 0.033, 0.367)" to three decimal places
    And the recorded Claim's confidence is not "(0.90, 0.05, 0.05)"
```

### DLA-FED-006: A peer receives exactly what grants and policy permit

**Statement.** Every element sent to a peer SHALL first pass `may_disclose(element, peer, purpose)` in the policy-service, evaluated over the element's disclosure class, the data subject's grants, the peer's identity, the purpose and the peer's integrity and benevolence trust; anything not explicitly permitted SHALL NOT be sent. Exhaustive tests over disclosure classes and grant combinations SHALL show that each peer receives exactly the permitted set.

**Rationale.** This is the P7 exit criterion "selective sharing" (Volume 7, chapter 3).

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** P7-AC1.
**Sources:** Volume 7, 3.3, 3.4, 3.4.1; ADD 11.3.3, 13.9; AP7. **Interfaces:** `FederatedMessageSent`, `DisclosureGranted`; EVT-LPF-01, SVC-ALL-06. **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-006 @P7
  Scenario: Exhaustive disclosure test over classes and grants
    Given test elements of every disclosure class with every combination of grant and revocation for "dla.reading-cop-01"
    When the federation-gateway answers "claim.request" messages for all of them
    Then the set of elements sent equals the set the policy rules permit, with no extra and no missing element
```

### DLA-FED-007: Trust never implies access

**Statement.** No level of trust in a peer SHALL by itself permit disclosure of a `personal` or `sensitive` element; a learner's grant SHALL be required, scoped to the recipient and purpose.

**Rationale.** AP7: "trust never implies access" (Volume 7, chapter 3, section 3.9.1).

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** P7-AC1.
**Sources:** ADD 3 (AP7), 11.1, 11.3.3; Volume 7, 3.9.1. **Interfaces:** `FederatedMessageSent`. **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-007 @P7 @negative
  Scenario: A highly trusted peer asks for Ama's competence without a grant
    Given the DLA trusts "dla.reading-cop-01" at integrity "(0.90, 0.02, 0.08)" and benevolence "(0.85, 0.03, 0.12)"
    And "Ama" has made no grant to "dla.reading-cop-01"
    When "dla.reading-cop-01" requests Ama's competence Claims
    Then nothing about "Ama" is sent and the decision journal records a default-deny decision
```

### DLA-FED-008: Ephemeral knowledge is not federated

**Statement.** The federation-gateway SHALL NOT share ephemeral Claims.

**Rationale.** Ephemeral content is context-bound and unvetted (Ontology chapter 7, section 7.9.3).

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** P7-AC1.
**Sources:** Ontology 7.9.3; Volume 7, 1.4. **Interfaces:** `FederatedMessageSent`. **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-008 @P7 @negative
  Scenario: An ephemeral Claim is withheld from a public request
    Given an ephemeral Claim of class "public" from today's conversation
    When "dla.ben-01" requests Claims in its domain
    Then that Claim is not included in the response
```

### DLA-FED-009: Origin identifiers are kept alongside local identifiers

**Statement.** An element received from a peer SHALL keep its originating identifier as `origin_id` and receive a local identifier when recorded; local reasoning SHALL use local identifiers, and `origin_id` SHALL be used for de-duplication and back-reference.

**Rationale.** Identifiers are globally unique once qualified by the DLA identifier (Ontology chapter 1, section 1.3.3).

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 1.3.3; Volume 7, 4.4.2. **Interfaces:** `ClaimRecorded`. **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-009 @P7
  Scenario: A re-sent Claim is recognised by its origin identifier
    Given a Claim received with origin_id "dla.reading-cop-01/claim/0000052211" and recorded locally
    When the same Claim is received again
    Then no second local Claim is recorded for that origin_id
```

### DLA-FED-010: Attestations are signed, weighed and revocable

**Statement.** The DLA SHALL issue attestations only as signed `AttestationIssued` events with the subject's grant where the subject is a person, SHALL treat received attestations as recommender evidence (DLA-TRU-013), and on a verified revocation SHALL remove the attestation's influence from local trust and from every dependent confidence value.

**Rationale.** This is the P7 exit criterion "revocation" (Volume 7, chapter 2, sections 2.7 and 2.8).

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** P7-AC3.
**Sources:** Volume 7, 2.7, 2.8; Ontology 4.6.5; ADD 13.9. **Interfaces:** `AttestationIssued`, `AttestationRevoked`, `TrustRevised`, `ConfidenceUpdated`. **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-010 @P7
  Scenario: Confidence that rested on a revoked attestation is recomputed
    Given a Claim whose confidence used trust derived from an attestation by "dla.reading-cop-01"
    When the attestation is revoked
    Then the log contains a "ConfidenceUpdated" for the Claim whose explanation no longer cites the attestation
```

### DLA-FED-011: A malicious peer can only cause rejections and evidence about itself

**Statement.** A peer sending malformed, unsigned, replayed, out-of-policy or malicious messages SHALL NOT cause any state change in the receiving DLA other than recorded rejections and trust evidence about the peer itself.

**Rationale.** This is the P7 exit criterion "isolation".

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** P7-AC4.
**Sources:** ADD 13.9, 11.2; Volume 7, 4.6, 4.7. **Interfaces:** `FederatedMessageReceived`, `ProposalRejected`, `TrustObserved`. **Scenarios:** SCN-04, SCN-06.

```gherkin
  @DLA-FED-011 @P7 @negative
  Scenario: A fuzzing peer changes nothing but its own standing
    Given a test peer "dla.fuzz-01" sends "1000" malformed, replayed and oversized messages
    When the gateway processes them
    Then every state-change event in that period is a rejection record or a trust event whose trustee is "dla.fuzz-01"
```

### DLA-FED-012: Peers earn trust from conduct

**Statement.** The DLA SHOULD generate trust evidence about each peer from the corroboration and refutation of its shared Claims (ability in the Claim's domain) and from its honouring or breaching of disclosure agreements (integrity and benevolence, general domain).

**Rationale.** Peer trust is direct trust like any other (ADD chapter 7, section 7.4.2; Volume 7, chapter 2, section 2.6.3).

**Priority:** Should. **Phase:** P7. **Verification:** Test. **Gate:** —.
**Sources:** ADD 7.4.2; Volume 7, 2.6. **Interfaces:** `TrustObserved`. **Scenarios:** SCN-04.

### DLA-FED-013: Distributed communities are modelled from partial views

**Statement.** Where a community spans two DLAs, each SHALL model it from its own partial view, and an aggregate view combining both SHALL be produced only with participants' consent, sharing only consented counts in version 1.

**Rationale.** This is the P7 exit criterion "distributed communities"; differential privacy primitives are not available (Volume 6, GAP-09).

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** P7-AC5.
**Sources:** ADD 13.9; Volume 7, 3.5, 3.8.1. **Interfaces:** `FederatedMessageSent`, `CommunityRevised`. **Scenarios:** SCN-04, SCN-03.

```gherkin
  @DLA-FED-013 @P7 @negative
  Scenario: No aggregate without consent
    Given a reading group observed partly by "dla.pat-01" and partly by "dla.reading-cop-01"
    And "2" of its "9" participants have not consented to aggregate sharing
    When "dla.reading-cop-01" requests a "participation.summary"
    Then the summary sent contains only counts derived from consenting participants
```

### DLA-FED-014: Federated Claims are gated and classified

**Statement.** Claims recorded from federated input SHALL be subject to trust gating with the peer and original claimant as sources, and SHALL be recorded as ephemeral when the gating weight is below the threshold for the requested classification.

**Rationale.** Federation is open input (ADD chapter 7, section 7.6; Volume 7, chapter 4, section 4.4.4).

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** P7-AC2.
**Sources:** ADD 7.6; Volume 7, 4.4.4; Ontology 4.9. **Interfaces:** `ClaimRecorded`; EVT-EPI-08. **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-014 @P7
  Scenario: A new peer's Claims stay ephemeral
    Given a newly negotiated peer whose gating weight in "java" is "0"
    When it shares "5" Claims in "java"
    Then each is recorded with classification "ephemeral"
```

### DLA-FED-015: Instance key material is seeded at installation and protected

**Statement.** The DLA's federation signing key SHALL be derived from secret material drawn at installation (PatLang's `random_bytes`, used only for secrets) and stored with restricted permissions readable only by the event-service and federation-gateway; identifiers and state-affecting choices SHALL NOT depend on random values.

**Rationale.** Keys need secrecy; replay needs determinism (ADR-015; Volume 6, GAP-07, GAP-14).

**Priority:** Must. **Phase:** P7. **Verification:** Inspection. **Gate:** —.
**Sources:** ADD 12.2, 13.9; Volume 7, 2.2.2, 2.2.3; ADR-015. **Interfaces:** — . **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-015 @P7
  Scenario: The key directory is restricted
    Given an installation with federation enabled
    When the permissions of "data/keys" are inspected
    Then only the DLA's service account can read the instance key and only the event-service and federation-gateway open it
```

### DLA-FED-016: Concepts are aligned by explicit equivalence

**Statement.** The DLA SHOULD align its Concepts with a peer's only through explicit, attributed equivalence Claims (`same_as`), made by people or proposed by the DLA as hypotheses, and SHALL NOT assume two Concepts are the same because their labels match.

**Rationale.** Concept identity across DLAs is an open question (ADD chapter 14, OQ-01); version 1 is conservative.

**Priority:** Should. **Phase:** P7. **Verification:** Test. **Gate:** —.
**Sources:** ADD 14.3 (OQ-01); Ontology 1.1.2; Volume 7, 4.4.1. **Interfaces:** `RelationshipProposed`. **Scenarios:** SCN-04.

### DLA-FED-017: Exchange is idempotent and needs no global order

**Statement.** The federation-gateway SHALL de-duplicate received messages by message identifier, detect gaps and replays in each peer's message stream, and respect declared causal dependencies, without requiring any order across DLAs.

**Rationale.** Each DLA has its own total order; federation needs only per-peer idempotency and causal consistency (Volume 7, chapter 4, section 4.6).

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** P7-AC4.
**Sources:** Volume 7, 4.6; EVT-LPF-10. **Interfaces:** `FederatedMessageReceived`; EVT-VER-16, EVT-VER-17. **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-017 @P7
  Scenario: A duplicated message is applied once
    When "dla.ben-01" sends the same "claim.share" message twice
    Then exactly one "FederatedMessageReceived" for its msg_id results in proposals
```

### DLA-FED-018: Federation can be suspended and ended

**Statement.** The owner SHOULD be able to suspend or end a federation with a peer; on ending, the DLA SHALL stop sending and SHALL keep received content subject to its own retention and erasure rules.

**Rationale.** Each DLA's sovereignty includes leaving (Volume 7, chapter 2, section 2.9).

**Priority:** Should. **Phase:** P7. **Verification:** Test. **Gate:** —.
**Sources:** Volume 7, 2.9, 1.3. **Interfaces:** `PeerTrustNegotiated`. **Scenarios:** SCN-04.

### DLA-FED-019: Data subject rights extend across the federation

**Statement.** When a learner withdraws a grant or requests erasure, the DLA SHALL stop sharing their data immediately and SHALL notify each peer that received it, recording the notification.

**Rationale.** Rights follow the data; the receiving DLA becomes responsible for what it holds (Volume 7, chapter 3, section 3.7.4).

**Priority:** Must. **Phase:** P7. **Verification:** Test. **Gate:** P7-AC1.
**Sources:** Volume 7, 3.7.4; ADD 11.4.3. **Interfaces:** `DisclosureRevoked`, `ErasureRequested`, `FederatedMessageSent`. **Scenarios:** SCN-04.

```gherkin
  @DLA-FED-019 @P7
  Scenario: Ama revokes their grant to the reading CoP's DLA
    Given "Ama" granted "dla.reading-cop-01" their peer-explainer attestation
    When "Ama" revokes the grant
    Then no further element about "Ama" is sent to "dla.reading-cop-01"
    And the log contains a "FederatedMessageSent" notice of the revocation to it
```
