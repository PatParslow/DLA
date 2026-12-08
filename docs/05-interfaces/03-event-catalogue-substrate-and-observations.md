# Chapter 3: Event Catalogue: Substrate, Agenda and Observations

Chapters 3 to 7 are the event catalogue: one entry for every event type a DLA's services may publish, with its category, who may produce it, who receives it by default, its payload schema, the conditions under which it may be published, what it changes, what must cause it, its default disclosure class and a complete example. This chapter opens the catalogue with the rules for reading an entry, then gives the substrate events (the log itself, sequencing configuration, snapshots, rollback, schema registration, compaction), the agenda events through which all background work is scheduled and dispatched, and the observation events through which the world enters the DLA. Clauses are numbered `EVT-OBS-nn`.

## 3.1 How to read a catalogue entry

### 3.1.1 The attribute table

Every entry begins with a short attribute table.

- **Category** is `observation`, `proposal` or `state` (ADD chapter 6, section 6.3; chapter 1, section 1.7). A `state` entry marked **spontaneous** may be published without a `causation_id` (EVT-ENV-20); all other state events need one.
- **Producers** lists the services the schema registry permits to publish the type (EVT-ENV-08). "Any service" means every one of the fifteen canonical services. For `state` types with several producers, the sequencer additionally applies the per-element ownership check of chapter 8, section 8.6, so a producer may publish the type only for elements it owns.
- **Default subscribers** lists the services whose inboxes receive the event under the default subscription table of chapter 8, section 8.2. The audit-service receives every type and is not repeated in each entry. "Routed" means the event-service adds a recipient determined by a payload field (chapter 8, section 8.2.2).
- **Disclosure default** is the type's default DisclosureClass. The envelope's `disclosure` is at least this restrictive (EVT-TYP-11), and an entry may state a rule that obliges the producer to raise it.
- **Creates / changes** names the element kinds the event creates (with their `@self` placeholders) or modifies, and the lifecycle transitions it performs (Ontology chapter 7).

**EVT-OBS-01.** For the comparison of an envelope's `disclosure` with a type's default (EVT-TYP-11), the class `internal` MUST be treated as at least as restrictive as `public` and `community`, and as not satisfying a default of `personal` or `sensitive`. An event that concerns an identifiable person and also carries operational state MUST use `personal` (or `sensitive`), never `internal`.

The clause settles a case the partial order of chapter 2, section 2.7 leaves open. Without it, a type whose default is `public` (a `ResourceIngested` of a published textbook) could never be marked `internal`, and a type whose default is `internal` could be lowered to `community` by a producer reasoning that the two are incomparable. Treating `internal` as above the two shareable classes and below the person-related ones matches what each class is for: `internal` restricts the audience to auditors, which is stricter than sharing with anyone, but it gives no protection to a data subject, so it may not stand in for `personal`.

### 3.1.2 The payload table and its JSON Schema

The payload table uses the notation of chapter 2, section 2.1: **Field**, **Type**, **Req** (R, N or O) and **Meaning**, with **(subject)** marking a field whose person or entity reference MUST also appear in the envelope's `subjects`.

**EVT-OBS-02.** A payload table is normative and defines a JSON Schema (draft 2020-12) by the following mapping, which the schema registry applies mechanically when a type version is registered:

1. The payload is an object with `"additionalProperties": false`.
2. Fields marked R or N are listed in `required`; fields marked O are not.
3. A field marked N accepts `null` in addition to its type (`{"oneOf": [<type>, {"type": "null"}]}`).
4. `string`, `integer` and `boolean` map to the JSON types of those names; integers that are times or counts carry `"minimum": 0`.
5. A type from chapter 2 maps to `{"$ref": "<TypeName>"}` against the base URI `https://dla.example/schema/v1/`.
6. `ElementRef<k1|k2>` maps to `{"$ref": "ElementRef"}`, with the kind restriction of EVT-TYP-07 checked by the owning service; `ElementRef<k> | PendingRef` maps to a `oneOf` of the two.
7. `[T]` maps to an array of `T`; `{T}` maps to an array of `T` with `"uniqueItems": true`, sorted in code-point order (chapter 1, section 1.2, rule 10). Every optional array has `"minItems": 1`, because an empty list is written by omission.
8. An enumeration written `a | b | c` maps to `{"enum": ["a", "b", "c"]}`.
9. A field whose type is a nested object defined in a sub-table maps to an object built by the same rules.
10. Free-text fields carry `"maxLength": 16384` unless the table states another limit; labels carry 64.

Where a payload has constraints the mapping cannot produce (a discriminated union, a conditional requirement), the entry gives the full JSON Schema block, and the block governs. Constraints that JSON Schema cannot express at all are stated as clauses.

The mapping exists so that the payload tables in chapters 3 to 7 are machine-checkable without one hand-written schema block per type drifting from their tables. A table and a block that disagree are a defect in the catalogue; the registry generates the schema from the table and compares it with any block, so the disagreement is found when the type is registered, not when an event fails in production.

### 3.1.3 Examples

Each entry ends with a complete example drawn from the reference deployment `dla.pat-01` (conventions, section 7). Examples are shown as **outbox messages**: every producer-set envelope field, and none of the four sequencer-set fields (`event_id`, `seq`, `recorded_at`, `prev_hash`), exactly as the producer publishes them (EVT-ENV-07). The caption states the sequence number at which the example was committed, which is what `@self` placeholders resolve to and what later examples cite. On commit the record gains the sequencer fields exactly as in chapter 1, section 1.12.3. Examples are pretty-printed with keys in canonical order; the wire carries the canonical form. Signatures in signed examples are real Ed25519 signatures computed over the canonical signing input of EVT-ENV-25, with keys derived from the RFC 8032 test vector seeds, which are public and MUST NOT be used for real keys.

The example people and identifiers are fixed across the volume:

| Element | Identifier |
|---------|-----------|
| The DLA itself | `dla.pat-01/dla/0000000001` |
| Sam (lecturer, reviewer) | `dla.pat-01/person/0000000203` |
| Ama (learner) | `dla.pat-01/person/0000000214` |
| Ben (learner) | `dla.pat-01/person/0000000219` |
| Chen (learner) | `dla.pat-01/person/0000000221` |
| Rowan (researcher) | `dla.pat-01/person/0000000377` |
| Peer `dla.reading-cop-01` | `dla.pat-01/dla/0000018450` |
| Peer `dla.ben-01` | `dla.pat-01/dla/0000024610` |
| Concept `java` | `dla.pat-01/concept/0000000410` |
| Concept `java-class` | `dla.pat-01/concept/0000000415` |
| Concept `recursion` | `dla.pat-01/concept/0000000880` |
| Concept `object reference semantics` | `dla.pat-01/concept/0000000903` |
| Concept `interfaces` | `dla.pat-01/concept/0000000917` |
| Concept `learning-science` | `dla.pat-01/concept/0000001290` |
| Resource *Java Language Specification* | `dla.pat-01/resource/0000000522` |
| Claim "In Java, object variables hold references to objects." (foundational) | `dla.pat-01/claim/0000000951` |
| Claim "Assigning one object variable to another copies the object." (Ben's misconception) | `dla.pat-01/claim/0000014630` |
| Ben's tutorial on assignment | `dla.pat-01/activity/0000020510` |

Producer instance names are `es-1`, `ag-1`, `ps-1`, `au-1`, `pg-1`, `is-1`, `mb-1`, `ms-1`, `ts-1`, `gs-1`, `ds-1`, `rs-1`, `ids-1`, `cs-1` and `fg-1`, one per service.

### 3.1.4 Two clauses that apply to every entry

**EVT-OBS-03.** An entry's **Preconditions** are obligations on the producer: a producer MUST NOT publish an event whose preconditions do not hold at the sequence number of the last event it has applied. Preconditions that the sequencer can check (category, producer, ownership, causation existence) are additionally enforced at sequencing; the rest are the producer's responsibility, and a consumer that finds one violated treats the event as a poison event (chapter 8, section 8.9), never as a reason to skip it.

**EVT-OBS-04.** An entry's **Effects** are obligations on consumers: every subscriber that maintains the projection named MUST apply exactly the stated change, in sequence order, and MUST apply nothing that the entry does not state. In particular, a consumer MUST NOT infer a state transition of an element owned by another service from an event of its own: the owner's own event is the only record of the owner's state.

EVT-OBS-04 is the event-level form of the ownership rule. The reflection-service records a Contradiction between two Claims; it is tempting for the goal-service, on seeing it, to mark the Claims contested in its own read model. It must not: the Claims become contested when the model-service publishes `ClaimRevised` with state `contested` (chapter 4, section 4.3.2), and only then. Two services that each derived the transition for themselves would disagree whenever their derivation rules differed, and replay could not tell which was right.

## 3.2 Substrate events

The substrate events record facts about the log and the fabric themselves: the log's creation, the schemas registered, who subscribes to what, which services are running, snapshots, rollback and compaction. All are owned by the event-service except where a service records something about itself (`ServiceStarted`, `ServiceStopped`, `SnapshotPartWritten`). Rollback commands and freeze commands are reviewer events, specified with the other reviewer events in chapter 7, section 7.4.

### 3.2.1 `EventLogInitialised`

| Attribute | Value |
|-----------|-------|
| Category | `state`, spontaneous |
| Producers | event-service |
| Default subscribers | every service |
| Disclosure default | `internal` |
| Creates / changes | creates the self `dla` element (`@self`) |

The first event in every log. It fixes the DLA identifier from which every element identifier is formed, creates the DLA's representation of itself (Ontology chapter 2, section 2.1.2), and records the configuration the log was started under.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `dla_id` | string | R | The DLA identifier, `dla.` followed by 1 to 62 lower-case letters, digits or hyphens. |
| `self` | ElementRef<dla> | R | Always `@self`; resolves to `<dla-id>/dla/0000000001`. |
| `display_name` | string | R | Human-readable name of the DLA. |
| `owner_name` | string | R | The owner's display name. The owner's Person element is created later by the identity-service, which links it to the self element by `EntityRevised`. |
| `instance_public_key` | string | R | The instance's Ed25519 public key (64 hex digits), used to sign automatic freezes (EVT-ENV-24) and, after P7, as the federation key. |
| `catalogue_version` | string | R | The version of this catalogue the log starts under, `"1.0"`. |
| `registry_digest` | string | R | SHA-256 of the canonical JSON of the initial schema registry (every type, version, category, producer list and schema). |
| `config_digest` | string | R | SHA-256 of `config/instance.json` at initialisation (ADD chapter 12, section 12.2). |

**Preconditions.** The log is empty. `seq` will be 1 and `prev_hash` sixty-four zeros (EVT-ENV-22).

**Effects.** Every service records `dla_id` and the self identifier. The identity-service creates the self model assembly with the self element as its subject; ownership of the self element passes to the identity-service from the next event onward (chapter 8, section 8.6). The event-service loads the initial registry, which must hash to `registry_digest`.

**Causation.** None; `actor` is `@self` (EVT-ENV-09).

**EVT-OBS-05.** A log MUST contain exactly one `EventLogInitialised`, at sequence number 1. The sequencer MUST reject the type at any other position with reason `producer_not_permitted`.

Example (committed as seq 1):

```json
{
  "actor": "@self",
  "category": "state",
  "disclosure": "internal",
  "occurred_at": 1772442000000,
  "payload": {
    "catalogue_version": "1.0",
    "config_digest": "b2d07e069d75befe5a5ddae63f23000909be56354546711f09ad86b4bbc03f09",
    "display_name": "Pat's DLA for programming and trust research",
    "dla_id": "dla.pat-01",
    "instance_public_key": "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c",
    "owner_name": "Pat",
    "registry_digest": "1c0be323a57b8775453d8ae49f1a0988e6a8be7e2d197eaaa740bd0aba644a96",
    "self": "@self"
  },
  "producer": {"instance": "es-1", "service": "event-service"},
  "producer_event_key": "event-service/es-1.e1/000000000001",
  "provenance": {"origin": "assigned"},
  "subjects": ["@self"],
  "type": "EventLogInitialised",
  "type_version": "1.0"
}
```

### 3.2.2 `SchemaVersionRegistered`

| Attribute | Value |
|-----------|-------|
| Category | `state`, spontaneous (registration is a deployment act) |
| Producers | event-service (event types); model-service (predicates); model-broker-service (prompt contracts); federation-gateway (federation message types) |
| Default subscribers | event-service, perception-gateway, model-broker-service, model-service, reflection-service, federation-gateway |
| Disclosure default | `internal` |
| Creates / changes | adds a version to one of four registries |

One event type serves four registries, because all four have the same shape: a named, versioned schema whose versions must be recorded in the log so that replay knows which version applied to each recorded item (ADD chapter 6, section 6.10; chapter 10, section 10.4 for prompt contracts; Ontology chapter 3, section 3.2.1 for predicates; Volume 7, chapter 4, section 4.9 for federation messages).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `registry` | `event-type` \| `predicate` \| `prompt-contract` \| `federation-message` | R | Which registry. |
| `name` | string | R | Event type name, predicate name, contract name or message type. |
| `version` | string | R | `"<major>.<minor>"` for event types and federation messages; `"<n>"` for prompt contracts (`extract-claims@3` is `name` `extract-claims`, `version` `"3"`); `"<major>.<minor>"` for predicates. |
| `status` | `current` \| `deprecated` | R | `deprecated` marks a version producers must no longer publish (chapter 10, section 10.6). |
| `schema` | ContentRef | R | Blob holding the schema: the payload JSON Schema, the predicate signature and contradiction specification, the full prompt contract, or the message body schema. `ref_kind` is `blob`. |
| `schema_sha256` | string | R | SHA-256 of the schema in canonical JSON, repeated so that verifiers need not open the blob. |
| `category` | `observation` \| `proposal` \| `state` | O | Event types only. |
| `producers` | {string} | O | Event types only: permitted producer services. |
| `upcaster` | Upcaster | O | Event types only, for a new major version: the upcaster from the previous major (chapter 10, section 10.4). |
| `supersedes` | string | O | The version this one replaces, if any. |
| `note` | string | O | Human-readable change note, at most 1,024 characters. |

**Upcaster:**

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `from_major` | integer | R | The major version upcast from; always `to_major − 1`. |
| `code_sha256` | string | R | SHA-256 of the upcaster's compiled code module. |
| `fixture_sha256` | string | R | SHA-256 of the fixture set the upcaster was tested against (chapter 10, section 10.5). |

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/payload/SchemaVersionRegistered-1.0",
  "type": "object",
  "required": ["name", "registry", "schema", "schema_sha256", "status", "version"],
  "additionalProperties": false,
  "properties": {
    "registry": {"enum": ["event-type", "predicate", "prompt-contract", "federation-message"]},
    "name": {"type": "string", "pattern": "^([A-Z][A-Za-z]+|[a-z][a-z0-9_.-]{0,63})$"},
    "version": {"type": "string", "pattern": "^(0|[1-9][0-9]*)(\\.(0|[1-9][0-9]*))?$"},
    "status": {"enum": ["current", "deprecated"]},
    "schema": {"$ref": "ContentRef"},
    "schema_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
    "category": {"enum": ["observation", "proposal", "state"]},
    "producers": {"type": "array", "items": {"type": "string"}, "uniqueItems": true, "minItems": 1},
    "upcaster": {
      "type": "object", "required": ["code_sha256", "fixture_sha256", "from_major"], "additionalProperties": false,
      "properties": {"from_major": {"type": "integer", "minimum": 1},
                     "code_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
                     "fixture_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"}}
    },
    "supersedes": {"type": "string"},
    "note": {"type": "string", "maxLength": 1024}
  },
  "allOf": [
    {"if": {"properties": {"registry": {"const": "event-type"}}},
     "then": {"required": ["category", "producers"]},
     "else": {"not": {"anyOf": [{"required": ["category"]}, {"required": ["producers"]}, {"required": ["upcaster"]}]}}}
  ]
}
```

**EVT-OBS-06.** The sequencer MUST reject a `SchemaVersionRegistered` whose producer is not the one listed for its `registry` (reason `producer_not_permitted`). A registration of an event type version MUST be committed before any event of that type and version; the sequencer validates each payload against the version registered at the time it is sequenced (chapter 10, section 10.3).

**Preconditions.** The schema blob exists and hashes to `schema_sha256`. For a new major event-type version, an upcaster is supplied and its fixtures pass. For a predicate, its argument types refer to registered Concepts or literal types.

**Effects.** The event-service adds the version to its validation registry. The model-service adds a predicate to the claims rule store's catalogue. The model-broker-service makes the contract version available for routing; calls made before the event keep citing the version they used. The perception-gateway refreshes the predicate subset it passes to extraction contracts. The reflection-service refreshes contradiction specifications. The federation-gateway adds the message type version to what it may negotiate.

**Causation.** None required. A registration made as part of a reviewed upgrade SHOULD carry the `ReviewerDecisionRecorded` that approved it as `causation_id`.

Example (committed as seq 20130): the model broker registers version 3 of the claim extraction contract, which adds the `report` modality to its output schema.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "disclosure": "internal",
  "occurred_at": 1793972098140,
  "payload": {
    "name": "extract-claims",
    "note": "Adds report modality and requires source spans for every proposition.",
    "registry": "prompt-contract",
    "schema": {"blob": "blob:sha256:c83481428be6312e1d49e06e5d918713a05cbd5b1cab83b58d00bfea8c916eba", "media_type": "application/json", "ref_kind": "blob"},
    "schema_sha256": "0404225bff43d35e0c70c1734fdc41333bb6961c707f227fb2c98134b18c1ea3",
    "status": "current",
    "supersedes": "2",
    "version": "3"
  },
  "producer": {"instance": "mb-1", "service": "model-broker-service"},
  "producer_event_key": "model-broker-service/mb-1.e1/000000004410",
  "provenance": {"origin": "assigned", "sources": ["dla.pat-01/person/0000000203"]},
  "subjects": ["dla.pat-01/dla/0000000001"],
  "type": "SchemaVersionRegistered",
  "type_version": "1.0"
}
```

### 3.2.3 `SubscriptionChanged`

| Attribute | Value |
|-----------|-------|
| Category | `state`, spontaneous |
| Producers | event-service |
| Default subscribers | event-service |
| Disclosure default | `internal` |
| Creates / changes | changes the subscription table |

The subscription table is part of the event-service's projection and so must be changed by an event: a replay that used the current table for old events would deliver them to services that did not receive them at the time, and the delivery record would no longer match what the log says happened.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `subscriber` | string | R | The service whose subscriptions change. |
| `added` | [Subscription] | O | Subscriptions added. |
| `removed` | [Subscription] | O | Subscriptions removed. |
| `reason` | `deployment` \| `phase-enabled` \| `service-retired` \| `correction` | R | Why. |
| `effective_from` | integer | R | The first sequence number to which the change applies; MUST be greater than the event's own. |
| `config_digest` | string | R | SHA-256 of the subscription configuration file after the change. |

**Subscription:** `type` (string, R), the event type; `route` (string, O), the routing rule name when the subscription is routed (chapter 8, section 8.2.2).

**Preconditions.** At least one of `added` and `removed` is present. A removal never removes a subscription that ownership requires (a service's subscription to its own state events and to proposals it owns).

**Effects.** The event-service applies the change to deliveries of events with `seq ≥ effective_from`. Replay of earlier events uses the table as it was. A newly added subscriber that needs history replays the log from its start (or from a snapshot containing its part) before going live.

**Causation.** None, or the `ReviewerDecisionRecorded` approving a phase change.

Example (committed as seq 30988): enabling the federation-gateway's subscriptions when phase P7 is switched on for `dla.pat-01`.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "disclosure": "internal",
  "occurred_at": 1796165414140,
  "payload": {
    "added": [
      {"type": "AttestationIssued"},
      {"type": "DisclosureGranted"},
      {"type": "DisclosureRevoked"},
      {"type": "PeerDiscovered"},
      {"type": "TrustRevised"}
    ],
    "config_digest": "391a6a9bbcd279e1904f6ea5ad60f7bb22e35d5956196d091329a257949d61b2",
    "effective_from": 30989,
    "reason": "phase-enabled",
    "subscriber": "federation-gateway"
  },
  "producer": {"instance": "es-1", "service": "event-service"},
  "producer_event_key": "event-service/es-1.e1/000000001207",
  "provenance": {"origin": "assigned", "sources": ["dla.pat-01/person/0000000203"]},
  "subjects": ["dla.pat-01/dla/0000000001"],
  "type": "SubscriptionChanged",
  "type_version": "1.0"
}
```

The example lists five of the gateway's subscriptions for brevity of illustration; a real change lists every subscription the configuration adds.

### 3.2.4 `ServiceStarted`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | any service, about itself only |
| Default subscribers | event-service, agenda-service, identity-service |
| Disclosure default | `internal` |
| Creates / changes | nothing |

A service publishes `ServiceStarted` when it has finished replay and switched to live mode (ADD chapter 6, section 6.5.3; ADD chapter 12, section 12.4). It is a record on the fabric, separate from the signals status interface: the agenda-service needs it to know that the service can take dispatched work, and the identity-service records the DLA's operating state from it (ADD chapter 9, section 9.4). Neither use feeds instrumentation into reasoning (ANTI-12): the event states that a component is available, which is operational fact, not internal state of a cognitive process.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `service` | string | R | MUST equal `producer.service`. |
| `instance` | string | R | MUST equal `producer.instance`. |
| `code_sha256` | string | R | SHA-256 of the running executable. |
| `build` | string | R | Build label, for example `model-broker-service 1.4.2`. |
| `snapshot_seq` | integer | N | Sequence number of the snapshot restored, or `null` if replay started from event 1. |
| `live_from_seq` | integer | R | Highest sequence number applied when live mode began. |
| `previous_stop` | `clean` \| `unclean` \| `none` | R | Whether the last run ended with `ServiceStopped` (`clean`), without one (`unclean`), or this is the first start (`none`). |
| `degraded` | {string} | O | Named degraded modes in force, for example `ollama-unavailable`. |

**EVT-OBS-07.** The sequencer MUST reject a `ServiceStarted` or `ServiceStopped` whose `service` or `instance` differs from its `producer` (reason `payload_invalid`).

**Preconditions.** The service has replayed to the head it observed and is answering `live` on its status interface.

**Effects.** The agenda-service marks the service available and its declared concurrency free. The identity-service updates the self model's operating-state Claims (through `ClaimProposed` to the model-service; chapter 6, section 6.3.2). An `unclean` previous stop is an alert condition for the audit-service.

**Causation.** None, or the `RollbackPerformed` that caused the restart.

Example (committed as seq 20401): the model broker restarts after the owner changes the local extraction model.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "disclosure": "internal",
  "occurred_at": 1794026840140,
  "payload": {
    "build": "model-broker-service 1.4.2",
    "code_sha256": "3c44ab17fa6321700910cb238df72447a8ba15f9ffaa182e9610cb36e3c8f2cb",
    "instance": "mb-1",
    "live_from_seq": 20400,
    "previous_stop": "clean",
    "service": "model-broker-service",
    "snapshot_seq": 19800
  },
  "producer": {"instance": "mb-1", "service": "model-broker-service"},
  "producer_event_key": "model-broker-service/mb-1.e1/000000004502",
  "provenance": {"origin": "observed"},
  "subjects": ["dla.pat-01/dla/0000000001"],
  "type": "ServiceStarted",
  "type_version": "1.0"
}
```

### 3.2.5 `ServiceStopped`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | any service, about itself only |
| Default subscribers | event-service, agenda-service, identity-service |
| Disclosure default | `internal` |
| Creates / changes | nothing |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `service` | string | R | MUST equal `producer.service`. |
| `instance` | string | R | MUST equal `producer.instance`. |
| `reason` | `quit` \| `upgrade` \| `rollback` \| `poison-event` \| `configuration` | R | Why the service stopped live processing. |
| `last_applied_seq` | integer | R | Highest sequence number fully applied. |
| `failed_seq` | integer | O | For `poison-event`: the event whose application failed (chapter 8, section 8.9). |
| `detail` | string | O | Diagnostic text, at most 2,048 characters, containing no payload content of the failed event. |

**EVT-OBS-08.** A service that halts on a poison event MUST publish `ServiceStopped` with reason `poison-event` and `failed_seq` before ceasing to consume its inbox, and MUST keep answering its status interface with mode `halted`.

**Preconditions.** For every reason except `poison-event`, the service has applied every event it acknowledged and has no un-journalled effects in flight.

**Effects.** The agenda-service stops dispatching to the service and re-queues any dispatched, uncompleted item for it once it restarts. The identity-service records reduced operating state.

**Causation.** `RollbackRequested` for reason `rollback`; otherwise none.

Example (committed as seq 20398):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "disclosure": "internal",
  "occurred_at": 1794026234140,
  "payload": {
    "instance": "mb-1",
    "last_applied_seq": 20397,
    "reason": "upgrade",
    "service": "model-broker-service"
  },
  "producer": {"instance": "mb-1", "service": "model-broker-service"},
  "producer_event_key": "model-broker-service/mb-1.e1/000000004501",
  "provenance": {"origin": "observed"},
  "subjects": ["dla.pat-01/dla/0000000001"],
  "type": "ServiceStopped",
  "type_version": "1.0"
}
```

### 3.2.6 `SnapshotRequested`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | event-service |
| Default subscribers | every service |
| Disclosure default | `internal` |
| Creates / changes | opens a snapshot at its own sequence number |

A snapshot is coordinated through the log so that every service serialises its projections at exactly the same point (ADD chapter 6, section 6.8.2). The snapshot is "as of" the `SnapshotRequested` event's own sequence number `s`: each service serialises the state reached after applying event `s`.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `reason` | `schedule` \| `pre-compaction` \| `pre-erasure` \| `pre-rollback` \| `reviewer` | R | Why the snapshot is taken. |
| `expected_parts` | {string} | R | The services expected to write a part: every service running at `s`. |
| `item` | ElementRef<event> | O | The `AgendaItemDispatched` for a scheduled snapshot. |
| `pinned` | boolean | O | `true` if the snapshot must be retained regardless of the retention schedule (rollback and compaction points). Default `false`. |

**Preconditions.** No other snapshot is incomplete (every earlier `SnapshotRequested` has a `SnapshotTaken`, or has been abandoned by a later `SnapshotRequested` with reason `reviewer`).

**Effects.** Each service listed in `expected_parts`, on applying the event, serialises its projections (including rule stores and the latest explanation records, ADD chapter 7, section 7.3.4) to `data/snapshots/<s>/<service>.json` and publishes `SnapshotPartWritten`. A service in replay mode that reaches an old `SnapshotRequested` does not write a part: snapshots are written only in live mode.

**Causation.** The `AgendaItemDispatched` for scheduled snapshots; the `ErasureRequested`, `RollbackRequested` or compaction item for the others.

Example (committed as seq 20600):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020598",
  "correlation_id": "agd-0000020598",
  "disclosure": "internal",
  "occurred_at": 1794067038140,
  "payload": {
    "expected_parts": ["agenda-service", "audit-service", "community-service", "discovery-service", "event-service", "federation-gateway", "goal-service", "identity-service", "interaction-service", "model-broker-service", "model-service", "perception-gateway", "policy-service", "reflection-service", "trust-service"],
    "item": "dla.pat-01/event/0000020598",
    "reason": "schedule"
  },
  "producer": {"instance": "es-1", "service": "event-service"},
  "producer_event_key": "event-service/es-1.e1/000000000977",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020598"]},
  "subjects": ["dla.pat-01/dla/0000000001"],
  "type": "SnapshotRequested",
  "type_version": "1.0"
}
```

### 3.2.7 `SnapshotPartWritten`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | any service, for its own part |
| Default subscribers | event-service |
| Disclosure default | `internal` |
| Creates / changes | nothing |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `snapshot` | ElementRef<event> | R | The `SnapshotRequested` event. |
| `service` | string | R | MUST equal `producer.service`. |
| `path` | string | R | Relative path of the part under the data directory. |
| `sha256` | string | R | SHA-256 of the part file. |
| `bytes` | integer | R | Size of the part file. |
| `format_version` | string | R | The service's projection format version, so that a later build knows whether it can read the part (ADD chapter 12, section 12.8). |

**Preconditions.** The part file is completely written and flushed, and its hash verified.

**Effects.** The event-service records the part; when every expected part is present it publishes `SnapshotTaken`.

**Causation.** The `SnapshotRequested` event.

Example (committed as seq 20604):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000020600",
  "correlation_id": "agd-0000020598",
  "disclosure": "internal",
  "occurred_at": 1794067846140,
  "payload": {
    "bytes": 412883117,
    "format_version": "ms-proj-7",
    "path": "snapshots/0000020600/model-service.json",
    "service": "model-service",
    "sha256": "79015e7fad6dbd454760badbf541384b0dfe611e4a6d27f9010fee234a9cccdb",
    "snapshot": "dla.pat-01/event/0000020600"
  },
  "producer": {"instance": "ms-1", "service": "model-service"},
  "producer_event_key": "model-service/ms-1.e1/000000021733",
  "provenance": {"origin": "observed", "source_events": ["dla.pat-01/event/0000020600"]},
  "subjects": ["dla.pat-01/dla/0000000001"],
  "type": "SnapshotPartWritten",
  "type_version": "1.0"
}
```

### 3.2.8 `SnapshotTaken`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | event-service |
| Default subscribers | event-service, agenda-service |
| Disclosure default | `internal` |
| Creates / changes | completes the snapshot |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `snapshot` | ElementRef<event> | R | The `SnapshotRequested` event; the snapshot's sequence number is that event's. |
| `parts` | [Part] | R | One entry per part, sorted by `service`. |
| `retention_class` | `daily` \| `weekly` \| `pinned` | R | Under which retention rule the snapshot is kept (ADD chapter 6, section 6.8.2: 14 daily, 12 weekly, pinned indefinitely). |
| `manifest_sha256` | string | R | SHA-256 of the canonical JSON of `parts`, written also to `data/snapshots/<s>/manifest.json`. |

**Part:** `service` (string, R), `sha256` (string, R), `bytes` (integer, R), `part_event` (ElementRef<event>, R), the `SnapshotPartWritten`.

**Preconditions.** Every service in `expected_parts` has published a part whose file hash the event-service has verified.

**Effects.** The snapshot becomes usable for restart, rollback and point-in-time replay. Snapshots beyond the retention schedule and not pinned become eligible for deletion; deletion of a snapshot file is housekeeping and needs no event, because snapshots are never the system of record. The agenda-service completes the snapshot item.

**Causation.** The last `SnapshotPartWritten` received.

Example (committed as seq 20617):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020616",
  "correlation_id": "agd-0000020598",
  "disclosure": "internal",
  "occurred_at": 1794070472140,
  "payload": {
    "manifest_sha256": "9aef0b8e1a4a70ba6ddf55c39e43d1e7ba30f22efd981f888494cd613e282d98",
    "parts": [
      {"bytes": 1883402, "part_event": "dla.pat-01/event/0000020601", "service": "agenda-service", "sha256": "cf3f838ebc3800e7f0826699f962ede0b6b06152890680b061fae1862278a6c7"},
      {"bytes": 2209331, "part_event": "dla.pat-01/event/0000020602", "service": "audit-service", "sha256": "7fae3a8492af4fff6cf91ff65e51e61f862e2f3a037fa2cba23522687bd72bb1"},
      {"bytes": 9122870, "part_event": "dla.pat-01/event/0000020610", "service": "community-service", "sha256": "76e83779cde183ead0534d8d9298e522d10155e4639d8671520cef7ff1dbc842"},
      {"bytes": 31877015, "part_event": "dla.pat-01/event/0000020607", "service": "discovery-service", "sha256": "c958acfb3b3ec57c24cca56e4c10e4ff3ed56e03ce2102681e3fc88b1e21769d"},
      {"bytes": 6650112, "part_event": "dla.pat-01/event/0000020603", "service": "event-service", "sha256": "89268914bcb2a0f34fd1066ea94072d7f67935f83d00f854652a11a3171964da"},
      {"bytes": 246104, "part_event": "dla.pat-01/event/0000020615", "service": "federation-gateway", "sha256": "6232523e04adb9537d4907a83a775faef88bac9e79cc9c3ddfdbe5703c3421d3"},
      {"bytes": 14093771, "part_event": "dla.pat-01/event/0000020606", "service": "goal-service", "sha256": "cf99ca377c432ea23da8e5886e5bd0bef52cb3263ad85423513e2cf6b923707a"},
      {"bytes": 58233901, "part_event": "dla.pat-01/event/0000020609", "service": "identity-service", "sha256": "cd41d67a3bfe383ec0645b9ee51328d199199e4b2827ecd67dbe4f651466e4a2"},
      {"bytes": 3318620, "part_event": "dla.pat-01/event/0000020613", "service": "interaction-service", "sha256": "a04df0c1f64d9128676db1d9765f1a6f1d53bdfe4b0087329dcded9d128b243d"},
      {"bytes": 7710032, "part_event": "dla.pat-01/event/0000020612", "service": "model-broker-service", "sha256": "dcbcc0e6f9b1ec284fad21b7d37003ee4de4aa1c01409c326f4e48f5c9c120d4"},
      {"bytes": 412883117, "part_event": "dla.pat-01/event/0000020604", "service": "model-service", "sha256": "79015e7fad6dbd454760badbf541384b0dfe611e4a6d27f9010fee234a9cccdb"},
      {"bytes": 905117, "part_event": "dla.pat-01/event/0000020614", "service": "perception-gateway", "sha256": "7545bcd7a77dbfa9cb404da550412f95d053c65ded8cf7dc9b9296406b6a3793"},
      {"bytes": 4120558, "part_event": "dla.pat-01/event/0000020611", "service": "policy-service", "sha256": "df69dae9dda9d46c1a6bddc47402c8c055684ae6ef75be77546e17a24c97a117"},
      {"bytes": 21980443, "part_event": "dla.pat-01/event/0000020608", "service": "reflection-service", "sha256": "73e0f9027ed3428fc42a0d84bc91a17658caea0d36291ee481797242e80f7134"},
      {"bytes": 44718209, "part_event": "dla.pat-01/event/0000020605", "service": "trust-service", "sha256": "c23eabb19cfac3a18e927f7ff1de90691657c3216e9e720042a18c69dc026a4a"}
    ],
    "retention_class": "daily",
    "snapshot": "dla.pat-01/event/0000020600"
  },
  "producer": {"instance": "es-1", "service": "event-service"},
  "producer_event_key": "event-service/es-1.e1/000000000978",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020600"]},
  "subjects": ["dla.pat-01/dla/0000000001"],
  "type": "SnapshotTaken",
  "type_version": "1.0"
}
```

The sizes are those of a DLA about eight months into operation; the model-service part dominates because it holds the claims rule store and every Claim's latest explanation record.

### 3.2.9 `RollbackPerformed`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | event-service |
| Default subscribers | every service |
| Disclosure default | `internal` |
| Creates / changes | marks the head at which rollback took effect; records exclusions |

Rollback is commanded by a signed `RollbackRequested` from the audit-service (chapter 7, section 7.4.6) and carried out by every service; `RollbackPerformed` is the event-service's record, at the head, that the rollback is in force from here on (ADD chapter 6, section 6.9.2).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `request` | ElementRef<event> | R | The `RollbackRequested`. |
| `snapshot` | ElementRef<event> | R | The `SnapshotRequested` of the snapshot restored. |
| `snapshot_seq` | integer | R | Its sequence number `s`. |
| `replay_to` | integer | R | `h − 1`, where `h` is this event's own sequence number: the last event re-applied. |
| `exclusions` | [Exclusion] | O | Rules selecting events to treat as never accepted, copied from the request. |
| `excluded_count` | integer | R | Number of events in `s + 1 .. h − 1` the exclusions matched. |
| `excluded_list` | ContentRef | O | Blob listing every excluded sequence number, required when `excluded_count` exceeds 256. |
| `excluded` | [integer] | O | The excluded sequence numbers inline, when 256 or fewer. |

**Exclusion** (shared with `RollbackRequested`):

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `by` | `source` \| `producer` \| `correlation` \| `seq-range` \| `event` | R | Selection kind. |
| `value` | string | O | Element reference (source), service name (producer), correlation id or event id. |
| `from_seq`, `to_seq` | integer | O | For `seq-range`, inclusive. |
| `categories` | {`observation` \| `proposal` \| `state`} | O | Restrict the rule to these categories; default all. |

**EVT-OBS-09.** During replay after a `RollbackPerformed`, every consumer MUST treat each event in its `excluded` set as if it had never been delivered, and MUST re-derive the consequences of every other event in `s + 1 .. h − 1`. A proposal excluded this way is neither accepted nor rejected; a dependent proposal waiting on it through a PendingRef MUST be rejected with reason `dependency_rejected`.

The exclusion applies to every later replay too: a service rebuilt from event 1 a year later reaches the `RollbackPerformed` at `h`, restores its projections as they were after replaying `1 .. s` (which it has to hand, because it is replaying), and re-applies `s + 1 .. h − 1` without the excluded events, so its state after `h` is the same as the live DLA's was.

**Preconditions.** Every service has acknowledged the `RollbackRequested` by stopping live processing (`ServiceStopped`, reason `rollback`). The snapshot is complete and readable by every current service build.

**Effects.** Every service restores from snapshot `s`, replays `s + 1 .. h − 1` with the exclusions, then resumes live mode from `h + 1`. Excluded events stay in the log. Elements whose only support was excluded disappear from projections; elements with independent support keep it.

**Causation.** The `RollbackRequested`.

Example (committed as seq 20990): after Sam's domain freeze (chapter 1, section 1.12.4), Sam rolls back to the morning snapshot and excludes the proposals of the coordinated flood, identified by their correlation id.

```json
{
  "actor": "dla.pat-01/person/0000000203",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020988",
  "disclosure": "internal",
  "occurred_at": 1794145818140,
  "payload": {
    "excluded": [20902, 20904, 20905, 20909, 20911, 20914, 20917, 20918, 20921, 20925, 20927, 20930, 20933, 20936],
    "excluded_count": 14,
    "exclusions": [{"by": "correlation", "categories": ["proposal"], "value": "act-0000020896"}],
    "replay_to": 20989,
    "request": "dla.pat-01/event/0000020988",
    "snapshot": "dla.pat-01/event/0000020600",
    "snapshot_seq": 20600
  },
  "producer": {"instance": "es-1", "service": "event-service"},
  "producer_event_key": "event-service/es-1.e1/000000001013",
  "provenance": {"origin": "assigned", "source_events": ["dla.pat-01/event/0000020988"], "sources": ["dla.pat-01/person/0000000203"]},
  "subjects": ["dla.pat-01/concept/0000000903", "dla.pat-01/person/0000000203"],
  "type": "RollbackPerformed",
  "type_version": "1.0"
}
```

### 3.2.10 `CompactionPerformed`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | event-service |
| Default subscribers | event-service, policy-service |
| Disclosure default | `internal` |
| Creates / changes | records rewritten segments and their chain repair |

Compaction replaces the payloads of eligible old events with digests (Ontology chapter 7, section 7.11; ADD chapter 6, section 6.10.2). The rewrite breaks the hash chain at every rewritten record, and EVT-ENV-23 excuses such a break only where a record says exactly which hashes changed. The canonical catalogue names no event for this; `CompactionPerformed` is the record (see the Additions in the volume README). Erasure uses the same chain repair structure inside `ErasureCompleted` (chapter 7, section 7.3.7).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `compaction_point` | integer | R | The highest sequence number compacted. |
| `snapshot` | ElementRef<event> | R | The pinned `SnapshotRequested` taken at or after `compaction_point`, from which replay of earlier history starts. |
| `rule` | ElementRef<claim> | R | The retention policy Claim that made the events eligible. |
| `job` | ElementRef<event> | R | The `RetentionApplied` event whose actions included this compaction. |
| `events_compacted` | integer | R | Number of records whose payload was replaced. |
| `segments` | [ChainRepair] | R | One entry per rewritten segment, in segment order. |

**ChainRepair** (shared with `ErasureCompleted`):

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `segment_first_seq` | integer | R | First sequence number of the segment (its file name). |
| `original_file_sha256` | string | R | SHA-256 of the segment file before rewriting. |
| `replacement_file_sha256` | string | R | SHA-256 after rewriting. |
| `records_rewritten` | integer | R | Number of records changed in the segment. |
| `record_hashes` | ContentRef | R | Blob listing, for each rewritten record, `[seq, original_record_sha256, replacement_record_sha256]`. |

A compacted record keeps its envelope; its payload becomes `{"compacted": {"payload_sha256": <hash of the original payload's canonical JSON>, "summary": <one-line effect summary>}}`. A verifier that meets a record whose `prev_hash` does not match the recomputed hash of its predecessor looks the predecessor up in the `record_hashes` of a `ChainRepair`; the break is excused exactly when the stored `prev_hash` equals the listed original hash and the recomputed hash equals the listed replacement hash.

**EVT-OBS-10.** The event-service MUST NOT compact a record that a non-retired element's provenance or explanation record references (Ontology chapter 7, section 7.11), a record inside the open segment, or any record with a sequence number above the pinned snapshot's. It MUST write the replacement segment, verify it, write `CompactionPerformed` to the log and only then atomically replace the original file, so that a crash leaves either the original segment or a segment whose repair is already recorded.

**Preconditions.** The pinned snapshot exists. Every compacted record is eligible under the rule.

**Effects.** Replay of history before `compaction_point` starts from the pinned snapshot. Upcasters never see compacted payloads, because replay never applies them. The policy-service records the compaction against the retention job.

**Causation.** The `RetentionApplied` naming the compaction.

Example (committed as seq 21450): compaction of the turns of ephemeral conversations from September, which produced no lasting Claims.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000021446",
  "correlation_id": "agd-0000021441",
  "disclosure": "internal",
  "occurred_at": 1794238738140,
  "payload": {
    "compaction_point": 9999,
    "events_compacted": 2113,
    "job": "dla.pat-01/event/0000021446",
    "rule": "dla.pat-01/claim/0000000318",
    "segments": [
      {"original_file_sha256": "eea07c23a89f459f475b0879609f1420b8f0db4cf03d4ee7789528dfead588fb", "record_hashes": {"blob": "blob:sha256:5b171d7b418bb7084db36a5aebcc6ab28f55fc56aa146e5014a7d73113681bfc", "media_type": "application/json", "ref_kind": "blob"}, "records_rewritten": 2113, "replacement_file_sha256": "aacfb0856f127189f2a39213548f87111d8a3b99d346a1d3464593de0ec55eb9", "segment_first_seq": 1}
    ],
    "snapshot": "dla.pat-01/event/0000020600"
  },
  "producer": {"instance": "es-1", "service": "event-service"},
  "producer_event_key": "event-service/es-1.e1/000000001150",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000021446"]},
  "subjects": ["dla.pat-01/claim/0000000318"],
  "type": "CompactionPerformed",
  "type_version": "1.0"
}
```

## 3.3 Agenda events

All background cognitive work passes through the agenda-service (ADD chapter 8, section 8.1). The agenda's items are not ontology elements: an item is identified by the event identifier of the `AgendaItemScheduled` that created it, written `@self:event` in that event and an ElementRef of kind `event` everywhere else. Six event types cover an item's life.

**Figure 3.1: Agenda item lifecycle and the events that drive it.**

```mermaid
stateDiagram-v2
    [*] --> scheduled : AgendaItemScheduled (from AgendaItemRequested or own rule)
    scheduled --> dispatched : AgendaItemDispatched
    dispatched --> completed : AgendaItemCompleted (by performer)
    dispatched --> scheduled : AgendaItemCompleted outcome=failed, retry allowed
    scheduled --> cancelled : AgendaItemCancelled
    dispatched --> cancelled : AgendaItemCancelled
    scheduled --> scheduled : BudgetExceeded (deferred)
    completed --> [*]
    cancelled --> [*]
```

An item is scheduled either because a service asked (`AgendaItemRequested`) or because the agenda-service's own rules derive it from another event (a `GapIdentified` above the consideration threshold, a `SelfPredictionMade` with a check time, a recurring schedule). It is dispatched to its performing service, which does the work and reports completion. It can be cancelled at any point before completion, and deferred by a budget. `overdue` is not a separate event: it is derived by the agenda-service from `deadline` and the clock, and reported by its status and queries.

### 3.3.1 `AgendaItemRequested`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | any service |
| Default subscribers | agenda-service |
| Disclosure default | `internal` (`personal` when `attention_of` or `target` identifies a person) |
| Creates / changes | nothing |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `item_type` | string | R | One of the item types of ADD chapter 8, Table 8.1: `claim-review`, `trust-review`, `goal-review`, `gap-consideration`, `investigation-step`, `self-prediction-check`, `self-prediction`, `reflection-sweep`, `identity-review`, `community-window`, `expiry`, `retention`, `snapshot`, `verification-replay`, `outreach`, `erasure-step`. |
| `owner_service` | string | R | The service that will perform the work. |
| `target` | ElementRef | N | The element the work concerns, or `null` for scope-wide work (a sweep). |
| `scope` | string | O | Free description of the scope when `target` is `null`, at most 256 characters. |
| `due_at` | integer | R | Earliest time the item may run. |
| `deadline` | integer | O | Latest useful time. |
| `budget` | Cost | O | Expected cost by dimension. |
| `attention_of` | {ElementRef<person>} | O | (subject) People whose attention the work needs; their attention budgets apply. |
| `origin` | {ElementRef<event>} | R | The events that make the work necessary. |
| `reason` | string | R | Why, at most 512 characters, shown on the reviewer console. |

`self-prediction` (asking the reflection-service to make a prediction about a learner-facing act) and `erasure-step` (one service's part of an erasure) extend Table 8.1; both are listed in the README's Additions.

**Preconditions.** The producer is not the agenda-service (which schedules its own items directly). Requests for people's attention name every person concerned.

**Effects.** The agenda-service evaluates the request against duplicates (an equal item already scheduled for the same target and type is merged, keeping the earlier `due_at`) and emits `AgendaItemScheduled`, or, if the request names an owner that does not perform that item type, ignores it and raises an alert. A request is not a proposal: the agenda-service has no validation that could reject a well-formed request, only scheduling decisions.

**Causation.** The event whose processing gave rise to the need.

Example (committed as seq 20470): the discovery-service asks for a question to be put to Sam about a contested definition, as one step of an investigation.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000020468",
  "correlation_id": "inv-0000020455",
  "disclosure": "personal",
  "occurred_at": 1794040778140,
  "payload": {
    "attention_of": ["dla.pat-01/person/0000000203"],
    "budget": {"attention": {"dla.pat-01/person/0000000203": "10/1"}, "elapsed": "48/1", "intrusion": 1},
    "deadline": 1794386400000,
    "due_at": 1794040778140,
    "item_type": "outreach",
    "origin": ["dla.pat-01/event/0000020455", "dla.pat-01/event/0000020468"],
    "owner_service": "interaction-service",
    "reason": "Investigation step 2 (ask-expert): Sam's view on whether 'pass by reference' describes Java argument passing.",
    "target": "dla.pat-01/question/0000020449"
  },
  "producer": {"instance": "ds-1", "service": "discovery-service"},
  "producer_event_key": "discovery-service/ds-1.e1/000000006120",
  "provenance": {"origin": "observed", "source_events": ["dla.pat-01/event/0000020455", "dla.pat-01/event/0000020468"]},
  "subjects": ["dla.pat-01/person/0000000203", "dla.pat-01/question/0000020449"],
  "type": "AgendaItemRequested",
  "type_version": "1.0"
}
```

### 3.3.2 `AgendaItemScheduled`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | agenda-service |
| Default subscribers | agenda-service |
| Disclosure default | `internal` (`personal` as for the request) |
| Creates / changes | creates an agenda item (`@self:event`) in state `scheduled` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `item` | ElementRef<event> | R | Always `@self:event`. |
| `item_type` | string | R | As in `AgendaItemRequested`. |
| `owner_service` | string | R | The performer. |
| `target` | ElementRef | N | As requested. |
| `scope` | string | O | As requested. |
| `due_at` | integer | R | Earliest run time. |
| `deadline` | integer | O | Latest useful time. |
| `priority` | Rational | R | Computed priority in [0, 1] (ADD chapter 8, section 8.1.3). |
| `budget` | Cost | O | Expected cost. |
| `attention_of` | {ElementRef<person>} | O | (subject) As requested. |
| `origin` | {ElementRef<event>} | R | Why the item exists. |
| `request` | ElementRef<event> | O | The `AgendaItemRequested`, when there was one. |
| `recurrence` | string | O | For recurring items, the schedule rule name (`nightly-sweep`, `weekly-community-window`). |
| `explanation` | ExplanationRecord | R | How `priority` was computed: base, importance, urgency and freshness penalty with their inputs. |

**Preconditions.** No equal item is already scheduled (same type, target and owner).

**Effects.** The agenda-service adds the item to its ordered queue. The item's priority is recomputed (and a new `AgendaItemScheduled` is not emitted) when its inputs change; the recomputed priority is recorded in the `AgendaItemDispatched` that eventually dispatches it, with its explanation, so that every dispatch decision is explained by values in the log.

**Causation.** The `AgendaItemRequested`, or the event from which the agenda-service's rule derived the item (`GapIdentified`, `SelfPredictionMade`, `InvestigationPlanned`, `GoalAdopted`), or none for a recurring item created at bootstrap.

Example (committed as seq 20471):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020470",
  "correlation_id": "inv-0000020455",
  "disclosure": "personal",
  "occurred_at": 1794040980140,
  "payload": {
    "attention_of": ["dla.pat-01/person/0000000203"],
    "budget": {"attention": {"dla.pat-01/person/0000000203": "10/1"}, "elapsed": "48/1", "intrusion": 1},
    "deadline": 1794386400000,
    "due_at": 1794040778140,
    "explanation": {
      "id": "@self:explanation",
      "inputs": [
        {"from": "dla.pat-01/event/0000020470", "name": "item_type", "value": "outreach"},
        {"from": "dla.pat-01/gap/0000020440", "name": "importance", "value": "3/5"},
        {"from": "dla.pat-01/event/0000020470", "name": "deadline", "value": 1794386400000}
      ],
      "operator": "agenda_priority_v1",
      "parameters": {"base_outreach": "4/5", "policy_version": "agenda-policy@2"},
      "result": "12/25",
      "steps": [{"inputs": ["item_type", "importance", "deadline"], "note": "4/5 x 3/5 x urgency 1 x freshness 1", "op": "multiply", "result": "12/25"}],
      "value_of": "dla.pat-01/event/0000020471#priority"
    },
    "item": "@self:event",
    "item_type": "outreach",
    "origin": ["dla.pat-01/event/0000020455", "dla.pat-01/event/0000020468"],
    "owner_service": "interaction-service",
    "priority": "12/25",
    "request": "dla.pat-01/event/0000020470",
    "target": "dla.pat-01/question/0000020449"
  },
  "producer": {"instance": "ag-1", "service": "agenda-service"},
  "producer_event_key": "agenda-service/ag-1.e1/000000009310",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000020470"]},
  "subjects": ["dla.pat-01/person/0000000203", "dla.pat-01/question/0000020449"],
  "type": "AgendaItemScheduled",
  "type_version": "1.0"
}
```

### 3.3.3 `AgendaItemDispatched`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | agenda-service |
| Default subscribers | agenda-service; routed to the service named in `owner_service` |
| Disclosure default | `internal` (`personal` as for the item) |
| Creates / changes | item `scheduled` → `dispatched`; opens an `agd-` episode |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `item` | ElementRef<event> | R | The item. |
| `item_type` | string | R | Repeated so that the performer need not keep the agenda's projection. |
| `owner_service` | string | R | The performer; determines routing. |
| `target` | ElementRef | N | Repeated from the item. |
| `attempt` | integer | R | 1 for the first dispatch; incremented on retry. |
| `priority` | Rational | R | Priority at dispatch. |
| `expected_duration_ms` | integer | R | Expected duration, after which the agenda-service consults the performer's status (ADD chapter 8, section 8.1.2, step 5). |
| `budget_reserved` | Cost | O | Budget reserved for the work. |
| `explanation` | ExplanationRecord | R | Why this item was chosen now: its priority with inputs, and the items it was ranked above. |

**Preconditions.** The item is `scheduled`, `due_at` has passed, its performer is live (`ServiceStarted` with no later `ServiceStopped`) and below its concurrency limit, and no budget forbids it.

**Effects.** The item becomes `dispatched`. The performer, on applying the event in live mode, does the work; every event the work produces carries this event as `causation_id` (or descends from it) and `correlation_id` `agd-<seq10>` of this event, unless the work belongs to an existing episode (an investigation step keeps its `inv-` correlation). In replay mode the performer does nothing: the events the work produced are already in the log.

**Causation.** The `AgendaItemScheduled`, or the `AgendaItemCompleted` with outcome `failed` that prompts a retry.

Example (committed as seq 20480):

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020471",
  "correlation_id": "inv-0000020455",
  "disclosure": "personal",
  "occurred_at": 1794042798140,
  "payload": {
    "attempt": 1,
    "budget_reserved": {"attention": {"dla.pat-01/person/0000000203": "10/1"}},
    "expected_duration_ms": 30000,
    "explanation": {
      "id": "@self:explanation",
      "inputs": [
        {"from": "dla.pat-01/event/0000020471", "name": "priority", "value": "12/25"},
        {"from": "dla.pat-01/event/0000020466", "name": "next_ranked", "value": "2/5"}
      ],
      "operator": "agenda_dispatch_v1",
      "parameters": {"policy_version": "agenda-policy@2"},
      "result": "dispatch",
      "value_of": "dla.pat-01/event/0000020471#state"
    },
    "item": "dla.pat-01/event/0000020471",
    "item_type": "outreach",
    "owner_service": "interaction-service",
    "priority": "12/25",
    "target": "dla.pat-01/question/0000020449"
  },
  "producer": {"instance": "ag-1", "service": "agenda-service"},
  "producer_event_key": "agenda-service/ag-1.e1/000000009318",
  "provenance": {"explanation": "@self:explanation", "origin": "derived", "source_events": ["dla.pat-01/event/0000020471"]},
  "subjects": ["dla.pat-01/person/0000000203", "dla.pat-01/question/0000020449"],
  "type": "AgendaItemDispatched",
  "type_version": "1.0"
}
```

The correlation id stays `inv-0000020455` because the outreach is a step of an existing investigation; a free-standing item such as the nightly sweep would carry `agd-@self`.

### 3.3.4 `AgendaItemCompleted`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | any service that performs dispatched work |
| Default subscribers | agenda-service |
| Disclosure default | `internal` (`personal` as for the item) |
| Creates / changes | nothing directly; the agenda-service moves its item to `completed`, or back to `scheduled` for a retry |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `item` | ElementRef<event> | R | The item. |
| `dispatch` | ElementRef<event> | R | The `AgendaItemDispatched` this completes; also the `causation_id`. |
| `outcome` | `completed` \| `failed` \| `declined` \| `partial` | R | `declined` means the work needed a person who declined; `partial` means some work was done and the remainder rescheduled by the performer. |
| `cost` | Cost | R | Cost incurred, by dimension; `{}` if none. |
| `result_events` | {ElementRef<event>} | O | Events the work produced, for the reviewer's "what did this item do?". |
| `retry` | boolean | O | For `failed`: whether the performer asks for a retry. Default `false`. |
| `note` | string | O | At most 512 characters. |

**EVT-OBS-11.** A performer MUST publish exactly one `AgendaItemCompleted` per `AgendaItemDispatched` it receives in live mode, after every event the work produced. The agenda-service MUST NOT infer completion or failure from elapsed time: if a completion is overdue it consults the performer's status and, if the performer is unresponsive, reports it to the audit-service (ADD chapter 8, section 8.1.2, step 5).

**Preconditions.** The dispatch has not already been completed.

**Effects.** The agenda-service marks the item completed (or reschedules it with `attempt + 1` on `failed` with `retry`), releases the reservation, charges `cost` to the budgets and frees the performer's concurrency slot.

**Causation.** The `AgendaItemDispatched`.

Example (committed as seq 20530): the interaction-service has delivered the question to Sam.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000020480",
  "correlation_id": "inv-0000020455",
  "disclosure": "personal",
  "occurred_at": 1794052898140,
  "payload": {
    "cost": {},
    "dispatch": "dla.pat-01/event/0000020480",
    "item": "dla.pat-01/event/0000020471",
    "note": "Question delivered by email channel; Sam's attention is charged when Sam answers.",
    "outcome": "completed",
    "result_events": ["dla.pat-01/event/0000020484"]
  },
  "producer": {"instance": "is-1", "service": "interaction-service"},
  "producer_event_key": "interaction-service/is-1.e1/000000008850",
  "provenance": {"origin": "observed", "source_events": ["dla.pat-01/event/0000020480"]},
  "subjects": ["dla.pat-01/person/0000000203", "dla.pat-01/question/0000020449"],
  "type": "AgendaItemCompleted",
  "type_version": "1.0"
}
```

### 3.3.5 `AgendaItemCancelled`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | agenda-service |
| Default subscribers | agenda-service; routed to the service named in `owner_service` |
| Disclosure default | `internal` (`personal` as for the item) |
| Creates / changes | item `scheduled` or `dispatched` → `cancelled` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `item` | ElementRef<event> | R | The item. |
| `owner_service` | string | R | The performer, so that a dispatched item can be stopped. |
| `reason` | `target-retired` \| `goal-satisfied` \| `gap-resolved` \| `superseded` \| `requester-withdrew` \| `erasure` \| `rollback` \| `reviewer` | R | Why. |
| `cause` | ElementRef<event> | R | The event that made the item unnecessary. |

**Preconditions.** The item is not completed or cancelled.

**Effects.** The agenda-service removes the item. A performer that is working on it in live mode stops at its next safe point and still publishes `AgendaItemCompleted` with outcome `partial` and the cost incurred, so that the budgets stay correct.

**Causation.** `cause`.

Example (committed as seq 20545): Ama's sub-goal on recursion is satisfied, so the probe exercise scheduled for Ama is cancelled (ADD chapter 6, Figure 6.2).

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020543",
  "disclosure": "personal",
  "occurred_at": 1794055928140,
  "payload": {
    "cause": "dla.pat-01/event/0000020543",
    "item": "dla.pat-01/event/0000020390",
    "owner_service": "discovery-service",
    "reason": "goal-satisfied"
  },
  "producer": {"instance": "ag-1", "service": "agenda-service"},
  "producer_event_key": "agenda-service/ag-1.e1/000000009341",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020543"]},
  "subjects": ["dla.pat-01/goal/0000017702", "dla.pat-01/person/0000000214"],
  "type": "AgendaItemCancelled",
  "type_version": "1.0"
}
```

### 3.3.6 `BudgetExceeded`

| Attribute | Value |
|-----------|-------|
| Category | `state` |
| Producers | agenda-service |
| Default subscribers | agenda-service, model-broker-service, identity-service |
| Disclosure default | `internal` (`personal` for per-person budgets) |
| Creates / changes | defers the listed items |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `budget` | `background-model-time` \| `escalation-spend` \| `outreach` \| `expert-attention` \| `sweep-cpu` | R | The budget of ADD chapter 8, section 8.1.4. |
| `person` | ElementRef<person> | O | (subject) For per-person budgets. |
| `period_start`, `period_end` | integer | R | The budget period. |
| `limit` | Cost | R | The limit. |
| `used` | Cost | R | Usage when the limit was reached. |
| `deferred` | {ElementRef<event>} | R | The items deferred. |
| `deferred_until` | integer | R | When they become eligible again (normally `period_end`). |

**Preconditions.** Dispatching the next item would exceed the limit.

**Effects.** The deferred items keep state `scheduled` with `due_at` raised to `deferred_until`. The model-broker-service refuses escalations for an exceeded `escalation-spend` until `period_end` (with `EscalationDenied`, failed condition `budget`). The identity-service records the condition in the self model's operating state, so that the DLA can tell a person why it has not done something. Work is never silently dropped (ADD chapter 8, section 8.1.4).

**Causation.** The event whose processing hit the limit (the `AgendaItemScheduled` of the item that could not be dispatched).

Example (committed as seq 20560): Ama's proactive-message budget for the week (two messages) is used, so a suggested exercise waits until Monday.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020552",
  "disclosure": "personal",
  "occurred_at": 1794058958140,
  "payload": {
    "budget": "outreach",
    "deferred": ["dla.pat-01/event/0000020552"],
    "deferred_until": 1794268800000,
    "limit": {"intrusion": 2},
    "period_end": 1794268800000,
    "period_start": 1793664000000,
    "person": "dla.pat-01/person/0000000214",
    "used": {"intrusion": 2}
  },
  "producer": {"instance": "ag-1", "service": "agenda-service"},
  "producer_event_key": "agenda-service/ag-1.e1/000000009355",
  "provenance": {"origin": "derived", "source_events": ["dla.pat-01/event/0000020552"]},
  "subjects": ["dla.pat-01/person/0000000214"],
  "type": "BudgetExceeded",
  "type_version": "1.0"
}
```

Outreach is counted in the `intrusion` dimension, one unit per proactive message, which is how a count of messages is expressed in the five-dimension Cost without a sixth dimension.

## 3.4 Observation events

Observations record what happened in or to the DLA's world: messages, responses, documents read, outcomes, Activities, participation, checks, external signals (ADD chapter 6, section 6.3). They are facts about the DLA's experience, not about the world: `UtteranceReceived` records that Ben said something, not that it is true. Observations of language-model calls (`ModelCallRequested`, `ModelCallCompleted`, `EscalationCompleted`) are in chapter 7 with the other model-broker events; `TrustObserved` is in chapter 5 with trust; `LearnerModelContested` in chapter 6; `PrivacyRequestReceived`, `FreezeRequested` and the federation observations in chapter 7.

**EVT-OBS-12.** `ActivityStarted` and `ResourceIngested` are registered as element-creating observations (EVT-ENV-18). `ActivityEnded`, and `ResourceIngested` when it names an existing Resource, are registered as element-observing: they update the observed fields of an Activity or Resource (its end time and outcome; its retrieval time and content hash), which the model-service applies to the element as owner. No other observation changes any element. Corrections to an Activity or Resource (a wrong participant, a wrong author) are model-service state changes (`EntityRevised`, chapter 4, section 4.5.3), never further observations.

The distinction keeps ownership intact. An observation can say what was observed about an episode or a document because the element is nothing more than the record of the observation. It cannot assert something about the element that was not observed, such as "this Activity's subject was actually Chen, not Ben": that is a judgement, and judgements on elements belong to their owner.

### 3.4.1 `UtteranceReceived`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | interaction-service (the DLA's own conversational interface), perception-gateway (observed channels) |
| Default subscribers | perception-gateway, interaction-service |
| Disclosure default | `personal` (`sensitive` when the producer's classifier or the speaker marks it so) |
| Creates / changes | nothing |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `activity` | ElementRef<activity> | R | The Activity the turn belongs to. |
| `speaker` | ElementRef<person\|dla> | R | (subject) Who spoke. |
| `addressed_to` | {ElementRef<person\|dla\|community>} | R | Who the turn was addressed to. |
| `channel` | string | R | Channel name: `dla-chat`, `dla-voice`, or an observed channel such as `cs1oop-forum`. |
| `text` | string | R | The turn as received, at most 16,384 characters; longer content goes in `text_blob` and `text` holds the first 1,000 characters. |
| `text_blob` | ContentRef | O | Full text when longer than the limit. |
| `lang` | string | R | BCP 47 tag, as detected by the producer. |
| `turn_index` | integer | R | Position of the turn in the Activity, from 1. |
| `in_reply_to` | ElementRef<event> | O | The `ResponseDelivered` or `UtteranceReceived` this replies to. |
| `attachments` | [ContentRef] | O | Attached files, as blobs. |

**EVT-OBS-13.** The perception-gateway MUST NOT publish `UtteranceReceived` for a person in an observed channel unless the policy-service's `may_observe` query permits observing that person in that channel for that purpose, and MUST record the query in `provenance.reads`. A turn by a person who is not a consenting principal in an observed channel MUST NOT be published as `UtteranceReceived`; it is counted only in `ParticipationObserved` aggregates.

**Preconditions.** The Activity exists (created by an earlier `ActivityStarted`).

**Effects.** No projection changes except the interaction-service's conversation state (turn list, last turn). The perception-gateway, on applying it in live mode, requests extraction (`ModelCallRequested`).

**Causation.** None for a turn arriving from outside.

Example (committed as seq 20702): Ama asks about interfaces in their own tutorial session.

```json
{
  "actor": "dla.pat-01/person/0000000214",
  "category": "observation",
  "correlation_id": "act-0000020700",
  "disclosure": "personal",
  "occurred_at": 1794087642140,
  "payload": {
    "activity": "dla.pat-01/activity/0000020700",
    "addressed_to": ["dla.pat-01/dla/0000000001"],
    "channel": "dla-chat",
    "lang": "en",
    "speaker": "dla.pat-01/person/0000000214",
    "text": "Is an interface just an abstract class with no fields? My notes say they're the same thing.",
    "turn_index": 1
  },
  "producer": {"instance": "is-1", "service": "interaction-service"},
  "producer_event_key": "interaction-service/is-1.e1/000000008902",
  "provenance": {"origin": "observed", "sources": ["dla.pat-01/person/0000000214"]},
  "subjects": ["dla.pat-01/activity/0000020700", "dla.pat-01/person/0000000214"],
  "type": "UtteranceReceived",
  "type_version": "1.0"
}
```

### 3.4.2 `ResponseDelivered`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | interaction-service |
| Default subscribers | agenda-service, interaction-service, model-service, reflection-service |
| Disclosure default | `personal` |
| Creates / changes | nothing |

The record of what the DLA said, to whom, and which plan it realised (ADD chapter 10, section 10.5). The plan is what makes every sentence traceable to the Claims and explanations it realised, and it is what the model-service follows when it discounts echoes of the DLA's own suggestions (ADD chapter 7, section 7.6.1).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `activity` | ElementRef<activity> | R | The Activity. |
| `recipients` | {ElementRef<person\|community\|dla>} | R | (subject) Who received it. |
| `channel` | string | R | Delivery channel. |
| `text` | string | R | The text delivered. |
| `in_reply_to` | ElementRef<event> | O | The turn answered; absent for proactive messages. |
| `proactive` | boolean | O | `true` for outreach not prompted by a turn; counts against outreach budgets. Default `false`. |
| `plan` | ResponsePlan | R | The response plan realised. |
| `rendering` | `phrased` \| `template` | R | Whether the text was phrased by a language model or rendered from templates (degraded mode, ADD chapter 10, section 10.10). |
| `phrasing_call` | ElementRef<event> | O | The `ModelCallCompleted` of the phrasing call, when `phrased`. |
| `effect_key` | string | R | The idempotency key under which delivery was journalled (chapter 8, section 8.8). |

**ResponsePlan:** `moves` ([Move], R); `constraints` (object, O: `reading_level`, `max_words`, `preferences` claim refs).

**Move:** `move` (`answer` \| `explain` \| `ask` \| `suggest-peer` \| `offer-exercise` \| `decline` \| `qualify` \| `refer`, R); `claims` ({ElementRef<claim>}, O); `explanations` ({ElementRef<explanation>}, O); `resources` ({ElementRef<resource>}, O); `confidence` (`strong` \| `some` \| `mixed` \| `none` \| `not-applicable`, R), the words used for the confidence of the move's content (ADD chapter 9, section 9.3.2); `attribution` ({ElementRef}, O), the claimants the text must name.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/payload/ResponseDelivered-1.0#/$defs/ResponsePlan",
  "type": "object",
  "required": ["moves"],
  "additionalProperties": false,
  "properties": {
    "moves": {
      "type": "array", "minItems": 1, "maxItems": 16,
      "items": {
        "type": "object", "required": ["confidence", "move"], "additionalProperties": false,
        "properties": {
          "move": {"enum": ["answer", "explain", "ask", "suggest-peer", "offer-exercise", "decline", "qualify", "refer"]},
          "claims": {"type": "array", "items": {"$ref": "ElementRef"}, "uniqueItems": true, "minItems": 1},
          "explanations": {"type": "array", "items": {"$ref": "ElementRef"}, "uniqueItems": true, "minItems": 1},
          "resources": {"type": "array", "items": {"$ref": "ElementRef"}, "uniqueItems": true, "minItems": 1},
          "confidence": {"enum": ["strong", "some", "mixed", "none", "not-applicable"]},
          "attribution": {"type": "array", "items": {"$ref": "ElementRef"}, "uniqueItems": true, "minItems": 1}
        }
      }
    },
    "constraints": {
      "type": "object", "additionalProperties": false,
      "properties": {
        "reading_level": {"enum": ["introductory", "intermediate", "advanced"]},
        "max_words": {"type": "integer", "minimum": 1},
        "preferences": {"type": "array", "items": {"$ref": "ElementRef"}, "uniqueItems": true, "minItems": 1}
      }
    }
  }
}
```

**Preconditions.** The phrasing output (if any) passed the broker's validation; delivery has been journalled under `effect_key`.

**Effects.** The interaction-service's conversation state records the turn. The model-service indexes the plan's Claims against the recipients, for echo detection. The reflection-service checks pending self-predictions whose observable is this delivery. The agenda-service charges proactive messages to outreach budgets.

**Causation.** The `ModelCallCompleted` of the phrasing call, or, for template rendering, the `UtteranceReceived` answered.

Example (committed as seq 20526): the reply to Ben's question of chapter 1, section 1.12.1.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000020525",
  "correlation_id": "act-0000020510",
  "disclosure": "personal",
  "occurred_at": 1794049271480,
  "payload": {
    "activity": "dla.pat-01/activity/0000020510",
    "channel": "dla-chat",
    "effect_key": "dla.pat-01/event/0000020525#0",
    "in_reply_to": "dla.pat-01/event/0000020512",
    "phrasing_call": "dla.pat-01/event/0000020525",
    "plan": {
      "constraints": {"max_words": 120, "reading_level": "introductory"},
      "moves": [
        {"attribution": ["dla.pat-01/resource/0000000522"], "claims": ["dla.pat-01/claim/0000000951"], "confidence": "strong", "move": "explain"},
        {"claims": ["dla.pat-01/claim/0000014630"], "confidence": "not-applicable", "move": "qualify"},
        {"confidence": "not-applicable", "move": "offer-exercise", "resources": ["dla.pat-01/resource/0000011870"]}
      ]
    },
    "recipients": ["dla.pat-01/person/0000000219"],
    "rendering": "phrased",
    "text": "Yes: a and b now refer to the same object. In Java an object variable holds a reference to an object, not the object itself (Java Language Specification, 4.3.1), so b = a copies the reference. Thinking of it as a copy of the object is a common first picture. Want to try exercise 2 on the sheet, which traces exactly this?"
  },
  "producer": {"instance": "is-1", "service": "interaction-service"},
  "producer_event_key": "interaction-service/is-1.e1/000000008846",
  "provenance": {"model_calls": ["dla.pat-01/event/0000020525"], "origin": "observed", "source_events": ["dla.pat-01/event/0000020512", "dla.pat-01/event/0000020525"]},
  "subjects": ["dla.pat-01/activity/0000020510", "dla.pat-01/person/0000000219"],
  "type": "ResponseDelivered",
  "type_version": "1.0"
}
```

### 3.4.3 `ResourceIngested`

| Attribute | Value |
|-----------|-------|
| Category | `observation`, element-creating |
| Producers | perception-gateway |
| Default subscribers | perception-gateway, model-service |
| Disclosure default | `public` (raised per EVT-OBS-14) |
| Creates / changes | creates a Resource (`@self`), or updates the retrieval fields of an existing one |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `resource` | ElementRef<resource> | R | `@self` for a new Resource; the existing Resource for a re-retrieval. |
| `resource_type` | `document` \| `web-page` \| `book` \| `paper` \| `video` \| `dataset` \| `code` \| `specification` \| `assessment` \| `conversation-transcript` \| `other` | R | Ontology chapter 2, section 2.1.5. |
| `title` | string | R | Title as found, at most 512 characters. |
| `locator` | string | R | File path, URL or DOI. |
| `content_hash` | string | R | SHA-256 of the retrieved bytes. |
| `content` | ContentRef | R | The retrieved bytes, as a blob (`ref_kind` `blob`). |
| `ingest_channel` | `folder` \| `fetch` \| `upload` \| `channel` | R | How it arrived. |
| `uploaded_by` | ElementRef<person> | O | (subject) For uploads. |
| `authors` | {ElementRef<person\|organisation>} | O | Known authors, already resolved. |
| `author_mentions` | [string] | O | Author names not yet resolved; the perception-gateway publishes `PersonProposed` or relies on an existing Organisation for each. |
| `published_at` | integer | O | Publication date as stated by the source. |
| `editorial_control` | `peer-reviewed` \| `edited` \| `none` \| `unknown` | O | The review the Resource passed before publication, as its metadata states (Ontology chapter 2, section 2.1.5). Absent means `unknown`. It decides how the Resource's integrity weighs its evidence (Ontology chapter 4, section 4.5.1). |
| `licence` | Licence | R | `{"quotation": "permitted" \| "restricted" \| "unknown", "note": string (O)}`: governs whether excerpt text may be stored (EVT-TYP-13). |
| `previous_hash` | string | O | For a re-retrieval, the content hash of the previous retrieval. |

**EVT-OBS-14.** A producer MUST raise the envelope's `disclosure` to at least `personal` when `resource_type` is `conversation-transcript` or `assessment`, or when the Resource was uploaded by or is authored by a person who is a principal; and to at least `community` when it arrived through an observed community channel.

**Preconditions.** The blob has been written and its hash verified (EVT-ENV-28). For a re-retrieval, `resource` exists and `content_hash` differs from `previous_hash`, or the retrieval is the scheduled re-check of a web page (an equal hash is then still recorded, as evidence the page is unchanged).

**Effects.** The model-service creates or updates the Resource: `resource_type`, `locator`, `content_hash`, `retrieved_at` (the event's `occurred_at`), `authors`, `published_at`. The perception-gateway records the locator as ingested, so the same file is not read twice, and requests summarisation and extraction.

**Causation.** None for a file in the ingestion folder; the `AgendaItemDispatched` for a scheduled fetch; the `UtteranceReceived` for an attachment.

Example (committed as seq 20322): the module handbook placed in the ingestion folder by Sam.

```json
{
  "actor": "dla.pat-01/person/0000000203",
  "category": "observation",
  "disclosure": "community",
  "occurred_at": 1794010882140,
  "payload": {
    "author_mentions": ["School of Computer Science"],
    "content": {"blob": "blob:sha256:36e9419806a21601536a061370d9f7e5398e3c8669c490292bdd66a4a38500ad", "media_type": "application/pdf", "ref_kind": "blob"},
    "content_hash": "36e9419806a21601536a061370d9f7e5398e3c8669c490292bdd66a4a38500ad",
    "ingest_channel": "folder",
    "licence": {"note": "Institutional document; quotation for module support permitted.", "quotation": "permitted"},
    "locator": "resources/ingest/cs1oop-handbook-2026-27.pdf",
    "resource": "@self",
    "resource_type": "specification",
    "title": "CS1OOP Object-Oriented Programming: Module Handbook 2026/27"
  },
  "producer": {"instance": "pg-1", "service": "perception-gateway"},
  "producer_event_key": "perception-gateway/pg-1.e1/000000011870",
  "provenance": {"origin": "observed", "sources": ["dla.pat-01/person/0000000203"]},
  "subjects": ["@self", "dla.pat-01/person/0000000203"],
  "type": "ResourceIngested",
  "type_version": "1.0"
}
```

The Resource is `dla.pat-01/resource/0000020322`. Sam is the actor and in `subjects` because Sam placed the file; Sam is not its author.

### 3.4.4 `InteractionOutcomeObserved`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | interaction-service, perception-gateway |
| Default subscribers | agenda-service, discovery-service, reflection-service, identity-service |
| Disclosure default | `personal` |
| Creates / changes | nothing |

What came of an interaction: an exercise answered, a request declined, a commitment kept, a re-share with or without credit. Outcomes are the raw material of trust evidence (ADD chapter 7, section 7.4.2), of self-prediction checks and of investigation steps that wait for a person.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `about` | ElementRef<event> | R | The request, response, offer or post the outcome concerns. |
| `person` | ElementRef<person\|dla\|community> | R | (subject) Whose act the outcome is. |
| `activity` | ElementRef<activity> | N | The Activity, if any. |
| `outcome_kind` | `answered` \| `declined` \| `no-response` \| `accepted` \| `completed` \| `failed` \| `commitment-honoured` \| `commitment-broken` \| `credited-reshare` \| `uncredited-reshare` \| `feedback` | R | What happened. `no-response` is recorded only when the request's own deadline passes, never inferred from silence before it. |
| `result` | object | O | Kind-specific detail: for an exercise, `{"exercise": string, "correct": boolean, "answer_turn": event ref}`; for feedback, `{"rating": "helpful" \| "unhelpful"}`. |
| `content` | ContentRef | O | The response itself, as a turn or measurement. |

**Preconditions.** `about` exists. For `no-response`, the deadline of the request has passed.

**Effects.** No owned projection changes directly. The reflection-service checks self-predictions observing this outcome; the discovery-service completes investigation steps waiting on it; the identity-service, the reflection-service or the community-service apply their trust-evidence rules and publish `TrustObserved` where a rule matches (chapter 5, section 5.2.2); the agenda-service charges attention used.

**Causation.** The `UtteranceReceived` in which the answer arrived, or the deadline's `AgendaItemDispatched` for `no-response`.

Example (committed as seq 20533): Ben answers exercise 2 correctly.

```json
{
  "actor": "dla.pat-01/person/0000000219",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000020531",
  "correlation_id": "act-0000020510",
  "disclosure": "personal",
  "occurred_at": 1794049402200,
  "payload": {
    "about": "dla.pat-01/event/0000020526",
    "activity": "dla.pat-01/activity/0000020510",
    "outcome_kind": "answered",
    "person": "dla.pat-01/person/0000000219",
    "result": {"answer_turn": "dla.pat-01/event/0000020531", "correct": true, "exercise": "aliasing-2"}
  },
  "producer": {"instance": "is-1", "service": "interaction-service"},
  "producer_event_key": "interaction-service/is-1.e1/000000008849",
  "provenance": {"origin": "observed", "source_events": ["dla.pat-01/event/0000020531"], "sources": ["dla.pat-01/person/0000000219"]},
  "subjects": ["dla.pat-01/activity/0000020510", "dla.pat-01/person/0000000219"],
  "type": "InteractionOutcomeObserved",
  "type_version": "1.0"
}
```

### 3.4.5 `ActivityStarted`

| Attribute | Value |
|-----------|-------|
| Category | `observation`, element-creating |
| Producers | interaction-service, perception-gateway, discovery-service, reflection-service, federation-gateway |
| Default subscribers | model-service, reflection-service, identity-service, community-service |
| Disclosure default | `community` (`personal` whenever `subject` contains a person) |
| Creates / changes | creates an Activity (`@self`) in state `running`; opens an `act-` episode |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `activity` | ElementRef<activity> | R | Always `@self`. |
| `activity_type` | Activity `activity_type` enumeration | R | Chapter 2, section 2.14. |
| `subject` | {ElementRef<person\|dla\|community>} | R | (subject) Who is acting. |
| `object` | {ElementRef} | O | What the Activity is directed at. |
| `tools` | {ElementRef<resource\|method>} | O | Resources and Methods used. |
| `community` | ElementRef<community> | N | Community context. |
| `rules` | {ElementRef<claim>} | O | Norm Claims in force, including the consent condition under which it is recorded. |
| `division_of_labour` | [DivisionEntry] | O | `{"entity": ElementRef, "role": string}` pairs; `role` is a Role display name or a plain label. |
| `started_at` | integer | R | Start time. |
| `parent` | ElementRef<activity> | O | Enclosing Activity (an investigation step inside a reflection cycle). |

**Preconditions.** Every person in `subject` is a principal who has consented to recording of this activity type, or the Activity is an aggregate observation session (in which case `subject` lists only the DLA and the community).

**Effects.** The model-service creates the Activity. The community-service adds it to the current window's interaction graph. The identity-service links it to the learner models of its subjects.

**Causation.** None when a person opens a conversation; the `AgendaItemDispatched` for agenda work; the `InvestigationStarted` for an investigation step.

Example (committed as seq 20510): Ben opens the tutorial in which the exchanges of chapter 1 take place.

```json
{
  "actor": "dla.pat-01/person/0000000219",
  "category": "observation",
  "correlation_id": "act-@self",
  "disclosure": "personal",
  "occurred_at": 1794049200000,
  "payload": {
    "activity": "@self",
    "activity_type": "tutorial",
    "community": null,
    "division_of_labour": [
      {"entity": "dla.pat-01/dla/0000000001", "role": "tutor"},
      {"entity": "dla.pat-01/person/0000000219", "role": "learner"}
    ],
    "object": ["dla.pat-01/concept/0000000903"],
    "rules": ["dla.pat-01/claim/0000000250"],
    "started_at": 1794049200000,
    "subject": ["dla.pat-01/dla/0000000001", "dla.pat-01/person/0000000219"],
    "tools": ["dla.pat-01/resource/0000011870"]
  },
  "producer": {"instance": "is-1", "service": "interaction-service"},
  "producer_event_key": "interaction-service/is-1.e1/000000008839",
  "provenance": {"origin": "observed", "sources": ["dla.pat-01/person/0000000219"]},
  "subjects": ["@self", "dla.pat-01/dla/0000000001", "dla.pat-01/person/0000000219"],
  "type": "ActivityStarted",
  "type_version": "1.0"
}
```

### 3.4.6 `ActivityEnded`

| Attribute | Value |
|-----------|-------|
| Category | `observation`, element-observing |
| Producers | interaction-service, perception-gateway, discovery-service, reflection-service, federation-gateway |
| Default subscribers | model-service, reflection-service, identity-service, community-service |
| Disclosure default | `community` (`personal` as for `ActivityStarted`) |
| Creates / changes | Activity `running` → `ended` |

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `activity` | ElementRef<activity> | R | The Activity. |
| `ended_at` | integer | R | End time. |
| `end_reason` | `completed` \| `idle-timeout` \| `closed-by-person` \| `abandoned` | R | Why it ended. |
| `outcome` | Outcome | O | `{"summary": string (≤ 1,024), "evidence": {ElementRef<evidence>} (O)}`: what came of it. |

**EVT-OBS-15.** An Activity SHOULD be ended by the service that started it. An Activity left running beyond its type's idle timeout (policy; default 30 minutes for conversations) MUST be ended by its starting service with `end_reason` `idle-timeout`, so that ephemeral Claims tied to it expire on schedule.

**Preconditions.** The Activity is `running`.

**Effects.** The model-service sets `ended_at`, `outcome` and state `ended`. The reflection-service checks self-predictions whose check time is the end of the Activity. Ephemeral Claims bound to the Activity get their expiry fixed at the later of 24 hours after creation and `ended_at` (Ontology chapter 7, section 7.9.3).

**Causation.** The last event of the Activity, or none for a timeout detected by the starting service.

Example (committed as seq 20541):

```json
{
  "actor": "dla.pat-01/person/0000000219",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000020539",
  "correlation_id": "act-0000020510",
  "disclosure": "personal",
  "occurred_at": 1794050100000,
  "payload": {
    "activity": "dla.pat-01/activity/0000020510",
    "end_reason": "closed-by-person",
    "ended_at": 1794050100000,
    "outcome": {"evidence": ["dla.pat-01/evidence/0000020534"], "summary": "Ben traced aliasing correctly in exercise 2 after the explanation; still to confirm with exercise 3."}
  },
  "producer": {"instance": "is-1", "service": "interaction-service"},
  "producer_event_key": "interaction-service/is-1.e1/000000008853",
  "provenance": {"origin": "observed", "sources": ["dla.pat-01/person/0000000219"]},
  "subjects": ["dla.pat-01/activity/0000020510", "dla.pat-01/person/0000000219"],
  "type": "ActivityEnded",
  "type_version": "1.0"
}
```

### 3.4.7 `ParticipationObserved`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | perception-gateway, interaction-service, federation-gateway (hub statistics) |
| Default subscribers | community-service |
| Disclosure default | `personal` (`community` for aggregate observations) |
| Creates / changes | nothing |

One act of participation in an observed channel or community, the input to community detection and participation inference (ADD chapter 9, section 9.5). For people who are not consenting principals, the observation is pseudonymous: it carries a channel-scoped pseudonym and never a Person reference (ADD chapter 9, section 9.5.4).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `channel` | string | R | The observed channel. |
| `community` | ElementRef<community> | O | The Community, if the channel is already matched to one. |
| `participant` | ElementRef<person\|dla> | N | (subject) The participant if a consenting principal; otherwise `null`. |
| `pseudonym` | string | O | Channel-scoped pseudonym (`fp-` plus 6 to 16 hex digits) when `participant` is `null`. |
| `act` | `post` \| `question` \| `answer` \| `reply` \| `reshare` \| `label` \| `read` \| `reaction` | R | The act. |
| `in_reply_to` | Party | O | `{"participant": ElementRef}` or `{"pseudonym": string}`: whose contribution it answers. |
| `credited` | Party | O | For a re-share, whom it credits. |
| `labels` | [string] | O | Labels applied (each a Label). |
| `about` | {ElementRef<concept\|resource>} | O | What the contribution concerned, as resolved by perception. |
| `activity` | ElementRef<activity> | O | The observation-session Activity. |

**EVT-OBS-16.** Exactly one of `participant` (non-null) and `pseudonym` MUST be present. A pseudonym MUST be derived so that it cannot be linked across channels or back to a person by anyone without the perception-gateway's channel key, and MUST NOT be reused after the channel's observation terms change.

**Preconditions.** Observation of the channel is configured and permitted by policy.

**Effects.** The community-service adds the act to the current window's signals: interaction density, role differentiation, vocabulary (labels counted with trust gating), recognition (`credited`).

**Causation.** None (the post arrived from outside).

Example (committed as seq 20655): Chen answers a question posted in the module forum by someone who is not a consenting principal.

```json
{
  "actor": "dla.pat-01/person/0000000221",
  "category": "observation",
  "correlation_id": "act-0000020611",
  "disclosure": "personal",
  "occurred_at": 1794078148140,
  "payload": {
    "about": ["dla.pat-01/concept/0000000917"],
    "act": "answer",
    "activity": "dla.pat-01/activity/0000020611",
    "channel": "cs1oop-forum",
    "in_reply_to": {"pseudonym": "fp-3a91c0e7"},
    "labels": ["interfaces", "week-7"],
    "participant": "dla.pat-01/person/0000000221"
  },
  "producer": {"instance": "pg-1", "service": "perception-gateway"},
  "producer_event_key": "perception-gateway/pg-1.e1/000000012340",
  "provenance": {"origin": "observed", "reads": [{"as_of": 20654, "query": "may_observe", "service": "policy-service", "subject": "dla.pat-01/person/0000000221"}], "sources": ["dla.pat-01/person/0000000221"]},
  "subjects": ["dla.pat-01/concept/0000000917", "dla.pat-01/person/0000000221"],
  "type": "ParticipationObserved",
  "type_version": "1.0"
}
```

### 3.4.8 `ContractChecked`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | any service |
| Default subscribers | model-broker-service, reflection-service |
| Disclosure default | `internal` (`personal` when `about` identifies a person) |
| Creates / changes | nothing |

A record that a declared condition was evaluated against what happened, with its result as data. Self-prediction checks, prompt-contract validation outcomes and plan-step postconditions use it. It is not a PatLang contract failure: a failing `require` or `ensure` halts the program (exit 3) and guards only invariants of the checking code; the comparison results that the DLA learns from are recorded here instead (ADD chapter 8, section 8.4.4).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `contract_kind` | `self-prediction` \| `prompt-contract` \| `plan-step` \| `retention-invariant` | R | What kind of declared condition. |
| `contract` | string | R | Its name: a prediction's event id, `extract-claims@3`, a method name. |
| `about` | {ElementRef} | R | (subject where a person) The elements or events checked. |
| `condition` | string | R | The condition, as declared, at most 1,024 characters. |
| `expected` | any | R | The expected value or outcome. |
| `observed` | any | R | What was observed. |
| `result` | `pass` \| `fail` \| `uncheckable` | R | The comparison result. |
| `detail` | string | O | At most 1,024 characters. |

**Preconditions.** The observation needed by the condition exists in the log (or, for `uncheckable`, the check time has passed without it).

**Effects.** The reflection-service publishes `SelfPredictionChecked` for self-prediction checks. The model broker updates contract reliability statistics for prompt-contract checks.

**Causation.** The observation that made the check possible.

Example (committed as seq 20536): the check of the self-prediction made before the explanation to Ben.

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "observation",
  "causation_id": "dla.pat-01/event/0000020533",
  "correlation_id": "act-0000020510",
  "disclosure": "personal",
  "occurred_at": 1794049402950,
  "payload": {
    "about": ["dla.pat-01/event/0000020524", "dla.pat-01/event/0000020533", "dla.pat-01/person/0000000219"],
    "condition": "Ben's answer to exercise aliasing-2 is marked correct before the Activity ends.",
    "contract": "dla.pat-01/event/0000020524",
    "contract_kind": "self-prediction",
    "expected": {"correct": true},
    "observed": {"correct": true},
    "result": "pass"
  },
  "producer": {"instance": "rs-1", "service": "reflection-service"},
  "producer_event_key": "reflection-service/rs-1.e1/000000005506",
  "provenance": {"origin": "observed", "source_events": ["dla.pat-01/event/0000020524", "dla.pat-01/event/0000020533"]},
  "subjects": ["dla.pat-01/event/0000020524", "dla.pat-01/person/0000000219"],
  "type": "ContractChecked",
  "type_version": "1.0"
}
```

### 3.4.9 `ExternalSignalReceived`

| Attribute | Value |
|-----------|-------|
| Category | `observation` |
| Producers | perception-gateway, interaction-service |
| Default subscribers | perception-gateway |
| Disclosure default | `community` (raised per content) |
| Creates / changes | nothing |

Structured signals from systems outside the DLA that are neither conversation turns nor documents: an institutional timetable feed, an enrolment list, a calendar entry, a repository webhook. Like any observation, the signal records that the system said something; the perception-gateway turns its content into proposals (a revised assessment date becomes a `ClaimProposed` whose claimant is the issuing Organisation).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `source_system` | string | R | Configured name of the external system. |
| `issuer` | ElementRef<organisation\|person\|dla> | N | The entity responsible for the system's content, when known. |
| `signal_kind` | `timetable-change` \| `assessment-date` \| `enrolment-list` \| `calendar` \| `feed-item` \| `webhook` | R | The kind of signal. |
| `body` | object | O | The signal's structured content, when at most 8 KB. |
| `body_blob` | ContentRef | O | The content as a blob, when larger. |
| `about` | {ElementRef} | O | Elements the signal concerns, as resolved. |
| `external_time` | integer | O | The time the external system reports for the signal, which is payload, never `occurred_at` (chapter 1, section 1.11). |

**Preconditions.** Exactly one of `body` and `body_blob` is present. The source system is configured.

**Effects.** None on owned projections. The perception-gateway converts the content into proposals.

**Causation.** None.

Example (committed as seq 20660): the university timetable feed moves the CS1OOP exam a week earlier, which is the change that ADD chapter 8, section 8.5 follows into the agenda.

```json
{
  "actor": "dla.pat-01/organisation/0000000141",
  "category": "observation",
  "disclosure": "community",
  "occurred_at": 1794079158140,
  "payload": {
    "about": ["dla.pat-01/resource/0000020322"],
    "body": {"assessment": "CS1OOP written examination", "new_date": "2027-01-13", "old_date": "2027-01-20", "room": "Lecture Theatre 2"},
    "external_time": 1794078000000,
    "issuer": "dla.pat-01/organisation/0000000141",
    "signal_kind": "timetable-change",
    "source_system": "uni-timetable-feed"
  },
  "producer": {"instance": "pg-1", "service": "perception-gateway"},
  "producer_event_key": "perception-gateway/pg-1.e1/000000012361",
  "provenance": {"origin": "observed", "sources": ["dla.pat-01/organisation/0000000141"]},
  "subjects": ["dla.pat-01/organisation/0000000141", "dla.pat-01/resource/0000020322"],
  "type": "ExternalSignalReceived",
  "type_version": "1.0"
}
```

`organisation/0000000141` is the university's registry office, recorded by `OrganisationRecorded` at bootstrap; it is the actor because the signal reports its act, not the DLA's.
