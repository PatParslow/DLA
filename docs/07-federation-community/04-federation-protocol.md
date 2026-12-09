# Chapter 4: The Federation Protocol

This chapter specifies the messages DLAs exchange: the signed, versioned envelope, every message type with a concrete example, how each maps to the federation events in the canonical catalogue, how Claims are exchanged by reference and re-weighed by the receiver, how DLAs help each other with Gaps, how idempotency and ordering work when there is no shared log, how failures are handled, the transport bridge that carries messages between machines, and how the protocol is versioned. Volume 5 holds the normative schemas; this chapter explains them and the reasons for them.

## 4.1 Design goals

The protocol is shaped by the federation model of Chapter 1 and the disclosure rules of Chapter 3. Six goals follow from them.

1. **Every message is attributable.** A message is signed by the sender's operational key, and the signature binds every field, so a receiver can prove who said what, and a relay or proxy can neither forge nor alter a message.
2. **Every message is a statement, never a command.** A receiver interprets each message under its own policy and trust. No message type exists whose effect is "change your state".
3. **Messages derive from events; they are not events.** The sender records `FederatedMessageSent` in its own log; the receiver records `FederatedMessageReceived` in its own. Nothing crosses as an event, and no sequence number from one DLA appears in the other's ordering (Chapter 1, section 1.3.1).
4. **Delivery is at least once; processing is exactly once in effect.** Retries are normal. Receivers de-duplicate by message identifier.
5. **The transport is untrusted.** Integrity comes from signatures, and confidentiality of personal payloads from end-to-end encryption, so the bridge and any relay need be trusted only to deliver.
6. **The protocol evolves without flag days.** Versions are negotiated per peer, and minor versions add without breaking.

## 4.2 The envelope

Every message has the same outer structure.

```json
{
  "fed": "1.0",
  "msg_id": "dla.pat-01/event/0000031204",
  "msg_type": "claim.offer",
  "from": {"dla_id": "dla.pat-01", "pin": "7c4e9a12d0b35f68e21a94c07bd3f5e86a1c29d4b7e03f5a8c6d12e9f40b7a35", "epoch": 1},
  "to": {"dla_id": "dla.ben-01", "pin": "b81e4c0a6f93d2e7c5a1f0b4d8e36a92c7f15b0e4a6d93c2f8e1b7a05d4c9e36"},
  "agreement": "4d1f0c9e8b7a6d5c4b3a29180f7e6d5c4b3a2918f0e1d2c3b4a5968778695a4b",
  "peer_seq": 412,
  "in_reply_to": null,
  "depends_on": [],
  "conversation": "dla.pat-01/event/0000031190",
  "sent_at": 1796210400000,
  "expires_at": 1796815200000,
  "body_enc": "none",
  "body_hash": "a3c9e1f05b7d2c48e6a0f3b9d17c5e2a8f4b0c6d3e9a1f7b5c2d8e0a4f6b3c19",
  "body": { },
  "sig": {"alg": "ed25519", "epoch": 1, "slot": 1, "value": "<128 hex digits>"}
}
```

### 4.2.1 Fields

| Field | Meaning |
|-------|---------|
| `fed` | Protocol version, `MAJOR.MINOR` (section 4.9). |
| `msg_id` | The sender's event identifier for the `FederatedMessageSent` event that records this message. Globally unique, because it is prefixed by the sender's dla-id and that DLA's sequence numbers never repeat; and deterministic, so a replayed sender produces the same identifier (ADR-015). |
| `msg_type` | One of the types in section 4.3. |
| `from`, `to` | dla-id (for display), pin (for identity) and, for the sender, the key epoch the signature uses. |
| `agreement` | Hash of the agreement in force (Chapter 2, section 2.5.4), or `null` for messages allowed without one (`peer.hello`, `peer.proof`, `policy.statement`, `trust.*`, and public `claim.request` where the receiver's policy allows). |
| `peer_seq` | A counter the sender keeps per recipient, incremented for each new message (not for retries). Lets the receiver detect gaps and replays (section 4.6). |
| `in_reply_to` | The `msg_id` this message answers. |
| `depends_on` | `msg_id`s that must be processed before this one (section 4.6.3). Usually empty. |
| `conversation` | Correlation: the `msg_id` of the message that opened the exchange. The receiver maps it to its own Activity's `correlation_id` for the `federation-exchange` Activity (Ontology chapter 2, section 2.3). |
| `sent_at`, `expires_at` | Milliseconds since the Unix epoch. A receiver rejects a message past its expiry and one whose `sent_at` is more than 10 minutes in the future by its own clock. |
| `body_enc` | `none` or `x25519-chacha20poly1305` (section 4.8.4). |
| `body_hash` | SHA-256 of the canonical form of `body` as transmitted (ciphertext when encrypted). |
| `body` | Type-specific content, or a ciphertext object when encrypted. |
| `sig` | Signature by the sender's key at `epoch`, `slot`, over the digest defined below. |

### 4.2.2 Canonical form

Signatures cover bytes, so sender and receiver must agree on one byte form of a JSON value. The canonical form is: UTF-8; object keys sorted by Unicode code point; no insignificant whitespace; strings with the minimal escapes JSON requires; integers in plain decimal; no floating-point numbers anywhere. Opinions and other rationals are written as strings holding an exact fraction or integer, `"83/100"` or `"0"`, which preserves the DLA's exact arithmetic across the boundary (ADR-018) and removes number formatting as a source of signature failures. PatLang's `self_hosting/lib/json.patlang` parses and writes JSON; producing the canonical form needs key sorting and the number rule enforced on output, which is a small but security-relevant addition (GAP-05).

### 4.2.3 What is signed

The signed digest is the SHA-256 of the canonical form of the envelope with the `sig` field removed. Because `body_hash` is inside the signed envelope, the signature covers the body indirectly; the receiver checks `body_hash` against the body before trusting it. Signing one digest per message, rather than signing parts separately, keeps the cost to one Ed25519 signature and one verification per message, which matters because Ed25519 is the most expensive step in processing a message (Chapter 2, section 2.3.1).

### 4.2.4 Receiving pipeline

On receipt, the federation-gateway applies these checks in order, stopping at the first failure:

1. size within limit (256 KiB by default) and well-formed canonical JSON;
2. `fed` major version supported;
3. `to.pin` is this DLA's pin;
4. `from.pin` known; `from.epoch` known, or fetch the sender's transitions and hold the message until they verify (Chapter 2, section 2.3.2);
5. signature valid for the digest under the key at `from.epoch`, `sig.slot`, and that key not revoked at or before `sent_at`;
6. `body_hash` matches;
7. not expired, not from the future;
8. not a duplicate (section 4.6.1);
9. the message type is permitted under the agreement (or without one, for the types listed above), and within rate limits;
10. decrypt if encrypted; validate the body against the type's schema.

Every message that passes step 5 is recorded as `FederatedMessageReceived`, with `accepted: true` or `accepted: false` and the failing step. Messages that fail before step 5 are recorded with the transport metadata and payload hash only, not the payload, because an unverified payload is not attributable to anyone and may be junk or personal data the DLA has no reason to hold. Recording rejections matters: the reviewer sees attempted abuse, and the reflection-service's coordination detection can see patterns of rejected messages.

## 4.3 Message types

Table 4.1 lists the message types and the events each produces. Every sent message produces `FederatedMessageSent` at the sender and `FederatedMessageReceived` at the receiver; the table lists the further events.

**Table 4.1: Message types and events.**

| Type | Purpose | Further events at sender | Further events at receiver |
|------|---------|--------------------------|----------------------------|
| `peer.hello`, `peer.proof` | identity and key possession (Chapter 2, section 2.5.2) | `PeerDiscovered` once proof completes | `PeerDiscovered` once proof completes |
| `peer.introduce` | introduce a third DLA | `AttestationIssued` (the introduction's attestation) | `AttestationIssued` (issuer = introducer); `PeerDiscovered` for the introduced DLA, pin basis `attested` |
| `policy.statement` | state commitments | none | proposals of norm Claims with the peer as claimant |
| `trust.propose`, `trust.counter`, `trust.accept`, `trust.decline` | negotiate an agreement | `PeerTrustNegotiated` on mutual accept | `PeerTrustNegotiated` on mutual accept; trust-service events for initial trust |
| `claim.offer` | offer Claims unprompted | none | `ClaimProposed`, `EvidenceProposed` (section 4.4) |
| `claim.request` | ask for Claims matching a pattern | none | an agenda item for the response |
| `claim.share` | answer a request | none | `ClaimProposed`, `EvidenceProposed` |
| `gap.help_request` | ask for help with a Gap (section 4.5) | `InvestigationStepCompleted` when the step's responses close | an agenda item; possibly `QuestionProposed` |
| `gap.help_response` | answer a help request | none | `ClaimProposed`, `EvidenceProposed`; the step's evidence |
| `attestation.issue` | issue an attestation | `AttestationIssued` | `AttestationIssued` (issuer = peer); trust-service `TrustRevised` |
| `attestation.revoke` | revoke an attestation | `AttestationRevoked` | `AttestationRevoked`; trust-service recomputation |
| `participation.summary` | member DLA to hub, under grants (Chapter 5, section 5.6) | none | proposals to the community-service |
| `statistic.release` | hub to members: community statistics | none | proposals to the community-service |
| `notice` | erasure, correction, class raise, grant revocation | none | the corresponding local actions, then `receipt` |
| `receipt` | acknowledge delivery and processing | none | delivery state updated (a projection) |
| `error` | report a refusal or failure | none | delivery state updated |
| `peer.goodbye` | end an agreement | `PeerTrustNegotiated` (status `ended`) | `PeerTrustNegotiated` (status `ended`) |

The examples below show only `body`, with the envelope fields that matter noted; the envelope is always as in section 4.2.

### 4.3.1 `peer.hello` and `peer.proof`

```json
{
  "versions": ["1.0"],
  "identity": {
    "genesis": "record patlang-genesis 1\npackage dla_pat_01\nview 5e1d...c07a\ncreated 2026-03-02\n",
    "transitions_from_epoch": 0,
    "transitions": ["<record bytes of epoch 0 to 1 transition>"],
    "signatures": ["<sig file bytes for each record>"]
  },
  "endpoint": {"inbox": "https://fed.pat.example.org/dla/v1/inbox", "relay": null},
  "nonce": "e39b0d6a5c2f81749ab3c5d7e9f10264b8a3c5e7f9012b4d6f8a1c3e5b7d9f02",
  "proof_of": null
}
```

The reply from the peer has the same shape with its own identity and nonce, and `"proof_of": {"nonce": "<the initiator's nonce>", "sig": "<128 hex digits>"}`. `peer.proof` carries only `proof_of`. An `endpoint` may also carry `"sealed_only": true` for a direct inbox (section 4.8.5); a sender that does not know the flag treats such an inbox as unusable rather than sending to it unsealed. The identity records are the trust package's text records, carried as strings, so the receiver can run the trust package's own checks on the exact bytes that were signed.

### 4.3.2 `peer.introduce`

`dla.ben-01` introduces the reading group's DLA to `dla.pat-01`.

```json
{
  "introduced": {"dla_id": "dla.reading-cop-01", "pin": "e2d5a8f1c4b7093e6d2a5f8c1b4e7a0d3c6f9b2e5a8d1c4f7b0e3a6d9c2f5b81", "endpoint": "https://fed.reading.example.org/dla/v1/inbox"},
  "attestation": {"id": "dla.ben-01/event/0000044017", "domain": "trust-systems", "facet": "ability",
                  "opinion": {"b": "7/10", "d": "1/10", "u": "1/5", "a": "1/2"},
                  "basis": {"positive": 14, "negative": 2, "evidence_weights": {"r": "7", "s": "1"}, "kinds": ["claim-fate"]},
                  "issued_at": 1796200000000, "expires_at": 1811900000000},
  "note": "Hub DLA for the trust-research reading group."
}
```

The `basis` gives raw outcome counts; `evidence_weights` gives the weights the stated opinion is computed from, after the asymmetric weighting (`β = 2`) and the decay of older outcomes, so here `(7/10, 1/10, 1/5)` follows from `r = 7`, `s = 1`, `W = 2`. The introduction carries the introducer's attestation inline, so the receiver can weigh it at once (Chapter 2, section 2.6.1 works the numbers for this case).

### 4.3.3 `policy.statement`

```json
{
  "domains": ["trust-systems", "learning-science"],
  "classes_offered": ["public", "community:dla.reading-cop-01/community/0000002210"],
  "granularities": ["summary", "statistic"],
  "retention": {"public_claims": "while-referenced-plus-P2Y", "personal_under_grant": "grant-terms"},
  "purposes_accepted": ["peer-matching", "community-statistics"],
  "controller": {"name": "Reading group organisers", "contact": "fed-contact@reading.example.org", "jurisdiction": "GB"},
  "forwarding": {"permitted": true, "hop_limit": 1},
  "external_lm": {"used": true, "federated_personal_data_sent": false},
  "x25519_public": "8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a",
  "rate_limits": {"per_day": 200, "claim_offer_per_hour": 20}
}
```

`x25519_public` is the sender's key-agreement key for this peer relationship, signed here by the operational key as part of the envelope, which is how end-to-end encryption keys are authenticated (section 4.8.4).

### 4.3.4 `trust.propose`, `trust.counter`, `trust.accept`, `trust.decline`

```json
{
  "proposal": {
    "domains": ["trust-systems", "learning-science"],
    "message_types": ["claim.offer", "claim.request", "claim.share", "gap.help_request", "gap.help_response", "attestation.issue", "attestation.revoke", "notice", "receipt", "error"],
    "personal_data": [],
    "rate_limits": {"per_day": 200, "claim_offer_per_hour": 20},
    "forwarding": {"permitted": true, "hop_limit": 1},
    "duration_days": 365
  },
  "attestations": [{"issuer_pin": "b81e4c0a6f93d2e7c5a1f0b4d8e36a92c7f15b0e4a6d93c2f8e1b7a05d4c9e36", "id": "dla.ben-01/event/0000039511"}]
}
```

A `trust.counter` body has the same shape with the modified proposal and `"counters": "<msg_id of the proposal>"`. A `trust.accept` body is `{"agreement_hash": "4d1f...5a4b"}`, the SHA-256 of the canonical form of the accepted `proposal` object; both sides must send the same hash. A `trust.decline` body is `{"reason": "scope-not-acceptable", "detail": "learning-science not offered"}`.

### 4.3.5 `claim.offer`, `claim.request`, `claim.share`

Claim exchange is the core of federation and section 4.4 explains it in full. An offer:

```json
{
  "claims": [{
    "origin_id": "dla.pat-01/claim/0000031177",
    "content_hash": "6b2f9e0d4c8a1b7e5f3d2c9a0e8b6f4d1c7a5e3b9f0d2c8e6a4b1f7d5c3e9a20",
    "proposition": {"text": "A Java record cannot declare instance fields other than its components.", "lang": "en",
                    "structured": {"predicate": "declares_instance_fields", "args": [{"id": "dla.pat-01/concept/0000004410", "label": "java record"}, "non-component"], "polarity": false}},
    "claimant": {"kind": "resource", "label": "The Java Language Specification, Java SE 21 Edition", "external_refs": [["url", "https://docs.oracle.com/javase/specs/jls/se21/html/"]]},
    "domain": {"id": "dla.pat-01/concept/0000000410", "label": "java"},
    "modality": "assertion",
    "classification": "operational",
    "evidence": [
      {"kind": "document", "direction": "supports", "source": "claimant", "method": "desk-study",
       "excerpt": {"locator": "section 8.10.3", "content_hash": "0f9a3d7c1e5b8a2d6f4c0e9b7a3d1f5c8e2b6a4d0f9c7e3a1b5d8f2c6e4a0b97"}},
      {"kind": "experiment", "direction": "supports", "source": "sender", "method": "experiment",
       "summary": "A record declaring an extra instance field fails to compile (javac 21)."}
    ],
    "sender_confidence": {"b": "83/100", "d": "1/50", "u": "3/20", "a": "1/2"},
    "sender_position": "accept"
  }]
}
```

A request asks for Claims by pattern:

```json
{"pattern": {"domain_label": "java", "subject_labels": ["java record"], "predicates": ["declares_instance_fields"], "text_query": "record fields"},
 "max_results": 10, "purpose": "gap-resolution"}
```

A share answers it with the same structure as an offer, plus `"in_reply_to"` in the envelope and `"withheld": {"personal": 0, "out_of_scope": 1}` reporting counts by reason only where the counts themselves disclose nothing (Chapter 3, section 3.4.1).

### 4.3.6 `attestation.issue` and `attestation.revoke`

```json
{
  "attestation": {
    "id": "dla.pat-01/event/0000031552",
    "subject": {"kind": "resource", "external_refs": [["doi", "10.1007/978-3-319-42337-1"]], "label": "Subjective Logic (Jøsang, 2016)"},
    "domain": "trust-systems",
    "facet": "ability",
    "opinion": {"b": "23/27", "d": "2/27", "u": "2/27", "a": "1/2"},
    "basis": {"positive": 23, "negative": 1, "evidence_weights": {"r": "23", "s": "2"}, "kinds": ["claim-fate", "evidence-reference-fidelity"]},
    "issued_at": 1796300000000,
    "expires_at": 1811900000000
  }
}
```

A revocation:

```json
{"revokes": "dla.pat-01/event/0000031552", "reason": "trust-dropped", "revoked_at": 1799000000000,
 "detail": "Two Claims attributed to this resource found misquoted in later editions; under review."}
```

An attestation about a person would name a pairwise pseudonym as subject (Chapter 7, section 7.2.3) and carry the grant reference; one about a peer DLA names its pin.

### 4.3.7 `participation.summary` and `statistic.release`

These are the hub messages of Chapter 5, section 5.6. A member DLA's summary for one consenting principal:

```json
{"community": {"hub_id": "dla.reading-cop-01/community/0000002210"},
 "participant": {"pseudonym": "pp-1c9e4a7f20b3d856"},
 "grant": "dla.pat-01/event/0000029903",
 "window": {"from": 1795600000000, "to": 1796204800000},
 "mode": "practitioner",
 "roles": ["reviewer", "explorer"],
 "activity_counts_band": "6-10"}
```

A hub's statistic:

```json
{"community": "dla.reading-cop-01/community/0000002210",
 "statistic": "count-holding-stance", "about": {"claim_content_hash": "c41e...9b02", "label": "propagated trust needs no path-length discount"},
 "value": 6, "mechanism": {"kind": "two-sided-geometric", "alpha": "3/5"},
 "cohort_min": 5, "epsilon_spent_this_term": "ln(5/3) x 2"}
```

### 4.3.8 `notice`, `receipt`, `error`, `peer.goodbye`

```json
{"notice": "erasure", "grant": "dla.pat-01/event/0000029903", "pseudonym": "pp-1c9e4a7f20b3d856",
 "requested_at": 1800000000000, "respond_by": 1802592000000}
```

Other notice kinds are `correction` (with the corrected summary), `class-raise` (with the element's `origin_id` and new class) and `grant-revoked`.

```json
{"receipt_for": "dla.pat-01/event/0000031204", "status": "processed", "local_event": "dla.ben-01/event/0000051877"}
```

`status` is `received` (verified and recorded), `processed` (the resulting proposals have been decided) or `completed` (for notices: the requested action is done). Receipts let the sender's delivery projection know when to stop retrying.

```json
{"error_for": "dla.pat-01/event/0000031210", "code": "out-of-scope", "detail": "domain learning-science not in agreement"}
```

```json
{"reason": "owner-ended", "effective_at": 1803945600000}
```

## 4.4 Claim exchange

### 4.4.1 By reference and content hash

A Claim travels as its federated view (Chapter 3, section 3.5.1): proposition, content hash, claimant, domain, modality, classification, evidence references, and the sender's confidence and position as information. It never travels as the sender's internal record. Concepts in structured arguments travel as the sender's identifier plus label, and the receiver resolves them to its own Concepts through `same_as` alignment or records them as candidates (Chapter 1, section 1.4.2).

The content hash lets the receiver recognise that it already holds a Claim with the same proposition. A match does not merge anything. If the receiver already holds a Claim with the same content hash *and the same claimant*, the incoming evidence references are attached to the existing local Claim as new evidence proposals; if the claimant differs, a new local Claim is recorded and linked to the existing one by `same_as` (Ontology chapter 3, section 3.2.4), so the DLA can see that several independent claimants assert the same thing.

### 4.4.2 `origin_id` and attribution

The receiver's federation-gateway turns an offered Claim into:

1. a `ClaimProposed` event with the **original claimant** (here the Java Language Specification, resolved to the receiver's own Resource element if it holds one, or a new Resource element created from the external references), `provenance.origin = federated`, `provenance.origin_id = dla.pat-01/claim/0000031177`, and `provenance.sources` naming the sending peer;
2. one `EvidenceProposed` event per evidence reference;
3. one further `EvidenceProposed` event of kind `testimony` whose source is the sending peer: the peer's act of relaying is itself evidence, weighed by trust in the peer.

Attribution is therefore preserved twice: the original claimant stays the claimant, and the peer's role is recorded as testimony evidence and provenance. The Rationale describes the peer as "a further claimant" (Rationale chapter 7, section 7.2.5); in the ontology's terms that is realised by the testimony item and, where the peer itself concluded the Claim (the sender's own Claims, with claimant = sender), by the sender being the claimant outright.

When the receiver records the Claim, its local identifier comes from its own sequencer (`dla.ben-01/claim/0000051880`), and all local reasoning uses that. `origin_id` serves de-duplication (a second offer of the same `origin_id` from the same peer adds nothing new), back-references (a later revocation or correction notice names the `origin_id`), and explanation ("this Claim reached me from `dla.pat-01`").

### 4.4.3 The receiver re-weighs; it never imports confidence

The receiver computes confidence with its own algorithm (Ontology chapter 3, section 3.5) from the evidence it accepts, discounted by its own trust. `sender_confidence` is stored on the `FederatedMessageReceived` event and shown in explanations ("the sender's confidence was 0.83 belief") but never enters the computation. Re-weighing is a P7 acceptance criterion (ADD chapter 13, `13-roadmap.md`).

Evidence references are handled according to whether the receiver can check them:

- **Checkable.** A document excerpt whose Resource the receiver holds: it resolves the locator, hashes the passage and compares with `excerpt.content_hash`. If they match, the item becomes ordinary local document evidence, with source the Resource and weight discounted by the receiver's trust in that Resource. If they do not match, the item is rejected (`EvidenceRejected`) and the mismatch is integrity evidence about the peer (Chapter 2, section 2.6.3).
- **Not checkable.** An experiment the sender ran, an excerpt from a Resource the receiver does not hold, an observation the receiver cannot see: these contribute only through the peer's testimony item, which collects all unchecked references from one message into one independence group (they all rest on the peer's say-so, so they are dependent; Ontology chapter 1, section 1.5.5).

**Worked example.** `dla.reading-cop-01` offers `dla.pat-01` the Claim "Spaced practice improves retention compared with massed practice" (domain `learning-science`), citing five primary studies by DOI and excerpt hash, with `sender_confidence` `(0.79, 0.01, 0.21)`. `dla.pat-01` holds two of the five papers and verifies both excerpts. Its trust:

| Trust held by `dla.pat-01` | Opinion |
|---|---|
| in `dla.reading-cop-01`, `learning-science`, ability | (0.60, 0.10, 0.30) |
| in `dla.reading-cop-01`, general, integrity | (0.80, 0.05, 0.15) |
| in each verified paper, `learning-science`, ability | (0.85, 0.05, 0.10) |
| in the `literature-review` method, `learning-science` | (0.80, 0.05, 0.15) |

The relayed testimony for the three unverified studies is one item of raw weight 1, discounted first by ability and then by integrity (Ontology chapter 4, section 4.3.1). Each verified study is a document item reporting experimental results, raw weight 3 (as in Ontology chapter 5, section 5.5.4), discounted by trust in the paper and in the method. The following program computes the result exactly.

```patlang
# Re-weighing a federated Claim with the receiver's own trust (exact rationals).
make a function called discount takes t, o returns r
  return [t[0] * o[0], t[0] * o[1], t[1] + t[2] + t[0] * o[2]]
end

make a function called from_counts takes r, s returns o
  return [r / (r + s + 2), s / (r + s + 2), 2 / (r + s + 2)]
end

make a function called to_r takes o returns r
  return 2 * o[0] / o[2]
end

make a function called show takes label, o returns done
  print(label + ": b=" + to_s(o[0]) + " d=" + to_s(o[1]) + " u=" + to_s(o[2]))
  return true
end

# Trust held by dla.pat-01 (Ontology 4.3.1: integrity discounts ability).
let peer_ability = [6/10, 1/10, 3/10]      # dla.reading-cop-01, learning-science
let peer_integrity = [8/10, 5/100, 15/100] # dla.reading-cop-01, general
let paper_ability = [85/100, 5/100, 10/100]
let litrev_method = [80/100, 5/100, 15/100]

# Relayed testimony: the evidence references dla.pat-01 cannot check.
let relayed = discount(peer_integrity, discount(peer_ability, from_counts(1, 0)))
show("relayed testimony", relayed)

# A reference dla.pat-01 resolved by content hash to a paper it holds.
let verified = discount(litrev_method, discount(paper_ability, from_counts(3, 0)))
show("one verified study", verified)

let r_total = to_r(relayed) + 2 * to_r(verified)
let result = from_counts(r_total, 0)
show("local confidence", result)
print("r_total = " + to_s(r_total))
```

Run with the v2 interpreter, it prints:

```
relayed testimony: b=4/25 d=0 u=21/25
one verified study: b=51/125 d=0 u=74/125
local confidence: b=1219/1996 d=0 u=777/1996
r_total = 2438/777
```

In decimals: the relayed testimony contributes `(0.160, 0, 0.840)`, about 0.381 units of positive evidence; each verified study contributes `(0.408, 0, 0.592)`, about 1.378 units; the total is about 3.138 units, giving local confidence `(0.611, 0, 0.389)`. Three things are visible. The sender's `(0.79, 0.01, 0.21)` played no part. The two studies `dla.pat-01` checked for itself carry seven times the weight of the three it took on the peer's word, which is how it should be. And the local result is less certain than the sender's, because `dla.pat-01` has less verified evidence than `dla.reading-cop-01`; if it later obtains the other three papers and verifies them, its confidence will rise towards the sender's by its own route. The belief policy (Ontology chapter 3, section 3.3.2) leaves `dla.pat-01`'s Belief at `suspend` for now (`b < 0.7`), and the Claim's remaining uncertainty may become a `low-confidence` Gap whose obvious Method is to retrieve the three missing papers.

### 4.4.4 Gating and classification of federated Claims

A federated Claim proposed for operational classification is subject to trust-gated learning like any Claim from open input (ADD chapter 7, `07-epistemic-and-trust-runtime.md`, section 7.6): the model-service obtains the gating weight `g` for the claimant and, for relayed testimony, for the relaying peer, and records the Claim as operational only if the weight passes the policy threshold. Otherwise the Claim is recorded as ephemeral and expires unless corroborated or promoted (Ontology chapter 7, section 7.9.4). An unknown peer's offers (`g = 0`) therefore never outlive their day unless something else supports them. Claims arriving as foundational are never accepted as foundational: classification is the receiver's decision, and consolidation needs local evidence and, by default, reviewer approval.

## 4.5 Distributed discovery

### 4.5.1 Asking peers to help with a Gap

When the discovery-service plans an Investigation for a Gap (Ontology chapter 5, section 5.5.2), one available Method is to ask peers. It is registered as the Method `federated-query` (by `MethodRegistered`, a catalogue extension rather than an ontology change): family `social`; preconditions "an agreement in force with at least one peer covering the Gap's domain" and "the Gap is disclosable"; effect "testimony and document evidence on the target Claims"; evidence kind `testimony` (with `document` where the receiver can verify references); cost mainly `elapsed` (hours to days), with no attention or intrusion cost to any person. Its planning cost is divided by the projected probability of method trust in the domain, as for any Method, so a DLA whose peers have been unhelpful in a domain learns to ask them less.

Only some Gaps are disclosable. `missing-claim`, `low-confidence`, `contested`, `contradiction`, `coverage` and non-personal `unexplained-observation` Gaps may be sent if their scope elements are public. `learner-prerequisite`, `misconception`, `self-knowledge` and any Gap whose scope includes a person are never sent: they describe people or the DLA's internal state. The policy-service decides, as for any outbound element.

### 4.5.2 The request and its responses

```json
{
  "gap": {
    "origin_id": "dla.pat-01/gap/0000032007",
    "kind": "low-confidence",
    "domain": {"id": "dla.pat-01/concept/0000001290", "label": "learning-science"},
    "targets": [{"content_hash": "c7d1...4e88", "text": "Retrieval practice improves long-term retention more than restudying.",
                 "current_uncertainty_band": "high"}],
    "helpful_evidence": {"kinds": ["document", "experiment"], "min_items": 2, "prefer": "primary studies"},
    "not_needed": ["testimony without references"]
  },
  "respond_by": 1796900000000,
  "hop_limit": 1,
  "reply_mode": "via-forwarder"
}
```

The request states the current uncertainty only as a band, not an opinion, because the receiver has no use for the requester's number and it would invite anchoring. Responses are `gap.help_response` messages carrying Claims in the `claim.share` structure, or `{"no_relevant_knowledge": true}`, which is useful too: a peer with relevant domain trust that knows nothing relevant is weak evidence that the Gap is not trivially closable.

At the requester, each response becomes Claim and Evidence proposals as in section 4.4, and the Investigation step completes when `respond_by` passes or enough evidence has arrived (`InvestigationStepCompleted`). Method trust feedback then follows the ordinary rule (Ontology chapter 5, section 5.4.3): if the peers' evidence pointed towards the eventual resolution, `federated-query` gains trust in that domain, and each responding peer gains ability evidence in the domain for its Claims' fate.

At the receiver, a help request becomes an agenda item for its discovery-service, prioritised under the receiver's own Goals. A receiver is never obliged to answer, and a peer that asks often and helps rarely will find, through the receiver's benevolence trust in it, that its requests are scheduled late.

### 4.5.3 Forwarding

With `hop_limit` 1, a receiver that cannot help may forward the request to its own peers whose agreements permit forwarding. It wraps the original signed request in a `gap.help_request` of its own, adding `"forwarded": {"original": <original envelope>, "by": "<its pin>"}`, and decrements the hop limit. With `reply_mode: via-forwarder`, second-hop responses come back to the forwarder, which relays them to the requester as its own `gap.help_response` with the original responses embedded and still signed by their authors. The requester can verify each embedded response's signature even though it has no agreement with its author, and weighs it by trust derived through the forwarder (propagated, with the forwarder as recommender; Ontology chapter 4, section 4.6.2). The second-hop peer never learns the requester's identity unless the requester chose `reply_mode: direct`. Forwarding never exceeds the requester's hop limit, and the forwarder's agenda bears its cost.

## 4.6 Idempotency and ordering across DLAs

There is no shared log and no global order between DLAs (Chapter 1, section 1.3.1). Within each DLA, the sequencer gives a total order to everything recorded, including `FederatedMessageReceived` events. Between DLAs, the protocol provides de-duplication, gap detection and causal dependencies, which is all the federation needs.

### 4.6.1 De-duplication

`msg_id` is unique and stable across retries: a retry sends the identical bytes, with the same identifier and signature. The receiving gateway keeps a projection of `(sender pin, msg_id)` pairs from its own `FederatedMessageReceived` events, rebuilt on replay like any projection. A message whose pair is present is a duplicate: the gateway sends the original `receipt` again and does nothing else. Downstream services are idempotent by event identifier anyway (suite design decision 2), so even a duplicate that slipped through would not double-count, but de-duplication at the gateway stops duplicates being recorded as fresh observations.

### 4.6.2 Gap and replay detection

`peer_seq` increases by one for each new message from a sender to a recipient. The receiver tracks the highest contiguous `peer_seq` received from each peer and a window of the last 1,024 above it. A message with a `peer_seq` below the window, or already in it, is a replay or duplicate. A gap in the sequence (412 arrives after 410) is normal under retries and relays; the receiver processes 412 and keeps the gap open. Gaps that stay open beyond a timeout are reported in receipts, so the sender can see what was lost and resend. Ordering by `peer_seq` is not required for processing, because almost every message type is independent of the others.

### 4.6.3 Causal dependencies

Where order matters, the sender states it in `depends_on`. A `claim.share` that answers a request lists nothing (its `in_reply_to` is enough). A correction notice lists the `msg_id` of the message it corrects. A receiver holds a message whose dependencies it has not processed, for up to the message's expiry, then processes it with the dependency recorded as missing and asks for it in its receipt.

Two rules override dependency order because their safe outcome does not depend on order:

- **Revocations dominate** (Chapter 2, section 2.8.1). A revocation that arrives before its attestation leaves a tombstone; the later attestation is recorded and treated as revoked.
- **Erasure and grant-revocation notices apply immediately** to whatever the receiver holds, and to anything that arrives later under the same grant.

### 4.6.4 Why no global order is needed

Federation messages are statements to be weighed, and every weighing operation the receiver performs is order-insensitive in the ways that matter: cumulative fusion of evidence is commutative (adding evidence weights), trust evidence accumulates by addition before decay, and decay is applied by elapsed periods from recorded times. The only order-sensitive cases are an attestation and its revocation, and an element and its correction, both handled above. A global order across DLAs would need consensus machinery for no gain (Chapter 7, section 7.6).

## 4.7 Failure handling

**Table 4.2: Failures and responses.**

| Failure | Detected by | Response | Trust consequence |
|---------|-------------|----------|-------------------|
| Peer unreachable | transport error, timeout | The agenda-service schedules retries with exponential backoff (1, 2, 4 minutes ... capped at 6 hours) until the message expires; then the delivery projection marks it failed and the reviewer console lists it. Revocations and notices are retried until the agreement ends, with a longer cap. | `TrustObserved` negative, availability domain, only for receipts overdue beyond the agreement's stated time, never for a single timeout. |
| Bridge returns overloaded | HTTP 503 or 429 | Retry later, honouring any stated delay. | none |
| Malformed message, bad canonical form | check 1 | Reject; record metadata and hash only; `error` reply where the sender is identifiable. | none (cannot be attributed before the signature check) |
| Invalid signature | check 5 | Reject; record metadata and hash. | none against the claimed sender, since anyone can put another's name on a message; rate-limit the transport source. |
| Unknown key epoch | check 4 | Fetch the sender's transitions from its endpoint; hold the message; verify; then continue. | none |
| Key revoked before `sent_at` | check 5 | Reject; record. | flagged to the reviewer: either a compromise in progress or a stale sender. |
| Expired, or from the future | check 7 | Reject; `error` with code `expired` or `clock-skew`. | none, unless repeated (clock discipline is an integrity matter in the `federation-peer` role). |
| Out of agreement scope | check 9 | Reject; `error` with code `out-of-scope`. | integrity negative if repeated after error replies. |
| Rate limit exceeded | check 9 | Reject with `error` code `rate-limited`; hold nothing. | integrity negative if persistent. |
| Body fails schema | check 10 | Reject; `error` with the schema path. | none for the first; repeated failures suggest an incompatible implementation. |
| Gateway crashes mid-processing | restart | `FederatedMessageReceived` is recorded before any proposal is emitted. On restart, the gateway replays to the head and finds received messages whose proposals are not yet recorded, and emits them; proposals are idempotent by causation. | none |
| Sender crashes after signing, before sending | restart | `FederatedMessageSent` is recorded when the message is signed and queued. The delivery projection shows it unsent; the gateway sends the stored bytes. | none |
| Evidence reference does not match | model-service check | `EvidenceRejected` for the item. | integrity negative (Chapter 2, section 2.6.3). |
| Peer sends contradictory Claims | reflection-service | Ordinary contradiction handling; both are the peer's Claims. | ability evidence follows resolution. |

Two principles run through the table. **A failure can be held against a peer only when it is attributable to that peer**: nothing before signature verification is, and transient transport failures are nobody's fault. **No failure causes a state change other than a recorded rejection and trust evidence about the sender**, which is the isolation acceptance criterion for phase 7 (ADD chapter 13, `13-roadmap.md`, section 13.9).

## 4.8 The transport bridge

### 4.8.1 The constraint

PatLang has a TLS 1.3 client and server, but a server handshake takes about 3 seconds (Volume 6, GAP-28), so the DLA terminates TLS at its bridge (ADD chapter 1, constraint C3; ADR-019). A listener binds 127.0.0.1 unless the program declares `tcp_allow_incoming()` and makes it with `tcp_listen_incoming(port)`; such a listener takes plain TCP connections from other machines, and `tcp_disallow_incoming()` withdraws the permission. A program that declares `tcp_allow_remote()` can connect out to other hosts, resolve names (`dns_resolve`), and so make outbound HTTPS connections with the TLS client (PatLang `docs/spec/values-and-memory.md`, section on TCP). Federation traffic therefore splits:

- **Outbound** messages go directly from the federation-gateway, which declares `tcp_allow_remote()`, over the TLS client to the peer's inbox URL or to a relay, verifying the server's certificate against the system's roots. No bridge is involved. `self_hosting/lib/http_client.patlang` sends the HTTPS `POST` with a body over the TLS client (Volume 6, chapter 8, section 8.7.3).
- **Inbound** messages arrive through the **transport bridge**, a TLS-terminating reverse proxy on the DLA's host that forwards to the gateway's localhost port (ADD chapter 12, `12-deployment.md`, section 12.5.4). The gateway could take connections from other machines itself, and could terminate TLS on them with PatLang's server, but not at an acceptable cost (OQ-15 in ADD chapter 14). Section 4.8.5 gives the conditions under which a DLA may instead take inbound messages directly, once every message body is sealed end to end.

The TLS client has no client-certificate support, so mutual TLS between DLAs is not available. It is not needed: DLAs authenticate each other by the signatures on every message, which is stronger than a transport credential because it survives relays and is recorded with the message.

### 4.8.2 Bridge design

**Figure 4.1: Transport bridge, direct and relayed paths.**

```mermaid
flowchart LR
    subgraph HostB["dla.ben-01 host"]
        GB[federation-gateway<br/>tcp_allow_remote, TLS client]
    end
    subgraph HostP["dla.pat-01 host"]
        PX[transport bridge<br/>TLS 1.3 server, public address<br/>path and size filter, rate limit]
        GP[federation-gateway<br/>127.0.0.1:9471]
        PM[port marshal 9400]
        GP -. registers 'federation' .-> PM
        PX -->|HTTP to 127.0.0.1:9471| GP
        GP -->|outbound TLS| OUT((internet))
    end
    subgraph Relay["relay service"]
        RL[store and forward<br/>mailboxes by pin]
    end
    subgraph Laptop["dla.reading-cop-01 laptop, no public address"]
        GR[federation-gateway<br/>outbound only]
    end
    GB -->|HTTPS POST /dla/v1/inbox| PX
    GB -->|HTTPS POST deposit| RL
    GR -->|HTTPS GET collect, signed challenge| RL
    GR -->|HTTPS POST /dla/v1/inbox| PX
```

The figure shows both paths. On the direct path, `dla.ben-01`'s gateway posts to `dla.pat-01`'s public inbox URL; the bridge terminates TLS and forwards the request to the gateway on 127.0.0.1. On the relayed path, a DLA without a public address (the reading group's DLA on a laptop) never accepts connections at all: senders deposit messages for it at a relay, and its gateway collects them by outbound connections. Every DLA can send directly; only DLAs that want inbound delivery need a bridge.

**Bridge requirements.** The bridge is off-the-shelf software (a reverse proxy such as nginx, Caddy or HAProxy, or a TLS tunnel such as stunnel), configured as follows:

- TLS 1.3 with a certificate for the DLA's federation host name, from a public or institutional authority;
- one path forwarded (`/dla/v1/inbox`, `POST` only) plus the public identity document and revocation list (`GET`); everything else refused;
- request body limit 256 KiB, matching the gateway's limit;
- rate limiting per source address, as a first line against floods before any signature work is spent;
- forwarding to the fixed localhost port the gateway listens on (9471 by default). The gateway also registers the name `federation` with the port marshal on 9400 so that local tools (the supervisor, the audit-service) find it by name; the bridge cannot speak the port marshal's protocol, which is why the inbox port is fixed;
- the source address passed in a header, used only for rate limiting and abuse reports, never as identity;
- access logs kept for the bridge connection records the audit trail requires (ADD chapter 11, section 11.7.4).

The bridge authenticates nobody at the application level for federation (it does for learners and reviewers on other paths, ADD chapter 12, section 12.5.2). It does not need to: every message is checked by signature at the gateway, and an unauthenticated flood is stopped by the bridge's rate limits and the gateway's cheap early checks before the expensive signature check.

**HTTP framing.** A message is posted as `Content-Type: application/json` with the canonical envelope as the body. The gateway answers `202 Accepted` with a `receipt` body (status `received`) once the message passes verification and is recorded, `400` with an `error` body for rejections attributable to a verified sender, and `400` with no body otherwise. PatLang has an HTTP client library but no server-side request parsing; the gateway's minimal HTTP/1.1 handling is part of GAP-04.

### 4.8.3 Relays

A relay is a store-and-forward service with one mailbox per recipient pin. Senders deposit signed (and, for personal payloads, encrypted) envelopes; recipients collect them. To collect, a recipient proves it holds the key for the mailbox's pin by signing a relay-issued challenge, the same pattern as `peer.proof`. The relay can read envelope headers (it must, to route), but it cannot alter a message without breaking its signature and cannot read encrypted bodies. Its powers are to delay, drop or reveal traffic patterns. Delay and drop are visible through `peer_seq` gaps and missing receipts. Traffic patterns (who writes to whom, how often) are metadata a relay inevitably sees, which is a reason to prefer direct delivery where possible and to choose a relay operator under a processor agreement (Chapter 3, section 3.7.1).

A relay can be a PatLang program behind its own bridge, a PatLang program taking sealed deposits on its own incoming listener (section 4.8.5), or a third-party service. The DLA does not trust it beyond availability, and records it as an Organisation trustee in the `federation-peer` role so that its reliability is evidenced like anything else.

### 4.8.4 End-to-end encryption

Public Claims need no confidentiality. Personal payloads (anything sent under a grant), notices about people, and every message through a relay are encrypted end to end, so that neither the bridge operator (who sees plaintext after TLS termination on the receiving host, though that host is the recipient's own) nor a relay can read them.

Each side derives an X25519 key for the peer relationship from its installation seed (Chapter 2, section 2.2.2) and sends its public half in `policy.statement`, where the operational key's signature authenticates it (section 4.3.3). From the X25519 shared secret, each side derives two directional keys with HKDF-SHA-256 (info strings naming the two pins and the direction), and encrypts each body with ChaCha20-Poly1305. The nonce is the 96-bit encoding of `peer_seq`, which is unique per direction per key, so no randomness is needed; retries resend identical ciphertext. The associated data is the SHA-256 of the canonical envelope without `body` and `sig`, which binds the ciphertext to its envelope. The encrypted body is `{"ct": "<base64>"}`, and `body_hash` covers it. Keys are rotated with each agreement renewal.

PatLang provides the three primitives, all on modints and passing the constant-time check: X25519 in the `curve25519` package, HKDF-SHA-256 in the `tls` package (`tls_hkdf_extract`, `tls_hkdf_expand`), and ChaCha20-Poly1305 in the `aead` package (Volume 6, GAP-08, closed). Sealing costs about 5 ms and 60 to 80 µs a byte (GAP-27): about 0.1 seconds for a typical body of 1 to 2 KB, and 15 to 20 seconds at the 256 KiB limit. Until a DLA's gateway seals bodies, personal payloads are not sent to peers through a relay, and travel only over the TLS path through the receiver's bridge.

### 4.8.5 Direct inbound delivery

Once end-to-end encryption is in place, a DLA may take inbound messages on the federation-gateway's own listener instead of through a bridge. The gateway declares `tcp_allow_incoming()` and listens with `tcp_listen_incoming` on the port its deployment configuration names. This removes the only non-PatLang component from a federation-only deployment. It is permitted under five conditions:

1. **Every body is sealed.** On a direct inbox, every message body is encrypted as in section 4.8.4, public Claims included, and the gateway rejects an unsealed body before parsing it. A network observer then sees what a relay sees: envelope headers, sizes and timing.
2. **The inbox is advertised as direct.** The `endpoint` object of `peer.hello` (section 4.3.1) and of the public identity document gives the inbox as an `http` URL with `"sealed_only": true`, which the sender's signature covers. A sender posts to it over plain HTTP only if the flag is present, and otherwise uses HTTPS as before.
3. **The gateway does the bridge's filtering.** It accepts only `POST /dla/v1/inbox` and the two public `GET` documents. It applies the 256 KiB body limit while reading, and rate-limits per source address before any signature work. It closes a connection that has not completed a request within 10 seconds.
4. **The declaration is reversible at once.** During an incident the gateway calls `tcp_disallow_incoming()`, which refuses further connections from other machines while loopback tools keep working (ADD chapter 11, section 11.3.1).
5. **The choice is recorded.** Switching an inbox between bridged and direct is a configuration change made by the owner and recorded in the audit trail. It is announced to peers by an updated public identity document and in the `endpoint` of the next `peer.hello`.

A learner-facing interface is never served this way: browsers need TLS, which the bridge provides (ADR-019; GAP-28).

## 4.9 Versioning

The `fed` field carries `MAJOR.MINOR`. Peers list supported versions in `peer.hello` and use the highest common one (Chapter 2, section 2.5.2), recorded in the agreement.

- **Minor versions add.** A new optional field, a new message type, a new notice kind or error code. A receiver ignores fields it does not know (they are still covered by the signature, so they cannot be injected), and refuses a message type it does not know with `error` code `type-unsupported`. New message types are only sent to peers whose agreed minor version includes them.
- **Major versions break.** A changed canonical form, signature digest or envelope field meaning. Peers support at least the current and previous major version during a transition period of 12 months, and renegotiate agreements to move.
- **Schemas are registered.** Each message type's schema version is registered in the DLA's own log (`SchemaVersionRegistered`) when the gateway adopts it, so replay knows which schema applied to a recorded message (ADD chapter 6, `06-event-architecture.md`, section 6.10).
- **Record formats are versioned separately.** The identity records carry their own version (`record patlang-genesis 1`), governed by the trust package.

## 4.10 Summary

Every federation message is a canonical JSON envelope signed by the sender's operational key, identified by the sender's own event identifier, and recorded once at each end as `FederatedMessageSent` and `FederatedMessageReceived`. Claims travel by reference, with content hashes, original attribution and evidence references; the receiver verifies what it can, takes the rest on the peer's testimony, and computes its own confidence, never importing the sender's. Gaps that describe no person can be shared for distributed discovery, with forwarding under a hop limit. De-duplication by message identifier, per-peer sequence numbers and explicit dependencies replace any need for a global order, with revocations and erasures applied whatever the order. Outbound traffic goes straight out over PatLang's TLS client; inbound traffic arrives through a TLS-terminating bridge or is collected from a relay; signatures and end-to-end encryption make both untrusted for anything but delivery.
