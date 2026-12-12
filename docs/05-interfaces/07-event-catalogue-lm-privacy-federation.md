# Chapter 7: Event Catalogue: Language Models, Privacy, Human Control and Federation

This chapter completes the catalogue with four groups of events at the DLA's boundaries: language-model calls and Claude escalation (the model-broker-service); consent, disclosure, erasure and retention (the policy-service); freeze, release, discard, rollback and reviewer decisions (the audit-service); and federation with peer DLAs (the federation-gateway, phase P7). Entries follow chapter 3, section 3.1. Clauses are numbered `EVT-LPF-nn`.

## 7.1 Rules common to this chapter

These events are where the DLA's obligations to people outside its own process set are discharged: what may be sent to an external model, what a person has agreed to, what a reviewer has commanded, what a peer has been told. Every one of them must be provable later to someone who was not present, which is why this chapter contains most of the signed events of EVT-ENV-24.

**EVT-LPF-01.** An event in this chapter that records a decision depending on a policy query (`may_disclose`, `may_record`, `may_observe`, `may_escalate`, `consent`) MUST record the query in `provenance.reads` with its `as_of` sequence number (EVT-TYP-08). A reviewer asking "why was this allowed?" is answered from the event and the policy state at `as_of`, never by re-running the query against today's policy.

**EVT-LPF-02.** No event in this chapter may carry the content of a `sensitive` element, except that `PrivacyRequestReceived`, `ConsentRecorded` and `DisclosureGranted` may name that a sensitive category exists in a person's data (without its content) so that the person's choices about it can be recorded.

## 7.2 Language-model events

Every language-model call is a request–response pair through the fabric (ADD chapter 6, section 6.6): the requester publishes `ModelCallRequested`, the broker performs the call in live mode and publishes `ModelCallCompleted`, and the requester converts the output into proposals. Escalation to Claude inserts `EscalationRequested`, a decision (`EscalationApproved` or `EscalationDenied`) and, when approved, `EscalationCompleted` before the final `ModelCallCompleted` (ADD chapter 10, section 10.8). Outputs are recorded once and never regenerated: replay reads the recorded output.

**Figure 7.1: An escalated call.**

```mermaid
sequenceDiagram
    participant DS as discovery-service
    participant ES as event-service
    participant MB as model-broker-service
    participant AU as audit-service
    DS->>ES: ModelCallRequested (synthesise-literature@2)
    ES->>MB: ModelCallRequested
    MB->>ES: EscalationRequested (task class requires reviewer approval)
    ES->>AU: EscalationRequested
    AU->>ES: EscalationApproved (signed by Sam)
    ES->>MB: EscalationApproved
    MB->>MB: outbound HTTPS to Claude; validate output
    MB->>ES: EscalationCompleted (tokens, cost, output blob)
    MB->>ES: ModelCallCompleted (route escalated, output)
    ES->>DS: ModelCallCompleted
```

The discovery-service never learns whether its call was local or escalated except from the `route` field: the broker decides routing, and the requester's code path is the same either way.

### 7.2.1 `ModelCallRequested`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | perception-gateway, interaction-service, model-service, discovery-service, reflection-service |
| Default subscribers | model-broker-service |
| Disclosure default | `internal` (at least the most restrictive input) |
| Creates / changes | nothing |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `contract` | object | R | `{"name": string, "version": string}`, a registered prompt contract. |
| `inputs` | [Input] | R | `{"name": string, "ref": ElementRef (O), "blob": string (O), "value": any (O), "disclosure": DisclosureClass}`: each input by reference where possible; exactly one of `ref`, `blob`, `value`. |
| `requester` | string | R | MUST equal `producer.service`; determines routing of the completion. |
| `purpose` | string | R | Free label for audit (`extract-utterance`, `phrase-response`). |
| `priority` | `interactive` \| `background` | R | Interactive calls preempt background ones (ADD chapter 8, section 8.1.4). |
| `escalation_allowed` | boolean | R | Whether the requester accepts an escalated route (the contract's routing must also allow it). |

**EVT-LPF-03.** A requester MUST NOT include any input whose disclosure class exceeds the contract's `disclosure_max` for local models; the broker applies the stricter external limit itself before any escalation. Because `sensitive` events are never delivered to the broker (EVT-TYP-12), a request carrying a `sensitive` input is never acted on; the requester MUST NOT publish one.

**Effects.** The broker queues the call; in live mode it performs it, in replay mode it does nothing.

**Causation.** The event whose processing needs the call.

Example (committed as seq 20513): the extraction request for Ben's message of chapter 1, section 1.12.1.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000020512",
  "correlation_id": "act-0000020510",
  "disclosure": "personal",
  "occurred_at": 1794049262400,
  "payload": {
    "contract": {"name": "extract-claims", "version": "3"},
    "escalation_allowed": false,
    "inputs": [
      {"disclosure": "personal", "name": "text", "ref": "dla.pat-01/event/0000020512"},
      {"disclosure": "personal", "name": "speaker", "ref": "dla.pat-01/person/0000000219"},
      {"disclosure": "public", "name": "active_domains", "value": ["dla.pat-01/concept/0000000903", "dla.pat-01/concept/0000000410"]}
    ],
    "priority": "interactive",
    "purpose": "extract-utterance",
    "requester": "perception-gateway"
  },
  "producer": {"instance": "pg-1", "service": "perception-gateway"},
  "producer_event_key": "perception-gateway/pg-1.e1/000000012204",
  "provenance": {"origin": "observed", "source_events": ["dla.pat-01/event/0000020512"]},
  "subjects": ["dla.pat-01/person/0000000219"],
  "type": "ModelCallRequested",
  "type_version": "1.0"
}
```

### 7.2.2 `ModelCallCompleted`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | model-broker-service |
| Default subscribers | model-broker-service; routed to the requester |
| Disclosure default | `internal` (as for the request) |
| Creates / changes | nothing |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `request` | ElementRef<event> | R | The `ModelCallRequested`; also the `causation_id`. |
| `requester` | string | R | Copied for routing. |
| `contract` | object | R | As requested. |
| `route` | `local` \| `escalated` | R | |
| `model` | object | R | `{"provider": "ollama" \| "anthropic", "name": string, "digest": string (O)}`. |
| `outcome` | `valid` \| `invalid` \| `failed` \| `denied` \| `unavailable` | R | `invalid`: output failed validation after the permitted retry; `denied`: escalation refused and no local fallback; `unavailable`: no model reachable. |
| `output` | any | O | The validated output, inline when the record stays within limits. |
| `output_blob` | ContentRef | O | The output as a blob, otherwise. |
| `prompt_blob` | ContentRef | R | The assembled prompt, as a blob; deleted after the model-call retention period (90 days by default, Ontology chapter 7, section 7.10). |
| `validation` | object | R | `{"stages_passed": [string], "errors": [string] (O), "attempts": integer}` (ADD chapter 10, section 10.6). |
| `latency_ms` | integer | R | |
| `tokens` | object | R | `{"in": integer, "out": integer}`. |
| `cost` | Cost | R | |
| `escalation` | ElementRef<event> | O | The `EscalationCompleted`, for `escalated`. |

**EVT-LPF-04.** Exactly one `ModelCallCompleted` MUST follow each `ModelCallRequested` the broker received in live mode. The broker MUST journal the raw output under the effect key `<request event id>#0` before publishing (chapter 8, section 8.8), so that a crash between the call and the publication never causes a second call.

**Effects.** The requester (in live mode) converts valid output into proposals, citing this event in `provenance.model_calls`. The broker updates contract reliability as fates arrive.

**Causation.** The request, or the `EscalationCompleted`.

Example (committed as seq 20517):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000020513",
  "correlation_id": "act-0000020510",
  "disclosure": "personal",
  "occurred_at": 1794049265500,
  "payload": {
    "contract": {"name": "extract-claims", "version": "3"},
    "cost": {"compute": "3/1"},
    "latency_ms": 2912,
    "model": {"digest": "sha256:6a0746a1ec1a", "name": "qwen2.5:7b-instruct", "provider": "ollama"},
    "outcome": "valid",
    "output": {"propositions": [{"modality": "assertion", "span": [37, 70], "stance": {"holder": "speaker", "position": "accept"}, "structured": {"args": ["java-object-variable"], "predicate": "copies_on_assignment"}, "text": "Assigning one object variable to another copies the object."}], "questions": [{"form": "whether", "span": [0, 44]}]},
    "prompt_blob": {"blob": "blob:sha256:22983715a40ec82c8a2cb623dc03ed2f05aea5898f690a76f3ad9f9c3c123e3a", "media_type": "application/json", "ref_kind": "blob"},
    "request": "dla.pat-01/event/0000020513",
    "requester": "perception-gateway",
    "route": "local",
    "tokens": {"in": 1184, "out": 142},
    "validation": {"attempts": 1, "stages_passed": ["schema", "grounding", "contract-rules", "policy"]}
  },
  "producer": {"instance": "mb-1", "service": "model-broker-service"},
  "producer_event_key": "model-broker-service/mb-1.e1/000000004530",
  "provenance": {"origin": "observed", "source_events": ["dla.pat-01/event/0000020513"]},
  "subjects": ["dla.pat-01/person/0000000219"],
  "type": "ModelCallCompleted",
  "type_version": "1.0"
}
```

### 7.2.3 `EscalationRequested`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | model-broker-service |
| Default subscribers | agenda-service, model-broker-service |
| Disclosure default | `internal` |
| Creates / changes | nothing |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `request` | ElementRef<event> | R | The `ModelCallRequested`. |
| `contract` | object | R | |
| `reason` | `task-class` \| `local-failed-twice` \| `low-self-trust` | R | ADD chapter 10, section 10.8. |
| `inputs_disclosure` | DisclosureClass | R | Highest class among inputs after minimisation. |
| `pseudonymised` | boolean | R | Whether learner names were replaced by stable pseudonyms. |
| `consents` | {ElementRef<event>} | O | `ConsentRecorded` events permitting external processing of personal inputs. |
| `estimated_cost` | Cost | R | |
| `approval_mode` | `policy` \| `reviewer-each-time` | R | |

**Effects.** For `policy`, the broker decides itself (checking disclosure, consent and the agenda's escalation budget) and publishes `EscalationApproved` or `EscalationDenied`. For `reviewer-each-time`, the audit-service puts the request before the reviewer; the broker waits for the decision, which is state-based (the call stays queued until a decision event exists).

Example (committed as seq 21200): a literature synthesis for Rowan's investigation.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000021198",
  "correlation_id": "inv-0000021150",
  "disclosure": "internal",
  "occurred_at": 1794188238140,
  "payload": {
    "approval_mode": "reviewer-each-time",
    "contract": {"name": "synthesise-literature", "version": "2"},
    "estimated_cost": {"money": {"amount": "3/5", "currency": "GBP"}},
    "inputs_disclosure": "public",
    "pseudonymised": false,
    "reason": "task-class",
    "request": "dla.pat-01/event/0000021198"
  },
  "producer": {"instance": "mb-1", "service": "model-broker-service"},
  "producer_event_key": "model-broker-service/mb-1.e1/000000004701",
  "provenance": {"origin": "observed", "source_events": ["dla.pat-01/event/0000021198"]},
  "subjects": ["dla.pat-01/dla/0000000001"],
  "type": "EscalationRequested",
  "type_version": "1.0"
}
```

### 7.2.4 `EscalationApproved`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-broker-service (policy approval); audit-service (reviewer approval, signed) |
| Default subscribers | agenda-service, model-broker-service |
| Disclosure default | `internal` |
| Creates / changes | authorises one escalation; reserves escalation budget |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `escalation` | ElementRef<event> | R | The `EscalationRequested`; also the causation. |
| `approved_by` | ElementRef<person\|dla> | R | (subject) The reviewer, or the self element for policy approval. |
| `cost_ceiling` | Cost | R | The most the call may spend. |
| `conditions` | object | R | `{"disclosure": "ok", "consent": "ok" \| "not-needed", "budget": "ok"}`. |

The reviewer-approved form carries a `signature` by the reviewer's key (EVT-ENV-24). Example (committed as seq 21202), signed by Sam:

```json
{
  "actor": "dla.pat-01/person/0000000203",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000021200",
  "correlation_id": "inv-0000021150",
  "disclosure": "internal",
  "occurred_at": 1794188642140,
  "payload": {
    "approved_by": "dla.pat-01/person/0000000203",
    "conditions": {"budget": "ok", "consent": "not-needed", "disclosure": "ok"},
    "cost_ceiling": {"money": {"amount": "1/1", "currency": "GBP"}},
    "escalation": "dla.pat-01/event/0000021200"
  },
  "producer": {"instance": "au-1", "service": "audit-service"},
  "producer_event_key": "audit-service/au-1.e1/000000000431",
  "provenance": {"origin": "assigned", "reads": [{"as_of": 21201, "query": "budget_status", "service": "agenda-service"}], "sources": ["dla.pat-01/person/0000000203"]},
  "signature": {"alg": "ed25519", "public_key": "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a", "sig": "18a0d1821579953c91e7a0db126112e49d0de0bd6b26f327b8b307f5f98ba39886259ea3ac0fee125875e8ff993032e1cb95ae075644517fc1ce4db11eed7b03", "signer": "dla.pat-01/person/0000000203"},
  "subjects": ["dla.pat-01/person/0000000203"],
  "type": "EscalationApproved",
  "type_version": "1.0"
}
```

### 7.2.5 `EscalationDenied`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | model-broker-service; audit-service (reviewer, signed) |
| Default subscribers | model-broker-service |
| Disclosure default | `internal` |
| Creates / changes | refuses one escalation |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `escalation` | ElementRef<event> | R | |
| `failed_condition` | `disclosure` \| `consent` \| `budget` \| `reviewer-declined` \| `contract-routing` | R | |
| `detail` | string | R | |
| `fallback` | `local` \| `none` | R | Whether the broker will run the task locally (with a note in provenance) or complete it as `denied`. |

Example (committed as seq 21220): a phrasing call for Ben would have sent their personal data externally, and Ben has not consented to external processing.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000021218",
  "disclosure": "internal",
  "occurred_at": 1794192278140,
  "payload": {
    "detail": "Input includes personal learner-model content; no consent to external processing is recorded for the data subject.",
    "escalation": "dla.pat-01/event/0000021218",
    "failed_condition": "consent",
    "fallback": "local"
  },
  "producer": {"instance": "mb-1", "service": "model-broker-service"},
  "producer_event_key": "model-broker-service/mb-1.e1/000000004722",
  "provenance": {"origin": "derived", "reads": [{"as_of": 21219, "query": "consent", "service": "policy-service", "subject": "dla.pat-01/person/0000000219"}], "source_events": ["dla.pat-01/event/0000021218"]},
  "subjects": ["dla.pat-01/dla/0000000001"],
  "type": "EscalationDenied",
  "type_version": "1.0"
}
```

Ben is deliberately not named: the denial concerns the DLA's processing, and naming Ben would make an `internal` record personal without need. The consent read names Ben as its subject, which is enough for audit.

### 7.2.6 `EscalationCompleted`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | model-broker-service |
| Default subscribers | agenda-service, model-broker-service |
| Disclosure default | `internal` |
| Creates / changes | nothing; charges escalation spend |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `escalation` | ElementRef<event> | R | |
| `approval` | ElementRef<event> | R | |
| `model` | object | R | `{"provider": "anthropic", "name": string}`; the model identifier is configuration. |
| `outcome` | `returned` \| `failed` \| `unreachable` | R | |
| `tokens` | object | R | |
| `cost` | Cost | R | Actual spend, charged to the escalation budget. |
| `prompt_blob`, `output_blob` | ContentRef | R | Exactly what was sent and received. |
| `latency_ms` | integer | R | |

Example (committed as seq 21210):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000021202",
  "correlation_id": "inv-0000021150",
  "disclosure": "internal",
  "occurred_at": 1794190258140,
  "payload": {
    "approval": "dla.pat-01/event/0000021202",
    "cost": {"money": {"amount": "41/100", "currency": "GBP"}},
    "escalation": "dla.pat-01/event/0000021200",
    "latency_ms": 38110,
    "model": {"name": "configured-claude-model", "provider": "anthropic"},
    "outcome": "returned",
    "output_blob": {"blob": "blob:sha256:90b8b679e146c5c5c8ff805a183d878d78911d82c22bac77ac32b6b03c43ee4d", "media_type": "application/json", "ref_kind": "blob"},
    "prompt_blob": {"blob": "blob:sha256:b1cedc2ba509b85dbc436cb685f84f42bf6854fc1d76ac92b572ceb1a6db3553", "media_type": "application/json", "ref_kind": "blob"},
    "tokens": {"in": 18240, "out": 3105}
  },
  "producer": {"instance": "mb-1", "service": "model-broker-service"},
  "producer_event_key": "model-broker-service/mb-1.e1/000000004708",
  "provenance": {"origin": "observed", "source_events": ["dla.pat-01/event/0000021202"]},
  "subjects": ["dla.pat-01/dla/0000000001"],
  "type": "EscalationCompleted",
  "type_version": "1.0"
}
```

## 7.3 Privacy events

The policy-service owns consent records, disclosure grants, data subject requests, retention decisions and disclosure-class raises (ADD chapter 5, section 5.3.3). Consent records, grants and requests are identified, like agenda items, by their creating events (`@self:event`): a Person's `consent_ref` is the event identifier of its `ConsentRecorded`.

### 7.3.1 `PrivacyRequestReceived`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | interaction-service; federation-gateway (erasure and revocation notices from peers about data the DLA received) |
| Default subscribers | policy-service |
| Disclosure default | `personal` |
| Creates / changes | nothing |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `person` | ElementRef<person\|community> | R | (subject) The data subject, or a Community for a community agreement. |
| `request_kind` | `consent` \| `consent-withdrawal` \| `grant` \| `grant-revocation` \| `access` \| `rectification` \| `erasure` \| `restriction` \| `objection` \| `portability` | R | ADD chapter 11, section 11.4.3. |
| `details` | object | R | Kind-specific: the terms version and options for `consent`; the proposed grant for `grant`; the purposes for `objection`. |
| `authenticated_principal` | string | R | The bridge's authenticated principal identifier (ADD chapter 11, section 11.3.2), or the peer pin for federation notices. |
| `on_behalf_of` | ElementRef<person> | O | When a parent, guardian or institution acts for the subject under policy. |
| `activity` | ElementRef<activity> | O | |

Example (committed as seq 21300): Eli accepts the consent terms at enrolment, declining observation of forum posts.

```json
{
  "actor": "dla.pat-01/person/0000021032",
  "category": "observation",
  "correlation_id": "act-0000021298",
  "disclosure": "personal",
  "occurred_at": 1794208438140,
  "payload": {
    "activity": "dla.pat-01/activity/0000021298",
    "authenticated_principal": "sso:u2611043",
    "details": {"declined_options": ["observe-forum-posts"], "external_processing": false, "terms_version": "dla.pat-01/claim/0000000260"},
    "person": "dla.pat-01/person/0000021032",
    "request_kind": "consent"
  },
  "producer": {"instance": "is-1", "service": "interaction-service"},
  "producer_event_key": "interaction-service/is-1.e1/000000009120",
  "provenance": {"origin": "observed", "sources": ["dla.pat-01/person/0000021032"]},
  "subjects": ["dla.pat-01/person/0000021032"],
  "type": "PrivacyRequestReceived",
  "type_version": "1.0"
}
```

### 7.3.2 `ConsentRecorded`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | policy-service |
| Default subscribers | perception-gateway, interaction-service, policy-service, model-broker-service, identity-service, community-service |
| Disclosure default | `personal` |
| Creates / changes | creates a consent record (`@self:event`) |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `consent` | ElementRef<event> | R | `@self:event`. |
| `person` | ElementRef<person\|community> | R | (subject) A Community records a community's agreement to be observed, with its settings as norm Claims (Volume 7, chapter 5). |
| `outcome` | `given` \| `declined` | R | `declined` records a refusal so that the same purpose is not asked again in the period (Volume 7, chapter 3, section 3.3.3). |
| `purposes` | {string} | R | Purposes consented to or declined. |
| `sources_included`, `sources_excluded` | {string} | O | Sources of data covered or excluded. |
| `external_processing` | boolean | R | Consent to processing of personal inputs by external models. |
| `lawful_basis` | `consent` \| `public-task` \| `legitimate-interests` \| `contract` | R | |
| `terms` | ElementRef<claim> | R | The versioned terms Claim. |
| `expires_at` | integer | O | |
| `request` | ElementRef<event> | R | |

**Effects.** The identity-service links the consent to the Person (`EntityRevised`, `consent_ref`, `is_principal`) and creates the learner model assembly; the perception-gateway updates what it may observe; the model broker updates external-processing permissions; the community-service applies community agreements.

Example (committed as seq 21302):

```json
{
  "actor": "dla.pat-01/person/0000021032",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000021300",
  "correlation_id": "act-0000021298",
  "disclosure": "personal",
  "occurred_at": 1794208842140,
  "payload": {
    "consent": "@self:event",
    "external_processing": false,
    "lawful_basis": "consent",
    "outcome": "given",
    "person": "dla.pat-01/person/0000021032",
    "purposes": ["learner-model", "tutoring"],
    "request": "dla.pat-01/event/0000021300",
    "sources_excluded": ["observed-forum"],
    "sources_included": ["dla-conversations", "probe-exercises"],
    "terms": "dla.pat-01/claim/0000000260"
  },
  "producer": {"instance": "ps-1", "service": "policy-service"},
  "producer_event_key": "policy-service/ps-1.e1/000000003301",
  "provenance": {"origin": "proposed", "source_events": ["dla.pat-01/event/0000021300"], "sources": ["dla.pat-01/person/0000021032"]},
  "subjects": ["dla.pat-01/person/0000021032"],
  "type": "ConsentRecorded",
  "type_version": "1.0"
}
```

### 7.3.3 `ConsentWithdrawn`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | policy-service |
| Default subscribers | perception-gateway, interaction-service, policy-service, model-broker-service, identity-service, community-service |
| Disclosure default | `personal` |
| Creates / changes | narrows or ends a consent record |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `consent` | ElementRef<event> | R | |
| `person` | ElementRef<person\|community> | R | (subject) |
| `purposes_withdrawn` | {string} | R | |
| `all` | boolean | R | Whether all processing under the consent ends. |
| `erasure_scheduled` | ElementRef<event> | O | The `ErasureRequested` for data held only for the withdrawn purposes (ADD chapter 11, section 11.4.3, objection). |
| `request` | ElementRef<event> | R | |

**Effects.** Processing for the purposes stops from this event on. Services stop observing or inferring for those purposes immediately; data held only for them is erased through the erasure flow.

Example (committed as seq 21310): Chen withdraws consent to observation of forum posts.

```json
{
  "actor": "dla.pat-01/person/0000000221",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000021308",
  "disclosure": "personal",
  "occurred_at": 1794210458140,
  "payload": {
    "all": false,
    "consent": "dla.pat-01/event/0000012250",
    "person": "dla.pat-01/person/0000000221",
    "purposes_withdrawn": ["community-modelling"],
    "request": "dla.pat-01/event/0000021308"
  },
  "producer": {"instance": "ps-1", "service": "policy-service"},
  "producer_event_key": "policy-service/ps-1.e1/000000003310",
  "provenance": {"origin": "proposed", "source_events": ["dla.pat-01/event/0000021308"], "sources": ["dla.pat-01/person/0000000221"]},
  "subjects": ["dla.pat-01/person/0000000221"],
  "type": "ConsentWithdrawn",
  "type_version": "1.0"
}
```

### 7.3.4 `DisclosureGranted`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | policy-service |
| Default subscribers | interaction-service, policy-service, identity-service, federation-gateway |
| Disclosure default | `personal` |
| Creates / changes | creates a grant (`@self:event`) |

The fields are those of Volume 7, chapter 3, section 3.3.2. A grant never changes an element's own `disclosure` field; it permits disclosure of matching elements to a named recipient, evaluated by `may_disclose`.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `grant` | ElementRef<event> | R | `@self:event`. |
| `grantor` | ElementRef<person\|community\|organisation> | R | (subject) |
| `subject` | ElementRef<person\|community> | R | (subject) Whose data. |
| `recipient` | object | R | `{"kind": "dla" \| "person" \| "community", "pin": string (O), "ref": ElementRef (O)}`. |
| `scope` | object | R | A query over kind, subject, domain and classification. |
| `granularity` | `claim` \| `summary` \| `statistic` | R | |
| `purpose` | `peer-matching` \| `participation` \| `community-statistics` \| `credential-verification` \| `mentoring-support` \| `identity-linking` \| `research` | R | |
| `onward` | boolean | R | |
| `retention` | string | R | |
| `expires_at` | integer | R | |
| `conditions` | [string] | O | |
| `request` | ElementRef<event> | R | |

Example (committed as seq 29903), Ama's grant of Volume 7, chapter 3, section 3.3.3:

```json
{
  "actor": "dla.pat-01/person/0000000214",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000029901",
  "disclosure": "personal",
  "occurred_at": 1795946244140,
  "payload": {
    "conditions": ["recipient-uses-pairwise-pseudonym"],
    "expires_at": 1803945600000,
    "grant": "@self:event",
    "grantor": "dla.pat-01/person/0000000214",
    "granularity": "summary",
    "onward": false,
    "purpose": "peer-matching",
    "recipient": {"kind": "dla", "pin": "b81e4c0a6f93d2e7c5a1f0b4d8e36a92c7f15b0e4a6d93c2f8e1b7a05d4c9e36"},
    "request": "dla.pat-01/event/0000029901",
    "retention": "until-expiry",
    "scope": {"domains_under": "dla.pat-01/concept/0000000880", "kinds": ["claim"], "predicate": "understands", "subject_is_grantor": true},
    "subject": "dla.pat-01/person/0000000214"
  },
  "producer": {"instance": "ps-1", "service": "policy-service"},
  "producer_event_key": "policy-service/ps-1.e1/000000004402",
  "provenance": {"origin": "proposed", "source_events": ["dla.pat-01/event/0000029901"], "sources": ["dla.pat-01/person/0000000214"]},
  "subjects": ["dla.pat-01/person/0000000214"],
  "type": "DisclosureGranted",
  "type_version": "1.0"
}
```

### 7.3.5 `DisclosureRevoked`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | policy-service |
| Default subscribers | interaction-service, policy-service, identity-service, federation-gateway |
| Disclosure default | `personal` |
| Creates / changes | ends a grant |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `grant` | ElementRef<event> | R | |
| `revoked_by` | ElementRef | R | (subject) |
| `subject` | ElementRef | R | (subject) |
| `reason` | `grantor-request` \| `expired` \| `agreement-ended` \| `erasure` | R | |
| `notice_required` | boolean | R | Whether recipients must be sent a deletion notice (the federation-gateway sends it on the guaranteed delivery path). |

Example (committed as seq 31400):

```json
{
  "actor": "dla.pat-01/person/0000000214",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000031398",
  "disclosure": "personal",
  "occurred_at": 1796248638140,
  "payload": {
    "grant": "dla.pat-01/event/0000029903",
    "notice_required": true,
    "reason": "grantor-request",
    "revoked_by": "dla.pat-01/person/0000000214",
    "subject": "dla.pat-01/person/0000000214"
  },
  "producer": {"instance": "ps-1", "service": "policy-service"},
  "producer_event_key": "policy-service/ps-1.e1/000000004520",
  "provenance": {"origin": "proposed", "source_events": ["dla.pat-01/event/0000031398"], "sources": ["dla.pat-01/person/0000000214"]},
  "subjects": ["dla.pat-01/person/0000000214"],
  "type": "DisclosureRevoked",
  "type_version": "1.0"
}
```

### 7.3.6 `ErasureRequested`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | policy-service |
| Default subscribers | every service |
| Disclosure default | `personal` |
| Creates / changes | creates a data subject request (`@self:event`); opens an `ers-` episode |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `erasure` | ElementRef<event> | R | `@self:event`. |
| `person` | ElementRef<person> | R | (subject) |
| `scope` | `all` \| `purposes` | R | |
| `purposes` | {string} | O | For `purposes`. |
| `reason` | `subject-request` \| `consent-withdrawn` \| `retention-expired` | R | |
| `deadline` | integer | R | Statutory deadline. |
| `request` | ElementRef<event> | O | The `PrivacyRequestReceived`, if any. |

**EVT-LPF-05.** Every service holding data about the person MUST, on applying `ErasureRequested` in live mode, stop using the data at once (the person-scoped restriction follows through `FreezeRequested` and `LearningFrozen`), purge it from its projections, caches, effect journal and held topics, and publish `AgendaItemCompleted` for its `erasure-step` item stating counts only. The event-service rewrites closed segments; records in the open segment are rewritten when it closes, the restriction remaining in force meanwhile.

**EVT-LPF-06.** After erasure every reference to the person in a rewritten record MUST be replaced by the erased-entity placeholder `<dla-id>/person/0000000000`, which is a valid ElementRef (no event has sequence number 0, so it names no element) and keeps the record schema-valid.

Example (committed as seq 47719), after Eli leaves the module and asks for erasure:

```json
{
  "actor": "dla.pat-01/person/0000021032",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000047717",
  "correlation_id": "ers-@self",
  "disclosure": "personal",
  "occurred_at": 1799545076140,
  "payload": {
    "deadline": 1802137076140,
    "erasure": "@self:event",
    "person": "dla.pat-01/person/0000021032",
    "reason": "subject-request",
    "request": "dla.pat-01/event/0000047717",
    "scope": "all"
  },
  "producer": {"instance": "ps-1", "service": "policy-service"},
  "producer_event_key": "policy-service/ps-1.e1/000000006010",
  "provenance": {"origin": "proposed", "source_events": ["dla.pat-01/event/0000047717"], "sources": ["dla.pat-01/person/0000021032"]},
  "subjects": ["dla.pat-01/person/0000021032"],
  "type": "ErasureRequested",
  "type_version": "1.0"
}
```

Once the erasure completes, this record itself is rewritten: its `person`, `actor`, `sources` and `subjects` entries become `dla.pat-01/person/0000000000`.

### 7.3.7 `ErasureCompleted`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | policy-service |
| Default subscribers | every service |
| Disclosure default | `internal` |
| Creates / changes | closes the erasure request |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `erasure` | ElementRef<event> | R | |
| `counts` | object | R | `{"elements": integer, "events": integer, "snapshots_regenerated": integer, "blobs_deleted": integer}`. |
| `segments` | [ChainRepair] | R | As in `CompactionPerformed` (chapter 3, section 3.2.10), copied from the event-service's step report. |
| `services_confirmed` | {string} | R | Services whose erasure step completed. |
| `register_entry` | string | R | SHA-256 identifying the entry in the erasure register used on restore (ADD chapter 11, section 11.4.4, step 7). |
| `mechanism` | `segment-rewrite` \| `key-destroyed` | O | How the erasure was done; absent means `segment-rewrite`. `key-destroyed` applies only after the crypto-shredding cut-over (ADR-022); `segments` is then empty unless pre-cut-over segments were also rewritten. |

The event contains no personal data: the person is identified only through the erasure request, which is itself rewritten.

Example (committed as seq 47790):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000047788",
  "correlation_id": "ers-0000047719",
  "disclosure": "internal",
  "occurred_at": 1799559418140,
  "payload": {
    "counts": {"blobs_deleted": 31, "elements": 412, "events": 1630, "snapshots_regenerated": 3},
    "erasure": "dla.pat-01/event/0000047719",
    "register_entry": "95d0daeb2666f668898d7bd736f7a689e74024bce1864a2dc71fd11b2b2d2c8d",
    "segments": [
      {"original_file_sha256": "73d49e9b4e5226ee9a956dde00c16b9c53caeea9596c81f1c9d3da36881eebd3", "record_hashes": {"blob": "blob:sha256:955dbd7a93c33f5130d423dd49c17cf585a5dc139ddbffae3ff35953e9b00030", "media_type": "application/json", "ref_kind": "blob"}, "records_rewritten": 902, "replacement_file_sha256": "1f3e1138d5c35e0a1aca6a0c3761f4ce7c756afa4d15f36bd918529fbafc5794", "segment_first_seq": 20001},
      {"original_file_sha256": "10441269cb374b40e88c8e51ebc022ff0d28bbd33e38bf0de5ece223fcaf0bdd", "record_hashes": {"blob": "blob:sha256:4f37808c2a1232b3f357a5cad0d46002f88063fb1b2e0d2c825d4cb52be692a1", "media_type": "application/json", "ref_kind": "blob"}, "records_rewritten": 728, "replacement_file_sha256": "f441d3b4d1f1148e8ac885c434e73794de2fc0714b9cc6c8b1af9863a4c9728a", "segment_first_seq": 40001}
    ],
    "services_confirmed": ["agenda-service", "audit-service", "community-service", "discovery-service", "event-service", "federation-gateway", "goal-service", "identity-service", "interaction-service", "model-broker-service", "model-service", "perception-gateway", "policy-service", "reflection-service", "trust-service"]
  },
  "producer": {"instance": "ps-1", "service": "policy-service"},
  "producer_event_key": "policy-service/ps-1.e1/000000006044",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000047788"]},
  "subjects": ["dla.pat-01/event/0000047719"],
  "type": "ErasureCompleted",
  "type_version": "1.0"
}
```

### 7.3.8 `RetentionApplied`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | policy-service |
| Default subscribers | event-service, policy-service, model-broker-service, model-service, trust-service, discovery-service, identity-service, community-service |
| Disclosure default | `internal` |
| Creates / changes | records a retention decision; owners act on it |

The policy-service decides what retention rules require; owners carry it out on their own elements (`ClaimRetired` with reason `retention`, `TrustReviewed` with `archived`, erasure for personal data), the model broker deletes expired prompt blobs, and the event-service compacts (`CompactionPerformed`).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `job` | ElementRef<event> | R | The `retention` `AgendaItemDispatched`. |
| `cutoff` | integer | R | The time the rules were evaluated against. |
| `actions` | [object] | R | `{"rule": ElementRef<claim>, "action": "retire" \| "archive" \| "erase" \| "compact" \| "delete-blobs", "owner": string, "count": integer, "targets": ContentRef}`: per rule, the action, the service that must perform it, how many targets, and the list as a blob. |

Example (committed as seq 21446):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000021441",
  "correlation_id": "agd-0000021441",
  "disclosure": "internal",
  "occurred_at": 1794237930140,
  "payload": {
    "actions": [
      {"action": "compact", "count": 2113, "owner": "event-service", "rule": "dla.pat-01/claim/0000000318", "targets": {"blob": "blob:sha256:dcbcc0e6f9b1ec284fad21b7d37003ee4de4aa1c01409c326f4e48f5c9c120d4", "media_type": "application/json", "ref_kind": "blob"}},
      {"action": "delete-blobs", "count": 1740, "owner": "model-broker-service", "rule": "dla.pat-01/claim/0000000321", "targets": {"blob": "blob:sha256:7545bcd7a77dbfa9cb404da550412f95d053c65ded8cf7dc9b9296406b6a3793", "media_type": "application/json", "ref_kind": "blob"}}
    ],
    "cutoff": 1794237900000,
    "job": "dla.pat-01/event/0000021441"
  },
  "producer": {"instance": "ps-1", "service": "policy-service"},
  "producer_event_key": "policy-service/ps-1.e1/000000003420",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000021441"]},
  "subjects": ["dla.pat-01/claim/0000000318", "dla.pat-01/claim/0000000321"],
  "type": "RetentionApplied",
  "type_version": "1.0"
}
```

### 7.3.9 `DisclosureClassRaised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | policy-service |
| Default subscribers | interaction-service, policy-service, model-service, identity-service, federation-gateway; routed to the owner of the element |
| Disclosure default | `internal` (at least the new class) |
| Creates / changes | records a raised class; the owner applies it to its element |

Accepted from Volume 7 (chapter 3, section 3.2.2): classes "can be raised" by later events, and a raise triggers notices to any recipient that received the element under the lower class.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `element` | ElementRef | R | |
| `owner` | string | R | The owning service; determines routing. |
| `from`, `to` | DisclosureClass | R | `to` MUST be more restrictive than `from`. |
| `reason` | string | R | Without the sensitive content itself (EVT-LPF-02). |
| `notices` | {ElementRef<dla>} | O | Peers to be sent `class-raise` notices. |

**Effects.** The owner publishes its kind's revision event with the raised class (`ClaimRevised` reason `disclosure-raised`, `EntityRevised`), citing this event.

Example (committed as seq 21330): a learner mentions a health condition in a conversation about deadlines; the conversation's Activity becomes sensitive.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000021328",
  "disclosure": "sensitive",
  "occurred_at": 1794214498140,
  "payload": {
    "element": "dla.pat-01/activity/0000021320",
    "from": "personal",
    "owner": "model-service",
    "reason": "Learner disclosed a special-category matter during the conversation.",
    "to": "sensitive"
  },
  "producer": {"instance": "ps-1", "service": "policy-service"},
  "producer_event_key": "policy-service/ps-1.e1/000000003360",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000021328"]},
  "subjects": ["dla.pat-01/activity/0000021320"],
  "type": "DisclosureClassRaised",
  "type_version": "1.0"
}
```

The event is itself `sensitive`, so it is not delivered to the federation-gateway, perception-gateway or model broker (EVT-TYP-12); the policy-service delivers any needed peer notice through a separate, content-free `class-raise` request.

## 7.4 Freeze, rollback and reviewer events

### 7.4.1 `FreezeRequested`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | reflection-service (coordination signatures), policy-service (person-scoped restriction for erasure and restriction requests) |
| Default subscribers | audit-service |
| Disclosure default | `internal` (`personal` for person scope) |
| Creates / changes | nothing |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `scope` | FreezeScope | R | `{"scope_kind": "global" \| "domain" \| "source" \| "kind" \| "person", "domains": {ElementRef} (O), "sources": {ElementRef} (O), "kinds": {string} (O), "persons": {ElementRef<person>} (O)}`. |
| `reason` | string | R | |
| `statistics` | object | O | The coordination statistics that triggered it (ADD chapter 7, section 7.7). |
| `automatic_eligible` | boolean | R | Whether policy permits the audit-service to apply it without a reviewer. |
| `cause` | ElementRef<event> | R | |

Example (committed as seq 20937): the coordination signature that preceded Sam's freeze in chapter 1, section 1.12.4. Policy did not permit an automatic freeze for this channel, so the request went to Sam, whose signed `LearningFrozen` (the example of chapter 1) was committed as seq 20939.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000020936",
  "correlation_id": "act-0000020896",
  "disclosure": "internal",
  "occurred_at": 1794135112140,
  "payload": {
    "automatic_eligible": false,
    "cause": "dla.pat-01/event/0000020936",
    "reason": "Coordination signature on content hash 3f6052d7c98e: 14 claimants with g = 0 in 40 minutes.",
    "scope": {"domains": ["dla.pat-01/concept/0000000903"], "scope_kind": "domain"},
    "statistics": {"distinct_claimants": 14, "window_minutes": 40, "zero_trust_share": "1/1"}
  },
  "producer": {"instance": "rs-1", "service": "reflection-service"},
  "producer_event_key": "reflection-service/rs-1.e1/000000005590",
  "provenance": {"origin": "observed", "source_events": ["dla.pat-01/event/0000020936"]},
  "subjects": ["dla.pat-01/concept/0000000903"],
  "type": "FreezeRequested",
  "type_version": "1.0"
}
```

### 7.4.2 `LearningFrozen`

| Attribute | Value |
|-----------|-------|
| Category | `state`, spontaneous when commanded at the console; signed |
| Producers | audit-service |
| Default subscribers | event-service, reflection-service, identity-service |
| Disclosure default | `internal` (`personal` for person scope) |
| Creates / changes | creates a freeze (`@self:event`) in force from the next sequence number |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `reason` | string | R | Why learning is frozen. |
| `requested_by` | ElementRef<person\|dla> | R | (subject) The reviewer, or the self element for an automatic restriction. |
| `scope` | FreezeScope | R | What is frozen (`FreezeRequested`). |
| `request` | ElementRef<event> | O | The `FreezeRequested`, when there was one. |
| `automatic` | boolean | O | `true` when applied under policy, signed by the instance key with signer the self element. Default `false`. |

Chapter 1, section 1.12.4 shows the reviewer-commanded form.

**EVT-LPF-07.** While a freeze is in force, the event-service MUST divert every proposal in scope from the owner's inbox to `dla.<owner>.held` (chapter 8, section 8.5), and MUST NOT divert observations or state changes. A person-scoped freeze additionally makes every owner treat the person's data as restricted: retained, not used in reasoning, not disclosed (ADD chapter 11, section 11.4.3).

Example (committed as seq 47721): the automatic person-scoped restriction at the start of Eli's erasure.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000047720",
  "correlation_id": "ers-0000047719",
  "disclosure": "personal",
  "occurred_at": 1799545480140,
  "payload": {
    "automatic": true,
    "reason": "Restriction during erasure request ers-0000047719.",
    "request": "dla.pat-01/event/0000047720",
    "requested_by": "dla.pat-01/dla/0000000001",
    "scope": {"persons": ["dla.pat-01/person/0000021032"], "scope_kind": "person"}
  },
  "producer": {"instance": "au-1", "service": "audit-service"},
  "producer_event_key": "audit-service/au-1.e1/000000000802",
  "provenance": {"origin": "assigned", "source_events": ["dla.pat-01/event/0000047720"]},
  "signature": {"alg": "ed25519", "public_key": "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c", "sig": "2131631d6ea8c598ffa09194c7e31e3dc6864668ddbf4735957f3781ed76ea7c02a70fb307d4c8ccc872211b477a875fba3988f8cd60600e0feaaabab2b3a20d", "signer": "dla.pat-01/dla/0000000001"},
  "subjects": ["dla.pat-01/dla/0000000001", "dla.pat-01/person/0000021032"],
  "type": "LearningFrozen",
  "type_version": "1.0"
}
```

### 7.4.3 `LearningUnfrozen`

| Attribute | Value |
|-----------|-------|
| Category | `state`; signed |
| Producers | audit-service |
| Default subscribers | event-service, reflection-service, identity-service |
| Disclosure default | `internal` |
| Creates / changes | ends a freeze |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `freeze` | ElementRef<event> | R | The `LearningFrozen`. |
| `reason` | string | R | |
| `held_disposition` | `released` \| `discarded` \| `mixed` \| `pending` | R | How the held proposals have been or will be handled; `pending` leaves them held for a later decision. |

Example (committed as seq 20995), signed by Sam after the rollback and the decisions on held proposals:

```json
{
  "actor": "dla.pat-01/person/0000000203",
  "category": "state",
  "disclosure": "internal",
  "occurred_at": 1794146828140,
  "payload": {
    "freeze": "dla.pat-01/event/0000020939",
    "held_disposition": "mixed",
    "reason": "Flood excluded by rollback; legitimate held proposals released, flood proposals discarded."
  },
  "producer": {"instance": "au-1", "service": "audit-service"},
  "producer_event_key": "audit-service/au-1.e1/000000000418",
  "provenance": {"origin": "assigned", "sources": ["dla.pat-01/person/0000000203"]},
  "signature": {"alg": "ed25519", "public_key": "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a", "sig": "64b03f27697a040e5db06987344538e59be9d188b776f17d32fd5099f3553f1fb4a202fa3088a3897cf3f392ac23852bc17b1e12c21f81be1c1aa09575cd190e", "signer": "dla.pat-01/person/0000000203"},
  "subjects": ["dla.pat-01/concept/0000000903", "dla.pat-01/person/0000000203"],
  "type": "LearningUnfrozen",
  "type_version": "1.0"
}
```

### 7.4.4 `HeldProposalsReleased`

| Attribute | Value |
|-----------|-------|
| Category | `state`; signed |
| Producers | audit-service |
| Default subscribers | event-service, reflection-service; routed to the owners of the listed proposals |
| Disclosure default | `internal` (at least the most restrictive listed proposal) |
| Creates / changes | moves listed proposals from held to delivered |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `freeze` | ElementRef<event> | R | |
| `proposals` | [integer] | R | Sequence numbers released, ascending, at most 4,096; larger sets use several events. |
| `owners` | {string} | R | Owner services of the listed proposals; determines routing. |
| `selection` | string | R | The reviewer's selection rule, as text. |

**EVT-LPF-08.** An owner MUST apply the released proposals, in ascending sequence order, as part of applying the `HeldProposalsReleased` event, reading them from the log (chapter 8, section 8.5). Its applied-sequence watermark advances to the release event, not to the proposals' own numbers.

Example (committed as seq 20994):

```json
{
  "actor": "dla.pat-01/person/0000000203",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020990",
  "disclosure": "personal",
  "occurred_at": 1794146626140,
  "payload": {
    "freeze": "dla.pat-01/event/0000020939",
    "owners": ["identity-service", "model-service"],
    "proposals": [20951, 20963],
    "selection": "Proposals from consenting principals in the tutorial channel, not in the flood correlation."
  },
  "producer": {"instance": "au-1", "service": "audit-service"},
  "producer_event_key": "audit-service/au-1.e1/000000000416",
  "provenance": {"origin": "assigned", "source_events": ["dla.pat-01/event/0000020990"], "sources": ["dla.pat-01/person/0000000203"]},
  "signature": {"alg": "ed25519", "public_key": "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a", "sig": "5667c055ef3f3caccae0c8bcb6bc30976c0143770b6f611949fcf9a22ae4f197a1d844c66cc275e4d1d242bbab637050942189dfdb3e042d259e7829555def02", "signer": "dla.pat-01/person/0000000203"},
  "subjects": ["dla.pat-01/concept/0000000903", "dla.pat-01/person/0000000203"],
  "type": "HeldProposalsReleased",
  "type_version": "1.0"
}
```

### 7.4.5 `HeldProposalsDiscarded`

| Attribute | Value |
|-----------|-------|
| Category | `state`; signed |
| Producers | audit-service |
| Default subscribers | event-service, reflection-service; routed to the owners and the producers of the listed proposals |
| Disclosure default | `internal` |
| Creates / changes | records the fate of listed held proposals as discarded |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `freeze` | ElementRef<event> | R | |
| `proposals` | [integer] | R | Sequence numbers discarded, ascending, at most 4,096; larger sets use several events. |
| `owners` | {string} | R | Owner services of the listed proposals; determines routing. |
| `producers` | {string} | R | Producers of the listed proposals; they learn the fate of their PendingRefs. |
| `selection` | string | R | The reviewer's selection rule, as text. |

**EVT-LPF-09.** A proposal listed in `HeldProposalsDiscarded` has the fate "rejected with reason `held_discarded`" for every purpose, including PendingRef resolution (EVT-ENV-15) and contract reliability statistics. No owner publishes a `ProposalRejected` for it.

Example (committed as seq 20992):

```json
{
  "actor": "dla.pat-01/person/0000000203",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020990",
  "disclosure": "internal",
  "occurred_at": 1794146222140,
  "payload": {
    "freeze": "dla.pat-01/event/0000020939",
    "owners": ["identity-service", "model-service"],
    "producers": ["perception-gateway"],
    "proposals": [20944, 20946, 20947, 20950, 20953],
    "selection": "Proposals in correlation act-0000020896 (the flood) sequenced after the freeze."
  },
  "producer": {"instance": "au-1", "service": "audit-service"},
  "producer_event_key": "audit-service/au-1.e1/000000000414",
  "provenance": {"origin": "assigned", "source_events": ["dla.pat-01/event/0000020990"], "sources": ["dla.pat-01/person/0000000203"]},
  "signature": {"alg": "ed25519", "public_key": "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a", "sig": "03bf383596bee33f985651669a654b8c4829f65d1fc2f8fb9811a522551cb095c0c52775c64e26539e9f541ad2493ff6c17e39458b35102576cacfcfe957e905", "signer": "dla.pat-01/person/0000000203"},
  "subjects": ["dla.pat-01/concept/0000000903", "dla.pat-01/person/0000000203"],
  "type": "HeldProposalsDiscarded",
  "type_version": "1.0"
}
```

### 7.4.6 `RollbackRequested`

| Attribute | Value |
|-----------|-------|
| Category | `state`, spontaneous; signed |
| Producers | audit-service |
| Default subscribers | every service |
| Disclosure default | `internal` |
| Creates / changes | stops live processing everywhere until `RollbackPerformed` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `snapshot` | ElementRef<event> | R | The `SnapshotRequested` of the chosen snapshot. |
| `snapshot_seq` | integer | R | |
| `exclusions` | [Exclusion] | O | As in `RollbackPerformed` (chapter 3, section 3.2.9). |
| `reason` | string | R | |

**Effects.** Every service finishes its current apply, publishes `ServiceStopped` with reason `rollback`, and waits for `RollbackPerformed`.

Example (committed as seq 20988):

```json
{
  "actor": "dla.pat-01/person/0000000203",
  "category": "state",
  "disclosure": "internal",
  "occurred_at": 1794145414140,
  "payload": {
    "exclusions": [{"by": "correlation", "categories": ["proposal"], "value": "act-0000020896"}],
    "reason": "Remove pre-freeze proposals of the coordinated copy-on-assignment flood.",
    "snapshot": "dla.pat-01/event/0000020600",
    "snapshot_seq": 20600
  },
  "producer": {"instance": "au-1", "service": "audit-service"},
  "producer_event_key": "audit-service/au-1.e1/000000000413",
  "provenance": {"origin": "assigned", "sources": ["dla.pat-01/person/0000000203"]},
  "signature": {"alg": "ed25519", "public_key": "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a", "sig": "1980f5b51d8b891156e709f07ba6c190d701363d0716dad7d19077ca6b7bc5100269a3c44665d0ad5b62addcc78c03fd6e4bae0c3c16a6d1a622d9a5426a8c0c", "signer": "dla.pat-01/person/0000000203"},
  "subjects": ["dla.pat-01/concept/0000000903", "dla.pat-01/person/0000000203"],
  "type": "RollbackRequested",
  "type_version": "1.0"
}
```

### 7.4.7 `ReviewerDecisionRecorded`

| Attribute | Value |
|-----------|-------|
| Category | `state`, spontaneous; signed |
| Producers | audit-service |
| Default subscribers | routed to the services in `applies_to` |
| Disclosure default | `internal` |
| Creates / changes | creates a decision record (`@self:event`) that other events cite |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `decision` | ElementRef<event> | R | `@self:event`. |
| `decision_kind` | `investigation-approval` \| `consolidation` \| `person-merge` \| `bootstrap-signoff` \| `trust-assignment` \| `escalation-class` \| `retention-exception` \| `alert-dismissal` \| `phase-enable` \| `values-review` | R | `values-review`: a stakeholder panel decision at a phase gate, or the reviewer's answer to a values concern (Volume 1, DLA-VAL-001, DLA-VAL-012). |
| `target` | {ElementRef} | R | What the decision is about (proposals, elements). |
| `outcome` | `approved` \| `declined` \| `approved-with-conditions` | R | |
| `conditions` | [string] | O | |
| `note` | string | O | |
| `applies_to` | {string} | R | Services that must act; determines routing. |

Example (committed as seq 20785): Sam approves the consolidation proposed at seq 20760.

```json
{
  "actor": "dla.pat-01/person/0000000203",
  "category": "state",
  "disclosure": "internal",
  "occurred_at": 1794104408140,
  "payload": {
    "applies_to": ["model-service"],
    "decision": "@self:event",
    "decision_kind": "consolidation",
    "note": "Reference comparison semantics are core language semantics; consolidation appropriate.",
    "outcome": "approved",
    "target": ["dla.pat-01/claim/0000003120", "dla.pat-01/event/0000020760"]
  },
  "producer": {"instance": "au-1", "service": "audit-service"},
  "producer_event_key": "audit-service/au-1.e1/000000000409",
  "provenance": {"origin": "assigned", "sources": ["dla.pat-01/person/0000000203"]},
  "signature": {"alg": "ed25519", "public_key": "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a", "sig": "cfa9e1fbb32d521b09819c0b965f7c57ecb093a57bbf42e388ab1d0698456c0d50e141b4ea1e69f9361bf7ea86b25c994ed6651cc24cd5af14a789ea0aa70d0f", "signer": "dla.pat-01/person/0000000203"},
  "subjects": ["dla.pat-01/claim/0000003120", "dla.pat-01/person/0000000203"],
  "type": "ReviewerDecisionRecorded",
  "type_version": "1.0"
}
```

## 7.5 Federation events

Federation events appear only from phase P7 (ADD chapter 13). Their protocol is specified in Volume 7, chapter 4; this section fixes the local events that record it. Messages are not events: the sender records `FederatedMessageSent` and the receiver `FederatedMessageReceived`, each in its own log.

**EVT-LPF-10.** A federation message's `msg_id` is the event identifier of the sender's `FederatedMessageSent`, which is known only after sequencing. The federation-gateway MUST therefore publish `FederatedMessageSent` with `msg_id` `@self:event` and the unsigned message body, and construct and sign the federation envelope (Volume 7, chapter 4, section 4.2.3) as an effect after the event is committed, journalled under the key `<event id>#0` (chapter 8, section 8.8). Re-sending after a crash re-uses the journalled signed bytes.

### 7.5.1 `IdentityTransitionRecorded`

| Attribute | Value |
|-----------|-------|
| Category | `state`, spontaneous for the DLA's own genesis |
| Producers | federation-gateway |
| Default subscribers | trust-service, identity-service, federation-gateway |
| Disclosure default | `internal` |
| Creates / changes | records a genesis or key transition record for the self or a peer |

Accepted from Volume 7 (chapter 2, section 2.3.3): without it, signature verification during replay would depend on records outside the log.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `dla` | ElementRef<dla> | R | The self element or the peer element. |
| `record_kind` | `genesis` \| `rotation` \| `exclusion` | R | |
| `epoch` | integer | R | Key epoch after the transition. |
| `pin` | string | R | The DLA's pin (hash of its genesis record). |
| `record` | ContentRef | R | The record bytes and signatures, as a blob. |
| `record_sha256` | string | R | |
| `verified` | boolean | R | For peers: whether the chain verified to the pin. Always `true` for the self. |
| `revoke_from` | integer | O | For exclusions: the time from which the excluded key's signatures are void. |

Example (committed as seq 31000): the DLA's own genesis when federation is enabled.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "disclosure": "internal",
  "occurred_at": 1796167838140,
  "payload": {
    "dla": "dla.pat-01/dla/0000000001",
    "epoch": 1,
    "pin": "7c4e9a12d0b35f68e21a94c07bd3f5e86a1c29d4b7e03f5a8c6d12e9f40b7a35",
    "record": {"blob": "blob:sha256:b2d07e069d75befe5a5ddae63f23000909be56354546711f09ad86b4bbc03f09", "media_type": "text/plain", "ref_kind": "blob"},
    "record_kind": "genesis",
    "record_sha256": "b2d07e069d75befe5a5ddae63f23000909be56354546711f09ad86b4bbc03f09",
    "verified": true
  },
  "producer": {"instance": "fg-1", "service": "federation-gateway"},
  "producer_event_key": "federation-gateway/fg-1.e1/000000000003",
  "provenance": {"origin": "assigned", "sources": ["dla.pat-01/dla/0000000001"]},
  "subjects": ["dla.pat-01/dla/0000000001"],
  "type": "IdentityTransitionRecorded",
  "type_version": "1.0"
}
```

### 7.5.2 `PeerDiscovered`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | federation-gateway |
| Default subscribers | interaction-service, policy-service, trust-service, identity-service, federation-gateway |
| Disclosure default | `internal` |
| Creates / changes | creates a peer `dla` element (`@self`) |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `peer` | ElementRef<dla> | R | `@self`. |
| `dla_id` | string | R | The peer's display identifier. |
| `pin` | string | R | |
| `epoch` | integer | R | |
| `view_hash` | string | R | |
| `endpoint` | string | R | |
| `channel` | `direct` \| `introduced` \| `directory` \| `well-known` \| `first-contact` | R | Volume 7, chapter 2, section 2.4.1. |
| `pin_basis` | `introduced` \| `attested` \| `directory` \| `first-use` | R | |
| `introduced_by` | ElementRef<event> | O | The introduction or attestation used. |
| `public_key` | string | R | Operational key at `epoch`. |

Example (committed as seq 24610, in April 2026), which is how `dla.ben-01` became local element `dla.pat-01/dla/0000024610` (chapter 2, section 2.10):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000024608",
  "disclosure": "internal",
  "occurred_at": 1776162678140,
  "payload": {
    "channel": "direct",
    "dla_id": "dla.ben-01",
    "endpoint": "https://fed.ben.example.org/dla/v1/inbox",
    "epoch": 1,
    "peer": "@self",
    "pin": "b81e4c0a6f93d2e7c5a1f0b4d8e36a92c7f15b0e4a6d93c2f8e1b7a05d4c9e36",
    "pin_basis": "introduced",
    "public_key": "fc51cd8e6218a1a38da47ed00230f0580816ed13ba3303ac5deb911548908025",
    "view_hash": "2ef16575e5caeb1a81ca93759099fcce367709f99d29e28251305083bd31250c"
  },
  "producer": {"instance": "fg-1", "service": "federation-gateway"},
  "producer_event_key": "federation-gateway/fg-1.e1/000000000140",
  "provenance": {"origin": "observed", "source_events": ["dla.pat-01/event/0000024608"]},
  "subjects": ["@self"],
  "type": "PeerDiscovered",
  "type_version": "1.0"
}
```

### 7.5.3 `PeerTrustNegotiated`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | federation-gateway |
| Default subscribers | policy-service, trust-service, federation-gateway |
| Disclosure default | `internal` |
| Creates / changes | records an agreement's terms and status for a peer |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `peer` | ElementRef<dla> | R | |
| `agreement_hash` | string | R | |
| `status` | `in-force` \| `suspended` \| `ended` | R | |
| `terms` | object | R | The accepted proposal: domains, message types, personal data, rate limits, forwarding, duration. |
| `protocol_version` | string | R | The negotiated `fed` version (chapter 10, section 10.7). |
| `initial_trust` | [object] | O | Initial trust the agreement specifies, `{"domain", "facet", "opinion"}`, which the trust-service records by `TrustAssigned` (source `federation-agreement`). |
| `messages` | {ElementRef<event>} | R | The `FederatedMessageReceived`/`Sent` events of the negotiation. |

Example (committed as seq 41240):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000041238",
  "disclosure": "internal",
  "occurred_at": 1798236318140,
  "payload": {
    "agreement_hash": "4d1f0c9e8b7a6d5c4b3a29180f7e6d5c4b3a2918f0e1d2c3b4a5968778695a4b",
    "messages": ["dla.pat-01/event/0000041226", "dla.pat-01/event/0000041231", "dla.pat-01/event/0000041238"],
    "peer": "dla.pat-01/dla/0000024610",
    "protocol_version": "1.0",
    "status": "in-force",
    "terms": {"domains": ["java"], "duration_days": 365, "forwarding": {"hop_limit": 1, "permitted": true}, "message_types": ["attestation.issue", "attestation.revoke", "claim.offer", "claim.request", "claim.share", "error", "notice", "receipt"], "rate_limits": {"claim_offer_per_hour": 20, "per_day": 200}}
  },
  "producer": {"instance": "fg-1", "service": "federation-gateway"},
  "producer_event_key": "federation-gateway/fg-1.e1/000000000151",
  "provenance": {"origin": "observed", "source_events": ["dla.pat-01/event/0000041238"]},
  "subjects": ["dla.pat-01/dla/0000024610"],
  "type": "PeerTrustNegotiated",
  "type_version": "1.0"
}
```

`origin` is `observed` because the agreement records what both parties exchanged and accepted; the event sets no opinion.

### 7.5.4 `FederatedMessageSent`

| Attribute | Value |
|-----------|-------|
| Category | `observation`; signed by the DLA's federation key |
| Producers | federation-gateway |
| Default subscribers | policy-service, identity-service, federation-gateway |
| Disclosure default | `internal` (`personal` when the body contains personal data under a grant) |
| Creates / changes | nothing; the gateway's delivery projection records the message |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `msg_id` | ElementRef<event> | R | `@self:event` (EVT-LPF-10). |
| `msg_type` | string | R | Volume 7, chapter 4, Table 4.1. |
| `peer` | ElementRef<dla> | R | |
| `to` | object | R | `{"dla_id": string, "pin": string}`. |
| `fed` | string | R | Protocol version. |
| `agreement` | string | N | |
| `peer_seq` | integer | R | |
| `in_reply_to` | string | N | Foreign `msg_id`. |
| `depends_on` | [string] | O | |
| `conversation` | string | R | |
| `body` | ContentRef | R | The body as sent (before encryption), as a blob. |
| `body_hash` | string | R | |
| `body_enc` | `none` \| `x25519-chacha20poly1305` | R | |
| `expires_at` | integer | R | |
| `disclosure_explanation` | ElementRef<explanation> | O | The `may_disclose` decisions for elements in the body. |
| `grants` | {ElementRef<event>} | O | Grants under which personal data was included. |
| `dp` | object | O | For `statistic.release`: `{"mechanism": "two-sided-geometric", "alpha": Rational, "epsilon_spent": string, "noise_draw": integer, "budget_period": string}`; the draw is recorded so replay re-applies it and never redraws (Volume 7, chapter 3, section 3.8.1). |

Example (committed as seq 41260): a `claim.offer` to `dla.ben-01`.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000041258",
  "correlation_id": "fed-@self",
  "disclosure": "internal",
  "occurred_at": 1798240358140,
  "payload": {
    "agreement": "4d1f0c9e8b7a6d5c4b3a29180f7e6d5c4b3a2918f0e1d2c3b4a5968778695a4b",
    "body": {"blob": "blob:sha256:a3c9e1f05b7d2c48e6a0f3b9d17c5e2a8f4b0c6d3e9a1f7b5c2d8e0a4f6b3c19", "media_type": "application/json", "ref_kind": "blob"},
    "body_enc": "none",
    "body_hash": "a3c9e1f05b7d2c48e6a0f3b9d17c5e2a8f4b0c6d3e9a1f7b5c2d8e0a4f6b3c19",
    "conversation": "dla.pat-01/event/0000041260",
    "expires_at": 1798845158140,
    "fed": "1.0",
    "in_reply_to": null,
    "msg_id": "@self:event",
    "msg_type": "claim.offer",
    "peer": "dla.pat-01/dla/0000024610",
    "peer_seq": 3,
    "to": {"dla_id": "dla.ben-01", "pin": "b81e4c0a6f93d2e7c5a1f0b4d8e36a92c7f15b0e4a6d93c2f8e1b7a05d4c9e36"}
  },
  "producer": {"instance": "fg-1", "service": "federation-gateway"},
  "producer_event_key": "federation-gateway/fg-1.e1/000000000170",
  "provenance": {"origin": "observed", "reads": [{"as_of": 41259, "query": "may_disclose", "service": "policy-service", "subject": "dla.pat-01/claim/0000031177"}], "source_events": ["dla.pat-01/event/0000041258"]},
  "signature": {"alg": "ed25519", "public_key": "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c", "sig": "acd962830f406f12596203d37b1251d5254a015add82b42bba3c6c46c72a4dcc92fd69c9a58b6ce0ada05f89ea99155522fd20fcc9291c883a83a677e73ac60e", "signer": "dla.pat-01/dla/0000000001"},
  "subjects": ["dla.pat-01/claim/0000031177", "dla.pat-01/dla/0000024610"],
  "type": "FederatedMessageSent",
  "type_version": "1.0"
}
```

`conversation` equals the message's own `msg_id` once resolved, because the message opens the exchange.

### 7.5.5 `FederatedMessageReceived`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | federation-gateway |
| Default subscribers | reflection-service, federation-gateway |
| Disclosure default | `internal` (`personal` when the body carries personal data) |
| Creates / changes | nothing; the gateway converts accepted content into proposals |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `peer` | ElementRef<dla> | N | `null` if the sender is not yet known. |
| `from` | object | R | `{"dla_id", "pin", "epoch"}`. |
| `msg_id` | string (foreign allowed) | R | |
| `msg_type` | string | R | |
| `fed` | string | R | |
| `peer_seq` | integer | O | |
| `accepted` | boolean | R | |
| `failed_step` | integer | O | The receiving pipeline step that failed (Volume 7, chapter 4, section 4.2.4). |
| `body_hash` | string | R | |
| `body` | ContentRef | O | Present only for messages that passed signature verification (step 5). |
| `sig` | object | O | The peer's signature object, kept for later verification. |
| `sender_confidence` | object | O | Informative only; never enters computation. |
| `transport` | object | R | `{"via": "bridge" \| "relay" \| "direct", "received_at": integer}`. `direct` is a message taken on the federation-gateway's own incoming listener, which accepts only sealed bodies (Volume 7, chapter 4, section 4.8.5; ADR-019). |
| `activity` | ElementRef<activity> | O | The `federation-exchange` Activity. |

Example (committed as seq 41270): a verified `claim.offer` from `dla.ben-01`.

```json
{
  "actor": "dla.pat-01/dla/0000024610",
  "category": "observation",
  "correlation_id": "fed-0000041260",
  "disclosure": "internal",
  "occurred_at": 1798242378140,
  "payload": {
    "accepted": true,
    "body": {"blob": "blob:sha256:aacfb0856f127189f2a39213548f87111d8a3b99d346a1d3464593de0ec55eb9", "media_type": "application/json", "ref_kind": "blob"},
    "body_hash": "aacfb0856f127189f2a39213548f87111d8a3b99d346a1d3464593de0ec55eb9",
    "fed": "1.0",
    "from": {"dla_id": "dla.ben-01", "epoch": 1, "pin": "b81e4c0a6f93d2e7c5a1f0b4d8e36a92c7f15b0e4a6d93c2f8e1b7a05d4c9e36"},
    "msg_id": "dla.ben-01/event/0000006412",
    "msg_type": "claim.offer",
    "peer": "dla.pat-01/dla/0000024610",
    "peer_seq": 5,
    "transport": {"received_at": 1798242378000, "via": "bridge"}
  },
  "producer": {"instance": "fg-1", "service": "federation-gateway"},
  "producer_event_key": "federation-gateway/fg-1.e1/000000000172",
  "provenance": {"origin": "observed", "sources": ["dla.pat-01/dla/0000024610"]},
  "subjects": ["dla.pat-01/dla/0000024610"],
  "type": "FederatedMessageReceived",
  "type_version": "1.0"
}
```

The actor is the peer: the observation records the peer's act. Its Claims enter as `ClaimProposed` and `EvidenceProposed` from the federation-gateway with `provenance.origin` `proposed` and `origin_id` set; nothing the peer sends becomes state directly.

### 7.5.6 `AttestationIssued`

| Attribute | Value |
|-----------|-------|
| Category | `state`; signed when the issuer is the DLA itself |
| Producers | federation-gateway |
| Default subscribers | trust-service, federation-gateway |
| Disclosure default | `internal` (`personal` for attestations about a person) |
| Creates / changes | creates an attestation record (`@self:event` when issued locally) |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `attestation` | string | R | `@self:event` for local issuance; the issuer's event id (foreign) for a received one. |
| `issuer` | ElementRef<dla> | R | The self element or the peer. |
| `subject` | object | R | `{"kind": string, "ref": ElementRef (O), "external_refs": [ExternalRef] (O), "pseudonym": string (O)}`. |
| `domain` | string | R | Domain label as attested, with local mapping in `domain_ref`. |
| `domain_ref` | ElementRef<concept\|role> | O | |
| `facet` | Trust `facet` | R | |
| `opinion` | Opinion | R | The issuer's stated opinion; an input to the recipient, never its result. |
| `basis` | object | R | `{"positive": integer, "negative": integer, "kinds": [string]}`. |
| `issued_at`, `expires_at` | integer | R | |
| `record` | ContentRef | R | The signed attestation bytes. |
| `received_in` | ElementRef<event> | O | For received attestations: the `FederatedMessageReceived`. |
| `grant` | ElementRef<event> | O | Required for attestations about a person. |

Example (committed as seq 41300): the DLA attests its trust in Jøsang's *Subjective Logic* (Resource `resource/0000000731`) to its peers.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000041298",
  "disclosure": "internal",
  "occurred_at": 1798248438140,
  "payload": {
    "attestation": "@self:event",
    "basis": {"kinds": ["claim-fate", "evidence-reference-fidelity"], "negative": 1, "positive": 23},
    "domain": "trust-systems",
    "domain_ref": "dla.pat-01/concept/0000001102",
    "expires_at": 1813800000000,
    "facet": "ability",
    "issued_at": 1798248438140,
    "issuer": "dla.pat-01/dla/0000000001",
    "opinion": {"a": "1/2", "b": "17/20", "d": "1/50", "u": "13/100"},
    "record": {"blob": "blob:sha256:3f6052d7c98e24ff2c139aaf33236c3582f332870f7e6d7ec54edfb61949a5a8", "media_type": "application/json", "ref_kind": "blob"},
    "subject": {"external_refs": [{"scheme": "doi", "value": "10.1007/978-3-319-42337-1"}], "kind": "resource", "ref": "dla.pat-01/resource/0000000731"}
  },
  "producer": {"instance": "fg-1", "service": "federation-gateway"},
  "producer_event_key": "federation-gateway/fg-1.e1/000000000181",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000041298"]},
  "signature": {"alg": "ed25519", "public_key": "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c", "sig": "7877af5128057f90ae382ce9fed8d749e104e709919064d96af6b2420f5f4672921c404b5544b6cf7b3f2184c0a4082efe2b2933c02cccd59ef0a595850b3a06", "signer": "dla.pat-01/dla/0000000001"},
  "subjects": ["dla.pat-01/concept/0000001102", "dla.pat-01/resource/0000000731"],
  "type": "AttestationIssued",
  "type_version": "1.0"
}
```

The opinion `(17/20, 1/50, 13/100)` sums to 1 and has `u ≤ 2/5`, meeting the minimum evidence level for issuance (Volume 7, chapter 2, section 2.7.2).

### 7.5.7 `AttestationRevoked`

| Attribute | Value |
|-----------|-------|
| Category | `state`; signed when the issuer is the DLA itself |
| Producers | federation-gateway |
| Default subscribers | trust-service, federation-gateway |
| Disclosure default | `internal` |
| Creates / changes | voids an attestation record |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `attestation` | string | R | The attestation identifier (local event id or foreign). |
| `issuer` | ElementRef<dla> | R | |
| `reason` | `trust-dropped` \| `subject-request` \| `issued-in-error` \| `key-compromised` | R | |
| `revoked_at` | integer | R | |
| `detail` | string | O | |
| `received_in` | ElementRef<event> | O | |

**Effects.** The trust-service removes the attestation's contribution and recomputes the affected relations (Ontology chapter 4, section 4.7, triggered review).

Example (committed as seq 48900): `dla.ben-01` revokes an attestation it had issued about a tutorial website after finding errors in it.

```json
{
  "actor": "dla.pat-01/dla/0000024610",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000048898",
  "disclosure": "internal",
  "occurred_at": 1799783638140,
  "payload": {
    "attestation": "dla.ben-01/event/0000007011",
    "detail": "Three code samples on the site found to rely on undefined behaviour.",
    "issuer": "dla.pat-01/dla/0000024610",
    "reason": "trust-dropped",
    "received_in": "dla.pat-01/event/0000048898",
    "revoked_at": 1799783000000
  },
  "producer": {"instance": "fg-1", "service": "federation-gateway"},
  "producer_event_key": "federation-gateway/fg-1.e1/000000000402",
  "provenance": {"origin": "federated", "origin_id": "dla.ben-01/event/0000007011", "source_events": ["dla.pat-01/event/0000048898"], "sources": ["dla.pat-01/dla/0000024610"]},
  "subjects": ["dla.pat-01/dla/0000024610"],
  "type": "AttestationRevoked",
  "type_version": "1.0"
}
```

A received revocation is recorded locally without an envelope signature: the peer's signature is inside the message recorded by `FederatedMessageReceived` (seq 48898), which the gateway verified before publishing (chapter 1, section 1.9.1).
