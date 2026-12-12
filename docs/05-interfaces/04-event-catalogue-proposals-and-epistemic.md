# Chapter 4: Event Catalogue: Proposals and Epistemic State

This chapter specifies the proposal events through which any component suggests a change to the knowledge model, the rejection event through which owners refuse them, and the state-change events of the epistemic layer: Claims, Evidence, confidence, classification, Concepts, Relationships, entity revisions, Stances, Beliefs and Contradictions. The entries follow the conventions of chapter 3, section 3.1. Clauses are numbered `EVT-EPI-nn`.

Proposals for kinds outside the epistemic layer are specified with their owners: `TrustAssignmentProposed`, `GoalProposed` and `QuestionProposed` in chapter 5; `IdentityRevisionProposed`, `PersonProposed` and `CommunityProposed` in chapter 6.

## 4.1 Rules common to proposals

A proposal records that some component suggests a change. It changes nothing (EVT-ENV-19). The owning service validates it in the order of ADD chapter 6, section 6.7.1 (schema, references, attribution, consent and disclosure, kind-specific rules, gating) and either publishes the state change that accepts it, with the proposal as `causation_id` (EVT-ENV-10), or publishes `ProposalRejected`.

**EVT-EPI-01.** Every proposal MUST receive exactly one fate in the log: an accepting state-change event whose `causation_id` is the proposal, a `ProposalRejected` naming it, or inclusion in a `HeldProposalsDiscarded` or in the `excluded` set of a `RollbackPerformed`. An owner MUST NOT leave a proposal it has received without a fate, except while it waits, in its pending set, for a PendingRef dependency or a reviewer decision to be recorded.

The rule makes rejection rates measurable and pending references resolvable. The model broker's contract reliability statistics divide accepted by decided proposals per contract; if proposals could disappear without a fate, the statistics would be biased towards whatever the owner preferred to ignore. Every dependent proposal can wait safely on its dependency, because the dependency's fate is certain to be recorded.

**EVT-EPI-02.** A service whose decision about one of its own elements rests on language-model output MUST first publish that output as a proposal, and then accept or reject its own proposal like any other. This applies to the model-service's classification and domain assignment by language model, the reflection-service's contradiction judgements on text-only Claims and the discovery-service's hypothesis generation.

EVT-EPI-02 is AP8 applied to owners. Without it, an owner that requested a model call could write the call's output straight into its state, and the log would show a state change caused by a `ModelCallCompleted`, which is exactly the shape ANTI-10 forbids. With it, every element touched by a language model has a proposal in its causal history whose `provenance.model_calls` names the call (EVT-ENV-19), and the carry-forward rule of EVT-TYP-09 puts the call into the element's provenance.

**EVT-EPI-03.** A proposal that would change an existing element MUST name it in a payload field and in `subjects`, and MAY carry `expected_revision`, the element's `revision` the proposer based its suggestion on. An owner receiving a proposal whose `expected_revision` is lower than the element's current revision MUST re-validate it against the current state and, if the suggestion no longer applies, reject it with reason `stale_revision`.

## 4.2 Proposals

### 4.2.1 `ClaimProposed`

| Attribute | Value |
|-----------|-------|
| Category | `proposal` |
| Producers | perception-gateway, interaction-service, discovery-service, reflection-service, identity-service, community-service, policy-service, federation-gateway, model-service (own model-assisted decisions, EVT-EPI-02) |
| Default subscribers | model-service, reflection-service |
| Disclosure default | `public` (at least the class of any person it is about) |
| Creates / changes | nothing; on acceptance the model-service creates a Claim |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `proposition` | Proposition | R | What is claimed. |
| `claimant` | ElementRef<person\|dla\|organisation\|community\|resource> | R | (subject) Who asserted it. Required (Ontology chapter 1, section 1.11, invariant 4). |
| `claim_subjects` | {ElementRef} | R | The entities and Concepts the Claim is about (the Claim's `subjects` field; renamed on the wire to avoid confusion with the envelope's). Persons in it are subjects of the envelope. |
| `modality` | Claim `modality` | R | Ontology chapter 3, section 3.2.2. Language-model hypotheses MUST be `hypothesis`. |
| `domain` | ElementRef<concept\|role> | O | Proposed domain; the model-service validates it or assigns one (Ontology chapter 3, section 3.2.3). |
| `classification` | Claim `classification` | O | Requested classification; the model-service decides, subject to gating. Default: decided by the owner. |
| `validity` | ValidityInterval | O | For time-bounded propositions. |
| `supersedes` | ElementRef<claim> | O | A Claim of the same claimant this one refines. |
| `expires_at` | integer | O | Requested expiry for an ephemeral Claim. |
| `initial_evidence` | EvidenceDraft | O | One Evidence item to attach on acceptance, typically the observation of the assertion itself. |
| `extraction_confidence` | `low` \| `medium` \| `high` | O | The extraction contract's own rating, informative only. |
| `labels` | [LabelAssignment] | O | Labels to apply on acceptance. |
| `purpose` | `knowledge` \| `policy-parameter` \| `self-model` \| `norm` | O | Default `knowledge`. `policy-parameter` is permitted only from the policy-service; `self-model` only from the identity-service and reflection-service. |

**EvidenceDraft** has the fields of `EvidenceProposed` (section 4.2.2) except `bears`, which is implied.

**EVT-EPI-04.** The model-service MUST accept a `ClaimProposed` with `purpose` `policy-parameter` from the policy-service without trust gating, recording it as foundational with the claimants named, because policy parameters are configuration under the owner's authority (ADD chapter 5, section 5.3.3); and MUST reject that purpose from any other producer with reason `not_authorised`.

**Preconditions.** The claimant exists (or is named by a PendingRef to a `PersonProposed` of the same producer). Every `model_calls` entry in provenance is listed (EVT-ENV-19).

**Effects.** None until a fate. The reflection-service adds the proposal to its coordination statistics by domain and content hash (ADD chapter 7, section 7.7).

**Causation.** The `ModelCallCompleted` of the extraction, or the observation it came from.

Example (committed as seq 20330): the perception-gateway extracts the assignment deadline from the module handbook ingested at seq 20322.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000020329",
  "disclosure": "community",
  "occurred_at": 1794012500000,
  "payload": {
    "claim_subjects": ["dla.pat-01/resource/0000020322"],
    "claimant": "dla.pat-01/resource/0000020322",
    "classification": "operational",
    "domain": "dla.pat-01/concept/0000000410",
    "extraction_confidence": "high",
    "initial_evidence": {
      "activity": "dla.pat-01/activity/0000020321",
      "content": {"excerpt": {"excerpt_hash": "2ef16575e5caeb1a81ca93759099fcce367709f99d29e28251305083bd31250c", "locator": {"page": 6, "section": "3.2"}, "resource": "dla.pat-01/resource/0000020322", "text": "Assignment 2 (class hierarchies) must be submitted by 16:00 on 14 March 2027."}, "ref_kind": "excerpt"},
      "direction": "supports",
      "evidence_kind": "document",
      "method": "dla.pat-01/method/0000000611",
      "raw_weight": "1/1",
      "source": "dla.pat-01/resource/0000020322"
    },
    "modality": "assertion",
    "proposition": {"lang": "en", "text": "The CS1OOP second assignment is due at 16:00 on 14 March 2027."},
    "validity": {"valid_from": 1788220800000, "valid_to": 1803081600000}
  },
  "producer": {"instance": "pg-1", "service": "perception-gateway"},
  "producer_event_key": "perception-gateway/pg-1.e1/000000011881",
  "provenance": {"model_calls": ["dla.pat-01/event/0000020329"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020322", "dla.pat-01/event/0000020329"], "sources": ["dla.pat-01/resource/0000020322"]},
  "subjects": ["dla.pat-01/resource/0000020322"],
  "type": "ClaimProposed",
  "type_version": "1.0"
}
```

`method/0000000611` is `desk-study`; `activity/0000020321` is the reading Activity the perception-gateway opened for the ingestion.

### 4.2.2 `EvidenceProposed`

| Attribute | Value |
|-----------|-------|
| Category | `proposal` |
| Producers | perception-gateway, interaction-service, discovery-service, reflection-service, identity-service, community-service, federation-gateway, model-service |
| Default subscribers | model-service, reflection-service |
| Disclosure default | `public` (`personal` when source or content concerns a person) |
| Creates / changes | nothing; on acceptance an Evidence element |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `bears` | ElementRef<claim> \| PendingRef | R | The Claim it bears on. |
| `direction` | `supports` \| `refutes` \| `qualifies` | R | Ontology chapter 3, section 3.4. |
| `evidence_kind` | Evidence `evidence_kind` | R | Ontology chapter 3, Table 3.1. |
| `source` | ElementRef<person\|dla\|organisation\|community\|resource\|method> | R | (subject) Who or what produced it. |
| `method` | ElementRef<method> | R | How it was obtained. |
| `activity` | ElementRef<activity> | R | Where it arose. |
| `content` | ContentRef | R | The evidence itself (chapter 2, section 2.8). |
| `raw_weight` | Rational | R | Weight before modifiers and discounting; defaults by kind are in Ontology Table 3.1. |
| `modifiers` | [Modifier] | O | `{"rule": string, "factor": Rational}`, the raw-weight modifiers the proposer believes apply (Ontology chapter 3, section 3.4.3); the model-service recomputes them. |
| `grounds` | [ElementRef<resource\|claim\|evidence>] \| `"unknown"` | O | What the item cites as its basis for this Claim (Ontology chapter 3, section 3.4); absent or `[]` for a primary item. |
| `primary` | boolean | O | The source reports its own data or observation. Absent means `false` for `document` and `testimony` kinds and `true` for `observation`, `measurement` and `experiment`. |
| `independence_group` | string | O | Proposed group; the model-service decides by the rules of Ontology chapter 1, section 1.5.5. |
| `supersedes` | ElementRef<evidence> | O | Evidence this corrects. |

**Preconditions.** For `content.ref_kind` `excerpt` with text, the hash matches (EVT-TYP-13). For self-reported evidence, `source` is the person.

**Effects.** None until a fate. Coordination statistics as for `ClaimProposed`.

**Causation.** The `InvestigationStepCompleted`, `InteractionOutcomeObserved`, `ModelCallCompleted` or `LearnerModelContested` it was built from.

Example (committed as seq 20538): the probe exercise on recursion of ADD chapter 7, section 7.3.5.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000020537",
  "correlation_id": "inv-0000020380",
  "disclosure": "personal",
  "occurred_at": 1794054600000,
  "payload": {
    "activity": "dla.pat-01/activity/0000020502",
    "bears": "dla.pat-01/claim/0000016022",
    "content": {"event": "dla.pat-01/event/0000020535", "path": "/result", "ref_kind": "event"},
    "direction": "supports",
    "evidence_kind": "observation",
    "method": "dla.pat-01/method/0000000623",
    "modifiers": [{"factor": "3/2", "rule": "supervised-individual-live-explanation"}],
    "raw_weight": "1/1",
    "source": "dla.pat-01/dla/0000000001"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006131",
  "provenance": {"methods": ["dla.pat-01/method/0000000623"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020535", "dla.pat-01/event/0000020537"], "sources": ["dla.pat-01/dla/0000000001"]},
  "subjects": ["dla.pat-01/claim/0000016022", "dla.pat-01/dla/0000000001", "dla.pat-01/person/0000000214"],
  "type": "EvidenceProposed",
  "type_version": "1.0"
}
```

`claim/0000016022` is "Ama understands recursion"; `method/0000000623` is `probe-learner`; event 20535 is Ama's observed answer. Ama is in `subjects` because the Claim is about Ama, which makes the event personal.

### 4.2.3 `StanceProposed`

| Attribute | Value |
|-----------|-------|
| Category | `proposal` |
| Producers | perception-gateway, interaction-service, discovery-service, reflection-service, community-service, federation-gateway |
| Default subscribers | reflection-service; routed by `holder`: identity-service for a person, reflection-service for the self element, community-service for a Community |
| Disclosure default | `personal` (`community` for a Community holder; `public` for the self) |
| Creates / changes | nothing; on acceptance a Stance |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `claim` | ElementRef<claim> \| PendingRef | R | The Claim. |
| `holder` | ElementRef<person\|dla\|community> | R | (subject) Whose position. |
| `position` | `accept` \| `reject` \| `suspend` | R | The position. |
| `opinion` | Opinion | R | The holder's degree of commitment as far as the DLA can tell. |
| `rationale` | {ElementRef} | R | What the position rests on. |
| `inferred` | boolean | R | `true` if the DLA inferred it. |
| `since` | integer | R | When the position was taken. |
| `stance` | ElementRef<stance> | O | An existing Stance of the same holder on the same Claim, when proposing a revision. |
| `withdraw` | boolean | O | Proposes withdrawal of `stance`. Default `false`. |

**EVT-EPI-05.** A `StanceProposed` whose holder is a person who is not a consenting principal MUST be rejected with reason `consent_absent`; an inferred Stance about a `sensitive` matter MUST NOT be proposed at all (ADD chapter 9, section 9.2.3).

**Preconditions.** The Claim exists or is named by PendingRef to the producer's own `ClaimProposed`.

**Effects.** None until a fate.

**Causation.** The `ModelCallCompleted` of the extraction, or the event the inference rests on.

Example (committed as seq 20706): from Ama's question at seq 20702, the extraction yields a new Claim with Ama as claimant ("An interface is an abstract class with no fields", proposed by the same producer at seq 20705 with key `perception-gateway/pg-1.e1/000000012415`) and Ama's acceptance of it. The Stance refers to the Claim by pending reference.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000020704",
  "correlation_id": "act-0000020700",
  "disclosure": "personal",
  "occurred_at": 1794087649210,
  "payload": {
    "claim": {"pending_key": "perception-gateway/pg-1.e1/000000012415"},
    "holder": "dla.pat-01/person/0000000214",
    "inferred": true,
    "opinion": {"a": "1/2", "b": "3/5", "d": "0/1", "u": "2/5"},
    "position": "accept",
    "rationale": ["dla.pat-01/event/0000020702"],
    "since": 1794087642140
  },
  "producer": {"instance": "pg-1", "service": "perception-gateway"},
  "producer_event_key": "perception-gateway/pg-1.e1/000000012416",
  "provenance": {"model_calls": ["dla.pat-01/event/0000020704"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020702", "dla.pat-01/event/0000020704"], "sources": ["dla.pat-01/person/0000000214"]},
  "subjects": ["dla.pat-01/person/0000000214"],
  "type": "StanceProposed",
  "type_version": "1.0"
}
```

The Claim cannot yet appear in `subjects`, because it has no identifier; the identity-service resolves the pending key to the `ClaimRecorded` at seq 20707 before recording the Stance (EVT-ENV-15).

### 4.2.4 `RelationshipProposed`

| Attribute | Value |
|-----------|-------|
| Category | `proposal` |
| Producers | perception-gateway, interaction-service, discovery-service, reflection-service, community-service, federation-gateway, model-service |
| Default subscribers | reflection-service; routed by `rel_kind`: identity-service for `enacts_role` and for `same_as` between Persons, model-service otherwise |
| Disclosure default | `public` (`personal` if either end is a person) |
| Creates / changes | nothing; on acceptance a Relationship or a change to one |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `rel_kind` | Relationship `rel_kind` | R | Ontology chapter 2, Table 2.1, except `participates_in` (Participation has its own events). |
| `from` | ElementRef | R | Source end (subject if a person). |
| `to` | ElementRef (foreign allowed for `same_as`) | R | Target end (subject if a person). |
| `scope` | ElementRef<community\|concept\|activity\|resource> | N | Context. |
| `asserted_by` | ElementRef<person\|dla\|organisation\|community\|resource> | R | (subject) Who asserts it. |
| `opinion` | Opinion | O | Proposed support; default derived by the owner from evidence. |
| `evidence` | {ElementRef<evidence>} | O | Existing Evidence. |
| `validity` | ValidityInterval | O | Temporal validity. |
| `attributes` | object | O | Kind-specific attributes: for `labelled` a LabelAssignment; for `shared_with` `{"credited": ElementRef}`; for `cites` `{"context": string}`. |
| `relationship` | ElementRef<relationship> | O | Existing Relationship to revise or close. |
| `close` | boolean | O | Propose closing `relationship` (setting `valid_to`). Default `false`. |

**EVT-EPI-06.** A `same_as` between two Persons MUST NOT be accepted without either the person's own confirmation (a testimony Evidence from that person) or a `ReviewerDecisionRecorded` of kind `person-merge` naming it (Ontology chapter 2, section 2.4). Until one exists the identity-service holds the proposal in its pending set.

**Preconditions.** Both ends exist; `rel_kind` admits their kinds.

**Effects.** None until a fate.

**Causation.** The observation or model call it came from.

Example (committed as seq 20712): Sam, in a conversation, states that recursion is a prerequisite of tree traversal.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000020711",
  "correlation_id": "act-0000020709",
  "disclosure": "public",
  "occurred_at": 1794089300000,
  "payload": {
    "asserted_by": "dla.pat-01/person/0000000203",
    "from": "dla.pat-01/concept/0000000880",
    "rel_kind": "prerequisite_of",
    "scope": null,
    "to": "dla.pat-01/concept/0000000884"
  },
  "producer": {"instance": "pg-1", "service": "perception-gateway"},
  "producer_event_key": "perception-gateway/pg-1.e1/000000012421",
  "provenance": {"model_calls": ["dla.pat-01/event/0000020711"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020710", "dla.pat-01/event/0000020711"], "sources": ["dla.pat-01/person/0000000203"]},
  "subjects": ["dla.pat-01/concept/0000000880", "dla.pat-01/concept/0000000884", "dla.pat-01/person/0000000203"],
  "type": "RelationshipProposed",
  "type_version": "1.0"
}
```

The envelope is `public` although Sam is named, because Sam's assertion about the concept graph is a professional statement Sam has agreed may be attributed publicly (a consent option recorded by the policy-service); without that option it would be `personal`.

### 4.2.5 `ConceptProposed`

| Attribute | Value |
|-----------|-------|
| Category | `proposal` |
| Producers | perception-gateway, discovery-service, community-service, federation-gateway, model-service |
| Default subscribers | model-service, reflection-service |
| Disclosure default | `public` |
| Creates / changes | nothing; on acceptance a Concept |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `preferred_label` | Label | R | Display label. |
| `concept_type` | `topic` \| `skill` \| `practice` \| `value` \| `misconception-pattern` | R | Ontology chapter 2, section 2.1.4. |
| `scope_note` | string | O | At most 1,024 characters. |
| `broader` | {ElementRef<concept>} | O | Proposed broader Concepts. |
| `label_basis` | LabelBasis | O | For Concepts from label usage: `{"occurrences": [LabelAssignment], "distinct_labellers": integer, "distinct_elements": integer, "gated_count": Rational}`. |
| `originating_community` | ElementRef<community> | O | The community the label emerged and converged within, when it is part of that community's repertoire (Volume 7, chapter 6). Absent for labels used across a channel by people of several groups. |
| `definition_claims` | {ElementRef<claim>} | O | Existing definition Claims. |

**Preconditions.** For label-based proposals, the thresholds of Ontology chapter 2, section 2.1.4.2 hold with each usage counted at its gating weight `g`.

**Effects.** None until a fate.

**Causation.** The community window or review that found the pattern.

Example (committed as seq 20741): the community-service proposes "sealed interfaces" from label usage across the module forum, by students and the lecturer. It is a course topic entering the DLA's concept graph, not any community's repertoire, so it names no `originating_community`.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000020739",
  "correlation_id": "agd-0000020731",
  "disclosure": "community",
  "occurred_at": 1794095100000,
  "payload": {
    "broader": ["dla.pat-01/concept/0000000917"],
    "concept_type": "topic",
    "label_basis": {"distinct_elements": 7, "distinct_labellers": 4, "gated_count": "61/20", "occurrences": [
      {"element": "dla.pat-01/resource/0000020590", "label": "sealed interfaces", "labeller": "dla.pat-01/person/0000000221"},
      {"element": "dla.pat-01/resource/0000020633", "label": "sealed-interface", "labeller": "dla.pat-01/person/0000000214"},
      {"element": "dla.pat-01/resource/0000020633", "label": "sealed interfaces", "labeller": "dla.pat-01/person/0000000203"}
    ]},
    "preferred_label": "sealed interfaces"
  },
  "producer": {"instance": "cs-1", "service": "community-service"},
  "producer_event_key": "community-service/cs-1.e1/000000002230",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020739"]},
  "subjects": ["dla.pat-01/concept/0000000917", "dla.pat-01/person/0000000203", "dla.pat-01/person/0000000214", "dla.pat-01/person/0000000221"],
  "type": "ConceptProposed",
  "type_version": "1.0"
}
```

Three of the seven occurrences are shown; a real proposal lists all of them. The gated count 61/20 = 3.05 is the sum of the labellers' gating weights over their usages, which exceeds the threshold of three.

### 4.2.6 `ClaimClassificationProposed`

| Attribute | Value |
|-----------|-------|
| Category | `proposal` |
| Producers | reflection-service, identity-service, goal-service, audit-service |
| Default subscribers | model-service |
| Disclosure default | `public` |
| Creates / changes | nothing; on acceptance `ClaimClassified` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `claim` | ElementRef<claim> | R | The Claim. |
| `from` | Claim `classification` | R | Current classification as the proposer saw it. |
| `to` | Claim `classification` | R | Proposed classification. |
| `migration` | `promotion` \| `consolidation` \| `demotion` | R | Ontology chapter 7, section 7.9.4. |
| `criteria` | object | R | The values the proposer checked: for consolidation `{"b": Rational, "u": Rational, "independent_sources": integer, "stable_reviews": integer}`; for promotion the referencing Goal or confirming person; for demotion the contrary evidence or scope split. |
| `approval` | ElementRef<event> | O | A `ReviewerDecisionRecorded` already obtained. |
| `expected_revision` | integer | O | EVT-EPI-03. |

**Preconditions.** `from` ≠ `to`; the migration is one Figure 7.3 allows.

**Effects.** None until a fate. During the first year of a DLA's operation the model-service holds a consolidation in its pending set until a `ReviewerDecisionRecorded` of kind `consolidation` names it (Ontology chapter 7, section 7.9.4).

**Causation.** The review that found the conditions met.

Example (committed as seq 20760):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000020758",
  "correlation_id": "agd-0000020750",
  "disclosure": "public",
  "occurred_at": 1794098300000,
  "payload": {
    "claim": "dla.pat-01/claim/0000003120",
    "criteria": {"b": "20/21", "independent_sources": 4, "stable_reviews": 3, "u": "1/21"},
    "expected_revision": 9,
    "from": "operational",
    "migration": "consolidation",
    "to": "foundational"
  },
  "producer": {"instance": "rs-1", "service": "reflection-service"},
  "producer_event_key": "reflection-service/rs-1.e1/000000005530",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020758"]},
  "subjects": ["dla.pat-01/claim/0000003120"],
  "type": "ClaimClassificationProposed",
  "type_version": "1.0"
}
```

`claim/0000003120` is "In Java, `==` applied to two object variables compares references, not object contents." Its confidence `(20/21, 0, 1/21)` corresponds to forty units of discounted supporting evidence with `W = 2`, above the foundational entry conditions `b ≥ 0.85`, `u ≤ 0.1`.

### 4.2.7 `ContradictionProposed`

| Attribute | Value |
|-----------|-------|
| Category | `proposal` |
| Producers | reflection-service (from its own model calls, EVT-EPI-02), perception-gateway, interaction-service, discovery-service, federation-gateway |
| Default subscribers | reflection-service |
| Disclosure default | `public` (the most restrictive class of its members) |
| Creates / changes | nothing; on acceptance a Contradiction |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `members` | {ElementRef<claim\|stance> \| PendingRef} | R | At least two conflicting elements. |
| `conflict_type` | Contradiction `conflict_type` | R | Ontology chapter 3, section 3.6.1. |
| `basis` | `rule` \| `model-judgement` \| `testimony` | R | How the conflict was found. |
| `rule` | string | O | The detection rule, for `rule`. |
| `note` | string | O | The judgement's reasoning as text, at most 2,048 characters, for display only. |

**Preconditions.** At least two members, none retired.

**Effects.** None until a fate. A `model-judgement` proposal is weighed at hypothesis strength: the reflection-service confirms it only if the structured evidence available does not contradict the judgement (Ontology chapter 3, section 3.6.2).

**Causation.** The `ModelCallCompleted` of the judgement, or the testimony.

Example (committed as seq 20770): the reflection-service asked the broker whether Ama's text-only Claim conflicts with an accepted Claim sharing its subject.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000020769",
  "disclosure": "personal",
  "occurred_at": 1794100100000,
  "payload": {
    "basis": "model-judgement",
    "conflict_type": "inferential",
    "members": ["dla.pat-01/claim/0000003502", "dla.pat-01/claim/0000020707"],
    "note": "An abstract class may declare constructors and instance fields; since Java 8 an interface may declare default methods but no instance fields or constructors, so the two are not the same construct."
  },
  "producer": {"instance": "rs-1", "service": "reflection-service"},
  "producer_event_key": "reflection-service/rs-1.e1/000000005541",
  "provenance": {"model_calls": ["dla.pat-01/event/0000020769"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020769"]},
  "subjects": ["dla.pat-01/claim/0000003502", "dla.pat-01/claim/0000020707", "dla.pat-01/person/0000000214"],
  "type": "ContradictionProposed",
  "type_version": "1.0"
}
```

`claim/0000003502` is "Since Java 8, an interface may declare default and static methods with bodies, but no instance fields." `claim/0000020707` is Ama's Claim; because Ama is its claimant, the event is personal.

### 4.2.8 `ProposalRejected`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-service, trust-service, goal-service, discovery-service, reflection-service, identity-service, community-service, policy-service |
| Default subscribers | reflection-service; routed to the producer of the rejected proposal, and to the model-broker-service when the proposal's provenance lists model calls |
| Disclosure default | `internal` (at least the class of the rejected proposal) |
| Creates / changes | records the proposal's fate |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `proposal` | ElementRef<event> | R | The rejected proposal; also the `causation_id`. |
| `proposal_type` | string | R | Its event type. |
| `proposer` | string | R | Its producer service; determines routing. |
| `reason` | Rejection `reason` | R | One of the codes of chapter 8, section 8.11: `schema_invalid`, `reference_unresolved`, `invalid_state`, `stale_revision`, `attribution_missing`, `consent_absent`, `disclosure_refused`, `kind_rule_failed`, `gating_refused`, `duplicate`, `dependency_rejected`, `not_authorised`, `reviewer_declined`, `subject_erased`, `misrouted`, `superseded`. |
| `check` | integer | R | The validation step that failed (1 to 6, ADD chapter 6, section 6.7.1), or 0 for reasons outside the steps (`dependency_rejected`, `superseded`, `misrouted`). |
| `detail` | string | R | Human-readable detail, at most 1,024 characters, without personal content beyond what the proposal held. |
| `existing` | ElementRef | O | For `duplicate`: the element that already records the content. |
| `conflicting` | {ElementRef} | O | Elements whose state forbade the change. |
| `model_calls` | {ElementRef<event>} | O | Copied from the proposal's provenance, so the broker can attribute the rejection to contracts without reading the proposal. |
| `reads` | (envelope) | | Queries consulted are recorded in `provenance.reads` as for any decision. |

**EVT-EPI-07.** The sequencer MUST reject a `ProposalRejected` whose producer is not a service to which the named proposal was routed as owner (reason `not_owner`). This is the ownership check of chapter 8, section 8.6 applied to rejections: only the owner of the proposed kind may decide a proposal's fate.

**Preconditions.** The proposal has no fate yet.

**Effects.** The proposer drops any pending dependants with `dependency_rejected` (EVT-ENV-15). The model broker updates the reliability of every contract in `model_calls`. The reflection-service adds the rejection to its statistics (unusual rejection patterns are a coordination signal).

**Causation.** The proposal.

Example (committed as seq 20335): a second extraction from the handbook's summary table proposed the same deadline Claim with the same claimant.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020331",
  "disclosure": "community",
  "occurred_at": 1794012560000,
  "payload": {
    "check": 5,
    "detail": "A Claim with the same content hash and claimant is already recorded; the excerpt from page 2 is offered instead as further evidence.",
    "existing": "dla.pat-01/claim/0000020333",
    "model_calls": ["dla.pat-01/event/0000020329"],
    "proposal": "dla.pat-01/event/0000020331",
    "proposal_type": "ClaimProposed",
    "proposer": "perception-gateway",
    "reason": "duplicate"
  },
  "producer": {"instance": "ms-1", "service": "model-service"},
  "producer_event_key": "model-service/ms-1.e1/000000021502",
  "provenance": {"model_calls": ["dla.pat-01/event/0000020329"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020331"]},
  "subjects": ["dla.pat-01/claim/0000020333", "dla.pat-01/resource/0000020322"],
  "type": "ProposalRejected",
  "type_version": "1.0"
}
```

## 4.3 Claims

### 4.3.1 `ClaimRecorded`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-service |
| Default subscribers | policy-service, model-service, goal-service, discovery-service, reflection-service, identity-service; routed to the proposer |
| Disclosure default | `public` (the class assigned to the Claim, at least) |
| Creates / changes | creates a Claim (`@self:claim`) in state `active`, and optionally its initial Evidence (`@self:evidence`) |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `claim` | ElementRef<claim> | R | `@self:claim`. |
| `proposition` | Proposition | R | As accepted. |
| `claimant` | ElementRef | R | (subject) As proposed. |
| `claim_subjects` | {ElementRef} | R | The Claim's subjects; the model-service indexes them as `about` links (a derived index, not Relationship elements). |
| `domain` | ElementRef<concept\|role> | R | Assigned domain. |
| `modality` | Claim `modality` | R | |
| `classification` | Claim `classification` | R | Decided classification. |
| `decay_class` | `standard` \| `volatile` | O | For operational Claims; absent means `standard` (Ontology chapter 1, section 1.5.2). |
| `confidence` | Opinion | R | Initial confidence. |
| `evidence_weights` | EvidenceWeights | R | Weights behind `confidence` (EVT-TYP-05). |
| `content_hash` | string | R | SHA-256 of the normalised form (Ontology chapter 3, section 3.2.4). |
| `element_disclosure` | DisclosureClass | R | The Claim element's own class. |
| `validity` | ValidityInterval | O | |
| `supersedes` | ElementRef<claim> | O | |
| `expires_at` | integer | O | Required when `classification` is `ephemeral`. |
| `labels` | [LabelAssignment] | O | |
| `initial_evidence` | EvidenceRecord | O | The Evidence created with the Claim, with `evidence` `@self:evidence` and the fields of `EvidenceAttached`. |
| `gating` | Gating | O | `{"g": Rational, "threshold": Rational, "requested": Claim `classification`}` for proposals from open input (ADD chapter 7, section 7.6). |
| `purpose` | as in `ClaimProposed` | O | |
| `proposal` | ElementRef<event> | N | The accepted proposal; `null` for Claims the model-service records on its own authority (inference). |
| `explanation` | ExplanationRecord | R | Domain assignment, gating decision and initial confidence. |

**EvidenceRecord** has the fields of `EvidenceAttached` except `bears` and `proposal`, which the enclosing `ClaimRecorded` implies.

**EVT-EPI-08.** A Claim recorded from open input whose claimant's gating weight is below the threshold for the requested classification MUST be recorded as `ephemeral`, never rejected for low trust: gating limits what the DLA learns, not what it records (ADD chapter 7, section 7.6).

**Preconditions.** Validation steps 1 to 6 passed.

**Effects.** The model-service creates the Claim (and Evidence), adds structured Claims above the relevance threshold to the claims rule store, and requests a `claim-review` or `expiry` agenda item by classification. The reflection-service runs incremental contradiction detection and creates a Belief. The goal-service re-evaluates conditions mentioning the predicate. The discovery-service checks unexplained observations and missing-claim Gaps. The identity-service links Claims about learners to their models. The policy-service loads `policy-parameter` Claims. The proposer resolves pending references.

**Causation.** The proposal, or the inference run.

Example (committed as seq 20333), accepting the proposal at seq 20330:

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020330",
  "disclosure": "community",
  "occurred_at": 1794012540000,
  "payload": {
    "claim": "@self:claim",
    "claim_subjects": ["dla.pat-01/resource/0000020322"],
    "claimant": "dla.pat-01/resource/0000020322",
    "classification": "operational",
    "confidence": {"a": "1/2", "b": "3/7", "d": "0/1", "u": "4/7"},
    "content_hash": "185396ae40c340d350839f03e1198298a527544c43bc1d05554bd61c0c14490b",
    "domain": "dla.pat-01/concept/0000000410",
    "element_disclosure": "community",
    "evidence_weights": {"W": "2/1", "r": "3/2", "s": "0/1"},
    "explanation": {
      "id": "@self:explanation",
      "inputs": [
        {"from": "dla.pat-01/event/0000020330", "name": "raw_weight", "value": "1/1"},
        {"from": "dla.pat-01/event/0000020326", "name": "source_trust", "value": {"a": "1/2", "b": "9/10", "d": "0/1", "u": "1/10"}}
      ],
      "notes": [{"rule": "domain-from-proposal", "text": "Proposed domain java accepted: the handbook's subject Concepts all lie under java."}],
      "operator": "confidence_algorithm_v1",
      "parameters": {"W": "2/1", "policy_version": "confidence-policy@3"},
      "result": {"a": "1/2", "b": "3/7", "d": "0/1", "u": "4/7"},
      "value_of": "dla.pat-01/claim/0000020333#confidence"
    },
    "initial_evidence": {
      "activity": "dla.pat-01/activity/0000020321",
      "adjusted_weight": "1/1",
      "content": {"excerpt": {"excerpt_hash": "2ef16575e5caeb1a81ca93759099fcce367709f99d29e28251305083bd31250c", "locator": {"page": 6, "section": "3.2"}, "resource": "dla.pat-01/resource/0000020322", "text": "Assignment 2 (class hierarchies) must be submitted by 16:00 on 14 March 2027."}, "ref_kind": "excerpt"},
      "direction": "supports",
      "evidence": "@self:evidence",
      "evidence_kind": "document",
      "independence_group": "res-0000020322",
      "method": "dla.pat-01/method/0000000611",
      "raw_weight": "1/1",
      "source": "dla.pat-01/resource/0000020322"
    },
    "modality": "assertion",
    "proposal": "dla.pat-01/event/0000020330",
    "proposition": {"lang": "en", "text": "The CS1OOP second assignment is due at 16:00 on 14 March 2027."},
    "validity": {"valid_from": 1788220800000, "valid_to": 1803081600000}
  },
  "producer": {"instance": "ms-1", "service": "model-service"},
  "producer_event_key": "model-service/ms-1.e1/000000021500",
  "provenance": {"explanation": "@self:explanation", "model_calls": ["dla.pat-01/event/0000020329"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020330"], "sources": ["dla.pat-01/resource/0000020322"]},
  "subjects": ["@self:claim", "@self:evidence", "dla.pat-01/resource/0000020322"],
  "type": "ClaimRecorded",
  "type_version": "1.0"
}
```

One document item of weight 1, discounted by the DLA's assigned trust in the handbook `(9/10, 0, 1/10)` and by the desk-study method trust, gives `r = 3/2` after quantisation; with `W = 2` the opinion is `(3/7, 0, 4/7)`. The explanation shows the two inputs that matter; a full record lists the method trust and the discount steps as well.

### 4.3.2 `ClaimRevised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-service |
| Default subscribers | policy-service, model-service, goal-service, discovery-service, reflection-service, identity-service |
| Disclosure default | `public` |
| Creates / changes | modifies a Claim; transitions `active` ⇄ `contested`, `stable` → `active` or `contested` |

`ClaimRevised` changes a Claim's form without changing what it claims (Ontology chapter 7, section 7.2), and records the Claim's state transitions that are caused by other services' events: a Contradiction detected or resolved by the reflection-service moves the Claim between `active`, `stable` and `contested` only when the model-service, its owner, publishes this event (EVT-OBS-04).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `claim` | ElementRef<claim> | R | The Claim. |
| `revision` | integer | R | The Claim's new revision number. |
| `reason` | `structured-form-added` \| `wording-sharpened` \| `scope-qualified` \| `validity-closed` \| `contested` \| `uncontested` \| `destabilised` \| `disclosure-raised` | R | Why. |
| `proposition` | Proposition | O | New form, for form changes. |
| `validity` | ValidityInterval | O | New validity. |
| `state` | `active` \| `contested` \| `stable` | O | New state, for transitions. |
| `element_disclosure` | DisclosureClass | O | Raised class (never lowered). |
| `cause` | ElementRef<event> | R | The proposal, `ContradictionDetected`, `ContradictionResolved`, `EvidenceAttached` or `DisclosureClassRaised` behind it. |
| `content_hash` | string | O | New content hash when the normalised form changed (adding a structured form changes it). |

**Preconditions.** At least one of `proposition`, `validity`, `state`, `element_disclosure` is present; the state transition, if any, is one of Figure 7.1.

**Effects.** The model-service updates the Claim and the rule store. Subscribers re-evaluate as for `ClaimRecorded`; a Claim entering `contested` raises a contested Gap through the discovery-service.

**Causation.** `cause`.

Example (committed as seq 20780): the model-service marks Ama's Claim contested after the reflection-service records the Contradiction at seq 20772.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020772",
  "disclosure": "personal",
  "occurred_at": 1794100500000,
  "payload": {
    "cause": "dla.pat-01/event/0000020772",
    "claim": "dla.pat-01/claim/0000020707",
    "reason": "contested",
    "revision": 2,
    "state": "contested"
  },
  "producer": {"instance": "ms-1", "service": "model-service"},
  "producer_event_key": "model-service/ms-1.e1/000000021710",
  "provenance": {"origin": "proposed", "source_events": ["dla.pat-01/event/0000020772"], "sources": ["dla.pat-01/person/0000000214"]},
  "subjects": ["dla.pat-01/claim/0000020707", "dla.pat-01/person/0000000214"],
  "type": "ClaimRevised",
  "type_version": "1.0"
}
```

### 4.3.3 `ClaimClassified`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-service |
| Default subscribers | model-service, discovery-service, reflection-service, identity-service |
| Disclosure default | `public` |
| Creates / changes | changes a Claim's classification |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `claim` | ElementRef<claim> | R | The Claim. |
| `from`, `to` | Claim `classification` | R | Old and new classification. |
| `migration` | `promotion` \| `consolidation` \| `demotion` | R | |
| `expires_at` | integer | N | New expiry: set when becoming ephemeral, `null` otherwise. |
| `gating` | Gating | O | For promotions from open input. |
| `proposal` | ElementRef<event> | O | The `ClaimClassificationProposed`, if any. |
| `approval` | ElementRef<event> | O | The `ReviewerDecisionRecorded`, where required. |
| `explanation` | ExplanationRecord | R | The criteria and values that met them. |

**Preconditions.** The migration's conditions hold (Ontology chapter 7, section 7.9); consolidations in the first year carry `approval`.

**Effects.** The model-service changes decay, review schedule and retention for the Claim (requesting a new review item); foundational Claims stop decaying. The reflection-service raises contradiction severity floors for foundational members.

**Causation.** The proposal, or the event that met a promotion condition (a `GoalAdopted` referencing the Claim).

Example (committed as seq 20790), after Sam approved the consolidation at seq 20785:

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020760",
  "correlation_id": "agd-0000020750",
  "disclosure": "public",
  "occurred_at": 1794101900000,
  "payload": {
    "approval": "dla.pat-01/event/0000020785",
    "claim": "dla.pat-01/claim/0000003120",
    "expires_at": null,
    "explanation": {
      "id": "@self:explanation",
      "inputs": [
        {"from": "dla.pat-01/event/0000019340", "name": "confidence", "value": {"a": "1/2", "b": "20/21", "d": "0/1", "u": "1/21"}},
        {"from": "dla.pat-01/event/0000020758", "name": "independent_sources", "value": 4},
        {"from": "dla.pat-01/event/0000020785", "name": "reviewer_approval", "value": "approved"}
      ],
      "operator": "consolidation_rule",
      "parameters": {"max_u": "1/10", "min_b": "17/20", "min_sources": 3, "policy_version": "classification-policy@2"},
      "result": "foundational",
      "value_of": "dla.pat-01/claim/0000003120#classification"
    },
    "from": "operational",
    "migration": "consolidation",
    "proposal": "dla.pat-01/event/0000020760",
    "to": "foundational"
  },
  "producer": {"instance": "ms-1", "service": "model-service"},
  "producer_event_key": "model-service/ms-1.e1/000000021741",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000020760", "dla.pat-01/event/0000020785"]},
  "subjects": ["dla.pat-01/claim/0000003120"],
  "type": "ClaimClassified",
  "type_version": "1.0"
}
```


### 4.3.4 `ClaimRetired`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-service |
| Default subscribers | agenda-service, policy-service, model-service, goal-service, discovery-service, reflection-service, identity-service |
| Disclosure default | `public` |
| Creates / changes | Claim → `retired`, or → `expired` (ephemeral only) |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `claim` | ElementRef<claim> | R | The Claim. |
| `reason` | `rejected` \| `superseded` \| `below-relevance` \| `retention` \| `reviewer` \| `expired` | R | Why. `expired` moves the Claim to state `expired`; every other reason to `retired`. |
| `superseded_by` | ElementRef<claim> | O | For `superseded`. |
| `contradiction` | ElementRef<contradiction> | O | For `rejected`. |
| `retention_job` | ElementRef<event> | O | The `RetentionApplied`, for `retention`. |
| `approval` | ElementRef<event> | O | For `reviewer`. |

**EVT-EPI-09.** The model-service MUST NOT retire a foundational Claim directly; it is demoted (`ClaimClassified`) and then retired (Ontology chapter 7, section 7.9.4). `expired` is permitted only for ephemeral Claims.

**Preconditions.** The Claim is `active`, `stable` or `contested`.

**Effects.** The Claim leaves the rule store and stops supporting inference; it remains queryable. Goals whose conditions it satisfied are re-evaluated. The agenda-service cancels items targeting it. Gaps it resolved may reopen (`GapRevised`).

**Causation.** The expiry item's `AgendaItemDispatched`, the `ContradictionResolved`, the superseding `ClaimRecorded`, or the `RetentionApplied`.

Example (committed as seq 20800): an ephemeral Claim from Ben's tutorial expires.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020797",
  "correlation_id": "agd-0000020797",
  "disclosure": "personal",
  "occurred_at": 1794135900000,
  "payload": {
    "claim": "dla.pat-01/claim/0000020520",
    "reason": "expired"
  },
  "producer": {"instance": "ms-1", "service": "model-service"},
  "producer_event_key": "model-service/ms-1.e1/000000021760",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020797"]},
  "subjects": ["dla.pat-01/claim/0000020520", "dla.pat-01/person/0000000219"],
  "type": "ClaimRetired",
  "type_version": "1.0"
}
```

`claim/0000020520` is "Ben is unsure whether `b = a` copies the object", recorded as ephemeral during the tutorial and not promoted.

## 4.4 Evidence and confidence

### 4.4.1 `EvidenceAttached`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-service |
| Default subscribers | model-service, discovery-service, reflection-service, identity-service; routed to the proposer |
| Disclosure default | `public` (as for the proposal) |
| Creates / changes | creates Evidence (`@self`) in state `accepted`; a superseded item → `superseded` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `evidence` | ElementRef<evidence> | R | `@self`. |
| `bears`, `direction`, `evidence_kind`, `source`, `method`, `activity`, `content`, `raw_weight` | as `EvidenceProposed` | R | As accepted (`bears` resolved; `source` is a subject). |
| `adjusted_weight` | Rational | R | Raw weight after the modifiers the model-service applied. |
| `modifiers` | [Modifier] | O | Modifiers applied. |
| `independence_group` | string | R | Assigned group. |
| `echo` | boolean | O | `true` when the causation chain reaches a `ResponseDelivered` whose plan contained the Claim (ADD chapter 7, section 7.6.1). Default `false`. |
| `supersedes` | ElementRef<evidence> | O | The item this replaces, which becomes `superseded`. |
| `proposal` | ElementRef<event> | N | The accepted proposal. |

Confidence is recomputed and published separately by `ConfidenceUpdated`, so that one evidence storm can be batched into one confidence change per Claim (ADD chapter 7, section 7.8).

**Preconditions.** The Claim is not retired; validation passed.

**Effects.** The model-service adds the item to its dependency index and schedules recomputation. The discovery-service records step evidence; the identity-service links competence evidence to the learner model.

**Causation.** The proposal.

Example (committed as seq 20540), accepting seq 20538:

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020538",
  "correlation_id": "inv-0000020380",
  "disclosure": "personal",
  "occurred_at": 1794054700000,
  "payload": {
    "activity": "dla.pat-01/activity/0000020502",
    "adjusted_weight": "3/2",
    "bears": "dla.pat-01/claim/0000016022",
    "content": {"event": "dla.pat-01/event/0000020535", "path": "/result", "ref_kind": "event"},
    "direction": "supports",
    "evidence": "@self",
    "evidence_kind": "observation",
    "independence_group": "act-0000020502",
    "method": "dla.pat-01/method/0000000623",
    "modifiers": [{"factor": "3/2", "rule": "supervised-individual-live-explanation"}],
    "proposal": "dla.pat-01/event/0000020538",
    "raw_weight": "1/1",
    "source": "dla.pat-01/dla/0000000001"
  },
  "producer": {"instance": "ms-1", "service": "model-service"},
  "producer_event_key": "model-service/ms-1.e1/000000021611",
  "provenance": {"methods": ["dla.pat-01/method/0000000623"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020538"], "sources": ["dla.pat-01/dla/0000000001"]},
  "subjects": ["@self", "dla.pat-01/claim/0000016022", "dla.pat-01/dla/0000000001", "dla.pat-01/person/0000000214"],
  "type": "EvidenceAttached",
  "type_version": "1.0"
}
```

### 4.4.2 `EvidenceRejected`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-service |
| Default subscribers | model-service, trust-service, discovery-service, reflection-service, identity-service; routed to the original proposer |
| Disclosure default | `public` |
| Creates / changes | Evidence `accepted` → `rejected` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `evidence` | ElementRef<evidence> | R | The item. |
| `reason` | `excerpt-mismatch` \| `wrong-subject` \| `instrument-fault` \| `fabricated` \| `misattributed` \| `duplicate` \| `contest-upheld` | R | Why. |
| `detail` | string | R | At most 1,024 characters. |
| `implicates_integrity` | boolean | R | Whether the reason implicates the source's integrity (`fabricated`, `misattributed`). |
| `cause` | ElementRef<event> | R | The check, contest or review that found the defect. |

**Preconditions.** The item is `accepted`.

**Effects.** The item stops contributing to confidence; the Claim is recomputed. If `implicates_integrity`, the model-service publishes `TrustObserved` (negative, integrity, general, weight 2) for the source, and the trust-service runs a triggered review (Ontology chapter 4, section 4.7).

**Causation.** `cause`.

Example (committed as seq 20810): an excerpt cited for a Claim about the `equals` contract turns out to quote a different section.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020808",
  "disclosure": "public",
  "occurred_at": 1794104000000,
  "payload": {
    "cause": "dla.pat-01/event/0000020808",
    "detail": "Excerpt hash does not match the text at JLS section 4.3.1; the quoted sentence is from the Object.equals API documentation.",
    "evidence": "dla.pat-01/evidence/0000019877",
    "implicates_integrity": false,
    "reason": "excerpt-mismatch"
  },
  "producer": {"instance": "ms-1", "service": "model-service"},
  "producer_event_key": "model-service/ms-1.e1/000000021780",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020808"]},
  "subjects": ["dla.pat-01/evidence/0000019877", "dla.pat-01/resource/0000000522"],
  "type": "EvidenceRejected",
  "type_version": "1.0"
}
```

### 4.4.3 `ConfidenceUpdated`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-service |
| Default subscribers | model-service, goal-service, discovery-service, reflection-service, identity-service |
| Disclosure default | `public` (the Claim's class) |
| Creates / changes | changes a Claim's `confidence`; may move it `active` ⇄ `contested` (two-sided evidence) or `stable` → `active` (material change) |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `claim` | ElementRef<claim> | R | The Claim. |
| `confidence` | Opinion | R | New confidence. |
| `previous` | Opinion | R | Previous confidence. |
| `evidence_weights` | EvidenceWeights | R | Fused weights (EVT-TYP-05). |
| `trigger` | `evidence-attached` \| `evidence-rejected` \| `trust-change` \| `review` \| `decay` \| `cascade` \| `rollback` | R | What prompted recomputation. |
| `state` | `active` \| `contested` | O | New state if the two-sidedness rule (`b ≥ 0.3` and `d ≥ 0.3`) changed it. |
| `trust_reads` | {ElementRef<event>} | O | `TrustRevised`, `TrustPropagated` or `TrustAssigned` events whose values were used. |
| `explanation` | ExplanationRecord | R | Every item, discount, fusion and parameter (Ontology chapter 3, section 3.5.1). |

**EVT-EPI-10.** The model-service MUST publish `ConfidenceUpdated` only when some component of the opinion changes by at least the emission threshold (policy; default 1/200), and MUST fold smaller changes into the next emission (ADD chapter 7, section 7.3.2).

**Preconditions.** The recomputation used only events at or below the sequence number the model-service has applied.

**Effects.** The reflection-service re-applies the belief policy with hysteresis. The goal-service re-evaluates conditions. The discovery-service applies low-confidence and contested rules. The identity-service updates learner summaries.

**Causation.** The triggering event.

Example (committed as seq 20542): Ama's recursion Claim after the probe evidence.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020540",
  "correlation_id": "inv-0000020380",
  "disclosure": "personal",
  "occurred_at": 1794054800000,
  "payload": {
    "claim": "dla.pat-01/claim/0000016022",
    "confidence": {"a": "1/2", "b": "13/18", "d": "1/18", "u": "2/9"},
    "evidence_weights": {"W": "2/1", "r": "13/2", "s": "1/2"},
    "explanation": {
      "id": "@self:explanation",
      "inputs": [
        {"from": "dla.pat-01/event/0000019431", "name": "previous_weights", "value": {"W": "2/1", "r": "5/1", "s": "1/2"}},
        {"from": "dla.pat-01/evidence/0000020540", "name": "new_item_weight", "value": "3/2"},
        {"from": "dla.pat-01/event/0000018220", "name": "self_trust_judging_understanding_recursion", "value": {"a": "1/2", "b": "4/5", "d": "1/20", "u": "3/20"}}
      ],
      "operator": "confidence_algorithm_v1",
      "parameters": {"W": "2/1", "policy_version": "confidence-policy@3"},
      "result": {"a": "1/2", "b": "13/18", "d": "1/18", "u": "2/9"},
      "steps": [{"inputs": ["previous_weights", "new_item_weight", "self_trust_judging_understanding_recursion"], "note": "discounted item contributes r = 3/2 in its own independence group; cumulative fusion adds evidence", "op": "cumulative_fusion", "result": {"r": "13/2", "s": "1/2"}}],
      "value_of": "dla.pat-01/claim/0000016022#confidence"
    },
    "previous": {"a": "1/2", "b": "2/3", "d": "1/15", "u": "4/15"},
    "trigger": "evidence-attached",
    "trust_reads": ["dla.pat-01/event/0000018220"]
  },
  "producer": {"instance": "ms-1", "service": "model-service"},
  "producer_event_key": "model-service/ms-1.e1/000000021612",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000020540"]},
  "subjects": ["dla.pat-01/claim/0000016022", "dla.pat-01/person/0000000214"],
  "type": "ConfidenceUpdated",
  "type_version": "1.0"
}
```

From `r = 5, s = 1/2` the opinion was `(2/3, 1/15, 4/15)`; the new item adds `3/2` to `r` (the step note simplifies the discount chain to its result), giving `r = 13/2`, total `13/2 + 1/2 + 2 = 9`, so `b = 13/18 ≈ 0.722`, `d = 1/18 ≈ 0.056`, `u = 2/9 ≈ 0.222`. With `b ≥ 0.7` and `u ≤ 0.25` the belief policy now accepts the Claim.

## 4.5 Concepts, relationships and entity revisions

### 4.5.1 `ConceptRecorded`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-service |
| Default subscribers | perception-gateway, model-service, trust-service, discovery-service, reflection-service, community-service; routed to the proposer |
| Disclosure default | `public` |
| Creates / changes | creates a Concept (`@self`) |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `concept` | ElementRef<concept> | R | `@self`. |
| `preferred_label`, `concept_type` | as proposed | R | |
| `scope_note` | string | O | |
| `broader` | {ElementRef<concept>} | O | Broader Concepts; each becomes a `broader` Relationship by a following `RelationshipChanged`, because this event creates the Concept only. |
| `definition_claims` | {ElementRef<claim>} | O | |
| `originating_community` | ElementRef<community> | O | |
| `content_hash` | string | R | SHA-256 of the case-folded NFC preferred label, used for federation alignment by label. |
| `proposal` | ElementRef<event> | N | |
| `explanation` | ExplanationRecord | O | Required for label-based Concepts: the gated counts. |

**Preconditions.** No existing Concept covers the label (case-folded match or `same_as`).

**Effects.** The model-service adds the Concept node; the trust-service adds it to the domain graph; the perception-gateway includes it in extraction context; the community-service links the originating community's repertoire.

**Causation.** The proposal.

Example (committed as seq 20744):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020741",
  "correlation_id": "agd-0000020731",
  "disclosure": "community",
  "occurred_at": 1794095300000,
  "payload": {
    "broader": ["dla.pat-01/concept/0000000917"],
    "concept": "@self",
    "concept_type": "topic",
    "content_hash": "343c1b436ab9cc6311eab18f7736caea30b439c2d80f9ba69a6eb9bcc59e1515",
    "explanation": {
      "id": "@self:explanation",
      "inputs": [{"from": "dla.pat-01/event/0000020741", "name": "gated_count", "value": "61/20"}],
      "operator": "label_to_concept_rule",
      "parameters": {"min_elements": 5, "min_gated_labellers": "3/1", "policy_version": "concept-policy@1"},
      "result": "accept",
      "value_of": "dla.pat-01/concept/0000020744#preferred_label"
    },
    "originating_community": "dla.pat-01/community/0000019904",
    "preferred_label": "sealed interfaces",
    "proposal": "dla.pat-01/event/0000020741"
  },
  "producer": {"instance": "ms-1", "service": "model-service"},
  "producer_event_key": "model-service/ms-1.e1/000000021720",
  "provenance": {"explanation": "@self:explanation", "origin": "proposed", "source_events": ["dla.pat-01/event/0000020741"], "sources": ["dla.pat-01/community/0000019904"]},
  "subjects": ["@self", "dla.pat-01/community/0000019904"],
  "type": "ConceptRecorded",
  "type_version": "1.0"
}
```

### 4.5.2 `RelationshipChanged`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-service (generic Relationships); identity-service (`enacts_role`, and `same_as` between Persons) |
| Default subscribers | model-service, trust-service, discovery-service, identity-service, community-service; routed to the proposer |
| Disclosure default | `public` (`personal` if either end is a person) |
| Creates / changes | creates (`@self`), revises or closes a Relationship |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `relationship` | ElementRef<relationship> | R | `@self` when created; the existing element otherwise. |
| `change` | `created` \| `revised` \| `closed` | R | |
| `rel_kind` | Relationship `rel_kind` | R | |
| `from`, `to` | ElementRef | R | (subject where a person) |
| `scope` | ElementRef | N | |
| `asserted_by` | ElementRef | R | (subject) |
| `opinion` | Opinion | R | Current support. |
| `evidence` | {ElementRef<evidence>} | O | |
| `validity` | ValidityInterval | R | `valid_to` set when `closed`. |
| `attributes` | object | O | Kind-specific. |
| `proposal` | ElementRef<event> | N | |
| `explanation` | ExplanationRecord | O | When `opinion` is computed from evidence. |

**EVT-EPI-11.** The sequencer's ownership check for `RelationshipChanged` is by `rel_kind`: the identity-service for `enacts_role` and Person–Person `same_as`; the model-service for every other kind. A `same_as` whose `to` is a foreign reference (another DLA's Concept, Community or pseudonymous Person, Volume 7) is permitted, and is the only Relationship whose end may be foreign.

**Preconditions.** For `created`, no open Relationship of the same kind, ends and scope exists; for `revised` and `closed`, the Relationship is open.

**Effects.** Concept-graph kinds change the trust-service's domain transfer graph and the discovery-service's prerequisite index; `same_as` makes the owner treat the elements as one for reasoning (Ontology chapter 2, section 2.4); interaction kinds feed community signals.

**Causation.** The proposal, or the event the owner's own rule derived it from.

Example (committed as seq 20714), accepting seq 20712:

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020712",
  "correlation_id": "act-0000020709",
  "disclosure": "public",
  "occurred_at": 1794089400000,
  "payload": {
    "asserted_by": "dla.pat-01/person/0000000203",
    "change": "created",
    "from": "dla.pat-01/concept/0000000880",
    "opinion": {"a": "1/2", "b": "1/2", "d": "0/1", "u": "1/2"},
    "proposal": "dla.pat-01/event/0000020712",
    "rel_kind": "prerequisite_of",
    "relationship": "@self",
    "scope": null,
    "to": "dla.pat-01/concept/0000000884",
    "validity": {"valid_from": 1794089300000}
  },
  "producer": {"instance": "ms-1", "service": "model-service"},
  "producer_event_key": "model-service/ms-1.e1/000000021705",
  "provenance": {"model_calls": ["dla.pat-01/event/0000020711"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020712"], "sources": ["dla.pat-01/person/0000000203"]},
  "subjects": ["@self", "dla.pat-01/concept/0000000880", "dla.pat-01/concept/0000000884", "dla.pat-01/person/0000000203"],
  "type": "RelationshipChanged",
  "type_version": "1.0"
}
```

The opinion `(1/2, 0, 1/2)` is one unit of testimony from Sam, discounted by the DLA's trust in Sam in `recursion`; the full explanation is omitted from this example because a single testimony item gives no fusion steps, but it is required whenever the opinion is computed (EVT-TYP-15) and a conforming event carries it.

### 4.5.3 `EntityRevised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-service (Concept, Resource, Activity corrections); identity-service (Person, Organisation, Role, the self `dla` element); federation-gateway (peer `dla` elements, from P7) |
| Default subscribers | perception-gateway, interaction-service, model-service, trust-service, identity-service, community-service |
| Disclosure default | `public` (the element's class) |
| Creates / changes | modifies the base or entity fields of one element |

The canonical catalogue has creating events for entities but no general revision event; Concepts change their preferred label as usage changes, Persons correct their names, Resources need corrected authors. `EntityRevised` is listed in the README's Additions.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `element` | ElementRef<concept\|resource\|activity\|person\|organisation\|role\|dla> | R | (subject if a person) The element. |
| `revision` | integer | R | New revision number. |
| `changes` | Changes | R | The fields changed, each present only if changed (below). |
| `reason` | `usage-shift` \| `rectification` \| `correction` \| `identity-pin` \| `consent-linked` \| `merge-alias` | R | Why. |
| `cause` | ElementRef<event> | R | The proposal, request or event behind it. |

**Changes:** `display_name` (string, O); `preferred_label` (Label, O); `scope_note` (string, O); `aliases_added` ({Label}, O); `aliases_removed` ({Label}, O); `external_refs_added` ([ExternalRef], O); `external_refs_removed` ([ExternalRef], O); `definition_claims_added` ({ElementRef<claim>}, O); `authors` ({ElementRef<person\|organisation>}, O), for a Resource; `subject` ({ElementRef<person\|dla\|community>}, O), an Activity correction; `contact_channels` ([string], O), for a Person; `is_principal` (boolean, O), for a Person; `consent_ref` (ElementRef<event>, O), for a Person, the `ConsentRecorded`.

**Preconditions.** The producer owns `element`; `changes` is non-empty; `is_principal` becomes `true` only with a `consent_ref`.

**Effects.** The owner updates the element; subscribers refresh display and resolution indexes.

**Causation.** `cause`.

Example (committed as seq 20820): usage in the forum has settled on "sealed interface" rather than "sealed interfaces"; the model-service changes the preferred label and keeps the old as an alias.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020818",
  "disclosure": "community",
  "occurred_at": 1794107000000,
  "payload": {
    "cause": "dla.pat-01/event/0000020818",
    "changes": {"aliases_added": ["sealed interfaces"], "preferred_label": "sealed interface"},
    "element": "dla.pat-01/concept/0000020744",
    "reason": "usage-shift",
    "revision": 2
  },
  "producer": {"instance": "ms-1", "service": "model-service"},
  "producer_event_key": "model-service/ms-1.e1/000000021801",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020818"]},
  "subjects": ["dla.pat-01/concept/0000020744"],
  "type": "EntityRevised",
  "type_version": "1.0"
}
```

## 4.6 Stances and Beliefs

### 4.6.1 `StanceRecorded`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | identity-service (person holders); community-service (Community holders) |
| Default subscribers | discovery-service, reflection-service, identity-service, community-service; routed to the proposer |
| Disclosure default | `personal` (`community` for Community holders) |
| Creates / changes | creates a Stance (`@self`) in state `held` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `stance` | ElementRef<stance> | R | `@self`. |
| `claim` | ElementRef<claim> | R | The Claim, resolved. |
| `holder` | ElementRef<person\|community> | R | (subject) Whose position. |
| `position` | Stance `position` | R | As accepted. |
| `opinion` | Opinion | R | As accepted. |
| `rationale` | {ElementRef} | R | As accepted. |
| `inferred` | boolean | R | As accepted. |
| `since` | integer | R | As accepted. |
| `proposal` | ElementRef<event> | N | The accepted `StanceProposed`; `null` when the owner records the Stance on its own authority. |

Chapter 1, section 1.12.3 shows a complete example. The DLA's own Stances are recorded by `BeliefCreated`, never by this type.

**EVT-EPI-12.** The sequencer MUST reject a `StanceRecorded` or `StanceRevised` whose holder is the self element (reason `not_owner`), or whose holder's kind does not match the producer (person → identity-service; community → community-service).

**Preconditions.** The holder is a consenting principal (persons) or a Community whose agreement to be modelled is recorded (Volume 7); no `held` Stance of the same holder on the same Claim exists (otherwise the proposal is accepted as `StanceRevised`).

**Effects.** The reflection-service runs stance-claim and stance-stance contradiction detection; the discovery-service raises misconception Gaps; the community-service updates stance clusters; the identity-service adds the Stance to the learner model's "what the DLA thinks you believe" view.

**Causation.** The proposal.

Example (committed as seq 20708), accepting seq 20706 once the pending key resolved to `claim/0000020707`:

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020706",
  "correlation_id": "act-0000020700",
  "disclosure": "personal",
  "occurred_at": 1794087650400,
  "payload": {
    "claim": "dla.pat-01/claim/0000020707",
    "holder": "dla.pat-01/person/0000000214",
    "inferred": true,
    "opinion": {"a": "1/2", "b": "3/5", "d": "0/1", "u": "2/5"},
    "position": "accept",
    "proposal": "dla.pat-01/event/0000020706",
    "rationale": ["dla.pat-01/event/0000020702"],
    "since": 1794087642140,
    "stance": "@self"
  },
  "producer": {"instance": "ids-1", "service": "identity-service"},
  "producer_event_key": "identity-service/ids-1.e1/000000003402",
  "provenance": {"model_calls": ["dla.pat-01/event/0000020704"], "origin": "proposed", "reads": [{"as_of": 20707, "query": "may_record", "service": "policy-service", "subject": "dla.pat-01/person/0000000214"}], "source_events": ["dla.pat-01/event/0000020706"], "sources": ["dla.pat-01/person/0000000214"]},
  "subjects": ["@self", "dla.pat-01/claim/0000020707", "dla.pat-01/person/0000000214"],
  "type": "StanceRecorded",
  "type_version": "1.0"
}
```

### 4.6.2 `StanceRevised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | identity-service, community-service |
| Default subscribers | discovery-service, reflection-service, identity-service, community-service |
| Disclosure default | `personal` |
| Creates / changes | modifies a Stance; `held` → `withdrawn` when withdrawn |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `stance` | ElementRef<stance> | R | The Stance. |
| `holder` | ElementRef | R | (subject) Repeated for routing and erasure. |
| `position` | Stance `position` | R | New position. |
| `previous_position` | Stance `position` | R | |
| `opinion` | Opinion | R | New opinion. |
| `rationale` | {ElementRef} | R | |
| `reason` | `stated-change` \| `contest` \| `new-evidence` \| `unconfirmed-decay` \| `withdrawn-by-holder` | R | |
| `withdrawn` | boolean | O | Default `false`. |
| `proposal` | ElementRef<event> | O | |

**Preconditions.** The Stance is `held`.

**Effects.** As for `StanceRecorded`. A learner's move from accept to reject on a misconception Claim closes the stance-claim Contradiction (the reflection-service resolves it) and is direct evidence of learning.

**Causation.** The proposal, contest or review.

Example (committed as seq 20850): two weeks later Ben explains aliasing correctly to Chen in the forum, and states that a copy needs `clone()` or a copy constructor; their Stance on the copy-on-assignment Claim (`stance/0000020523`, chapter 1) becomes reject.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020848",
  "disclosure": "personal",
  "occurred_at": 1794110000000,
  "payload": {
    "holder": "dla.pat-01/person/0000000219",
    "opinion": {"a": "1/2", "b": "0/1", "d": "3/4", "u": "1/4"},
    "position": "reject",
    "previous_position": "accept",
    "proposal": "dla.pat-01/event/0000020848",
    "rationale": ["dla.pat-01/event/0000020845", "dla.pat-01/event/0000020846"],
    "reason": "stated-change",
    "stance": "dla.pat-01/stance/0000020523"
  },
  "producer": {"instance": "ids-1", "service": "identity-service"},
  "producer_event_key": "identity-service/ids-1.e1/000000003450",
  "provenance": {"model_calls": ["dla.pat-01/event/0000020847"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020848"], "sources": ["dla.pat-01/person/0000000219"]},
  "subjects": ["dla.pat-01/person/0000000219", "dla.pat-01/stance/0000020523"],
  "type": "StanceRevised",
  "type_version": "1.0"
}
```

### 4.6.3 `BeliefCreated`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | reflection-service |
| Default subscribers | discovery-service, reflection-service, identity-service |
| Disclosure default | `public` (the Claim's class) |
| Creates / changes | creates a Stance with holder the self element (`@self`) |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `stance` | ElementRef<stance> | R | `@self`. |
| `claim` | ElementRef<claim> | R | |
| `holder` | ElementRef<dla> | R | Always the self element. |
| `position` | Stance `position` | R | From the belief policy. |
| `opinion` | Opinion | R | Equal to the Claim's confidence at decision time. |
| `rationale` | {ElementRef} | R | The `ConfidenceUpdated` or `ClaimRecorded` used, and any Contradiction. |
| `thresholds` | object | R | `{"accept_b", "accept_u", "reject_d", "reject_u", "revert_b", "revert_u"}`, Rationals (Ontology chapter 3, section 3.3.2; ADD chapter 7, section 7.5). |
| `policy_version` | string | R | |

**Preconditions.** No Belief exists for the Claim.

**Effects.** The Belief governs how the interaction-service presents the Claim as the DLA's view; the discovery-service compares learner Stances against accepted Beliefs.

**Causation.** The `ClaimRecorded`.

Example (committed as seq 20334): the deadline Claim, with confidence `(3/7, 0, 4/7)`, is held in suspension.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020333",
  "disclosure": "community",
  "occurred_at": 1794012550000,
  "payload": {
    "claim": "dla.pat-01/claim/0000020333",
    "holder": "dla.pat-01/dla/0000000001",
    "opinion": {"a": "1/2", "b": "3/7", "d": "0/1", "u": "4/7"},
    "policy_version": "belief-policy@2",
    "position": "suspend",
    "rationale": ["dla.pat-01/event/0000020333"],
    "stance": "@self",
    "thresholds": {"accept_b": "7/10", "accept_u": "1/4", "reject_d": "7/10", "reject_u": "1/4", "revert_b": "13/20", "revert_u": "3/10"}
  },
  "producer": {"instance": "rs-1", "service": "reflection-service"},
  "producer_event_key": "reflection-service/rs-1.e1/000000005480",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020333"]},
  "subjects": ["@self", "dla.pat-01/claim/0000020333", "dla.pat-01/dla/0000000001"],
  "type": "BeliefCreated",
  "type_version": "1.0"
}
```

### 4.6.4 `BeliefRevised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | reflection-service |
| Default subscribers | discovery-service, reflection-service, identity-service |
| Disclosure default | `public` |
| Creates / changes | modifies a Belief |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `stance` | ElementRef<stance> | R | The Belief. |
| `claim` | ElementRef<claim> | R | |
| `position`, `previous_position` | Stance `position` | R | |
| `opinion` | Opinion | R | |
| `rationale` | {ElementRef} | R | |
| `trigger` | `confidence-crossed` \| `contradiction-detected` \| `contradiction-resolved` \| `review` | R | |
| `thresholds` | object | R | As in `BeliefCreated`. |
| `policy_version` | string | R | |

**Preconditions.** The new position differs from the old, or the opinion changed by at least the emission threshold; hysteresis is respected.

**Effects.** As for `BeliefCreated`; the interaction-service presents the Claim according to the new position from the next response.

**Causation.** The trigger event.

Example (committed as seq 20544): Ama's recursion Claim crosses the acceptance thresholds at seq 20542.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020542",
  "correlation_id": "inv-0000020380",
  "disclosure": "personal",
  "occurred_at": 1794054810000,
  "payload": {
    "claim": "dla.pat-01/claim/0000016022",
    "opinion": {"a": "1/2", "b": "13/18", "d": "1/18", "u": "2/9"},
    "policy_version": "belief-policy@2",
    "position": "accept",
    "previous_position": "suspend",
    "rationale": ["dla.pat-01/event/0000020542"],
    "stance": "dla.pat-01/stance/0000016023",
    "thresholds": {"accept_b": "7/10", "accept_u": "1/4", "reject_d": "7/10", "reject_u": "1/4", "revert_b": "13/20", "revert_u": "3/10"},
    "trigger": "confidence-crossed"
  },
  "producer": {"instance": "rs-1", "service": "reflection-service"},
  "producer_event_key": "reflection-service/rs-1.e1/000000005512",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020542"]},
  "subjects": ["dla.pat-01/claim/0000016022", "dla.pat-01/person/0000000214", "dla.pat-01/stance/0000016023"],
  "type": "BeliefRevised",
  "type_version": "1.0"
}
```

## 4.7 Contradictions

### 4.7.1 `ContradictionDetected`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | reflection-service |
| Default subscribers | model-service, discovery-service, reflection-service, identity-service; routed to the proposer |
| Disclosure default | `public` (the most restrictive member class) |
| Creates / changes | creates a Contradiction (`@self`), unresolved |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `contradiction` | ElementRef<contradiction> | R | `@self`. |
| `members` | {ElementRef<claim\|stance>} | R | At least two. |
| `conflict_type` | Contradiction `conflict_type` | R | |
| `detected_by_rule` | string | R | The rule; `model-judgement-confirmed` when confirmed from a `ContradictionProposed`. |
| `severity` | Rational | R | At detection (Ontology chapter 3, section 3.6.3). |
| `proposal` | ElementRef<event> | N | |
| `explanation` | ExplanationRecord | R | Severity: projected probabilities of members and centrality. |

Severity changes after detection are not published: the reflection-service recomputes current severity on demand from member confidences and centrality, deterministically, and returns it with an explanation from its `contradictions` query (chapter 9, section 9.12). Only the detection-time value is a recorded fact.

**Preconditions.** No unresolved Contradiction with the same members and conflict type exists.

**Effects.** The model-service moves member Claims to `contested` (`ClaimRevised`); the discovery-service raises one Gap of kind `contradiction` (or `misconception` for stance-claim); the reflection-service re-evaluates Beliefs on members; the identity-service shows stance-claim conflicts in the learner model.

**Causation.** The proposal, or the event whose incremental detection found it.

Example (committed as seq 20772), confirming seq 20770:

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020770",
  "disclosure": "personal",
  "occurred_at": 1794100300000,
  "payload": {
    "conflict_type": "inferential",
    "contradiction": "@self",
    "detected_by_rule": "model-judgement-confirmed",
    "explanation": {
      "id": "@self:explanation",
      "inputs": [
        {"from": "dla.pat-01/claim/0000003502", "name": "p_member_1", "value": "9/10"},
        {"from": "dla.pat-01/claim/0000020707", "name": "p_member_2", "value": "5/8"},
        {"from": "dla.pat-01/claim/0000020707", "name": "centrality", "value": "1/5"}
      ],
      "operator": "contradiction_severity_v1",
      "parameters": {"policy_version": "reflection-policy@3"},
      "result": "1/8",
      "steps": [{"inputs": ["p_member_1", "p_member_2", "centrality"], "note": "min(9/10, 5/8) x 1/5", "op": "severity", "result": "1/8"}],
      "value_of": "dla.pat-01/contradiction/0000020772#severity"
    },
    "members": ["dla.pat-01/claim/0000003502", "dla.pat-01/claim/0000020707"],
    "proposal": "dla.pat-01/event/0000020770",
    "severity": "1/8"
  },
  "producer": {"instance": "rs-1", "service": "reflection-service"},
  "producer_event_key": "reflection-service/rs-1.e1/000000005543",
  "provenance": {"explanation": "@self:explanation", "model_calls": ["dla.pat-01/event/0000020769"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020770"]},
  "subjects": ["@self", "dla.pat-01/claim/0000003502", "dla.pat-01/claim/0000020707", "dla.pat-01/person/0000000214"],
  "type": "ContradictionDetected",
  "type_version": "1.0"
}
```

### 4.7.2 `ContradictionResolved`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | reflection-service |
| Default subscribers | model-service, trust-service, discovery-service, reflection-service, identity-service |
| Disclosure default | `public` |
| Creates / changes | sets a Contradiction's `resolution` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `contradiction` | ElementRef<contradiction> | R | |
| `resolution` | Contradiction `resolution` | R | Ontology chapter 3, section 3.6.4. |
| `rationale` | {ElementRef} | R | Evidence, Claims or reviewer decisions behind it. |
| `kept` | {ElementRef<claim\|stance>} | O | Members that stand. |
| `rejected` | {ElementRef<claim\|stance>} | O | For `one_rejected`. |
| `reviewer_decision` | ElementRef<event> | O | |

**EVT-EPI-13.** A stance-claim Contradiction involving a learner MUST be resolved only by a change of the learner's Stance or by the DLA revising its own position; the reflection-service MUST NOT resolve it `one_rejected` against the learner on its own authority (Ontology chapter 3, section 3.6.4).

**Preconditions.** The Contradiction is unresolved.

**Effects.** The model-service returns kept Claims to `active` and retires rejected ones (`ClaimRetired`, reason `rejected`); the reflection-service revises Beliefs and publishes `TrustObserved` (negative, ability) for claimants of rejected Claims; the trust-service runs a triggered review; the discovery-service resolves the Gap.

**Causation.** The evidence or decision that settled it.

Example (committed as seq 20860): Ama revises their Stance after the next tutorial; the reflection-service resolves the Contradiction in favour of the Java 8 Claim. Ama's Claim is not retired (Ama did assert it, and it records their earlier view); only the DLA's Belief rejects it.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020858",
  "disclosure": "personal",
  "occurred_at": 1794112000000,
  "payload": {
    "contradiction": "dla.pat-01/contradiction/0000020772",
    "kept": ["dla.pat-01/claim/0000003502"],
    "rationale": ["dla.pat-01/event/0000020858", "dla.pat-01/evidence/0000003510"],
    "resolution": "one_rejected"
  },
  "producer": {"instance": "rs-1", "service": "reflection-service"},
  "producer_event_key": "reflection-service/rs-1.e1/000000005570",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020858"]},
  "subjects": ["dla.pat-01/claim/0000003502", "dla.pat-01/contradiction/0000020772", "dla.pat-01/person/0000000214"],
  "type": "ContradictionResolved",
  "type_version": "1.0"
}
```

The resolution satisfies EVT-EPI-13: event 20858 is the `StanceRevised` in which Ama's own position changed, so the learner's Stance, not the DLA's authority, closed the conflict.
