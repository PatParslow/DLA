# Chapter 10: Versioning and Compatibility

A DLA's log is meant to be read for years: replayed after every projection change, rolled back to, inspected by reviewers, exported to learners. The event types written to it will change over that time, and the services reading it will be rebuilt many times. This chapter fixes how event type versions are numbered, which changes need which kind of version, how versions are registered, the contract every upcaster must meet, the fixtures that test them, how versions are deprecated, and how federation protocol versions are negotiated and recorded. The architectural rules are in ADD chapter 6, section 6.10.1 and ADD chapter 12, section 12.8. Clauses are numbered `EVT-VER-nn`.

## 10.1 Version numbers

Every event type has versions written `"<major>.<minor>"` (the envelope field `type_version`, chapter 1, Table 1.1). Every type in this catalogue starts at `1.0`, and the catalogue as a whole is version `1.0`, recorded in `EventLogInitialised.catalogue_version`.

**EVT-VER-01.** A type's versions MUST be registered in strictly increasing order: minor versions within a major increase by one, and a new major starts at minor 0. A registered version MUST NOT be changed or removed from the registry while any record in the log carries it, which in practice is forever: compaction replaces payloads but keeps envelopes, including `type_version`.

**EVT-VER-02.** The version a record carries is the version its producer used, and it is never rewritten (ADD chapter 6, section 6.10.1). Consumers receive records upcast to the current major version (section 10.4), but the stored bytes, the hash chain and any signature always refer to the original version.

The two numbers serve different readers. The minor version tells a consumer that fields may be present that it does not know, and that it may ignore them. The major version tells the event-service that an upcaster must run before the record reaches a consumer built for the current major. A consumer therefore only ever has to understand one major version of each type, the current one, however old the log.

## 10.2 Minor and major changes

**EVT-VER-03.** A change is **minor** if and only if every payload valid under the old version is valid under the new, and means the same, and every consumer that ignores unknown fields (EVT-ENV-03) handles payloads of the new version correctly. In practice the only minor changes are: adding an optional field (Req O) whose absence means what the old version meant; relaxing a length or count limit; and adding an optional nested field inside an optional object.

**EVT-VER-04.** Every other change is **major**: renaming, removing or retyping a field; making an optional field required; changing a field's meaning or units; adding a value to an enumeration (EVT-TYP-18); changing a field from single-valued to a list; changing the default of an optional field (because canonical encoding omits defaults, a changed default silently changes the meaning of every record that omitted the field); changing the category, the permitted producers or the creating behaviour of a type.

The enumeration rule surprises people: adding a value looks additive. But a consumer that switches on `ProposalRejected.reason` and meets a code it does not know cannot know whether the new code means "the proposal was malformed" or "the reviewer declined", and the two lead to different actions (the model broker counts the first against the contract and not the second). Making the change major forces an upcaster for old records and a deliberate update of every consumer, which is the right cost for a change in meaning.

**Example.** Suppose experience shows that `InteractionOutcomeObserved` needs to say how long the person took to respond. Adding `response_time_ms` (O) is a minor change: `1.0` → `1.1`. Old records lack the field and mean "not recorded", which is what absence means in `1.1`. Suppose instead that `outcome_kind` value `answered` must be split into `answered-correct` and `answered-incorrect`. That is a major change: `2.0`, with an upcaster mapping `answered` to one of the new values using `result.correct` where present, and to a retained value `answered-unscored` where not, so that the information is preserved exactly and nothing is guessed.

## 10.3 Registration and rolling upgrades

**EVT-VER-05.** A new type or version MUST be registered by `SchemaVersionRegistered` (chapter 3, section 3.2.2) before any producer publishes it. The sequencer validates each payload against the version named in its envelope as registered at the time of sequencing, and rejects an unregistered version with reason `unknown_version` (chapter 1, section 1.13, check 6).

**EVT-VER-06.** During a rolling upgrade a producer MAY publish any registered minor version of the current major (chapter 1, section 1.4.1). After a new major version is registered, producers MUST publish the new major; the sequencer MUST reject a record of an older major with reason `unknown_version` once the older major is deprecated (section 10.6), and SHOULD accept it until then so that producers and consumers can be upgraded in either order (ADD chapter 12, section 12.8).

The order of a schema change is therefore: register the new version (with its upcaster, if major); deploy consumers able to read it (they receive upcast records, so for a major change they must already understand the new major); deploy producers that publish it; deprecate the old version. Because consumers see only the current major after upcasting, a consumer upgrade and the registration of the new major must coincide for that consumer: in practice the service's new build is started after the registration event, and it replays from a snapshot or from event 1 (ADD chapter 12, section 12.8), reading every older record through the new upcaster.

**EVT-VER-07.** A projection format change in a service (its snapshot part's `format_version`) is not an event schema change and needs no registration, but the service MUST NOT read a snapshot part of a format it does not support; it replays from an older readable snapshot or from event 1 instead.

## 10.4 The upcaster contract

An upcaster converts a record of major version `n` into the corresponding record of major version `n + 1`. Upcasters are code (PatLang functions compiled into the event-service), registered by hash in `SchemaVersionRegistered.upcaster`.

**EVT-VER-08.** An upcaster MUST be:

1. **Pure and deterministic**: its output depends only on its input record; it reads no clock, no file, no other record, no projection and no random source.
2. **Total**: every record valid under version `n` maps to a record valid under version `n + 1`.
3. **Payload-only**: it changes `payload` and `type_version` and nothing else; the envelope (including `event_id`, `seq`, `subjects`, `provenance`, `disclosure`, `signature`) passes through unchanged.
4. **Single-step**: it converts from `n` to `n + 1` only. Records older by more than one major are upcast by composing upcasters in order.
5. **Information-preserving**: where the new version cannot represent something the old could, the upcaster MUST map it to an explicit value that says so (as `answered-unscored` above), never drop it or guess.
6. **Applied on read**: by the event-service when serving `event`, `read_range` and fan-out of an old record (for example during replay), never by rewriting stored records.

**EVT-VER-09.** A consumer MUST NOT depend on whether a record it receives was upcast. Signature and hash verification MUST be performed on the stored form; the event-service performs both before upcasting, so a consumer that needs to verify a signature itself MUST request the stored form (`event` with `stored: true`).

The purity rule matters for replay. An upcaster that looked anything up (the current concept graph, today's policy) would produce different upcast records on different days, and two replays of the same log would diverge. Because upcasters see only the record, the same stored log always yields the same upcast stream, and the nightly verification replay (EVT-SUB-21) checks the upcasters along with everything else.

**EVT-VER-10.** Language-model outputs recorded in `ModelCallCompleted` are data, not schema: an upcaster MUST NOT re-run, re-interpret or regenerate them. A change in a prompt contract's output schema is a new contract version (`SchemaVersionRegistered`, registry `prompt-contract`), and consumers read each recorded output under the contract version its event names.

## 10.5 Fixtures

**EVT-VER-11.** The test suite MUST contain a fixture log in which every registered version of every event type occurs at least once, with at least one example exercising each optional field and each enumeration value of that version. For every upcaster, the suite MUST contain the expected upcast output of each fixture record, and MUST check that upcasting reproduces it byte for byte (in canonical JSON). The SHA-256 of the fixture set is the `fixture_sha256` registered with the upcaster.

**EVT-VER-12.** The test suite MUST replay the fixture log through every service's current build and compare the resulting projections with stored expected projections, and MUST run the full replay determinism check (two replays of the fixture log yield byte-identical snapshot parts).

**EVT-VER-13.** The examples of chapters 1 and 3 to 7 MUST be included in the fixture set as records of version `1.0`, so that the specification's own examples are tested against the schemas they illustrate. An example that fails validation is a defect in this volume.

Fixtures grow with the catalogue and never shrink: removing a fixture for an old version would mean an old log could contain records no test exercises. The cost is a fixture log that grows with every major version; at the rate of change expected (a handful of major versions a year across 123 types) it stays well under a megabyte.

## 10.6 Deprecation

**EVT-VER-14.** A version is deprecated by registering it again with `status` `deprecated` (a new `SchemaVersionRegistered` for the same name and version, which supersedes the earlier status). After deprecation, producers MUST NOT publish the version and the sequencer MUST reject it with reason `unknown_version`. Consumers continue to receive old records of a deprecated version, upcast; the upcaster chain from a deprecated major MUST remain registered and tested for as long as the log contains records of it.

**EVT-VER-15.** A major version MUST NOT be deprecated until every registered producer of the type has been upgraded to publish its successor, as shown by the absence of records of the old major from any producer since the successor's registration over a period the owner sets (default 30 days), and the deprecation MUST be approved by a `ReviewerDecisionRecorded` of kind `phase-enable` or a configuration change recorded as an operational Claim (ADD chapter 12, section 12.8).

An event type itself is never removed. If a type falls out of use, its current version is deprecated and nothing new is published under it; its records remain readable and its upcasters remain in force. The same holds for enumeration values: a value withdrawn in a new major version is mapped by the upcaster to its successor value, never deleted.

## 10.7 Federation version negotiation

Federation messages are not events and have their own protocol version, `fed`, `MAJOR.MINOR` (Volume 7, chapter 4, section 4.9). Three hooks connect that version to the event catalogue.

**EVT-VER-16.** Each federation message type's body schema MUST be registered in the DLA's own log (`SchemaVersionRegistered`, registry `federation-message`, by the federation-gateway) before the gateway sends or accepts it. `FederatedMessageSent` and `FederatedMessageReceived` MUST record the `fed` version of the message, so that replay applies the body schema that was in force for each recorded message.

**EVT-VER-17.** The protocol version agreed with a peer (the highest common version listed in `peer.hello`) MUST be recorded in `PeerTrustNegotiated.protocol_version`. The gateway MUST NOT send a peer a message type or field introduced in a minor version higher than the agreed one, MUST refuse a received message type it does not know with an `error` of code `type-unsupported`, and MUST record such refusals as `FederatedMessageReceived` with `accepted` `false`.

**EVT-VER-18.** A change of federation major version requires renegotiation: a new `PeerTrustNegotiated` recording the new `protocol_version` before any message of the new major is sent to that peer. The gateway SHOULD support the current and previous federation major versions for 12 months (Volume 7, chapter 4, section 4.9).

The separation is deliberate. A DLA's event catalogue can change without affecting its peers, because nothing crosses as an event; a federation protocol change can be adopted peer by peer, because each agreement records its own version. What the hooks guarantee is that a DLA's own log is self-sufficient: replaying `dla.pat-01`'s log a year later reproduces every decision it made about federated content, using the protocol and body schema versions recorded at the time, without contacting any peer (Volume 7, chapter 1, section 1.3.2).

## 10.8 Other registries

The predicate catalogue and prompt contracts are versioned through the same event (`SchemaVersionRegistered`, registries `predicate` and `prompt-contract`).

**EVT-VER-19.** A predicate's signature (arity, argument types) MUST NOT change under its existing name; a changed signature is a new predicate, and existing structured Claims keep the predicate they were recorded with. A change to a predicate's contradiction specification is a new minor version of the predicate, effective for detection from its registration onward; contradictions already recorded are not re-derived.

**EVT-VER-20.** Every `ModelCallRequested` names a contract version, and every `ModelCallCompleted` echoes it. A new contract version takes effect for requests made after its registration; past calls keep their version in their records and in the provenance of everything derived from them, so that contract reliability can be measured per version and a regression traced to the version that introduced it.
