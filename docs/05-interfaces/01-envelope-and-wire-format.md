# Chapter 1: Envelope and Wire Format

Every event in a DLA, whether it records an utterance, proposes a Claim or revises a Trust relation, travels and is stored in the same outer structure: the envelope. This chapter fixes that structure field by field, the exact byte encoding (canonical JSON), how producers refer to elements that do not yet have identifiers, how the hash chain over the log is computed, what an Ed25519 signature covers, the size limits, and the rules for timestamps. It closes with complete envelopes for an observation, a proposal, a state change and a signed reviewer command, with the real hash and signature values computed from them.

The design reasons behind the envelope (why there is one log, one sequencer and three categories of event) are in ADD chapter 6 and ADR-004, ADR-005. This chapter states the contract. Clauses are numbered `EVT-ENV-nn`.

## 1.1 Conformance

Three parties handle envelopes, and each has distinct obligations.

- A **producer** is any service that publishes an event to its outbox topic `dla.<service>.outbox`. It fills in every envelope field except the four the sequencer sets.
- The **sequencer** is the part of the event-service that consumes outboxes, validates, assigns sequence numbers and appends to the log (ADD chapter 6, section 6.4). It is the only writer of the log.
- A **consumer** is any service that receives sequenced events in its inbox `dla.<service>.inbox`, or reads them from the log during replay.

**EVT-ENV-01.** A producer MUST publish only envelopes that conform to this chapter and to the payload schema of the event type and version it names (chapters 3 to 7).

**EVT-ENV-02.** The sequencer MUST reject, without assigning a sequence number, any envelope that fails a check in this chapter. A rejected envelope never enters the log; it is moved to the producer's rejection topic (chapter 8, section 8.7).

**EVT-ENV-03.** A consumer MUST accept every event delivered to it from the log, including events whose type version is newer than it understands in minor version only, and MUST ignore payload fields it does not recognise. It MUST NOT reject a committed event: invalid events never reach the log (ADD chapter 6, section 6.8.1, apply functions are total).

The asymmetry is deliberate. Validation happens once, at the sequencer, before an event becomes history. After that, an event is a fact about what the DLA did, and a consumer that refuses one would make its projection diverge from the log, which breaks the replay invariant (Ontology chapter 1, section 1.11, invariant 8).

## 1.2 Canonical JSON

Every envelope is encoded as **canonical JSON**: a single, fully determined serialisation of a JSON value. The same logical event always produces the same bytes on every machine. This matters because the hash chain (section 1.8) and signatures (section 1.9) are computed over bytes, and because replaying a log on a second machine must produce byte-identical re-encodings when tests compare them.

**EVT-ENV-04.** Envelopes MUST be encoded in canonical JSON, defined by the following rules.

1. **Encoding.** UTF-8, without a byte order mark.
2. **Whitespace.** No insignificant whitespace anywhere: no spaces after `:` or `,`, no indentation, no trailing newline inside the value. (Records in a log segment are separated by a single line feed, section 1.3, but the line feed is not part of the JSON value.)
3. **Object keys.** Sorted in ascending order of Unicode code point. Because every schema-defined key in this volume is lower-case ASCII with underscores, this is plain byte order for all of them. Map-valued fields whose keys are data (for example the `attention` map of a Cost, whose keys are person identifiers) follow the same rule.
4. **Duplicate keys.** Forbidden. An object containing the same key twice is invalid, not "last one wins".
5. **Numbers.** Only integers, written in decimal with no leading zeros, no plus sign, no fraction, no exponent, and no negative zero. Every integer MUST lie in the range −(2⁵³ − 1) to 2⁵³ − 1, so that every common JSON implementation reads it exactly. There are no floating-point numbers anywhere in the wire format.
6. **Rationals.** A value that is not an integer (an opinion component, an evidence weight, a priority, a salience) is a string `"n/d"` in lowest terms with `d ≥ 1`, defined in chapter 2, section 2.2.
7. **Strings.** Characters are written literally, except: quotation mark as `\"`, reverse solidus as `\\`, the five control characters U+0008, U+000C, U+000A, U+000D, U+0009 as `\b`, `\f`, `\n`, `\r`, `\t`, and every other character from U+0000 to U+001F as `\u00xx` with lower-case hexadecimal digits. Solidus `/` is not escaped. Non-ASCII characters are never escaped.
8. **Literals.** `true`, `false` and `null` in lower case.
9. **Absent optional fields.** A field marked optional in a schema whose value equals its declared default (absent, `null`, or empty list, as the schema states) MUST be omitted. A field marked nullable-required MUST be present, with `null` when it has no value. This "one value, one encoding" rule is what makes the serialisation unique: without it, `{"x":[]}` and `{}` would encode the same meaning differently and hash differently.
10. **Array order.** Array order is significant and preserved, except where a schema declares an array to be a set; set-valued arrays (for example `subjects`) MUST be sorted in ascending code-point order with no duplicates.

These rules match the output of a standard library serialiser configured for sorted keys, compact separators and literal non-ASCII characters (for example Python's `json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)` applied to a value containing no floats), which is how the examples in section 1.12 were computed and how a conformance test can generate expected bytes independently of the PatLang implementation (Volume 6). They differ from RFC 8785 (JSON Canonicalization Scheme) in two respects: RFC 8785 sorts keys by UTF-16 code units, which coincides with code-point order for every key this volume defines but not for all possible data keys, and RFC 8785 permits floating-point numbers with a defined formatting, which this format forbids outright.

**Why rationals are strings.** Opinions are exact rationals (ADR-018; Ontology chapter 1, section 1.4.4). JSON has no rational type, and a JSON number with a fraction is read as a binary float by almost every parser, which would silently turn `1/3` into an approximation and make two machines disagree. Encoding a rational as two integers in a string keeps it exact, keeps it readable (`"2/7"` is what a reviewer expects to see for `u` after one positive outcome), and keeps one encoding per value because lowest terms are required.

**EVT-ENV-05.** Producers SHOULD normalise human-language strings (utterance text, proposition text, rationale notes) to Unicode Normalisation Form C before publishing. The sequencer MUST NOT alter any string: it validates and stores what it received, because altering content after the producer computed a signature over it would invalidate the signature.

The consequence of EVT-ENV-05 is that two producers may publish the same sentence in different normal forms. Content hashes (conventions, section 2.2) are computed over the kind's normalised form, which applies NFC itself (Ontology chapter 3, section 3.2.4), so de-duplication does not depend on producers normalising correctly.

## 1.3 Record framing

In a log segment (ADD chapter 6, section 6.1.1), each event is one **record**: the canonical JSON of the complete envelope, followed by a single line feed (U+000A). Because canonical JSON escapes every control character inside strings, a record never contains an unescaped line feed, so splitting a segment on line feeds recovers the records exactly.

**EVT-ENV-06.** A segment file MUST consist only of complete records, each terminated by one line feed, except that the final record of the current (open) segment MAY be incomplete after a crash; the restart procedure of ADD chapter 6, section 6.4 truncates or completes it.

On the message fabric, a queue message carries exactly one envelope as its body, in the same canonical encoding, without the trailing line feed. Outbox messages lack the sequencer-set fields; inbox messages carry the full record.

## 1.4 The envelope, field by field

Table 1.1 lists every envelope field. "Set by" says who fills it in: **P** for the producer, **S** for the sequencer. "Req" is **R** (required, always present), **O** (optional, omitted when absent, rule 9 above).

**Table 1.1: Envelope fields.**

| Field | Type | Req | Set by | Constraints |
|-------|------|-----|--------|-------------|
| `event_id` | string | R | S | `<dla-id>/event/<seq10>`; the ten-digit zero-padded form of `seq`. |
| `seq` | integer | R | S | ≥ 1; exactly one more than the previous record's `seq`. |
| `type` | string | R | P | A registered event type name (PascalCase, past tense). |
| `type_version` | string | R | P | `"<major>.<minor>"`, each a non-negative integer without leading zeros; a version registered for `type`. |
| `category` | string | R | P | `observation`, `proposal` or `state`; MUST equal the category registered for `type`. |
| `occurred_at` | integer | R | P | Milliseconds since the Unix epoch, UTC; section 1.11. |
| `recorded_at` | integer | R | S | Milliseconds since the Unix epoch, UTC; non-decreasing along the log. |
| `producer` | object | R | P | `{"service": <service name>, "instance": <instance id>}`; section 1.4.2. |
| `producer_event_key` | string | R | P | `<service>/<instance>.<epoch>/<counter12>`; unique for all time; section 1.6. |
| `actor` | string | R | P | Element reference to an entity (person, dla, organisation, community); section 1.4.3. |
| `causation_id` | string | O | P | Event id of the event that directly caused this one. |
| `correlation_id` | string | O | P | Episode identifier; section 1.4.4. |
| `subjects` | array of string | R | P | Set of element references (sorted, unique), 1 to 64 entries; may contain `@self` placeholders. |
| `payload` | object | R | P | Conforms to the schema of `type` at `type_version`. |
| `provenance` | object | R | P | Envelope Provenance (chapter 2, section 2.4). |
| `disclosure` | string | R | P | DisclosureClass (chapter 2, section 2.7); at least the type's default class. |
| `prev_hash` | string | R | S | 64 lower-case hex digits; section 1.8. |
| `signature` | object | O | P | Signature object; section 1.9. Required for the event types listed in section 1.9.1. |

**EVT-ENV-07.** A producer MUST NOT include `event_id`, `seq`, `recorded_at` or `prev_hash` in an outbox message. The sequencer MUST reject an outbox message that contains any of them, with reason `sequencer_field_present`.

The rule is strict rather than "the sequencer overwrites" because a producer that sets these fields has misunderstood the protocol, and silently overwriting them would hide the defect. It also keeps signatures well defined: a signature covers exactly the producer-set fields (section 1.9).

### 1.4.1 Type, version and category

`type` names the event type. Every type is registered in the schema registry with exactly one category, one owner or set of permitted producers, a current version and its payload schema (chapter 10). `type_version` names the payload schema version the producer used. Producers MUST publish the current major version of a type; they MAY publish an older minor version of the current major version during a rolling upgrade (chapter 10, section 10.3).

**EVT-ENV-08.** The sequencer MUST reject an envelope whose `category` differs from the registered category of `type` (reason `category_mismatch`), and an envelope whose producer is not permitted for `type` (reason `producer_not_permitted`). For `state` events the sequencer MUST additionally apply the per-element ownership check of chapter 8, section 8.6.

Category is carried on every envelope even though it is derivable from `type`, for two reasons. A consumer or an auditor scanning raw segments can filter by category without loading the registry, and an explicit category makes a producer's misunderstanding (publishing what it believes is a state change for a kind it does not own) a validation failure at the boundary instead of a subtle defect downstream.

### 1.4.2 Producer

`producer.service` is one of the fifteen canonical service names (ADD chapter 5, Table 5.1). `producer.instance` identifies one running deployment of that service: lower-case letters, digits and hyphens, 1 to 32 characters, fixed in deployment configuration and stable across restarts (for example `pg-1`). On a single node there is one instance per service. Instances matter when a service is moved to another machine (ADD chapter 12) or when two instances of a stateless service such as the perception-gateway run side by side during an upgrade; each instance has its own outbox topic in that case (`dla.perception-gateway.outbox` becomes one topic per instance, chapter 8, section 8.1), because the queue library allows exactly one writer per topic.

### 1.4.3 Actor

`actor` is the entity on whose behalf the event happened: Ben for `UtteranceReceived` when Ben speaks, Sam for a freeze Sam commands as reviewer, the DLA's own self element (`<dla-id>/dla/0000000001`) for everything the DLA does on its own initiative. The actor is not the producer. The perception-gateway produces a `ClaimProposed` from Ben's utterance; its actor is the DLA itself, because the DLA, not Ben, proposed recording the Claim; Ben appears as the claimant in the payload and as a source in provenance.

**EVT-ENV-09.** `actor` MUST be a resolvable element reference to an entity of kind `person`, `dla`, `organisation` or `community`, or the placeholder `@self` on the one event that creates the self element (`EventLogInitialised`).

### 1.4.4 Causation and correlation

`causation_id` names the event that directly caused this one: the `ModelCallCompleted` whose output a proposal was built from, the proposal a state change accepts, the `AgendaItemDispatched` that started a review. It is omitted only for events with no cause inside the log: an utterance arriving from outside, a document dropped into an ingestion folder, a reviewer command typed at the console, and the first event.

**EVT-ENV-10.** `causation_id`, when present, MUST name an event already committed (its sequence number is lower than the event's own). A state-change event that accepts a proposal MUST name that proposal as its causation.

`correlation_id` names the episode the event belongs to, so that "everything that happened in this tutorial" is a single filter. Formats:

| Prefix | Episode | Example |
|--------|---------|---------|
| `act-<seq10>` | an Activity; the number is the Activity's creating sequence number | `act-0000020510` |
| `inv-<seq10>` | an Investigation | `inv-0000031377` |
| `agd-<seq10>` | a unit of agenda work, numbered by its `AgendaItemDispatched` event | `agd-0000044102` |
| `fed-<seq10>` | a federation session, numbered by the event that opened it | `fed-0000052001` |
| `ers-<seq10>` | an erasure, numbered by its `ErasureRequested` event | `ers-0000047719` |

**EVT-ENV-11.** An event caused by another event MUST carry the causing event's `correlation_id`, unless the event opens a new episode. The event that opens an episode (for example `ActivityStarted`) MUST use the placeholder form `act-@self` (or `inv-@self`, and so on), which consumers resolve to the prefix plus its own ten-digit sequence number. Events inside an Activity started by another service carry that Activity's resolved correlation id.

The Activity example in Ontology chapter 2, section 2.3.3 (`correlation_id` `act-0000020417` for `activity/0000020417`) follows this scheme.

### 1.4.5 Subjects

`subjects` lists the elements the event is about, and it is what the event-service's by-subject index is built from (ADD chapter 6, section 6.1.1). The by-subject index is how an element's history is reconstructed (Ontology chapter 1, section 1.2, consequence 1) and how erasure finds every event that mentions a person.

**EVT-ENV-12.** `subjects` MUST include every element the event creates (as a placeholder), every element whose state the event changes, every person the payload identifies as claimant, holder, speaker, source, owner or participant, and the target element of a proposal. It MAY include other referenced elements. It MUST NOT exceed 64 entries; an event concerning more elements (a retention job covering 3,000 Claims) MUST carry them in a payload list or a blob (section 1.10) and name only the job's principal subjects.

Including persons whenever they are identified is not optional: if a payload names Ama as holder and `subjects` omits her, the erasure of Ama's data would miss the event. The sequencer checks a subset of this rule mechanically (every person reference in a payload field the schema marks `subject: true` must appear in `subjects`) and rejects violations with reason `subject_missing`.

## 1.5 Referring to elements that do not exist yet

Identifiers are derived from sequence numbers (conventions, section 2.1; ADR-015), and a producer does not know the sequence number its event will receive. Two mechanisms handle the resulting forward references.

### 1.5.1 The `@self` placeholder

An event that creates an element refers to it as `@self`. Consumers resolve `@self` to `<dla-id>/<kind>/<seq10>`, where `seq10` is the event's own sequence number and `kind` is the element kind the field declares.

**EVT-ENV-13.** An event MUST create at most one element of each kind. Where a payload field accepts references to more than one kind, a placeholder in it MUST be written `@self:<kind>` (for example `@self:role`); where the field accepts exactly one kind, `@self` suffices. In `subjects`, which accepts every kind, the qualified form MUST be used whenever the event creates elements of more than one kind, and MAY be used always.

**EVT-ENV-14.** The sequencer MUST NOT rewrite placeholders. They are stored as published, so that the producer's signature remains valid and the record is exactly what the producer sent. Consumers MUST resolve placeholders when applying the event, and query results MUST return resolved identifiers.

The one-element-per-kind rule follows from the identifier scheme: two Participations created by one event would both be `<dla-id>/participation/<seq>`. Where one decision creates several elements of a kind (a detected Community with five participants), the owner emits one event per element: `CommunityDetected` for the Community, then one `ParticipationRevised` per participant (chapter 6). The cost is a few more events; the benefit is that every element still has exactly one creating event, which is invariant 1 of Ontology chapter 1, section 1.11.

Example: `RoleInferred` may create a new Role and the `enacts_role` Relationship that records an identity strand in the same event. Its payload uses `"role": "@self:role"` and `"strand": "@self:relationship"`; with sequence number 30144 these resolve to `dla.pat-01/role/0000030144` and `dla.pat-01/relationship/0000030144`.

### 1.5.2 Pending references

A producer sometimes needs to refer to an element that another service will create in response to another of its own proposals. The perception-gateway, having extracted from one utterance both a new Claim and the speaker's acceptance of it, publishes `ClaimProposed` and `StanceProposed` together; the Stance must point at a Claim that does not yet exist. The producer cannot use `@self` (the Claim is not created by the `StanceProposed`) and does not know the `ClaimProposed` event's sequence number.

It uses a **pending reference**: an object `{"pending_key": "<producer_event_key>"}` naming the producer event key of the proposal whose acceptance will create the element (chapter 2, section 2.8).

**EVT-ENV-15.** A consumer receiving a pending reference MUST resolve it through the event-service's producer-key index to the proposal's sequence number, and then to the element created by the state-change event whose `causation_id` is that proposal. Until the proposal has been accepted or rejected, the dependent proposal is held in the consumer's pending set. If the referenced proposal is rejected, the dependent proposal MUST be rejected with reason `dependency_rejected`.

Resolution is state-based, not time-based: a dependent proposal waits exactly until its dependency's fate is recorded in the log. Because the owner's acceptance or rejection is itself an event, the wait always ends, and replay reproduces the same outcome in the same order.

## 1.6 Producer event keys

The producer event key makes outbox publication idempotent. A producer that crashes after publishing but before recording that it published will publish the same event again on restart; the sequencer recognises the key and treats the second copy as a redelivery (ADD chapter 6, section 6.4, step 3).

Format: `<service>/<instance>.<epoch>/<counter12>`, for example `perception-gateway/pg-1.e1/000000012207`.

- `<service>` and `<instance>` repeat the `producer` object.
- `<epoch>` is `e` followed by a positive integer, incremented whenever the instance's counter state is lost or cannot be trusted (for example after restoring the service's local state from an old backup).
- `<counter12>` is a producer-local counter, zero-padded to twelve digits, strictly increasing within an epoch.

**EVT-ENV-16.** A producer MUST persist the next counter value durably before publishing the event that uses the current value, so that a restart can never reuse a counter value within an epoch. If a producer cannot establish that its counter state is current, it MUST start a new epoch.

**EVT-ENV-17.** A producer re-publishing an event after a crash MUST publish byte-identical producer-set fields under the same key. The sequencer MUST treat a message whose key is already in the producer-key index as a redelivery and MUST NOT append it again; if its producer-set fields differ from the committed record, the sequencer MUST additionally report a `key_reuse_conflict` on the producer's rejection topic, because that indicates a producer defect.

Why not use a content hash as the key? Two genuinely distinct events can have identical content: Ben may send the same message twice, and both are real observations. A counter distinguishes them; a hash would merge them.

## 1.7 Category-specific envelope rules

The three categories (ADD chapter 6, section 6.3) differ in who may produce them and in what their envelopes must say.

**EVT-ENV-18.** An `observation` MUST have `provenance.origin` equal to `observed`, and MUST be produced by a service registered as a permitted producer of its type. An observation MUST NOT modify any element except where its type is registered as element-creating (`ActivityStarted` creates an Activity; `ResourceIngested` creates a Resource), in which case it creates exactly that element.

**EVT-ENV-19.** A `proposal` MUST NOT create or modify any element. Its `subjects` MUST include the existing element it proposes to change, if any. Its `provenance.model_calls` MUST list every `ModelCallCompleted` event whose output contributed to it (AP8; Ontology chapter 1, section 1.6).

**EVT-ENV-20.** A `state` event MUST be produced by the owner of every element it creates or modifies (Table 5.2 of ADD chapter 5, as extended in chapter 8, section 8.6), and MUST carry a `causation_id` unless its type is registered as spontaneous (for example `EventLogInitialised`, reviewer commands, or `TrustReviewed` decay dispatched without an agenda item).

## 1.8 The hash chain

Each record carries `prev_hash`, the SHA-256 of the previous record. Altering, inserting or removing any committed record changes that record's bytes, so the next record's `prev_hash` no longer matches, and the break is detected by a single linear verification pass (ADD chapter 6, section 6.1.1).

### 1.8.1 What is hashed

**EVT-ENV-21.** For a record with `seq = n > 1`, `prev_hash` MUST be the lower-case hexadecimal SHA-256 digest of the exact bytes of record `n − 1` as stored: its canonical JSON encoding, including that record's own `prev_hash` and `signature` fields if present, and excluding the terminating line feed.

**EVT-ENV-22.** For the record with `seq = 1` (always `EventLogInitialised`), `prev_hash` MUST be sixty-four zeros.

Including the previous record's own `prev_hash` in what is hashed is what makes the structure a chain rather than a set of independent checksums: record `n`'s hash depends, transitively, on every earlier record. Excluding the line feed keeps the hash a function of the JSON value alone, so a record read from a queue message (no line feed) and the same record read from a segment (with line feed) hash identically.

The hash is computed over the record **as stored**, which includes unresolved `@self` placeholders and the original type version. Upcasting (chapter 10) happens on read and never changes the stored bytes, so it never disturbs the chain.

### 1.8.2 Segment boundaries

The chain runs across segment files without interruption: the first record of `segment-0000010001.evl` carries the hash of the last record of `segment-0000000001.evl`. When a segment is closed, the event-service writes a sidecar `segment-0000000001.evl.sha256` containing the SHA-256 of the whole segment file (all records with their line feeds) and the hash of its last record. The sidecar speeds verification of closed segments and is rebuildable; the chain inside the records is authoritative.

### 1.8.3 Verification

A verifier reads records in order, recomputes each record's SHA-256, and compares it with the next record's `prev_hash`. It also checks that `seq` increments by one and that `event_id` matches `seq`.

**EVT-ENV-23.** A verifier MUST report a chain break at record `n` unless an `ErasureCompleted` event later in the log lists record `n`'s segment among its rewritten segments with original and replacement hashes that account for the break (ADD chapter 6, section 6.9.3), or a compaction record does the same.

The exception is precise rather than general: a break is excused only where an erasure or compaction record says exactly which hashes changed, from what to what. An attacker who alters a record cannot produce such a record without also being able to append to the log, which only the sequencer can do, and the erasure record itself is inside the chain from the point it is appended.

## 1.9 Signatures

Most events need no signature: they are produced by services on the same machine, inside the trust boundary of the DLA's own process set, and their integrity after commit is protected by the hash chain. Signatures exist for events whose *origin* must be provable to someone other than the sequencer: commands issued by a human reviewer, and records that cross a federation boundary.

### 1.9.1 Which events are signed

**EVT-ENV-24.** The following MUST carry a `signature`: `LearningFrozen`, `LearningUnfrozen`, `HeldProposalsReleased`, `HeldProposalsDiscarded`, `RollbackRequested`, `ReviewerDecisionRecorded`, and `EscalationApproved` or `EscalationDenied` when produced by the audit-service (signed by the reviewer, or, for a freeze the audit-service applies automatically under policy in response to `FreezeRequested`, by the DLA's instance key with `signer` the self `dla` element); `AttestationIssued` and `AttestationRevoked` when the issuer is the DLA itself (signed by the DLA's federation key); `FederatedMessageSent` (signed by the DLA's federation key). Any other event MAY carry one.

Federated content received from a peer carries the peer's own signature inside the payload of `FederatedMessageReceived` (chapter 7), verified by the federation-gateway before the event is published; the envelope of `FederatedMessageReceived` itself is produced locally and need not be signed.

### 1.9.2 The signature object

```json
{
  "alg": "ed25519",
  "public_key": "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a",
  "sig": "0d7e05aa83d5a9fe199b5438af5a5ebd89bbc49108f96c7515a9cd4d3f5216ba1d7e3d3fca2d14a807c53512add72c7c93300ef607b74eb3c9cf70c97cf37a06",
  "signer": "dla.pat-01/person/0000000203"
}
```

| Field | Type | Meaning |
|-------|------|---------|
| `alg` | string | Always `ed25519` in this version. |
| `public_key` | string | The 32-byte Ed25519 public key, 64 lower-case hex digits. |
| `sig` | string | The 64-byte signature, 128 lower-case hex digits. |
| `signer` | string | Element reference to the entity whose key it is (a Person for a reviewer, the self `dla` element for the DLA's federation key). |

Hexadecimal is used because PatLang's `curve25519` package reads and writes keys and signatures in hex (`cv_hex`, `cv_hex_bytes`), and because hex has a single canonical form.

### 1.9.3 What is signed

**EVT-ENV-25.** The signing input MUST be the byte string `DLA-EVT-SIG-v1` followed by a single line feed (U+000A), followed by the canonical JSON of the envelope with the fields `event_id`, `seq`, `recorded_at`, `prev_hash` and `signature` removed. The signature MUST be an Ed25519 signature (RFC 8032, pure Ed25519) over that input.

**EVT-ENV-26.** The sequencer MUST verify every signature before sequencing, by removing the same five fields from the received message and checking the signature against `public_key`. It MUST reject an envelope whose signature fails (reason `signature_invalid`) and an envelope required to be signed whose `public_key` is not registered to `signer` with authority for the event type (reason `signer_not_authorised`). Reviewer keys and their authorities are policy, recorded by the policy-service.

The signing input excludes the sequencer fields because the producer signs before sequencing and cannot know them. It includes everything else, notably `producer_event_key`, `occurred_at` and the payload, so a signed command cannot be replayed under a new key or with an altered scope. The prefix `DLA-EVT-SIG-v1` is a domain separator: a signature made for a DLA event can never be mistaken for a signature over some other message that happens to share bytes with it, such as a federation handshake or a PatLang package record, which use different prefixes.

A verifier checking a committed record later (an auditor, or a peer DLA verifying an attestation) reconstructs the signing input from the stored record in the same way. Because the sequencer never rewrites producer fields (EVT-ENV-14), the reconstruction is exact.

## 1.10 Size limits and blobs

The reference scale (ADD chapter 4, section 4.3) assumes records averaging 1 to 2 KB. Limits keep the log compact and the sequencer's validation bounded.

**EVT-ENV-27.** The canonical encoding of a complete record MUST NOT exceed 65,536 bytes, except for `ModelCallRequested`, `ModelCallCompleted`, `EscalationCompleted` and `FederatedMessageReceived`, whose limit is 262,144 bytes. The sequencer MUST reject an oversized envelope (reason `too_large`), measuring the outbox message plus a fixed allowance of 256 bytes for the sequencer fields.

**EVT-ENV-28.** Content larger than the limit, or content whose retention differs from the event's (a long document's text, a full model prompt containing personal data), MUST be stored as a **blob** and referenced by `blob:sha256:<64 hex>`. A blob is a file at `data/blobs/<first two hex digits>/<64 hex>` whose SHA-256 is its name. A producer MUST write the blob completely, and verify its hash, before publishing the event that refers to it.

Blobs are content addressed, so two producers writing the same blob write the same file and the single-writer constraint of queue topics does not arise. Blobs have a second purpose: separating personal content from the record. A `ModelCallCompleted` whose prompt quoted Ben's message refers to the prompt as a blob; the model call log retention (prompt and response text 90 days, metadata indefinitely, Ontology chapter 7, section 7.10) is then applied by deleting blobs, without rewriting log segments. Erasure uses the same separation (ADD chapter 11).

Per-field limits apply within payloads: free-text fields such as an utterance's `text` are limited to 16,384 characters, labels to 64 characters, list fields to the maxima stated in each schema.

## 1.11 Timestamps

Both timestamps are integers counting milliseconds since 1970-01-01T00:00:00Z, read from the host clock (PatLang `clock_ms`; Ontology chapter 1, section 1.10).

**EVT-ENV-29.** `occurred_at` is set by the producer to the time the recorded thing happened: when Ben's message arrived, when the model call returned, when the trust-service decided to revise. It MUST NOT exceed `recorded_at` by more than 60,000 ms (reason `occurred_in_future`). It MAY be earlier than `recorded_at` by any amount, for example for a document whose ingestion was queued overnight.

**EVT-ENV-30.** `recorded_at` is set by the sequencer to `max(clock_ms(), recorded_at of the previous record)`, so that it is non-decreasing along the log even if the host clock steps backwards.

Ordering is always by `seq`, never by either timestamp. Timestamps drive decay periods, expiry, scheduling and human-readable history. Times from outside the DLA (a peer's clock, a forum post's timestamp, a document's publication date) are payload fields, never `occurred_at`, because the DLA cannot vouch for another clock.

## 1.12 Complete examples

The examples follow the exchange of ADD chapter 6, Figure 6.1, in which Ben asks about assignment during a tutorial Activity `dla.pat-01/activity/0000020510`. Ben is `dla.pat-01/person/0000000219`; the Claim "assigning one object variable to another copies the object" was recorded earlier from another learner as `dla.pat-01/claim/0000014630`. Envelopes are pretty-printed for reading; the log holds their canonical form.

### 1.12.1 An observation

```json
{
  "actor": "dla.pat-01/person/0000000219",
  "category": "observation",
  "correlation_id": "act-0000020510",
  "disclosure": "personal",
  "event_id": "dla.pat-01/event/0000020512",
  "occurred_at": 1794049262140,
  "payload": {
    "activity": "dla.pat-01/activity/0000020510",
    "addressed_to": ["dla.pat-01/dla/0000000001"],
    "channel": "dla-chat",
    "in_reply_to": "dla.pat-01/event/0000020511",
    "lang": "en",
    "speaker": "dla.pat-01/person/0000000219",
    "text": "If I do b = a and change b.name, a changes too? I thought b was a copy.",
    "turn_index": 3
  },
  "prev_hash": "92b52be1e798d94b6b921c23264b8cf503e43febb85b1e61db1fc598323adea3",
  "producer": {"instance": "is-1", "service": "interaction-service"},
  "producer_event_key": "interaction-service/is-1.e1/000000008841",
  "provenance": {"origin": "observed", "sources": ["dla.pat-01/person/0000000219"]},
  "recorded_at": 1794049262151,
  "seq": 20512,
  "subjects": ["dla.pat-01/activity/0000020510", "dla.pat-01/person/0000000219"],
  "type": "UtteranceReceived",
  "type_version": "1.0"
}
```

There is no `causation_id`: Ben's message has no cause inside the log. Provenance omits its empty lists under rule 9. The canonical encoding of this record is 956 bytes long and its SHA-256 is:

```
79124977b1959166d9d35c5e4ba082ebf71913d7b60bd1b9cc53d16aa943edb7
```

so record 20513 (the perception-gateway's `ModelCallRequested`) carries `"prev_hash": "79124977b1959166d9d35c5e4ba082ebf71913d7b60bd1b9cc53d16aa943edb7"`. A conformance test can reproduce this value by serialising the object above under section 1.2 and hashing the bytes.

### 1.12.2 A proposal

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "proposal",
  "causation_id": "dla.pat-01/event/0000020517",
  "correlation_id": "act-0000020510",
  "disclosure": "personal",
  "event_id": "dla.pat-01/event/0000020519",
  "occurred_at": 1794049265907,
  "payload": {
    "claim": "dla.pat-01/claim/0000014630",
    "holder": "dla.pat-01/person/0000000219",
    "inferred": true,
    "opinion": {"a": "1/2", "b": "3/5", "d": "0/1", "u": "2/5"},
    "position": "accept",
    "rationale": ["dla.pat-01/event/0000020512"],
    "since": 1794049262140
  },
  "prev_hash": "c9509358393eb59b671cb928f45a9503400a0ad07c638b8caf51be1f8d08ed54",
  "producer": {"instance": "pg-1", "service": "perception-gateway"},
  "producer_event_key": "perception-gateway/pg-1.e1/000000012207",
  "provenance": {
    "model_calls": ["dla.pat-01/event/0000020517"],
    "origin": "proposed",
    "source_events": ["dla.pat-01/event/0000020512", "dla.pat-01/event/0000020517"],
    "sources": ["dla.pat-01/person/0000000219"]
  },
  "recorded_at": 1794049265915,
  "seq": 20519,
  "subjects": ["dla.pat-01/claim/0000014630", "dla.pat-01/person/0000000219"],
  "type": "StanceProposed",
  "type_version": "1.0"
}
```

The actor is the DLA: the DLA proposes to record that Ben holds this position. The causation is the `ModelCallCompleted` (20517) that returned the extraction, and that call is listed in `provenance.model_calls` as EVT-ENV-19 requires. The opinion `(3/5, 0, 2/5)` is what an inferred stance from one clear statement receives under the identity-service's inference policy (Volume 6 gives the rule); it is a rational, encoded as strings.

### 1.12.3 A state change

```json
{
  "actor": "dla.pat-01/dla/0000000001",
  "category": "state",
  "causation_id": "dla.pat-01/event/0000020519",
  "correlation_id": "act-0000020510",
  "disclosure": "personal",
  "event_id": "dla.pat-01/event/0000020523",
  "occurred_at": 1794049266020,
  "payload": {
    "claim": "dla.pat-01/claim/0000014630",
    "holder": "dla.pat-01/person/0000000219",
    "inferred": true,
    "opinion": {"a": "1/2", "b": "3/5", "d": "0/1", "u": "2/5"},
    "position": "accept",
    "proposal": "dla.pat-01/event/0000020519",
    "rationale": ["dla.pat-01/event/0000020512"],
    "since": 1794049262140,
    "stance": "@self"
  },
  "prev_hash": "188e2a315f28372f61b946b6a4180b596764ee9bdca31948cf4e9bbeda341438",
  "producer": {"instance": "ids-1", "service": "identity-service"},
  "producer_event_key": "identity-service/ids-1.e1/000000003318",
  "provenance": {
    "model_calls": ["dla.pat-01/event/0000020517"],
    "origin": "proposed",
    "reads": [{"as_of": 20522, "query": "may_record", "service": "policy-service", "subject": "dla.pat-01/person/0000000219"}],
    "source_events": ["dla.pat-01/event/0000020519"],
    "sources": ["dla.pat-01/person/0000000219"]
  },
  "recorded_at": 1794049266031,
  "seq": 20523,
  "subjects": ["@self", "dla.pat-01/claim/0000014630", "dla.pat-01/person/0000000219"],
  "type": "StanceRecorded",
  "type_version": "1.0"
}
```

The Stance created is `dla.pat-01/stance/0000020523`, written `@self` in both the payload and `subjects`. The identity-service consulted the policy-service's `may_record` query before accepting (validation step 4, ADD chapter 6, section 6.7.1) and recorded the read, with the sequence number its answer was consistent with, in `provenance.reads` (chapter 2, section 2.4). The `model_calls` list is carried forward from the proposal, so the Stance can be found by the query "every element touched by a language model".

### 1.12.4 A signed reviewer command

Sam, acting as human reviewer, freezes learning in the domain `object reference semantics` (`dla.pat-01/concept/0000000903`) after a coordination alert. The audit-service publishes this outbox message (sequencer fields absent):

```json
{
  "actor": "dla.pat-01/person/0000000203",
  "category": "state",
  "disclosure": "internal",
  "occurred_at": 1794135600000,
  "payload": {
    "reason": "Coordination signature: 14 previously unseen sources proposed the same copy-on-assignment claim within 40 minutes.",
    "requested_by": "dla.pat-01/person/0000000203",
    "scope": {"domains": ["dla.pat-01/concept/0000000903"], "scope_kind": "domain"}
  },
  "producer": {"instance": "au-1", "service": "audit-service"},
  "producer_event_key": "audit-service/au-1.e1/000000000412",
  "provenance": {"origin": "assigned", "sources": ["dla.pat-01/person/0000000203"]},
  "signature": {
    "alg": "ed25519",
    "public_key": "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a",
    "sig": "0d7e05aa83d5a9fe199b5438af5a5ebd89bbc49108f96c7515a9cd4d3f5216ba1d7e3d3fca2d14a807c53512add72c7c93300ef607b74eb3c9cf70c97cf37a06",
    "signer": "dla.pat-01/person/0000000203"
  },
  "subjects": ["dla.pat-01/concept/0000000903"],
  "type": "LearningFrozen",
  "type_version": "1.0"
}
```

The signing input is `DLA-EVT-SIG-v1\n` followed by the canonical JSON of this object without `signature`: 669 bytes in total, with SHA-256 `7db11fd99552675a9f7bd5fcbb81db9bcc71083eb765b0d43194aed2148ba98b`. The key pair in this example is derived from the first test vector seed of RFC 8032 (`9d61b19d...7f60`), chosen so that readers can reproduce the signature; that seed is public and MUST NOT be used for a real reviewer key. After sequencing, the record gains `event_id`, `seq`, `recorded_at` and `prev_hash`; a later verifier removes them again, with `signature`, to rebuild the same 669 bytes.

## 1.13 Order of sequencer checks

For reproducible rejection reasons, the sequencer applies the checks of this chapter in a fixed order and reports the first that fails:

1. Parse: well-formed JSON, valid UTF-8 (`malformed`).
2. Canonical form: re-serialising the parsed value reproduces the received bytes exactly (`not_canonical`).
3. Sequencer fields absent (`sequencer_field_present`, EVT-ENV-07).
4. Size (`too_large`, EVT-ENV-27).
5. Required envelope fields present and well typed (`envelope_invalid`).
6. Known type and registered version (`unknown_type`, `unknown_version`).
7. Category matches and producer permitted (`category_mismatch`, `producer_not_permitted`, EVT-ENV-08).
8. Duplicate key: if `producer_event_key` is already committed, treat as redelivery (EVT-ENV-17); no rejection.
9. Payload conforms to schema (`payload_invalid`).
10. Subjects rule (`subject_missing`, EVT-ENV-12).
11. Ownership for state events (`not_owner`, chapter 8, section 8.6).
12. Causation exists (`causation_unknown`, EVT-ENV-10).
13. Timestamps (`occurred_in_future`, EVT-ENV-29).
14. Signature (`signature_invalid`, `signer_not_authorised`, EVT-ENV-24 to EVT-ENV-26).

**EVT-ENV-31.** The sequencer MUST apply these checks in this order and MUST report the first failing check's reason code on the producer's rejection topic, with the producer event key and the SHA-256 of the rejected message.

Check 2 deserves a note. Requiring producers to send canonical bytes, rather than having the sequencer canonicalise what it receives, means every producer's serialiser is tested on every event it sends. A producer that emits non-canonical JSON finds out at once, in development, instead of producing records whose hashes a second implementation cannot reproduce. Check 8 comes before payload validation so that a redelivered event is recognised cheaply and its fan-out re-run (ADD chapter 6, section 6.4, step 3) even if the registry has since gained a newer version of its schema.
