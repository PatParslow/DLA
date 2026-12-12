# Chapter 5: Event Catalogue: Trust, Goals and Discovery

This chapter specifies the events of the trust-service (trust evidence, revision, propagation, review and assignment), of the goal-service (goal proposals and the goal lifecycle) and of the discovery-service (Questions, Gaps, Investigations and Methods). Entries follow chapter 3, section 3.1. Clauses are numbered `EVT-TGD-nn`.

## 5.1 Rules common to this chapter

Three properties distinguish these events from the epistemic events of chapter 4. Trust relations are keyed, not merely identified: a Trust element's identity is fixed at creation, but its meaning is the key `(trustor, trustee, domain, facet)` with a derivation (Ontology chapter 4, section 4.2), and every trust event carries the key so that consumers can maintain key-indexed read models without resolving the element. Goals, Questions and Gaps belong to someone (a learner, the DLA, a community), so most of these events are personal. And discovery events drive the agenda: the agenda-service subscribes to every Gap and Investigation transition, because those are what it schedules.

**EVT-TGD-01.** Every trust state-change event (`TrustRevised`, `TrustPropagated`, `TrustReviewed`, `TrustAssigned`) MUST carry the relation's full key, its derivation, its resulting opinion and evidence weights, and an ExplanationRecord whose `value_of` is the relation's `#opinion` (EVT-TYP-15). A consumer MUST be able to rebuild the opinion from the event alone, without reading earlier events.

**EVT-TGD-02.** A trust event whose trustor or trustee is a person MUST have envelope disclosure at least `personal`. Trust held by the DLA in a person is personal data about that person (Ontology chapter 1, section 1.8); modelled trust between two other parties (Ontology chapter 4, section 4.5.4) is personal data about both.

**EVT-TGD-03.** Every state change to a Goal, Question, Gap or Investigation that changes its lifecycle state MUST name the new state in the payload field `state`, so that the agenda-service and the interaction-service can maintain lifecycle views without encoding the transition table of Ontology chapter 7.

## 5.2 Trust events

### 5.2.1 `TrustAssignmentProposed`

| Attribute | Value |
|-----------|-------|
| Category | `proposal` |
| Producers | audit-service (reviewer console), interaction-service (owner), policy-service (bootstrap configuration) |
| Default subscribers | trust-service, reflection-service |
| Disclosure default | `internal` (`personal` for person trustees) |
| Creates / changes | nothing; on acceptance `TrustAssigned` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `trustor` | ElementRef | R | Normally the self element. |
| `trustee` | ElementRef | R | (subject) |
| `domain` | ElementRef<concept\|role> | R | |
| `facet` | Trust `facet` | R | |
| `opinion` | Opinion | R | Assigned opinion; `u` MUST be at least 1/10 (Ontology chapter 4, section 4.6.6). |
| `assigner` | ElementRef<person> | R | (subject) The accountable person. |
| `basis` | string | R | Why, at most 1,024 characters (a credential, the set-text status, a colleague's standing). |
| `approval` | ElementRef<event> | O | A `ReviewerDecisionRecorded` of kind `trust-assignment`, where policy requires one. |

**EVT-TGD-04.** The trust-service MUST reject an assignment with `u < 1/10` (reason `kind_rule_failed`) and an assignment whose assigner lacks assigning authority under policy (reason `not_authorised`). Bootstrapping authority is held by the owner and the reviewer; after the bootstrapping sign-off, an assignment to a trustee with existing direct evidence requires a reviewer approval.

**Preconditions.** The trustee and domain exist.

**Effects.** None until a fate.

**Causation.** The reviewer command or owner request.

Example (committed as seq 20324): Sam, as owner's delegate and reviewer, assigns high ability trust in the module handbook as a source on the module's arrangements, through the interaction-service.

```json
{
  "actor": "dla.pat-01/person/0000000203",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000020323",
  "disclosure": "internal",
  "occurred_at": 1794011286140,
  "payload": {
    "assigner": "dla.pat-01/person/0000000203",
    "basis": "Official handbook issued by the School for CS1OOP 2026/27; authoritative on deadlines and assessment arrangements.",
    "domain": "dla.pat-01/concept/0000000410",
    "facet": "ability",
    "opinion": {"a": "1/2", "b": "9/10", "d": "0/1", "u": "1/10"},
    "trustee": "dla.pat-01/resource/0000020322",
    "trustor": "dla.pat-01/dla/0000000001"
  },
  "producer": {"instance": "is-1", "service": "interaction-service"},
  "producer_event_key": "interaction-service/is-1.e1/000000008760",
  "provenance": {"origin": "proposed", "source_events": ["dla.pat-01/event/0000020323"], "sources": ["dla.pat-01/person/0000000203"]},
  "subjects": ["dla.pat-01/dla/0000000001", "dla.pat-01/person/0000000203", "dla.pat-01/resource/0000020322"],
  "type": "TrustAssignmentProposed",
  "type_version": "1.0"
}
```

The domain is `java` because the handbook's Claims are recorded in that domain; a deployment that models module administration as its own Concept would assign in that domain instead.

### 5.2.2 `TrustObserved`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | interaction-service, model-service, discovery-service, reflection-service, community-service, federation-gateway |
| Default subscribers | trust-service |
| Disclosure default | `internal` (`personal` per EVT-TGD-02) |
| Creates / changes | nothing; the trust-service publishes `TrustRevised` |

One outcome bearing on one trust key (Ontology chapter 4, section 4.6.1). Trust evidence is generated by rules, never entered (ADD chapter 7, section 7.4.2).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `trustor` | ElementRef | R | |
| `trustee` | ElementRef | R | (subject) |
| `domain` | ElementRef<concept\|role> | R | |
| `facet` | Trust `facet` | R | |
| `outcome` | `positive` \| `negative` | R | |
| `weight` | Rational | R | Raw weight before α or β (default `"1/1"`; 2 for fabrication). |
| `cause` | ElementRef<event> | R | The event that produced the outcome. |
| `cause_kind` | `claim-fate` \| `evidence-integrity` \| `evidence-reference-fidelity` \| `attribution` \| `commitment` \| `method-outcome` \| `self-prediction` \| `attestation-outcome` \| `grant-respect` \| `vouched-fabrication` | R | Which rule of ADD chapter 7, Table 7.4.2 (extended by Volume 7, chapter 2, section 2.6.3) produced it. |
| `activity` | ElementRef<activity> | N | |

**EVT-TGD-05.** Each producer MUST emit `TrustObserved` only under the rules it owns: the model-service for corroboration and evidence integrity; the reflection-service for contradiction outcomes and self-prediction checks; the discovery-service for method outcomes; the community-service and interaction-service for attribution and commitments; the federation-gateway for peer claim fate, reference fidelity, attestation outcomes and grant respect. One cause MUST NOT yield two `TrustObserved` for the same key (the de-duplication that keeps an outcome from counting twice).

**EVT-TGD-06.** No `TrustObserved` may be derived from a propagated estimate, or credit corroboration to a person whose contribution was an echo of the DLA's own suggestion (ADD chapter 7, sections 7.6.1 and 4.6.4 of the Ontology).

**Preconditions.** The cause is committed and of a kind the rule names.

**Effects.** The trust-service applies decay, then accumulates (`r += α·weight` or `s += β·weight`), quantises and publishes `TrustRevised` (ADD chapter 7, section 7.4.1).

**Causation.** `cause`.

Example (committed as seq 48851): a Claim shared by the peer `dla.ben-01` is rejected when a contradiction is resolved, the ninth outcome of Ontology chapter 4, section 4.6.1.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000048850",
  "disclosure": "internal",
  "occurred_at": 1799773740140,
  "payload": {
    "activity": null,
    "cause": "dla.pat-01/event/0000048850",
    "cause_kind": "claim-fate",
    "domain": "dla.pat-01/concept/0000000410",
    "facet": "ability",
    "outcome": "negative",
    "trustee": "dla.pat-01/dla/0000024610",
    "trustor": "dla.pat-01/dla/0000000001",
    "weight": "1/1"
  },
  "producer": {"instance": "rs-1", "service": "reflection-service"},
  "producer_event_key": "reflection-service/rs-1.e1/000000009120",
  "provenance": {"origin": "observed", "source_events": ["dla.pat-01/event/0000048850"]},
  "subjects": ["dla.pat-01/dla/0000000001", "dla.pat-01/dla/0000024610"],
  "type": "TrustObserved",
  "type_version": "1.0"
}
```

### 5.2.3 `TrustRevised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | trust-service |
| Default subscribers | policy-service, model-service, trust-service, discovery-service, reflection-service, identity-service, community-service, federation-gateway |
| Disclosure default | `internal` (`personal` per EVT-TGD-02) |
| Creates / changes | creates a direct Trust relation (`@self`) on its first evidence, or modifies one |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `trust` | ElementRef<trust> | R | `@self` when the key has no direct relation yet; the relation otherwise. |
| `trustor`, `trustee`, `domain`, `facet` | as `TrustObserved` | R | The key (trustee is a subject). |
| `derivation` | `direct` | R | Always `direct` for this type. |
| `opinion` | Opinion | R | New opinion. |
| `previous` | Opinion | N | `null` on creation. |
| `evidence` | EvidenceWeights | R | Quantised weights. |
| `delta_p` | SignedRational | R | Change in projected probability. |
| `significant_drop` | boolean | O | `true` when the projected probability fell by more than the alert threshold (default 3/20). Default `false`. |
| `basis` | {ElementRef<event>} | R | The most recent events the value rests on (at most 32). |
| `last_decayed_at` | integer | R | |
| `policy_version` | string | R | |
| `explanation` | ExplanationRecord | R | |

**Preconditions.** Applied in sequence order from `TrustObserved` (or from recomputation after an attestation revocation).

**Effects.** The trust-service updates the relation and invalidates propagation cache entries through it. The model-service updates its trust read model and recomputes affected Claims above the recomputation threshold (ADD chapter 7, section 7.3.2). The reflection-service acts on `significant_drop`. The policy-service refreshes gating and disclosure inputs. The identity-service updates self-trust in the self model; the community-service updates mutual-trust signals; the federation-gateway updates peer standing.

**Causation.** The `TrustObserved`, or the `AttestationRevoked` that triggered recomputation.

Example (committed as seq 48852), the explanation being the one shown in chapter 2, section 2.10:

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000048851",
  "disclosure": "internal",
  "occurred_at": 1799773942140,
  "payload": {
    "basis": ["dla.pat-01/event/0000048810", "dla.pat-01/event/0000048851"],
    "delta_p": "-3/20",
    "derivation": "direct",
    "domain": "dla.pat-01/concept/0000000410",
    "evidence": {"W": "2/1", "r": "8/1", "s": "2/1"},
    "explanation": {
      "id": "@self:explanation",
      "inputs": [
        {"from": "dla.pat-01/event/0000048810", "name": "previous_weights", "value": {"W": "2/1", "r": "8/1", "s": "0/1"}},
        {"from": "dla.pat-01/event/0000048851", "name": "outcome", "value": "negative"},
        {"from": "dla.pat-01/event/0000048851", "name": "weight", "value": "1/1"}
      ],
      "operator": "evidence_counts",
      "parameters": {"W": "2/1", "alpha": "1/1", "beta": "2/1", "k_ability_per_day": "499/500", "policy_version": "trust-policy@4"},
      "result": {"a": "1/2", "b": "2/3", "d": "1/6", "u": "1/6"},
      "steps": [
        {"inputs": ["previous_weights"], "note": "no whole decay period elapsed since last update", "op": "decay", "result": {"r": "8/1", "s": "0/1"}},
        {"inputs": ["outcome", "weight"], "note": "s += beta * weight", "op": "accumulate", "result": {"r": "8/1", "s": "2/1"}}
      ],
      "value_of": "dla.pat-01/trust/0000041233#opinion"
    },
    "facet": "ability",
    "last_decayed_at": 1799769000000,
    "opinion": {"a": "1/2", "b": "2/3", "d": "1/6", "u": "1/6"},
    "policy_version": "trust-policy@4",
    "previous": {"a": "1/2", "b": "4/5", "d": "0/1", "u": "1/5"},
    "trust": "dla.pat-01/trust/0000041233",
    "trustee": "dla.pat-01/dla/0000024610",
    "trustor": "dla.pat-01/dla/0000000001"
  },
  "producer": {"instance": "ts-1", "service": "trust-service"},
  "producer_event_key": "trust-service/ts-1.e1/000000014403",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000048851"], "sources": ["dla.pat-01/dla/0000024610"]},
  "subjects": ["dla.pat-01/dla/0000000001", "dla.pat-01/dla/0000024610", "dla.pat-01/trust/0000041233"],
  "type": "TrustRevised",
  "type_version": "1.0"
}
```

Projected probability falls from `4/5 + 1/2 · 1/5 = 9/10` to `2/3 + 1/2 · 1/6 = 3/4`, a change of exactly −3/20. The alert fires only on a fall of *more than* 3/20, so `significant_drop` is omitted (false). A tenth outcome of the same kind would cross it.

### 5.2.4 `TrustPropagated`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | trust-service |
| Default subscribers | model-service, trust-service, discovery-service, reflection-service, federation-gateway |
| Disclosure default | `internal` (`personal` per EVT-TGD-02) |
| Creates / changes | creates (`@self`) or replaces the value of a propagated relation |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `trust` | ElementRef<trust> | R | `@self` on first propagation for the key; the propagated relation otherwise. |
| `trustor`, `trustee`, `domain`, `facet` | as `TrustRevised` | R | The key (trustee is a subject). |
| `derivation` | `propagated` | R | |
| `opinion` | Opinion | R | Replaces the previous propagated value; propagated values are recomputed, never accumulated. |
| `evidence` | EvidenceWeights | R | Evidence-space form of `opinion`, used only for fusion with direct evidence in decisions. |
| `paths` | integer | R | Number of independent path groups fused. |
| `pruned` | boolean | O | `true` if top-k pruning applied (ADD chapter 7, section 7.4.3). |
| `purpose` | string | R | The decision that needed it, from the trust query's `purpose`. |
| `explanation` | ExplanationRecord | R | Every path with every hop opinion. |

**EVT-TGD-07.** A propagated value MUST NOT be fed back as evidence into any relation on its paths (Ontology chapter 4, section 4.6.4), and the trust-service MUST invalidate it when any relation on any of its paths changes.

**Preconditions.** No direct relation exists for the key, or its `u` exceeds 4/5.

**Effects.** The trust-service caches the value. Consumers use it fused with any direct relation for the key.

**Causation.** The query or event that needed it (the `ClaimProposed` being weighed, the `ActivityStarted` of a peer suggestion).

Example (committed as seq 48870): the Dara example of Ontology chapter 4, section 4.6.3, computed when the interaction-service considers suggesting Dara as a peer explainer in recursion.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000048868",
  "disclosure": "personal",
  "occurred_at": 1799777578140,
  "payload": {
    "derivation": "propagated",
    "domain": "dla.pat-01/concept/0000000880",
    "evidence": {"W": "2/1", "r": "40/9", "s": "4/9"},
    "explanation": {
      "id": "@self:explanation",
      "inputs": [
        {"from": "dla.pat-01/trust/0000012044", "name": "dla_sam_recommender", "value": {"a": "1/2", "b": "4/5", "d": "1/20", "u": "3/20"}},
        {"from": "dla.pat-01/trust/0000030512", "name": "sam_dara_functional", "value": {"a": "1/2", "b": "7/10", "d": "1/10", "u": "1/5"}},
        {"from": "dla.pat-01/trust/0000016801", "name": "dla_ama_recommender", "value": {"a": "1/2", "b": "1/2", "d": "1/10", "u": "2/5"}},
        {"from": "dla.pat-01/trust/0000030530", "name": "ama_dara_functional", "value": {"a": "1/2", "b": "4/5", "d": "0/1", "u": "1/5"}}
      ],
      "operator": "propagation",
      "parameters": {"lambda": "4/5", "max_hops": 3, "policy_version": "trust-policy@4"},
      "result": {"a": "1/2", "b": "20/31", "d": "2/31", "u": "9/31"},
      "steps": [
        {"inputs": ["dla_sam_recommender", "sam_dara_functional"], "note": "path 1, one intermediary, no path-length discount", "op": "discount", "result": {"a": "1/2", "b": "14/25", "d": "2/25", "u": "9/25"}},
        {"inputs": ["dla_ama_recommender", "ama_dara_functional"], "note": "path 2, one intermediary", "op": "discount", "result": {"a": "1/2", "b": "2/5", "d": "0/1", "u": "3/5"}},
        {"inputs": [], "note": "paths share no intermediary; r = 28/9 + 4/3, s = 4/9", "op": "cumulative_fusion", "result": {"a": "1/2", "b": "20/31", "d": "2/31", "u": "9/31"}}
      ],
      "value_of": "dla.pat-01/trust/0000048870#opinion"
    },
    "facet": "ability",
    "opinion": {"a": "1/2", "b": "20/31", "d": "2/31", "u": "9/31"},
    "paths": 2,
    "purpose": "peer-suggestion",
    "trust": "@self",
    "trustee": "dla.pat-01/person/0000000224",
    "trustor": "dla.pat-01/dla/0000000001"
  },
  "producer": {"instance": "ts-1", "service": "trust-service"},
  "producer_event_key": "trust-service/ts-1.e1/000000014410",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000048868"]},
  "subjects": ["@self", "dla.pat-01/dla/0000000001", "dla.pat-01/person/0000000224"],
  "type": "TrustPropagated",
  "type_version": "1.0"
}
```

The exact result `(20/31, 2/31, 9/31) ≈ (0.645, 0.065, 0.290)` matches the Ontology's decimal working. Dara is `person/0000000224`, a consenting principal.

### 5.2.5 `TrustReviewed`

| Attribute | Value |
|-----------|-------|
| Category | `state`; spontaneous when decay is applied lazily at a decision |
| Producers | trust-service |
| Default subscribers | model-service, trust-service, discovery-service, reflection-service |
| Disclosure default | `internal` (`personal` per EVT-TGD-02) |
| Creates / changes | applies decay to a relation; `active` → `archived` with `archived` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `trust` | ElementRef<trust> | R | |
| `trustor`, `trustee`, `domain`, `facet`, `derivation` | as `TrustRevised` | R | The key (trustee is a subject) and the derivation reviewed. |
| `opinion` | Opinion | R | After decay. |
| `evidence` | EvidenceWeights | R | After decay and quantisation. |
| `periods` | integer | R | Whole decay periods applied. |
| `archived` | boolean | O | `true` archives the relation (Ontology chapter 7, section 7.5). Default `false`. |
| `archive_reason` | `trustee-erased` \| `trustee-gone` \| `unused-thin` | O | Required with `archived`. |
| `last_decayed_at` | integer | R | |
| `explanation` | ExplanationRecord | R | |

**Preconditions.** At least one whole period has elapsed since `last_decayed_at`, or the relation meets an archive condition. Decay uses the event's `occurred_at`, never wall-clock time at application.

**Effects.** As for `TrustRevised` without trust evidence; the discovery-service checks self-knowledge and coverage conditions on growing uncertainty.

**Causation.** The `trust-review` `AgendaItemDispatched`; none for lazy decay at a decision.

Example (committed as seq 48890): a weekly review decays the DLA's ability trust in the *Java Language Specification* in `java` by seven daily periods.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000048886",
  "correlation_id": "agd-0000048886",
  "disclosure": "internal",
  "occurred_at": 1799781618140,
  "payload": {
    "derivation": "direct",
    "domain": "dla.pat-01/concept/0000000410",
    "evidence": {"W": "2/1", "r": "9860837/1000000", "s": "0/1"},
    "explanation": {
      "id": "@self:explanation",
      "inputs": [{"from": "dla.pat-01/event/0000047140", "name": "previous_weights", "value": {"W": "2/1", "r": "10/1", "s": "0/1"}}],
      "operator": "decay",
      "parameters": {"k_ability_per_day": "499/500", "periods": 7, "policy_version": "trust-policy@4", "quantum": "1/1000000"},
      "result": {"a": "1/2", "b": "9860837/11860837", "d": "0/1", "u": "2000000/11860837"},
      "value_of": "dla.pat-01/trust/0000004121#opinion"
    },
    "facet": "ability",
    "last_decayed_at": 1799781618140,
    "opinion": {"a": "1/2", "b": "9860837/11860837", "d": "0/1", "u": "2000000/11860837"},
    "periods": 7,
    "trust": "dla.pat-01/trust/0000004121",
    "trustee": "dla.pat-01/resource/0000000522",
    "trustor": "dla.pat-01/dla/0000000001"
  },
  "producer": {"instance": "ts-1", "service": "trust-service"},
  "producer_event_key": "trust-service/ts-1.e1/000000014419",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000048886"]},
  "subjects": ["dla.pat-01/dla/0000000001", "dla.pat-01/resource/0000000522", "dla.pat-01/trust/0000004121"],
  "type": "TrustReviewed",
  "type_version": "1.0"
}
```

`r = 10 × (499/500)^7 = 9.8608372...`, quantised to `9860837/1000000`. The opinion is computed from the quantised weight, so `b ≈ 0.8314` and `u ≈ 0.1686`: a week without new evidence moves about 0.0019 of mass into uncertainty.

### 5.2.6 `TrustAssigned`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | trust-service |
| Default subscribers | model-service, trust-service, discovery-service, reflection-service, identity-service, federation-gateway; routed to the proposer |
| Disclosure default | `internal` (`personal` per EVT-TGD-02) |
| Creates / changes | creates an assigned relation (`@self`) or replaces an assigned value |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `trust` | ElementRef<trust> | R | |
| `trustor`, `trustee`, `domain`, `facet` | as `TrustRevised` | R | The key (trustee is a subject). |
| `derivation` | `assigned` | R | |
| `opinion` | Opinion | R | As proposed. |
| `evidence` | EvidenceWeights | R | Equivalent weights `r = W·b/u`, `s = W·d/u`, from which later decay and accumulation proceed. |
| `assigner` | ElementRef<person> | R | (subject) |
| `proposal` | ElementRef<event> | R | |
| `approval` | ElementRef<event> | O | |
| `source` | `bootstrap` \| `reviewer` \| `owner` \| `federation-agreement` | R | |
| `explanation` | ExplanationRecord | R | |

**Preconditions.** EVT-TGD-04 holds.

**Effects.** As for `TrustRevised`. From the next evidence on, the relation behaves like direct trust; the assigned origin remains in its provenance.

**Causation.** The proposal, or the `PeerTrustNegotiated` whose agreement specifies initial trust (Volume 7, chapter 2, section 2.6.1).

Example (committed as seq 20326):

```json
{
  "actor": "dla.pat-01/person/0000000203",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020324",
  "disclosure": "internal",
  "occurred_at": 1794011690140,
  "payload": {
    "assigner": "dla.pat-01/person/0000000203",
    "derivation": "assigned",
    "domain": "dla.pat-01/concept/0000000410",
    "evidence": {"W": "2/1", "r": "18/1", "s": "0/1"},
    "explanation": {
      "id": "@self:explanation",
      "inputs": [{"from": "dla.pat-01/event/0000020324", "name": "assigned_opinion", "value": {"a": "1/2", "b": "9/10", "d": "0/1", "u": "1/10"}}],
      "operator": "assignment_to_evidence",
      "parameters": {"W": "2/1", "min_u": "1/10", "policy_version": "trust-policy@4"},
      "result": {"W": "2/1", "r": "18/1", "s": "0/1"},
      "value_of": "dla.pat-01/trust/0000020326#opinion"
    },
    "facet": "ability",
    "opinion": {"a": "1/2", "b": "9/10", "d": "0/1", "u": "1/10"},
    "proposal": "dla.pat-01/event/0000020324",
    "source": "reviewer",
    "trust": "@self",
    "trustee": "dla.pat-01/resource/0000020322",
    "trustor": "dla.pat-01/dla/0000000001"
  },
  "producer": {"instance": "ts-1", "service": "trust-service"},
  "producer_event_key": "trust-service/ts-1.e1/000000009870",
  "provenance": {"explanation": "@self:explanation", "origin": "assigned", "source_events": ["dla.pat-01/event/0000020324"], "sources": ["dla.pat-01/person/0000000203"]},
  "subjects": ["@self", "dla.pat-01/dla/0000000001", "dla.pat-01/person/0000000203", "dla.pat-01/resource/0000020322"],
  "type": "TrustAssigned",
  "type_version": "1.0"
}
```

## 5.3 Goal events

### 5.3.1 `GoalProposed`

| Attribute | Value |
|-----------|-------|
| Category | `proposal` |
| Producers | perception-gateway, interaction-service, discovery-service, reflection-service, identity-service |
| Default subscribers | goal-service |
| Disclosure default | `personal` (`internal` for the DLA's own goals) |
| Creates / changes | nothing; on acceptance `GoalAdopted` (or a change to an existing Goal) |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `owner` | ElementRef<person\|dla\|community> | R | (subject) Whose goal. |
| `statement` | string | R | At most 1,024 characters. |
| `desired_state` | [Condition] | R | At least one Condition (chapter 2, section 2.13). |
| `success_criteria` | object | R | `{"text": string, "conditions": [Condition] (O), "confirmation_by": ElementRef<person> (O)}`. |
| `parent` | ElementRef<goal> | O | |
| `priority` | Rational | R | Owner's stated priority in [0, 1]. |
| `horizon` | integer | O | Target time. |
| `origin` | {ElementRef} | R | Why: a request, a module specification Resource, a Gap. |
| `goal` | ElementRef<goal> | O | An existing Goal, when proposing a change. |
| `change` | `revise` \| `suspend` \| `resume` \| `abandon` | O | With `goal`. |

**Preconditions.** For a person owner, the person is a consenting principal for goal modelling.

**Effects.** None until a fate.

**Causation.** The extraction or request.

Example (committed as seq 20690): Ama says they want to be confident with interfaces before reading week.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000020689",
  "correlation_id": "act-0000020685",
  "disclosure": "personal",
  "occurred_at": 1794085218140,
  "payload": {
    "desired_state": [{"args": ["dla.pat-01/person/0000000214", "dla.pat-01/concept/0000000917"], "max_u": "1/5", "min_b": "7/10", "predicate": "understands"}],
    "horizon": 1794614400000,
    "origin": ["dla.pat-01/event/0000020687"],
    "owner": "dla.pat-01/person/0000000214",
    "parent": "dla.pat-01/goal/0000017650",
    "priority": "7/10",
    "statement": "Ama can explain when to use an interface rather than an abstract class, before reading week.",
    "success_criteria": {"confirmation_by": "dla.pat-01/person/0000000214", "text": "Ama explains the difference correctly and says they feel confident with it."}
  },
  "producer": {"instance": "pg-1", "service": "perception-gateway"},
  "producer_event_key": "perception-gateway/pg-1.e1/000000012402",
  "provenance": {"model_calls": ["dla.pat-01/event/0000020689"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020687", "dla.pat-01/event/0000020689"], "sources": ["dla.pat-01/person/0000000214"]},
  "subjects": ["dla.pat-01/goal/0000017650", "dla.pat-01/person/0000000214"],
  "type": "GoalProposed",
  "type_version": "1.0"
}
```

### 5.3.2 `GoalAdopted`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | goal-service |
| Default subscribers | agenda-service, goal-service, discovery-service, reflection-service, identity-service; routed to the proposer |
| Disclosure default | `personal` |
| Creates / changes | creates a Goal (`@self`), state `adopted`, or `modelled` when `adopted_by_dla` is `false` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `goal` | ElementRef<goal> | R | `@self`. |
| `owner`, `statement`, `desired_state`, `success_criteria`, `priority`, `origin` | as proposed | R | (owner is a subject) |
| `parent` | ElementRef<goal> | N | |
| `horizon` | integer | N | |
| `adopted_by_dla` | boolean | R | |
| `state` | `adopted` \| `modelled` | R | EVT-TGD-03. |
| `values_check` | object | R | `{"conflicts": {ElementRef<claim>} (O), "capability_note": string (O)}` (ADD chapter 8, section 8.2.1). |
| `effective_priority` | Rational | R | |
| `progress` | Opinion | R | Initial progress from the conditions. |
| `review_at` | integer | R | |
| `proposal` | ElementRef<event> | N | |
| `explanation` | ExplanationRecord | R | Effective priority and the adoption decision. |

**EVT-TGD-08.** A goal that conflicts with a value Claim MUST be recorded with `adopted_by_dla` `false` and the conflicting Claims listed, not rejected: modelling a goal the DLA will not pursue is information the interaction-service needs to explain the DLA's position (Ontology chapter 5, section 5.1.4).

**Effects.** The agenda-service schedules a goal review and uses `effective_priority`; the discovery-service runs missing-claim and learner-prerequisite rules; the identity-service adds the Goal to the learner model.

**Causation.** The proposal.

Example (committed as seq 20693):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020690",
  "correlation_id": "act-0000020685",
  "disclosure": "personal",
  "occurred_at": 1794085824140,
  "payload": {
    "adopted_by_dla": true,
    "desired_state": [{"args": ["dla.pat-01/person/0000000214", "dla.pat-01/concept/0000000917"], "max_u": "1/5", "min_b": "7/10", "predicate": "understands"}],
    "effective_priority": "21/40",
    "explanation": {
      "id": "@self:explanation",
      "inputs": [
        {"from": "dla.pat-01/event/0000020690", "name": "stated_priority", "value": "7/10"},
        {"from": "dla.pat-01/event/0000020690", "name": "horizon_factor", "value": "3/4"}
      ],
      "operator": "goal_priority_v1",
      "parameters": {"policy_version": "goal-policy@2"},
      "result": "21/40",
      "value_of": "dla.pat-01/goal/0000020693#effective_priority"
    },
    "goal": "@self",
    "horizon": 1794614400000,
    "origin": ["dla.pat-01/event/0000020687"],
    "owner": "dla.pat-01/person/0000000214",
    "parent": "dla.pat-01/goal/0000017650",
    "priority": "7/10",
    "progress": {"a": "1/2", "b": "1/5", "d": "0/1", "u": "4/5"},
    "proposal": "dla.pat-01/event/0000020690",
    "review_at": 1794258000000,
    "state": "adopted",
    "statement": "Ama can explain when to use an interface rather than an abstract class, before reading week.",
    "success_criteria": {"confirmation_by": "dla.pat-01/person/0000000214", "text": "Ama explains the difference correctly and says they feel confident with it."},
    "values_check": {}
  },
  "producer": {"instance": "gs-1", "service": "goal-service"},
  "producer_event_key": "goal-service/gs-1.e1/000000004020",
  "provenance": {"explanation": "@self:explanation", "model_calls": ["dla.pat-01/event/0000020689"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020690"], "sources": ["dla.pat-01/person/0000000214"]},
  "subjects": ["@self", "dla.pat-01/goal/0000017650", "dla.pat-01/person/0000000214"],
  "type": "GoalAdopted",
  "type_version": "1.0"
}
```

`values_check` is `{}` because no conflicts or notes apply (an object, unlike a list, is written empty rather than omitted when required).

### 5.3.3 `GoalRevised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | goal-service |
| Default subscribers | agenda-service, goal-service, discovery-service, reflection-service, identity-service |
| Disclosure default | `personal` |
| Creates / changes | modifies a Goal; `suspended` → `active` (resume), `satisfied` → `active` (regression), `adopted` → `active` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `goal` | ElementRef<goal> | R | |
| `owner` | ElementRef | R | (subject) |
| `reason` | `horizon-changed` \| `priority-recomputed` \| `progress` \| `stalled` \| `resumed` \| `regressed` \| `revised-by-owner` \| `work-scheduled` | R | |
| `changes` | object | O | Changed fields: `statement`, `desired_state`, `horizon`, `priority`, `parent`. |
| `state` | `adopted` \| `active` \| `suspended` \| `satisfied` | R | Resulting state. |
| `effective_priority` | Rational | R | |
| `progress` | Opinion | R | |
| `explanation` | ExplanationRecord | R | |
| `cause` | ElementRef<event> | R | |

**Preconditions.** Something in the payload differs from the Goal's current values.

**Effects.** The agenda-service re-prioritises items tied to the Goal (the path by which "the exam is next week" changes overnight work, ADD chapter 8, section 8.2.4).

**Causation.** `cause`.

Example (committed as seq 20664): the exam moves earlier (ch 3, seq 20660); after the model-service records the new date (seq 20663), the goal-service shortens the horizon of Ama's exam goal.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020663",
  "disclosure": "personal",
  "occurred_at": 1794079966140,
  "payload": {
    "cause": "dla.pat-01/event/0000020663",
    "changes": {"horizon": 1799827200000},
    "effective_priority": "4/5",
    "explanation": {
      "id": "@self:explanation",
      "inputs": [
        {"from": "dla.pat-01/goal/0000017650", "name": "stated_priority", "value": "4/5"},
        {"from": "dla.pat-01/event/0000020663", "name": "horizon_factor", "value": "1/1"}
      ],
      "operator": "goal_priority_v1",
      "parameters": {"policy_version": "goal-policy@2"},
      "result": "4/5",
      "value_of": "dla.pat-01/goal/0000017650#effective_priority"
    },
    "goal": "dla.pat-01/goal/0000017650",
    "owner": "dla.pat-01/person/0000000214",
    "progress": {"a": "1/2", "b": "11/20", "d": "1/20", "u": "2/5"},
    "reason": "horizon-changed",
    "state": "active"
  },
  "producer": {"instance": "gs-1", "service": "goal-service"},
  "producer_event_key": "goal-service/gs-1.e1/000000004011",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000020663"]},
  "subjects": ["dla.pat-01/goal/0000017650", "dla.pat-01/person/0000000214"],
  "type": "GoalRevised",
  "type_version": "1.0"
}
```

### 5.3.4 `GoalSuspended`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | goal-service |
| Default subscribers | agenda-service, goal-service, discovery-service, reflection-service, identity-service |
| Disclosure default | `personal` |
| Creates / changes | Goal `active` → `suspended` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `goal` | ElementRef<goal> | R | |
| `owner` | ElementRef | R | (subject) |
| `reason` | `owner-request` \| `blocked` \| `values-review` \| `restriction` | R | `restriction` when a person-scoped freeze applies. |
| `until` | integer | O | Expected resumption. |
| `state` | `suspended` | R | |
| `cause` | ElementRef<event> | R | |

**Effects.** The agenda-service cancels or defers items for the Goal; the goal stops counting towards stall detection.

**Causation.** `cause` (a `GoalProposed` with `change` `suspend`, or a `LearningFrozen` of scope `person`).

Example (committed as seq 20871): Chen asks to pause the coding club goal until after the exams.

```json
{
  "actor": "dla.pat-01/person/0000000221",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020869",
  "disclosure": "personal",
  "occurred_at": 1794121780140,
  "payload": {
    "cause": "dla.pat-01/event/0000020869",
    "goal": "dla.pat-01/goal/0000015230",
    "owner": "dla.pat-01/person/0000000221",
    "reason": "owner-request",
    "state": "suspended",
    "until": 1799913600000
  },
  "producer": {"instance": "gs-1", "service": "goal-service"},
  "producer_event_key": "goal-service/gs-1.e1/000000004061",
  "provenance": {"origin": "proposed", "source_events": ["dla.pat-01/event/0000020869"], "sources": ["dla.pat-01/person/0000000221"]},
  "subjects": ["dla.pat-01/goal/0000015230", "dla.pat-01/person/0000000221"],
  "type": "GoalSuspended",
  "type_version": "1.0"
}
```

### 5.3.5 `GoalSatisfied`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | goal-service |
| Default subscribers | agenda-service, goal-service, discovery-service, reflection-service, identity-service |
| Disclosure default | `personal` |
| Creates / changes | Goal `active` → `satisfied` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `goal` | ElementRef<goal> | R | |
| `owner` | ElementRef | R | (subject) |
| `conditions_met` | [ConditionMet] | R | `{"index": integer, "claim": ElementRef<claim>, "confidence": Opinion}` per condition. |
| `progress` | Opinion | R | |
| `state` | `satisfied` | R | |
| `explanation` | ExplanationRecord | R | |

**Preconditions.** Every condition holds at the event's sequence number; a condition requiring confirmation has its testimony Evidence.

**Effects.** The agenda-service cancels pending work for the Goal; the parent's progress is recomputed; the reflection-service checks planning self-predictions ("the learner will reach this goal by the horizon").

**Causation.** The `ConfidenceUpdated` or `ClaimRecorded` that completed the conditions.

Example (committed as seq 20543): Ama's recursion sub-goal, from the confidence update at seq 20542.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020542",
  "correlation_id": "inv-0000020380",
  "disclosure": "personal",
  "occurred_at": 1794054805000,
  "payload": {
    "conditions_met": [{"claim": "dla.pat-01/claim/0000016022", "confidence": {"a": "1/2", "b": "13/18", "d": "1/18", "u": "2/9"}, "index": 0}],
    "explanation": {
      "id": "@self:explanation",
      "inputs": [{"from": "dla.pat-01/event/0000020542", "name": "condition_0", "value": {"a": "1/2", "b": "13/18", "d": "1/18", "u": "2/9"}}],
      "notes": [{"rule": "condition-threshold", "text": "b = 13/18 >= 7/10 and u = 2/9 <= 1/4"}],
      "operator": "goal_conditions_v1",
      "parameters": {"policy_version": "goal-policy@2"},
      "result": "satisfied",
      "value_of": "dla.pat-01/goal/0000017702#state"
    },
    "goal": "dla.pat-01/goal/0000017702",
    "owner": "dla.pat-01/person/0000000214",
    "progress": {"a": "1/2", "b": "13/18", "d": "1/18", "u": "2/9"},
    "state": "satisfied"
  },
  "producer": {"instance": "gs-1", "service": "goal-service"},
  "producer_event_key": "goal-service/gs-1.e1/000000004009",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000020542"]},
  "subjects": ["dla.pat-01/goal/0000017702", "dla.pat-01/person/0000000214"],
  "type": "GoalSatisfied",
  "type_version": "1.0"
}
```

### 5.3.6 `GoalAbandoned`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | goal-service |
| Default subscribers | agenda-service, goal-service, discovery-service, reflection-service, identity-service |
| Disclosure default | `personal` |
| Creates / changes | Goal → `abandoned` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `goal` | ElementRef<goal> | R | |
| `owner` | ElementRef | R | (subject) |
| `reason` | `owner-withdrew` \| `unrealistic` \| `values-conflict` \| `superseded` \| `erasure` | R | |
| `superseded_by` | ElementRef<goal> | O | |
| `state` | `abandoned` | R | |
| `cause` | ElementRef<event> | R | |

**Effects.** The agenda-service cancels items; gaps salient only because of this Goal lose importance (`GapRevised`).

**Causation.** `cause`.

Example (committed as seq 20880): Ben withdraws an old goal that had been modelled but never adopted.

```json
{
  "actor": "dla.pat-01/person/0000000219",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020878",
  "disclosure": "personal",
  "occurred_at": 1794123598140,
  "payload": {
    "cause": "dla.pat-01/event/0000020878",
    "goal": "dla.pat-01/goal/0000018933",
    "owner": "dla.pat-01/person/0000000219",
    "reason": "owner-withdrew",
    "state": "abandoned"
  },
  "producer": {"instance": "gs-1", "service": "goal-service"},
  "producer_event_key": "goal-service/gs-1.e1/000000004070",
  "provenance": {"origin": "proposed", "source_events": ["dla.pat-01/event/0000020878"], "sources": ["dla.pat-01/person/0000000219"]},
  "subjects": ["dla.pat-01/goal/0000018933", "dla.pat-01/person/0000000219"],
  "type": "GoalAbandoned",
  "type_version": "1.0"
}
```

## 5.4 Question events

### 5.4.1 `QuestionProposed`

| Attribute | Value |
|-----------|-------|
| Category | `proposal` |
| Producers | perception-gateway, interaction-service, reflection-service, federation-gateway |
| Default subscribers | discovery-service |
| Disclosure default | `personal` |
| Creates / changes | nothing; on acceptance `QuestionRaised` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `text` | string | R | The question as asked. |
| `asked_by` | ElementRef<person\|dla\|community> | R | (subject) |
| `about` | {ElementRef} | R | |
| `form` | Question `form` | R | |
| `target_proposition` | Proposition | O | For `whether` questions. |
| `motivated_by` | {ElementRef<goal>} | O | |
| `required` | object | O | `{"min_b": Rational, "max_u": Rational}`: the answer confidence the context needs. |
| `activity` | ElementRef<activity> | O | |

**Effects.** None until a fate.

**Causation.** The extraction.

Example (committed as seq 20717), from Ama's turn at seq 20702:

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000020704",
  "correlation_id": "act-0000020700",
  "disclosure": "personal",
  "occurred_at": 1794087650900,
  "payload": {
    "about": ["dla.pat-01/concept/0000000917"],
    "activity": "dla.pat-01/activity/0000020700",
    "asked_by": "dla.pat-01/person/0000000214",
    "form": "whether",
    "required": {"max_u": "3/10", "min_b": "3/5"},
    "target_proposition": {"lang": "en", "text": "A Java interface is an abstract class with no fields."},
    "text": "Is an interface just an abstract class with no fields?"
  },
  "producer": {"instance": "pg-1", "service": "perception-gateway"},
  "producer_event_key": "perception-gateway/pg-1.e1/000000012417",
  "provenance": {"model_calls": ["dla.pat-01/event/0000020704"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020702", "dla.pat-01/event/0000020704"], "sources": ["dla.pat-01/person/0000000214"]},
  "subjects": ["dla.pat-01/concept/0000000917", "dla.pat-01/person/0000000214"],
  "type": "QuestionProposed",
  "type_version": "1.0"
}
```

### 5.4.2 `QuestionRaised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | interaction-service, goal-service, discovery-service, identity-service; routed to the proposer |
| Disclosure default | `personal` |
| Creates / changes | creates a Question (`@self`), `open` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `question` | ElementRef<question> | R | `@self`. |
| `text`, `asked_by`, `about`, `form` | as proposed | R | |
| `target_proposition` | Proposition | N | |
| `motivated_by` | {ElementRef<goal>} | O | |
| `required` | object | R | Decided answer threshold. |
| `gap` | ElementRef<gap> | N | Linked Gap, if one exists. |
| `state` | `open` | R | |
| `proposal` | ElementRef<event> | N | |

**Effects.** The discovery-service checks whether an existing Claim answers it; if not, it raises a Gap per the question's target. The identity-service adds it to the learner model (questions are learner-model evidence, Ontology chapter 5, section 5.2).

Example (committed as seq 20719):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020717",
  "correlation_id": "act-0000020700",
  "disclosure": "personal",
  "occurred_at": 1794087651200,
  "payload": {
    "about": ["dla.pat-01/concept/0000000917"],
    "asked_by": "dla.pat-01/person/0000000214",
    "form": "whether",
    "gap": null,
    "proposal": "dla.pat-01/event/0000020717",
    "question": "@self",
    "required": {"max_u": "3/10", "min_b": "3/5"},
    "state": "open",
    "target_proposition": {"lang": "en", "text": "A Java interface is an abstract class with no fields."},
    "text": "Is an interface just an abstract class with no fields?"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006201",
  "provenance": {"model_calls": ["dla.pat-01/event/0000020704"], "origin": "proposed", "source_events": ["dla.pat-01/event/0000020717"], "sources": ["dla.pat-01/person/0000000214"]},
  "subjects": ["@self", "dla.pat-01/concept/0000000917", "dla.pat-01/person/0000000214"],
  "type": "QuestionRaised",
  "type_version": "1.0"
}
```

### 5.4.3 `QuestionAnswered`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | interaction-service, discovery-service, identity-service |
| Disclosure default | `personal` |
| Creates / changes | Question `open` → `answered` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `question` | ElementRef<question> | R | |
| `asked_by` | ElementRef | R | (subject) |
| `answer` | ElementRef<claim> | R | The answering Claim. |
| `answer_confidence` | Opinion | R | Its confidence, meeting `required`. |
| `other_answers` | {ElementRef<claim>} | O | Other candidate answers. |
| `state` | `answered` | R | |

Example (committed as seq 20865):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020863",
  "disclosure": "personal",
  "occurred_at": 1794120568140,
  "payload": {
    "answer": "dla.pat-01/claim/0000003502",
    "answer_confidence": {"a": "1/2", "b": "9/10", "d": "0/1", "u": "1/10"},
    "asked_by": "dla.pat-01/person/0000000214",
    "question": "dla.pat-01/question/0000020719",
    "state": "answered"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006288",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020863"]},
  "subjects": ["dla.pat-01/claim/0000003502", "dla.pat-01/person/0000000214", "dla.pat-01/question/0000020719"],
  "type": "QuestionAnswered",
  "type_version": "1.0"
}
```

Answering a `whether` question with the Claim that refutes its target proposition is correct: the answer is "no", and the Claim says why.

### 5.4.4 `QuestionWithdrawn`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | interaction-service, discovery-service, identity-service |
| Disclosure default | `personal` |
| Creates / changes | Question → `withdrawn` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `question` | ElementRef<question> | R | |
| `asked_by` | ElementRef | R | (subject) |
| `by` | ElementRef | R | (subject) Who withdrew it: the asker, or the DLA for its own questions. |
| `reason` | `asker-withdrew` \| `no-longer-relevant` \| `erasure` | R | |
| `state` | `withdrawn` | R | |

Example (committed as seq 20890): Rowan withdraws a literature question after changing the study's focus.

```json
{
  "actor": "dla.pat-01/person/0000000377",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020888",
  "disclosure": "personal",
  "occurred_at": 1794125618140,
  "payload": {
    "asked_by": "dla.pat-01/person/0000000377",
    "by": "dla.pat-01/person/0000000377",
    "question": "dla.pat-01/question/0000019210",
    "reason": "asker-withdrew",
    "state": "withdrawn"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006301",
  "provenance": {"origin": "proposed", "source_events": ["dla.pat-01/event/0000020888"], "sources": ["dla.pat-01/person/0000000377"]},
  "subjects": ["dla.pat-01/person/0000000377", "dla.pat-01/question/0000019210"],
  "type": "QuestionWithdrawn",
  "type_version": "1.0"
}
```

### 5.4.5 `QuestionReopened`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | interaction-service, discovery-service, identity-service |
| Disclosure default | `personal` |
| Creates / changes | Question `answered` → `open` |

The Ontology's Question lifecycle reopens an answered Question when its answer's confidence falls (Ontology chapter 7, section 7.7), but the catalogue named no event for the transition; `QuestionReopened` is listed in the README's Additions.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `question` | ElementRef<question> | R | |
| `asked_by` | ElementRef | R | (subject) |
| `answer` | ElementRef<claim> | R | The former answer. |
| `answer_confidence` | Opinion | R | Its confidence now, no longer meeting `required`. |
| `reason` | `answer-weakened` \| `answer-retired` | R | |
| `state` | `open` | R | |

Example (committed as seq 20950):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020948",
  "disclosure": "personal",
  "occurred_at": 1794137738140,
  "payload": {
    "answer": "dla.pat-01/claim/0000017420",
    "answer_confidence": {"a": "1/2", "b": "1/2", "d": "1/5", "u": "3/10"},
    "asked_by": "dla.pat-01/person/0000000219",
    "question": "dla.pat-01/question/0000017400",
    "reason": "answer-weakened",
    "state": "open"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006330",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020948"]},
  "subjects": ["dla.pat-01/claim/0000017420", "dla.pat-01/person/0000000219", "dla.pat-01/question/0000017400"],
  "type": "QuestionReopened",
  "type_version": "1.0"
}
```

## 5.5 Gap events

### 5.5.1 `GapIdentified`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | agenda-service, goal-service, discovery-service, identity-service |
| Disclosure default | `public` (`personal` when `owner_model` is a learner model or `scope` names a person) |
| Creates / changes | creates a Gap (`@self`), `open` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `gap` | ElementRef<gap> | R | `@self`. |
| `gap_kind` | Gap `gap_kind` | R | |
| `scope` | {ElementRef} | R | (subject where a person) |
| `owner_model` | `knowledge` \| `self` \| `learner:<person ref>` \| `community:<community ref>` | R | Whose knowledge has the gap. |
| `salience` | Rational | R | In [0, 1]. |
| `detected_by` | string | R | Rule name. |
| `source_elements` | {ElementRef} | R | |
| `state` | `open` | R | |
| `explanation` | ExplanationRecord | R | Salience: importance × uncertainty reducible × urgency. |

**Effects.** The agenda-service schedules a `gap-consideration` when salience exceeds the threshold; the goal-service links blocking gaps; the identity-service shows learner gaps ("things to work on").

**Causation.** The event whose rule fired.

Example (committed as seq 20774): the Contradiction at seq 20772 gives a learner-model gap.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020772",
  "disclosure": "personal",
  "occurred_at": 1794102186140,
  "payload": {
    "detected_by": "contradiction-to-gap",
    "explanation": {
      "id": "@self:explanation",
      "inputs": [
        {"from": "dla.pat-01/goal/0000020693", "name": "importance", "value": "21/40"},
        {"from": "dla.pat-01/method/0000000623", "name": "uncertainty_reducible", "value": "4/5"},
        {"from": "dla.pat-01/goal/0000020693", "name": "urgency", "value": "1/1"}
      ],
      "operator": "gap_salience_v1",
      "parameters": {"policy_version": "discovery-policy@3"},
      "result": "21/50",
      "value_of": "dla.pat-01/gap/0000020774#salience"
    },
    "gap": "@self",
    "gap_kind": "contradiction",
    "owner_model": "learner:dla.pat-01/person/0000000214",
    "salience": "21/50",
    "scope": ["dla.pat-01/concept/0000000917", "dla.pat-01/person/0000000214"],
    "source_elements": ["dla.pat-01/contradiction/0000020772"],
    "state": "open"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006240",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000020772"]},
  "subjects": ["@self", "dla.pat-01/concept/0000000917", "dla.pat-01/contradiction/0000020772", "dla.pat-01/person/0000000214"],
  "type": "GapIdentified",
  "type_version": "1.0"
}
```

### 5.5.2 `GapRevised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | agenda-service, goal-service, discovery-service, identity-service |
| Disclosure default | `public` (as for the Gap) |
| Creates / changes | changes a Gap's salience or scope; `resolved` or `accepted` → `open` (reopening) |

Salience is recomputed whenever its inputs change and the agenda-service orders work by it (Ontology chapter 5, section 5.3.2), and Gaps reopen (Ontology chapter 7, section 7.7); no catalogue event carried either change. `GapRevised` is listed in the README's Additions.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `gap` | ElementRef<gap> | R | |
| `salience` | Rational | R | |
| `previous_salience` | Rational | R | |
| `scope` | {ElementRef} | O | New scope, if changed. |
| `state` | Gap `status` | R | Resulting state. |
| `reason` | `inputs-changed` \| `reopened-resolution-weakened` \| `reopened-salience-rose` \| `sweep-rescore` | R | |
| `explanation` | ExplanationRecord | R | |

**EVT-TGD-09.** The discovery-service MUST publish `GapRevised` only when salience changes by at least the emission threshold (policy; default 1/50) or the state changes, so that sweep re-scoring of thousands of gaps does not flood the log with immaterial changes.

Example (committed as seq 20955): the exam move raises the importance of a gap on polymorphism prerequisites in Ama's model.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020664",
  "disclosure": "personal",
  "occurred_at": 1794138748140,
  "payload": {
    "explanation": {
      "id": "@self:explanation",
      "inputs": [
        {"from": "dla.pat-01/event/0000020664", "name": "importance", "value": "4/5"},
        {"from": "dla.pat-01/method/0000000623", "name": "uncertainty_reducible", "value": "3/4"},
        {"from": "dla.pat-01/event/0000020664", "name": "urgency", "value": "1/1"}
      ],
      "operator": "gap_salience_v1",
      "parameters": {"policy_version": "discovery-policy@3"},
      "result": "3/5",
      "value_of": "dla.pat-01/gap/0000018105#salience"
    },
    "gap": "dla.pat-01/gap/0000018105",
    "previous_salience": "9/20",
    "reason": "inputs-changed",
    "salience": "3/5",
    "state": "open"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006336",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000020664"]},
  "subjects": ["dla.pat-01/gap/0000018105", "dla.pat-01/person/0000000214"],
  "type": "GapRevised",
  "type_version": "1.0"
}
```

### 5.5.3 `GapResolved`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | agenda-service, goal-service, discovery-service, reflection-service, identity-service |
| Disclosure default | `public` (as for the Gap) |
| Creates / changes | Gap → `resolved` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `gap` | ElementRef<gap> | R | |
| `resolution` | {ElementRef} | R | Claims, Evidence or decisions that resolved it. |
| `investigation` | ElementRef<investigation> | O | |
| `condition` | string | R | The resolution condition that now holds, as text. |
| `state` | `resolved` | R | |

Example (committed as seq 20862):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020860",
  "disclosure": "personal",
  "occurred_at": 1794119962140,
  "payload": {
    "condition": "The Contradiction is resolved (one_rejected) and Ama's Stance now rejects the conflicting Claim.",
    "gap": "dla.pat-01/gap/0000020774",
    "resolution": ["dla.pat-01/contradiction/0000020772", "dla.pat-01/event/0000020858"],
    "state": "resolved"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006285",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020860"]},
  "subjects": ["dla.pat-01/gap/0000020774", "dla.pat-01/person/0000000214"],
  "type": "GapResolved",
  "type_version": "1.0"
}
```

### 5.5.4 `GapAccepted`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | agenda-service, goal-service, discovery-service, identity-service |
| Disclosure default | `public` |
| Creates / changes | Gap `open` or `investigating` → `accepted` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `gap` | ElementRef<gap> | R | |
| `reason` | `cost-exceeds-value` \| `no-method` \| `no-consent` \| `low-salience` \| `reviewer` | R | |
| `detail` | string | R | |
| `reconsider_above` | Rational | O | Salience at which it reopens. |
| `state` | `accepted` | R | |

**Effects.** Accepted self-knowledge gaps become limitations in the self model (the identity-service), so the DLA can say what it cannot help with.

Example (committed as seq 20960): a self-knowledge gap about judging essay quality has no usable method.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020958",
  "correlation_id": "agd-0000020958",
  "disclosure": "public",
  "occurred_at": 1794139758140,
  "payload": {
    "detail": "No benchmark or reviewer-marked essay set is available; asking Sam to mark DLA judgements would cost more attention than the gap's value.",
    "gap": "dla.pat-01/gap/0000016610",
    "reason": "no-method",
    "reconsider_above": "1/2",
    "state": "accepted"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006340",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020958"]},
  "subjects": ["dla.pat-01/gap/0000016610"],
  "type": "GapAccepted",
  "type_version": "1.0"
}
```

## 5.6 Investigation events

Investigation `inv-0000020455` of chapter 3 serves as the running example: a contested-definition Gap (`gap/0000020440`, whether "pass by reference" describes Java argument passing), investigated by desk study of the specification and by asking Sam.

### 5.6.1 `InvestigationPlanned`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | agenda-service, discovery-service, reflection-service |
| Disclosure default | `internal` (`personal` when a step involves a person) |
| Creates / changes | creates an Investigation (`@self`), `planned`; or replaces the plan of an existing one (re-planning) |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `investigation` | ElementRef<investigation> | R | `@self`, or the existing one when re-planning. |
| `targets` | {ElementRef<gap\|goal>} | R | |
| `plan` | [PlannedStep] | R | `{"step": integer, "method": ElementRef<method>, "bindings": object, "expected_cost": Cost, "evidence_kind": string, "requires": {ElementRef<person>} (O)}`. |
| `budget` | Cost | R | |
| `requested_by` | ElementRef | R | (subject where a person) |
| `planner` | object | R | `{"goal_state": [Condition], "actions_considered": integer, "cost_weighting": string}`. |
| `approvals_needed` | [string] | O | `people`, `budget`, `escalation`. |
| `replan_of` | integer | O | Plan revision replaced. |
| `state` | `planned` \| `running` \| `paused` | R | |
| `explanation` | ExplanationRecord | R | Why this plan: costs, method trust adjustments, alternatives rejected. |

**Effects.** The agenda-service creates `investigation-step` items as steps become due; the reflection-service may make an investigation self-prediction.

Example (committed as seq 20455), correlation `inv-@self` opening the episode:

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020452",
  "correlation_id": "inv-@self",
  "disclosure": "personal",
  "occurred_at": 1794037748140,
  "payload": {
    "approvals_needed": ["people"],
    "budget": {"attention": {"dla.pat-01/person/0000000203": "15/1"}, "compute": "600/1", "elapsed": "72/1"},
    "explanation": {
      "id": "@self:explanation",
      "inputs": [
        {"from": "dla.pat-01/trust/0000019001", "name": "desk_study_trust_java", "value": {"a": "1/2", "b": "7/10", "d": "1/10", "u": "1/5"}},
        {"from": "dla.pat-01/trust/0000019014", "name": "ask_expert_trust_java", "value": {"a": "1/2", "b": "3/5", "d": "1/10", "u": "3/10"}}
      ],
      "notes": [{"rule": "definitional-dispute", "text": "Definitional disputes need testimony as well as documents; desk study alone cannot settle usage."}],
      "operator": "planner_cost_v1",
      "parameters": {"policy_version": "discovery-policy@3"},
      "result": "desk-study then ask-expert",
      "value_of": "dla.pat-01/investigation/0000020455#plan"
    },
    "investigation": "@self",
    "plan": [
      {"bindings": {"resource": "dla.pat-01/resource/0000000522", "section": "15.12.4.5"}, "evidence_kind": "document", "expected_cost": {"compute": "300/1"}, "method": "dla.pat-01/method/0000000611", "step": 1},
      {"bindings": {"expert": "dla.pat-01/person/0000000203", "question": "dla.pat-01/question/0000020449"}, "evidence_kind": "testimony", "expected_cost": {"attention": {"dla.pat-01/person/0000000203": "10/1"}, "elapsed": "48/1", "intrusion": 1}, "method": "dla.pat-01/method/0000000619", "requires": ["dla.pat-01/person/0000000203"], "step": 2}
    ],
    "planner": {"actions_considered": 5, "cost_weighting": "default-researcher", "goal_state": [{"args": ["dla.pat-01/claim/0000020431"], "max_u": "3/10", "predicate": "evidence_weight_at_least"}]},
    "requested_by": "dla.pat-01/dla/0000000001",
    "state": "planned",
    "targets": ["dla.pat-01/gap/0000020440"]
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006101",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000020452"]},
  "subjects": ["@self", "dla.pat-01/gap/0000020440", "dla.pat-01/person/0000000203"],
  "type": "InvestigationPlanned",
  "type_version": "1.0"
}
```

`method/0000000619` is `ask-expert`; `claim/0000020431` is the contested Claim "Java passes object arguments by reference".

### 5.6.2 `InvestigationStarted`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | agenda-service, discovery-service |
| Disclosure default | `internal` (as for the Investigation) |
| Creates / changes | Investigation `planned` or `paused` → `running`; target Gaps `open` → `investigating` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `investigation` | ElementRef<investigation> | R | |
| `transition` | `start` \| `resume` | R | |
| `approvals` | {ElementRef<event>} | O | |
| `gaps_investigating` | {ElementRef<gap>} | R | Gaps moved to `investigating` (both kinds belong to the discovery-service). |
| `state` | `running` | R | |

Example (committed as seq 20457):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020456",
  "correlation_id": "inv-0000020455",
  "disclosure": "internal",
  "occurred_at": 1794038152140,
  "payload": {
    "gaps_investigating": ["dla.pat-01/gap/0000020440"],
    "investigation": "dla.pat-01/investigation/0000020455",
    "state": "running",
    "transition": "start"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006103",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020456"]},
  "subjects": ["dla.pat-01/gap/0000020440", "dla.pat-01/investigation/0000020455"],
  "type": "InvestigationStarted",
  "type_version": "1.0"
}
```

### 5.6.3 `InvestigationPaused`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | agenda-service, discovery-service |
| Disclosure default | `internal` |
| Creates / changes | Investigation `running` → `paused` |

The Ontology's lifecycle has `running ⇄ paused` (Ontology chapter 5, section 5.5.1) with no event for pausing; `InvestigationPaused` is listed in the README's Additions. Resumption is `InvestigationStarted` with `transition` `resume`.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `investigation` | ElementRef<investigation> | R | |
| `reason` | `awaiting-person` \| `budget` \| `reviewer` \| `restriction` \| `dependency` | R | |
| `resume_condition` | string | R | The state-based condition for resuming (a response arriving, a budget period starting), never a bare timeout. |
| `state` | `paused` | R | |

Example (committed as seq 20486): waiting for Sam's answer.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020484",
  "correlation_id": "inv-0000020455",
  "disclosure": "personal",
  "occurred_at": 1794044010140,
  "payload": {
    "investigation": "dla.pat-01/investigation/0000020455",
    "reason": "awaiting-person",
    "resume_condition": "InteractionOutcomeObserved about event 20484 by person 0000000203, or that request's deadline passing.",
    "state": "paused"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006124",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020484"]},
  "subjects": ["dla.pat-01/investigation/0000020455", "dla.pat-01/person/0000000203"],
  "type": "InvestigationPaused",
  "type_version": "1.0"
}
```

### 5.6.4 `InvestigationStepCompleted`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | agenda-service, discovery-service, reflection-service |
| Disclosure default | `internal` (`personal` when the step involved a person) |
| Creates / changes | records a step on the Investigation; updates `spent` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `investigation` | ElementRef<investigation> | R | |
| `step` | integer | R | |
| `method` | ElementRef<method> | R | |
| `outcome` | `succeeded` \| `failed` \| `declined` \| `timed-out` \| `no-decisive-evidence` | R | `timed-out` only when the step's own deadline passed. |
| `activity` | ElementRef<activity> | O | |
| `evidence_proposals` | {ElementRef<event>} | O | `EvidenceProposed` events the step produced. |
| `cost` | Cost | R | |
| `spent` | Cost | R | Cumulative. |
| `next` | `continue` \| `replan` \| `complete` \| `fail` | R | What the discovery-service will do next. |

Example (committed as seq 20628): Sam answers.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020626",
  "correlation_id": "inv-0000020455",
  "disclosure": "personal",
  "occurred_at": 1794072694140,
  "payload": {
    "cost": {"attention": {"dla.pat-01/person/0000000203": "8/1"}, "elapsed": "8/1", "intrusion": 1},
    "evidence_proposals": ["dla.pat-01/event/0000020627"],
    "investigation": "dla.pat-01/investigation/0000020455",
    "method": "dla.pat-01/method/0000000619",
    "next": "complete",
    "outcome": "succeeded",
    "spent": {"attention": {"dla.pat-01/person/0000000203": "8/1"}, "compute": "212/1", "elapsed": "9/1", "intrusion": 1},
    "step": 2
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006150",
  "provenance": {"methods": ["dla.pat-01/method/0000000619"], "origin": "derived", "source_events": ["dla.pat-01/event/0000020626"], "sources": ["dla.pat-01/person/0000000203"]},
  "subjects": ["dla.pat-01/investigation/0000020455", "dla.pat-01/person/0000000203"],
  "type": "InvestigationStepCompleted",
  "type_version": "1.0"
}
```

### 5.6.5 `InvestigationCompleted`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | agenda-service, goal-service, discovery-service, reflection-service, identity-service |
| Disclosure default | `internal` |
| Creates / changes | Investigation → `completed` or `failed` |

The catalogue has no separate failure event; the Ontology's `failed` state is reached by this event with `state` `failed`.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `investigation` | ElementRef<investigation> | R | |
| `state` | `completed` \| `failed` | R | |
| `outcome` | object | R | `{"summary": string, "gaps_resolved": {ElementRef<gap>} (O), "claims_affected": {ElementRef<claim>} (O)}`. |
| `spent` | Cost | R | |
| `method_feedback` | [object] | O | `{"method": ElementRef, "domain": ElementRef, "outcome": "positive" \| "negative"}`; each becomes a `TrustObserved` from the discovery-service. |

Example (committed as seq 20640):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020638",
  "correlation_id": "inv-0000020455",
  "disclosure": "personal",
  "occurred_at": 1794075118140,
  "payload": {
    "investigation": "dla.pat-01/investigation/0000020455",
    "method_feedback": [
      {"domain": "dla.pat-01/concept/0000000410", "method": "dla.pat-01/method/0000000611", "outcome": "positive"},
      {"domain": "dla.pat-01/concept/0000000410", "method": "dla.pat-01/method/0000000619", "outcome": "positive"}
    ],
    "outcome": {"claims_affected": ["dla.pat-01/claim/0000020431"], "gaps_resolved": ["dla.pat-01/gap/0000020440"], "summary": "JLS 15.12.4.5 and Sam's testimony agree: Java passes references by value; 'pass by reference' is a misleading description."},
    "spent": {"attention": {"dla.pat-01/person/0000000203": "8/1"}, "compute": "212/1", "elapsed": "10/1", "intrusion": 1},
    "state": "completed"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006158",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020638"]},
  "subjects": ["dla.pat-01/gap/0000020440", "dla.pat-01/investigation/0000020455", "dla.pat-01/person/0000000203"],
  "type": "InvestigationCompleted",
  "type_version": "1.0"
}
```

### 5.6.6 `InvestigationAbandoned`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | agenda-service, discovery-service, reflection-service |
| Disclosure default | `internal` |
| Creates / changes | Investigation → `abandoned` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `investigation` | ElementRef<investigation> | R | |
| `reason` | `salience-lost` \| `budget-exhausted` \| `reviewer-stopped` \| `targets-resolved-elsewhere` \| `erasure` | R | |
| `spent` | Cost | R | |
| `partial_findings` | string | O | |
| `state` | `abandoned` | R | |

Example (committed as seq 20970):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020968",
  "correlation_id": "inv-0000019870",
  "disclosure": "internal",
  "occurred_at": 1794141778140,
  "payload": {
    "investigation": "dla.pat-01/investigation/0000019870",
    "partial_findings": "Two of five candidate studies on interleaved practice retrieved; neither reported effect sizes for programming tasks.",
    "reason": "salience-lost",
    "spent": {"compute": "1840/1", "elapsed": "96/1"},
    "state": "abandoned"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006350",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020968"]},
  "subjects": ["dla.pat-01/investigation/0000019870"],
  "type": "InvestigationAbandoned",
  "type_version": "1.0"
}
```

## 5.7 Method events

### 5.7.1 `MethodRegistered`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | model-service, trust-service, discovery-service |
| Disclosure default | `public` |
| Creates / changes | creates a Method (`@self`) |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `method` | ElementRef<method> | R | `@self`. |
| `name` | string | R | `[a-z][a-z0-9-]*`. |
| `method_family` | `empirical` \| `analytical` \| `documentary` \| `social` \| `reflective` | R | |
| `preconditions`, `effects` | [Condition] | R | Planner form. |
| `evidence_kind` | Evidence `evidence_kind` | R | |
| `expected_weight` | Rational | R | |
| `cost` | Cost | R | |
| `requires_human` | {string} | O | Entity kinds needed. |
| `ethics_constraints` | {ElementRef<claim>} | O | |
| `binding` | string | R | Name of the PatLang action binding (Volume 6). |
| `approval` | ElementRef<event> | O | Reviewer approval for methods suggested by a language model (ADD chapter 10, Table 10.1). |

Example (committed as seq 30995): the `federated-query` Method of Volume 7, chapter 4, section 4.5.1, registered when federation is enabled.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000030988",
  "disclosure": "public",
  "occurred_at": 1796166828140,
  "payload": {
    "binding": "discovery.methods.federated_query",
    "cost": {"elapsed": "72/1"},
    "effects": [{"args": [{"var": "C"}], "predicate": "evidence_from_peers"}],
    "evidence_kind": "testimony",
    "expected_weight": "1/1",
    "method": "@self",
    "method_family": "social",
    "name": "federated-query",
    "preconditions": [{"args": [{"var": "D"}], "predicate": "agreement_covers_domain"}, {"args": [{"var": "G"}], "predicate": "gap_describes_no_person"}]
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000009001",
  "provenance": {"origin": "assigned", "source_events": ["dla.pat-01/event/0000030988"]},
  "subjects": ["@self"],
  "type": "MethodRegistered",
  "type_version": "1.0"
}
```

### 5.7.2 `MethodRevised`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | discovery-service |
| Default subscribers | model-service, trust-service, discovery-service |
| Disclosure default | `public` |
| Creates / changes | modifies a Method |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `method` | ElementRef<method> | R | |
| `revision` | integer | R | |
| `changes` | object | R | Any of `preconditions`, `effects`, `cost`, `expected_weight`, `requires_human`, `ethics_constraints`, `binding`. |
| `reason` | `cost-recalibrated` \| `precondition-added` \| `binding-updated` \| `ethics` \| `exploration-bonus` | R | |
| `cause` | ElementRef<event> | R | |

Example (committed as seq 20980): after the concentration finding of a nightly sweep, `probe-learner` gains a precondition excluding declared quiet periods such as exam weeks.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020978",
  "disclosure": "public",
  "occurred_at": 1794143798140,
  "payload": {
    "cause": "dla.pat-01/event/0000020978",
    "changes": {"preconditions": [{"args": [{"var": "L"}], "predicate": "consent_for"}, {"args": [{"var": "L"}], "predicate": "not_in_quiet_period"}]},
    "method": "dla.pat-01/method/0000000623",
    "reason": "precondition-added",
    "revision": 4
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006360",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020978"]},
  "subjects": ["dla.pat-01/method/0000000623"],
  "type": "MethodRevised",
  "type_version": "1.0"
}
```
