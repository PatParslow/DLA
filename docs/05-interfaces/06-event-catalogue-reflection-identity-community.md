# Chapter 6: Event Catalogue: Reflection, Identity and Community

This chapter specifies the events of the reflective and social layers: review completion (used by every owner), self-predictions, the self model and learner models, Persons, Organisations and Roles, and the community-service's Communities and Participation. Entries follow chapter 3, section 3.1. Clauses are numbered `EVT-RIC-nn`.

## 6.1 Rules common to this chapter

The events here describe people and the DLA itself more directly than any others: what the DLA believes a learner understands, which roles a person enacts in which community, what the DLA predicted about its own teaching and whether it was right. Three rules follow from that.

**EVT-RIC-01.** An event in this chapter that names a person in any payload field MUST be at least `personal`, whatever the type's default, and an event that concerns a person who is not a consenting principal MUST NOT be published at all, except `PersonProposed`, `PersonRecorded` and `OrganisationRecorded` for the attribution of Claims (Ontology chapter 2, section 2.1.1) and pseudonymous community statistics.

**EVT-RIC-02.** Self-model events (`IdentityRevised`, `SelfPredictionMade`, `SelfPredictionChecked`) describe functional capabilities, records and configuration. No payload field, enumeration value or free-text field of these events may assert or imply subjective experience, feelings or awareness on the DLA's part (ADR-013; ADD chapter 11, section 11.6). The identity-service MUST reject an `IdentityRevisionProposed` whose content does so, with reason `kind_rule_failed`.

**EVT-RIC-03.** Community-level events MUST NOT carry the identity of any participant who is not a consenting principal. Such participants appear only as counts or as channel-scoped pseudonyms (EVT-OBS-16).

## 6.2 Review and self-prediction events

### 6.2.1 `ReviewCompleted`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-service, trust-service, goal-service, discovery-service, reflection-service, identity-service, community-service, policy-service |
| Default subscribers | agenda-service, reflection-service; routed to the producer |
| Disclosure default | `internal` (`personal` when findings name a person) |
| Creates / changes | the state changes listed in `state_changes`, all on elements the producer owns |

Every owner reviews its own elements (Ontology chapter 7; README, Additions). `ReviewCompleted` closes a review item: it says what was reviewed, which of the producer's own elements changed state as a direct result of the review (a Claim judged stable), and what was found that others should act on (findings). Changes that have their own event types (a `ConfidenceUpdated` after review, a `TrustReviewed` decay) are published as those types with the review's dispatch as causation; `state_changes` is only for transitions that no other type records, chiefly `active` → `stable` for Claims.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `review_kind` | `claim-review` \| `trust-review` \| `goal-review` \| `identity-review` \| `reflection-sweep` \| `community-window` \| `policy-review` \| `retention-review` | R | |
| `item` | ElementRef<event> | O | The agenda item. |
| `scope` | string | R | What was reviewed, at most 256 characters. |
| `elements_reviewed` | integer | R | |
| `state_changes` | [StateChange] | O | `{"element": ElementRef, "from": string, "to": string, "rule": string}`, at most 64; more go to further `ReviewCompleted` events for the same item. |
| `findings` | [Finding] | O | Findings for others. |
| `activity` | ElementRef<activity> | O | The review's Activity (a `reflection-cycle` for sweeps). |
| `explanation` | ExplanationRecord | O | Required when `state_changes` is present: the criteria met. |

**Finding:**

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `finding_kind` | `contradictions-found` \| `stale-claims` \| `consolidation-candidates` \| `trust-anomaly` \| `goal-conflict` \| `concentration` \| `uncheckable-predictions` \| `self-model-static` \| `quiet-period-violation` \| `other` | R | |
| `about` | {ElementRef} | R | |
| `note` | string | R | At most 1,024 characters. |
| `statistics` | object | O | Kind-specific values. For `concentration` (Volume 7, chapter 6, section 6.8.3): `top3_share` (Rational, share of label uses taken by the three most used labels), `effective_labels` (Rational, inverse Simpson index), `suggestion_following_share` (Rational, share of new uses that follow a DLA suggestion), `window_series` (array of `{"window_start": integer, "top3_share": Rational, "effective_labels": Rational}`). |

**EVT-RIC-04.** The sequencer MUST reject a `ReviewCompleted` whose `state_changes` names an element the producer does not own (reason `not_owner`). A reviewing service that wants another owner's element changed reports a finding or publishes the appropriate proposal; it never lists the change itself.

**Preconditions.** The review item was dispatched to the producer (or the review is incremental and has no item).

**Effects.** The agenda-service records the review against its item and schedules the next review of the same scope. The reflection-service acts on findings (re-scoring gaps, adding exploration bonuses, proposing consolidations).

**Causation.** The `AgendaItemDispatched`.

Example (committed as seq 20978): the nightly reflection sweep after week 15 of term finds suggestion-driven narrowing in the first-year study group's recursion vocabulary, and a probe exercise offered during a learner's declared quiet period.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020972",
  "correlation_id": "agd-0000020972",
  "disclosure": "personal",
  "occurred_at": 1794143394140,
  "payload": {
    "activity": "dla.pat-01/activity/0000020973",
    "elements_reviewed": 1284,
    "findings": [
      {"about": ["dla.pat-01/community/0000019904", "dla.pat-01/concept/0000000880"], "finding_kind": "concentration", "note": "Recursion vocabulary in the study group has narrowed over four windows; most new uses follow the DLA's own 'unwinding' explanation.", "statistics": {"effective_labels": "13/5", "suggestion_following_share": "7/10", "top3_share": "17/20", "window_series": [{"effective_labels": "31/5", "top3_share": "11/20", "window_start": 1792368000000}, {"effective_labels": "13/5", "top3_share": "17/20", "window_start": 1794182400000}]}},
      {"about": ["dla.pat-01/method/0000000623", "dla.pat-01/person/0000000221"], "finding_kind": "quiet-period-violation", "note": "A probe-learner step was offered to Chen during a declared exam week; the offer was declined."}
    ],
    "item": "dla.pat-01/event/0000020972",
    "review_kind": "reflection-sweep",
    "scope": "Claims, Stances and community vocabulary changed since sweep agd-0000020630"
  },
  "producer": {"instance": "rs-1", "service": "reflection-service"},
  "producer_event_key": "reflection-service/rs-1.e1/000000005600",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020972"]},
  "subjects": ["dla.pat-01/community/0000019904", "dla.pat-01/concept/0000000880", "dla.pat-01/method/0000000623", "dla.pat-01/person/0000000221"],
  "type": "ReviewCompleted",
  "type_version": "1.0"
}
```

A model-service claim review that finds a Claim's projected probability steady within 1/20 over three reviews publishes `ReviewCompleted` with `"state_changes": [{"element": "dla.pat-01/claim/0000003120", "from": "active", "rule": "stability-3-reviews", "to": "stable"}]` and an explanation listing the three probabilities; that is the event that performs the `active → stable` transition of Ontology Figure 7.1.

### 6.2.2 `SelfPredictionMade`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | reflection-service |
| Default subscribers | agenda-service, reflection-service, identity-service |
| Disclosure default | `internal` (`personal` when it concerns a learner-facing act) |
| Creates / changes | creates a self-prediction record (`@self:event`), owned by the reflection-service |

Self-predictions are owned by the reflection-service, which makes and checks them all (ADD chapter 8, section 8.4.4). A self-prediction record is not an ontology element: like an agenda item it is identified by its creating event. The prediction's proposition also enters the knowledge model as a Claim of modality `prediction` with the DLA as claimant: the reflection-service publishes a `ClaimProposed` (purpose `self-model`) after this event, citing it in `provenance.source_events`, so that prediction-outcome contradictions can be detected and the capability Claim can be evidenced. The Claim belongs to the model-service, like every Claim; the prediction record, its check condition and its check belong to the reflection-service.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `prediction` | ElementRef<event> | R | `@self:event`. |
| `prediction_kind` | `teaching-act` \| `investigation` \| `extraction` \| `planning` | R | ADD chapter 8, section 8.4.4. |
| `proposition` | Proposition | R | The prediction. |
| `domain` | ElementRef<concept\|role> | R | The self-trust domain the check bears on. |
| `check` | object | R | `{"condition": string, "observable": string, "check_at": integer}`: the condition, the observation that decides it, and the latest check time. |
| `about` | {ElementRef} | R | (subject where a person) |
| `capability_claim` | ElementRef<claim> | O | The capability Claim the outcome will be evidence for. |
| `requested_by` | string | O | `identity-service` when requested through `AgendaItemRequested` (`self-prediction` item). |

**EVT-RIC-05.** A self-prediction MUST be checkable from observations the DLA collects anyway; the reflection-service MUST NOT make a prediction whose `observable` would require asking a person something solely to check the prediction (ADD chapter 8, section 8.4.4).

**Effects.** The agenda-service schedules a `self-prediction-check` at `check.check_at`; the reflection-service watches for the observable earlier; the identity-service lists the prediction in the self model.

**Causation.** The event at which the prediction point was reached (the response plan's decision, an `InvestigationPlanned`, a `ModelCallCompleted` for extraction).

Example (committed as seq 20524): before replying to Ben, the DLA predicts the outcome of the exercise it will offer.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020523",
  "correlation_id": "act-0000020510",
  "disclosure": "personal",
  "occurred_at": 1794049270000,
  "payload": {
    "about": ["dla.pat-01/concept/0000000903", "dla.pat-01/person/0000000219"],
    "capability_claim": "dla.pat-01/claim/0000009120",
    "check": {"check_at": 1794050100000, "condition": "Ben's answer to exercise aliasing-2 is marked correct before the Activity ends.", "observable": "InteractionOutcomeObserved about the offer, in activity 0000020510"},
    "domain": "dla.pat-01/concept/0000000903",
    "prediction": "@self:event",
    "prediction_kind": "teaching-act",
    "proposition": {"lang": "en", "text": "After the reference-semantics explanation, Ben will answer exercise aliasing-2 correctly."}
  },
  "producer": {"instance": "rs-1", "service": "reflection-service"},
  "producer_event_key": "reflection-service/rs-1.e1/000000005501",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020523"]},
  "subjects": ["dla.pat-01/concept/0000000903", "dla.pat-01/person/0000000219"],
  "type": "SelfPredictionMade",
  "type_version": "1.0"
}
```

`claim/0000009120` is `can(self, explain, concept/object-reference-semantics)`. The check time is the end of the tutorial; the check actually happened earlier, when the outcome arrived (chapter 3, section 3.4.8).

### 6.2.3 `SelfPredictionChecked`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | reflection-service |
| Default subscribers | reflection-service, identity-service |
| Disclosure default | `internal` (as for the prediction) |
| Creates / changes | closes the self-prediction record |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `prediction` | ElementRef<event> | R | The `SelfPredictionMade`. |
| `contract_check` | ElementRef<event> | R | The `ContractChecked` holding the comparison details. |
| `outcome_source` | object | R | `{"event": ElementRef<event>, "kind": "instrument" \| "person" \| "measurement"}`: the admissible outcome the prediction was checked against (Ontology chapter 6, section 6.2.2). Never an event recording the DLA's own judgement in the tested capability. For `uncheckable`, the observable that was expected. |
| `result` | `correct` \| `incorrect` \| `uncheckable` | R | |
| `domain` | ElementRef<concept\|role> | R | |
| `follow_up` | object | R | `{"trust_outcome": "positive" \| "negative" \| "none", "evidence_direction": "supports" \| "refutes" \| "none"}`: what the reflection-service will publish next. An `uncheckable` prediction yields negative self-trust evidence in the prediction-making domain (ADD chapter 8, section 8.4.2). |

**Effects.** The reflection-service publishes `TrustObserved` (self-trust in `domain`, cause kind `self-prediction`) and `EvidenceProposed` (kind `self-prediction-check`) for the capability Claim. The identity-service updates the self model's recent prediction record.

**Causation.** The `ContractChecked`.

Example (committed as seq 20539):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020536",
  "correlation_id": "act-0000020510",
  "disclosure": "personal",
  "occurred_at": 1794049403500,
  "payload": {
    "contract_check": "dla.pat-01/event/0000020536",
    "domain": "dla.pat-01/concept/0000000903",
    "follow_up": {"evidence_direction": "supports", "trust_outcome": "positive"},
    "outcome_source": {"event": "dla.pat-01/event/0000020533", "kind": "person"},
    "prediction": "dla.pat-01/event/0000020524",
    "result": "correct"
  },
  "producer": {"instance": "rs-1", "service": "reflection-service"},
  "producer_event_key": "reflection-service/rs-1.e1/000000005507",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020536"]},
  "subjects": ["dla.pat-01/concept/0000000903", "dla.pat-01/event/0000020524", "dla.pat-01/person/0000000219"],
  "type": "SelfPredictionChecked",
  "type_version": "1.0"
}
```

The outcome is Ben's own recorded answer (seq 20533), an admissible outcome of kind `person`. Ben is named in `subjects` though no payload field names Ben, because the prediction the event closes is about Ben; erasure of Ben's data must find it.

## 6.3 Identity events

The identity-service owns Persons, Organisations, Roles, `enacts_role` Relationships (identity strands), learners' Stances, and the assemblies of the self model and learner models (ADD chapter 5, Table 5.2, as extended in chapter 8, section 8.6). Most of what a model contains is held as other services' elements (Claims about the learner, the learner's Goals); the identity-service's own events record the assembly: which components exist, what changed, and why.

### 6.3.1 `IdentityRevisionProposed`

| Attribute | Value |
|-----------|-------|
| Category | `proposal` |
| Producers | reflection-service, interaction-service, perception-gateway, community-service |
| Default subscribers | identity-service |
| Disclosure default | `internal` (`personal` for learner models) |
| Creates / changes | nothing; on acceptance `IdentityRevised` or `LearnerModelRevised` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `model` | `self` \| `learner` | R | |
| `person` | ElementRef<person> | O | (subject) Required for `learner`. |
| `component` | `capability` \| `limitation` \| `interest` \| `value` \| `operating-state` \| `identity-strand` \| `preference` \| `narrative` \| `reasoning-access` \| `rectification` | R | Ontology chapter 6, sections 6.2.1 and 6.3.1. |
| `change` | object | R | Component-specific: for `reasoning-access`, `{"component": string, "reasoning_access": "transparent" \| "opaque"}`; for `rectification`, the corrected field and value; for `narrative`, `{"summary_claim": PendingRef}`. |
| `rationale` | {ElementRef} | R | |
| `expected_revision` | integer | O | |

**Effects.** None until a fate.

Example (committed as seq 20812): the reflection-service proposes that the self model record a limitation in extracting Claims from lecture slides, after the extraction contract's rejection rate for slides rose and the self-knowledge gap `gap/0000019922` was accepted.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000020810",
  "disclosure": "internal",
  "occurred_at": 1794109862140,
  "payload": {
    "change": {"capability": "extract-claims", "scope": "document-type/lecture-slides", "status": "limited"},
    "component": "limitation",
    "model": "self",
    "rationale": ["dla.pat-01/event/0000020810", "dla.pat-01/gap/0000019922"]
  },
  "producer": {"instance": "rs-1", "service": "reflection-service"},
  "producer_event_key": "reflection-service/rs-1.e1/000000005560",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020810"]},
  "subjects": ["dla.pat-01/dla/0000000001", "dla.pat-01/gap/0000019922"],
  "type": "IdentityRevisionProposed",
  "type_version": "1.0"
}
```

### 6.3.2 `IdentityRevised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | identity-service |
| Default subscribers | interaction-service, reflection-service, identity-service |
| Disclosure default | `internal` |
| Creates / changes | modifies the self model assembly and the self `dla` element |

The self model's contents are mostly Claims (capabilities, limitations, interests, values, operating state) owned by the model-service. The identity-service records operating-state and narrative Claims by publishing `ClaimProposed` with purpose `self-model`, and records in `IdentityRevised` the assembly change that links them, together with the components that are its own: identity strands of the self, reasoning-access settings, and the self element's entity fields, including the federation pin and key epoch recorded after an `IdentityTransitionRecorded` (Volume 7, chapter 2, section 2.1.1).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `component` | as in `IdentityRevisionProposed` \| `identity` | R | `identity` for the self element's own fields. |
| `changes` | [object] | R | `{"element": ElementRef, "field": string, "from": any, "to": any}` per change. |
| `reasoning_access` | object | O | For `reasoning-access`: `{"component": string, "setting": "transparent" \| "opaque"}` (ADD chapter 11, section 11.7.2). |
| `reason` | `proposal` \| `quarterly-review` \| `operating-state` \| `federation-identity` | R | |
| `proposal` | ElementRef<event> | O | |
| `explanation` | ExplanationRecord | O | |

**EVT-RIC-06.** Every change of a component's reasoning-access setting MUST be recorded by `IdentityRevised`, so that what the DLA's reasoning could see of itself at any sequence number is recoverable from the log and auditable.

**Effects.** The interaction-service uses the revised self model when describing the DLA's capabilities and when deciding which self-model components phrasing may refer to.

**Causation.** The proposal, review item or `IdentityTransitionRecorded`.

Example (committed as seq 31002): after the federation-gateway records the DLA's genesis identity (chapter 7, section 7.5.1, seq 31000), the identity-service records the pin on the self element.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000031000",
  "disclosure": "internal",
  "occurred_at": 1796168242140,
  "payload": {
    "changes": [{"element": "dla.pat-01/dla/0000000001", "field": "external_refs", "from": [], "to": [{"scheme": "dla-pin", "value": "7c4e9a12d0b35f68e21a94c07bd3f5e86a1c29d4b7e03f5a8c6d12e9f40b7a35"}, {"scheme": "dla-epoch", "value": "1"}]}],
    "component": "identity",
    "reason": "federation-identity"
  },
  "producer": {"instance": "ids-1", "service": "identity-service"},
  "producer_event_key": "identity-service/ids-1.e1/000000005110",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000031000"]},
  "subjects": ["dla.pat-01/dla/0000000001"],
  "type": "IdentityRevised",
  "type_version": "1.0"
}
```

### 6.3.3 `LearnerModelRevised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | identity-service |
| Default subscribers | interaction-service, discovery-service, identity-service |
| Disclosure default | `personal` |
| Creates / changes | modifies a learner model assembly |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `learner` | ElementRef<person> | R | (subject) |
| `reason` | `monthly-review` \| `contest` \| `rectification` \| `incremental` \| `consent-change` | R | |
| `components` | [object] | R | `{"component": string, "added": {ElementRef} (O), "removed": {ElementRef} (O)}`. |
| `summary` | object | R | `{"strengths": {ElementRef<claim>} (O), "to_work_on": {ElementRef<gap\|claim>} (O), "open_misconceptions": {ElementRef<contradiction>} (O), "strands_changed": {ElementRef<relationship>} (O)}`: the open learner model's summary view (ADD chapter 9, section 9.3.1). |
| `stale_inferences` | {ElementRef<stance>} | O | Inferred Stances past the confirmation threshold, flagged for a light-touch probe. |
| `cause` | ElementRef<event> | R | |

Example (committed as seq 21010): Ama's monthly review.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000021006",
  "correlation_id": "agd-0000021006",
  "disclosure": "personal",
  "occurred_at": 1794149858140,
  "payload": {
    "cause": "dla.pat-01/event/0000021006",
    "components": [{"added": ["dla.pat-01/claim/0000016022"], "component": "competence"}, {"added": ["dla.pat-01/goal/0000020693"], "component": "goals"}],
    "learner": "dla.pat-01/person/0000000214",
    "reason": "monthly-review",
    "summary": {"strengths": ["dla.pat-01/claim/0000016022"], "to_work_on": ["dla.pat-01/gap/0000018105"]}
  },
  "producer": {"instance": "ids-1", "service": "identity-service"},
  "producer_event_key": "identity-service/ids-1.e1/000000003520",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000021006"]},
  "subjects": ["dla.pat-01/person/0000000214"],
  "type": "LearnerModelRevised",
  "type_version": "1.0"
}
```

### 6.3.4 `LearnerModelContested`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | interaction-service |
| Default subscribers | reflection-service, identity-service |
| Disclosure default | `personal` |
| Creates / changes | nothing; the identity-service converts it to evidence or a revision |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `learner` | ElementRef<person> | R | (subject) Who contests; must be the data subject of the element. |
| `element` | ElementRef<claim\|stance\|goal> | R | What is contested. |
| `contest_kind` | `disagree` \| `correct-fact` \| `withdraw-stance` \| `explain-more` | R | |
| `statement` | string | R | The learner's words, at most 4,096 characters. |
| `activity` | ElementRef<activity> | R | The open-learner-model session. |

**EVT-RIC-07.** The identity-service MUST answer every contest with at least one recorded consequence (testimony `EvidenceProposed`, a `StanceRevised`, a `LearnerModelRevised` with reason `contest`, or a probe proposal) and MUST make the outcome visible to the learner, whatever it is (ADD chapter 9, section 9.3.3).

Example (committed as seq 21020): Ben contests the inferred Stance that they accept copy-on-assignment.

```json
{
  "actor": "dla.pat-01/person/0000000219",
  "category": "observation",
  "correlation_id": "act-0000021018",
  "disclosure": "personal",
  "occurred_at": 1794151878140,
  "payload": {
    "activity": "dla.pat-01/activity/0000021018",
    "contest_kind": "withdraw-stance",
    "element": "dla.pat-01/stance/0000020523",
    "learner": "dla.pat-01/person/0000000219",
    "statement": "I only thought that for a minute in the tutorial. I know b = a copies the reference now."
  },
  "producer": {"instance": "is-1", "service": "interaction-service"},
  "producer_event_key": "interaction-service/is-1.e1/000000009040",
  "provenance": {"origin": "observed", "sources": ["dla.pat-01/person/0000000219"]},
  "subjects": ["dla.pat-01/person/0000000219", "dla.pat-01/stance/0000020523"],
  "type": "LearnerModelContested",
  "type_version": "1.0"
}
```

### 6.3.5 `PersonProposed`

| Attribute | Value |
|-----------|-------|
| Category | `proposal` |
| Producers | perception-gateway, interaction-service, community-service, federation-gateway, model-service |
| Default subscribers | identity-service |
| Disclosure default | `personal` |
| Creates / changes | nothing; on acceptance `PersonRecorded` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `display_name` | string | R | |
| `aliases` | [string] | O | |
| `external_refs` | [ExternalRef] | O | `email-hash`, `institution-user`, `orcid`, `dla-pseudonym` (Volume 7). |
| `mention` | object | O | `{"text": string, "event": ElementRef<event>}`: where the person was mentioned. |
| `principal_candidate` | boolean | O | `true` for enrolment. Default `false`. |
| `same_as_candidates` | {ElementRef<person>} | O | Existing Persons who may be the same; the identity-service proposes `same_as`, never merges (Ontology chapter 2, section 2.4). |

Example (committed as seq 21030): the owner enrols Eli on the module.

```json
{
  "actor": "dla.pat-01/person/0000000203",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000021028",
  "disclosure": "personal",
  "occurred_at": 1794153898140,
  "payload": {
    "display_name": "Eli",
    "external_refs": [{"scheme": "institution-user", "value": "u2611043"}],
    "principal_candidate": true
  },
  "producer": {"instance": "is-1", "service": "interaction-service"},
  "producer_event_key": "interaction-service/is-1.e1/000000009052",
  "provenance": {"origin": "proposed", "source_events": ["dla.pat-01/event/0000021028"], "sources": ["dla.pat-01/person/0000000203"]},
  "subjects": ["dla.pat-01/person/0000000203"],
  "type": "PersonProposed",
  "type_version": "1.0"
}
```

### 6.3.6 `PersonRecorded`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | identity-service |
| Default subscribers | perception-gateway, interaction-service, policy-service, model-service, trust-service, identity-service, community-service; routed to the proposer |
| Disclosure default | `personal` |
| Creates / changes | creates a Person (`@self`) |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `person` | ElementRef<person> | R | `@self`. |
| `display_name` | string | R | |
| `aliases` | [string] | O | |
| `external_refs` | [ExternalRef] | O | |
| `is_principal` | boolean | R | `false` until consent is recorded; becomes `true` by `EntityRevised` with `consent_ref`. |
| `consent_ref` | ElementRef<event> | N | |
| `contact_channels` | [string] | O | |
| `proposal` | ElementRef<event> | N | |

**Effects.** The Person becomes available as claimant, source, holder and trustee. The interaction-service starts the consent flow for principal candidates (ADD chapter 9, section 9.1).

Example (committed as seq 21032):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000021030",
  "disclosure": "personal",
  "occurred_at": 1794154302140,
  "payload": {
    "consent_ref": null,
    "display_name": "Eli",
    "external_refs": [{"scheme": "institution-user", "value": "u2611043"}],
    "is_principal": false,
    "person": "@self",
    "proposal": "dla.pat-01/event/0000021030"
  },
  "producer": {"instance": "ids-1", "service": "identity-service"},
  "producer_event_key": "identity-service/ids-1.e1/000000003531",
  "provenance": {"origin": "proposed", "source_events": ["dla.pat-01/event/0000021030"], "sources": ["dla.pat-01/person/0000000203"]},
  "subjects": ["@self"],
  "type": "PersonRecorded",
  "type_version": "1.0"
}
```

### 6.3.7 `OrganisationRecorded`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | identity-service |
| Default subscribers | perception-gateway, model-service, trust-service, identity-service, community-service; routed to the proposer |
| Disclosure default | `public` |
| Creates / changes | creates an Organisation (`@self`) |

Organisations had no owner or creating event in the canonical catalogue; the identity-service owns them with Persons and Roles (README, Additions).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `organisation` | ElementRef<organisation> | R | `@self`. |
| `display_name` | string | R | |
| `org_type` | `university` \| `department` \| `office` \| `publisher` \| `standards-body` \| `company` \| `other` | R | |
| `parent` | ElementRef<organisation> | O | |
| `aliases` | [string] | O | |
| `external_refs` | [ExternalRef] | O | |
| `proposal` | ElementRef<event> | N | `null` for bootstrap configuration. |

Example (committed as seq 141): the registry office whose timetable feed appears in chapter 3, section 3.4.9, recorded from bootstrap configuration.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000000140",
  "disclosure": "public",
  "occurred_at": 1772445000000,
  "payload": {
    "display_name": "Academic Registry",
    "org_type": "office",
    "organisation": "@self",
    "parent": "dla.pat-01/organisation/0000000138",
    "proposal": null
  },
  "producer": {"instance": "ids-1", "service": "identity-service"},
  "producer_event_key": "identity-service/ids-1.e1/000000000012",
  "provenance": {"origin": "assigned", "source_events": ["dla.pat-01/event/0000000140"]},
  "subjects": ["@self", "dla.pat-01/organisation/0000000138"],
  "type": "OrganisationRecorded",
  "type_version": "1.0"
}
```

### 6.3.8 `RoleInferred`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | identity-service |
| Default subscribers | interaction-service, trust-service, identity-service, community-service |
| Disclosure default | `personal` |
| Creates / changes | may create a Role (`@self:role`); creates or revises an identity strand (`enacts_role` Relationship, `@self:relationship`) |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `role` | ElementRef<role> | R | Existing Role, or `@self:role`. |
| `new_role` | object | O | Required when `role` is `@self:role`: `{"display_name": string, "role_family": string, "behaviour_signature": string, "composite_of": {ElementRef<role>} (O)}`. |
| `strand` | ElementRef<relationship> | R | Existing strand, or `@self:relationship`. |
| `holder` | ElementRef<person\|dla> | R | (subject) |
| `context` | ElementRef<community\|activity> | R | |
| `opinion` | Opinion | R | |
| `recognised_by` | {ElementRef} | O | (subject where a person) |
| `self_identified` | boolean | N | |
| `evidence` | {ElementRef} | R | |
| `validity` | ValidityInterval | R | |
| `proposal` | ElementRef<event> | O | The community-service's `RelationshipProposed` (`enacts_role`). |
| `explanation` | ExplanationRecord | R | |

Example (committed as seq 30144), the case of chapter 1, section 1.5.1: Chen's consistent help with stack traces in the forum is recognised as a new Role.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000030141",
  "disclosure": "personal",
  "occurred_at": 1795994926140,
  "payload": {
    "context": "dla.pat-01/community/0000019904",
    "evidence": ["dla.pat-01/evidence/0000029950", "dla.pat-01/evidence/0000030020", "dla.pat-01/evidence/0000030101"],
    "explanation": {
      "id": "@self:explanation",
      "inputs": [{"from": "dla.pat-01/event/0000030141", "name": "recognition_events", "value": 3}],
      "operator": "role_signature_debug_helper",
      "parameters": {"policy_version": "community-policy@2"},
      "result": {"a": "1/2", "b": "3/5", "d": "0/1", "u": "2/5"},
      "value_of": "dla.pat-01/relationship/0000030144#opinion"
    },
    "holder": "dla.pat-01/person/0000000221",
    "new_role": {"behaviour_signature": "debug_helper_v1", "display_name": "debugging helper", "role_family": "learning"},
    "opinion": {"a": "1/2", "b": "3/5", "d": "0/1", "u": "2/5"},
    "proposal": "dla.pat-01/event/0000030141",
    "recognised_by": ["dla.pat-01/person/0000000214"],
    "role": "@self:role",
    "self_identified": null,
    "strand": "@self:relationship",
    "validity": {"valid_from": 1795390000000}
  },
  "producer": {"instance": "ids-1", "service": "identity-service"},
  "producer_event_key": "identity-service/ids-1.e1/000000004480",
  "provenance": {"explanation": "@self:explanation", "origin": "proposed", "source_events": ["dla.pat-01/event/0000030141"], "sources": ["dla.pat-01/community/0000019904"]},
  "subjects": ["@self:relationship", "@self:role", "dla.pat-01/community/0000019904", "dla.pat-01/person/0000000214", "dla.pat-01/person/0000000221"],
  "type": "RoleInferred",
  "type_version": "1.0"
}
```

## 6.4 Community events

The community-service owns Communities, Participation and Community Stances (as agreed with Volume 7; README, Additions). Its rule store holds the detection defaults (edge weights, internal share at least 1/2, match overlap at least 1/2, dissolution after six quiet windows, declared breaks, the `is_cop` evidence rule); Volume 7, chapter 5 is the reference for them.

**EVT-RIC-08.** Because one event creates at most one element of a kind (EVT-ENV-13), merges and splits are expressed as one event per affected Community: a merge revises the surviving Community (`CommunityRevised` with `predecessors`) and dissolves each absorbed one (`CommunityDissolved` with `successor`); a split creates each new Community with `CommunityDetected` carrying `predecessor`, and revises the original (`CommunityRevised` with `successors`). Participations move by `ParticipationRevised`, one per participant.

### 6.4.1 `CommunityProposed`

| Attribute | Value |
|-----------|-------|
| Category | `proposal` |
| Producers | community-service (its own detection, EVT-EPI-02 applies where a model call contributed), federation-gateway (hub statistics) |
| Default subscribers | community-service |
| Disclosure default | `community` |
| Creates / changes | nothing; on acceptance `CommunityDetected` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `principals` | {ElementRef<person\|dla>} | O | (subject) Consenting principals among the candidate's participants. |
| `pseudonymous_count` | integer | R | Other participants, counted only. |
| `domain` | {ElementRef<concept>} | R | |
| `windows` | integer | R | Consecutive windows the candidate persisted. |
| `signals` | object | R | Signal values (interaction density, shared objects, shared tools, vocabulary convergence, mutual trust, role differentiation, persistence), each a Rational. |
| `labels` | [string] | O | Names participants use. |
| `predecessor` | ElementRef<community> | O | For a split within the same observation context. |
| `channel_consent` | ElementRef<event> | R | The `ConsentRecorded` for the observed channel's community agreement (Volume 7, chapter 5, section 5.1.1). It also identifies the observation context: detection runs separately per context (Volume 7, chapter 5, section 5.2). |

Example (committed as seq 21096): in the interfaces lab's observed channel (a context separate from the module forum), three consenting learners and two others persist as a cluster for three weekly windows.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000021094",
  "correlation_id": "agd-0000021090",
  "disclosure": "personal",
  "occurred_at": 1794167230140,
  "payload": {
    "channel_consent": "dla.pat-01/event/0000012234",
    "domain": ["dla.pat-01/concept/0000000917"],
    "labels": ["interfaces crew"],
    "principals": ["dla.pat-01/person/0000000214", "dla.pat-01/person/0000000221", "dla.pat-01/person/0000000224"],
    "pseudonymous_count": 2,
    "signals": {"interaction_density": "3/5", "mutual_trust": "1/2", "persistence": "1/1", "role_differentiation": "2/5", "shared_objects": "4/5", "shared_tools": "7/10", "vocabulary_convergence": "1/2"},
    "windows": 3
  },
  "producer": {"instance": "cs-1", "service": "community-service"},
  "producer_event_key": "community-service/cs-1.e1/000000002301",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000021094"]},
  "subjects": ["dla.pat-01/person/0000000214", "dla.pat-01/person/0000000221", "dla.pat-01/person/0000000224"],
  "type": "CommunityProposed",
  "type_version": "1.0"
}
```

### 6.4.2 `CommunityDetected`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | community-service |
| Default subscribers | interaction-service, policy-service, trust-service, discovery-service, identity-service, community-service |
| Disclosure default | `community` |
| Creates / changes | creates a Community (`@self`), phase `emerging` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `community` | ElementRef<community> | R | `@self`. |
| `labels` | [string] | O | |
| `domain` | {ElementRef<concept>} | R | |
| `practices` | {ElementRef<concept>} | O | |
| `cohesion` | Opinion | R | |
| `is_cop` | Opinion | R | |
| `phase` | `emerging` | R | |
| `related_organisations` | {ElementRef<organisation>} | O | |
| `predecessor` | ElementRef<community> | O | For a split. |
| `proposal` | ElementRef<event> | R | |
| `explanation` | ExplanationRecord | R | The detection basis (Ontology chapter 6, section 6.6.2). |

**Effects.** Participants receive Participations by following `ParticipationRevised` events. The trust-service may hold community trust; the policy-service applies community disclosure rules; the identity-service uses the Community as a strand context.

Example (committed as seq 21098):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000021096",
  "correlation_id": "agd-0000021090",
  "disclosure": "community",
  "occurred_at": 1794167634140,
  "payload": {
    "cohesion": {"a": "1/2", "b": "1/2", "d": "1/10", "u": "2/5"},
    "community": "@self",
    "domain": ["dla.pat-01/concept/0000000917"],
    "explanation": {
      "id": "@self:explanation",
      "inputs": [{"from": "dla.pat-01/event/0000021096", "name": "signals", "value": {"interaction_density": "3/5", "persistence": "1/1"}}],
      "operator": "community_detection_v1",
      "parameters": {"min_participants": 3, "min_windows": 3, "policy_version": "community-policy@2"},
      "result": "detected",
      "value_of": "dla.pat-01/community/0000021098#cohesion"
    },
    "is_cop": {"a": "1/2", "b": "1/5", "d": "1/10", "u": "7/10"},
    "labels": ["interfaces crew"],
    "phase": "emerging",
    "proposal": "dla.pat-01/event/0000021096",
    "related_organisations": ["dla.pat-01/organisation/0000000139"]
  },
  "producer": {"instance": "cs-1", "service": "community-service"},
  "producer_event_key": "community-service/cs-1.e1/000000002302",
  "provenance": {"explanation": "@self:explanation", "origin": "proposed", "source_events": ["dla.pat-01/event/0000021096"]},
  "subjects": ["@self"],
  "type": "CommunityDetected",
  "type_version": "1.0"
}
```

### 6.4.3 `CommunityRevised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | community-service |
| Default subscribers | interaction-service, policy-service, trust-service, discovery-service, identity-service, community-service |
| Disclosure default | `community` |
| Creates / changes | modifies a Community; phase transitions other than to `dissolved` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `community` | ElementRef<community> | R | |
| `changes` | object | O | `labels`, `domain`, `practices`, `repertoire`, `norms`, `related_organisations`. |
| `phase` | `emerging` \| `active` \| `declining` | R | |
| `previous_phase` | Community `phase` | R | |
| `cohesion`, `is_cop` | Opinion | O | |
| `predecessors` | {ElementRef<community>} | O | Communities merged into this one. |
| `successors` | {ElementRef<community>} | O | Communities split from this one. |
| `window` | integer | R | Start of the window computed. |
| `explanation` | ExplanationRecord | R | |

Example (committed as seq 21099): the original study group records the split.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000021098",
  "correlation_id": "agd-0000021090",
  "disclosure": "community",
  "occurred_at": 1794167836140,
  "payload": {
    "community": "dla.pat-01/community/0000019904",
    "explanation": {
      "id": "@self:explanation",
      "inputs": [{"from": "dla.pat-01/event/0000021098", "name": "split_off", "value": "dla.pat-01/community/0000021098"}],
      "operator": "community_split_rule",
      "parameters": {"min_internal_share": "1/2", "policy_version": "community-policy@2"},
      "result": "active",
      "value_of": "dla.pat-01/community/0000019904#phase"
    },
    "phase": "active",
    "previous_phase": "active",
    "successors": ["dla.pat-01/community/0000021098"],
    "window": 1794182400000
  },
  "producer": {"instance": "cs-1", "service": "community-service"},
  "producer_event_key": "community-service/cs-1.e1/000000002303",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000021098"]},
  "subjects": ["dla.pat-01/community/0000019904", "dla.pat-01/community/0000021098"],
  "type": "CommunityRevised",
  "type_version": "1.0"
}
```

### 6.4.4 `CommunityDissolved`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | community-service |
| Default subscribers | interaction-service, policy-service, trust-service, discovery-service, identity-service, community-service |
| Disclosure default | `community` |
| Creates / changes | Community → `dissolved` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `community` | ElementRef<community> | R | |
| `reason` | `quiet` \| `merged` | R | `quiet`: signals below thresholds for the dissolution period (six windows, excluding declared breaks); `merged`: absorbed into `successor`. |
| `successor` | ElementRef<community> | O | Required for `merged`. |
| `last_active_window` | integer | R | |
| `explanation` | ExplanationRecord | R | |

**Effects.** Participations in the Community are closed by following `ParticipationRevised` events (or carried to the successor); the Community element and its history remain (Ontology chapter 6, section 6.6.3).

Example (committed as seq 21120): a summer reading circle falls silent.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000021116",
  "correlation_id": "agd-0000021116",
  "disclosure": "community",
  "occurred_at": 1794172078140,
  "payload": {
    "community": "dla.pat-01/community/0000011208",
    "explanation": {
      "id": "@self:explanation",
      "inputs": [{"from": "dla.pat-01/event/0000021116", "name": "quiet_windows", "value": 6}],
      "operator": "community_dissolution_rule",
      "parameters": {"policy_version": "community-policy@2", "quiet_windows": 6},
      "result": "dissolved",
      "value_of": "dla.pat-01/community/0000011208#phase"
    },
    "last_active_window": 1790553600000,
    "reason": "quiet"
  },
  "producer": {"instance": "cs-1", "service": "community-service"},
  "producer_event_key": "community-service/cs-1.e1/000000002320",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000021116"]},
  "subjects": ["dla.pat-01/community/0000011208"],
  "type": "CommunityDissolved",
  "type_version": "1.0"
}
```

### 6.4.5 `ParticipationRevised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | community-service |
| Default subscribers | interaction-service, trust-service, identity-service, community-service |
| Disclosure default | `personal` |
| Creates / changes | the first for a participant in a Community creates the Participation (`@self`); later ones change mode or close it |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `participation` | ElementRef<participation> | R | `@self` on creation. |
| `participant` | ElementRef<person\|dla> | R | (subject) A consenting principal. |
| `community` | ElementRef<community> | R | |
| `mode` | Participation `mode` | R | |
| `previous_mode` | Participation `mode` | N | `null` on creation. |
| `mode_opinion` | Opinion | R | |
| `signals` | object | R | Trust, participation, interaction, contribution, recognition, each a Rational. |
| `self_reported` | Participation `mode` | N | |
| `predecessor_participation` | ElementRef<participation> | O | When carried over from a split or merge. |
| `valid_to` | integer | O | Set when closing. |
| `explanation` | ExplanationRecord | R | |

Example (committed as seq 21102): Dara's Participation in the new Community, carried over from the original group.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000021098",
  "correlation_id": "agd-0000021090",
  "disclosure": "personal",
  "occurred_at": 1794168442140,
  "payload": {
    "community": "dla.pat-01/community/0000021098",
    "explanation": {
      "id": "@self:explanation",
      "inputs": [{"from": "dla.pat-01/event/0000021094", "name": "signals", "value": {"contribution": "3/5", "recognition": "2/5"}}],
      "operator": "participation_mode_rules",
      "parameters": {"policy_version": "community-policy@2"},
      "result": "contributor",
      "value_of": "dla.pat-01/participation/0000021102#mode"
    },
    "mode": "contributor",
    "mode_opinion": {"a": "1/2", "b": "1/2", "d": "0/1", "u": "1/2"},
    "participant": "dla.pat-01/person/0000000224",
    "participation": "@self",
    "predecessor_participation": "dla.pat-01/participation/0000019911",
    "previous_mode": null,
    "self_reported": null,
    "signals": {"contribution": "3/5", "interaction": "1/2", "participation": "7/10", "recognition": "2/5", "trust": "1/2"}
  },
  "producer": {"instance": "cs-1", "service": "community-service"},
  "producer_event_key": "community-service/cs-1.e1/000000002305",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000021098"]},
  "subjects": ["@self", "dla.pat-01/community/0000021098", "dla.pat-01/participation/0000019911", "dla.pat-01/person/0000000224"],
  "type": "ParticipationRevised",
  "type_version": "1.0"
}
```

Dara's earlier Participation in the original group (`participation/0000019911`) is closed by a separate `ParticipationRevised` with `valid_to`, so the trajectory stays continuous across the split through `predecessor_participation`.
