# Chapter 2: Peer Identity, Discovery and Trust Negotiation

Before two DLAs can exchange anything, each must be able to tell who the other is, find it, and decide how far to trust it and in what. This chapter specifies DLA identity (names, keys, and the signed records that bind them over time), how peers find each other, the trust negotiation protocol message by message, how initial trust for a new peer is set, how trust in peers is held per domain and facet, and how attestations are issued and revoked. Revocations get a section of their own because they are the federation's high-stakes events.

## 2.1 What a DLA's identity consists of

A DLA's identity has three layers, each answering a different question.

**The DLA identifier** (`dla.pat-01`) answers "what do people call it?". It is the human-readable name fixed when the instance is initialised, and the prefix of every identifier the instance creates (conventions, section 2.1). It is chosen by the owner and is unique within the owner's world, but nothing makes it globally unique: two unrelated owners could both name a DLA `dla.reading-cop-01`. The identifier is therefore a label, never proof of identity.

**The identity pin** answers "which DLA, exactly?". It is the SHA-256 hash of the DLA's genesis record (section 2.3), written as 64 lower-case hex digits. The genesis record names the DLA's first set of public keys, so the pin commits to them, and every later key change is a signed transition traceable back to the genesis. A peer that knows a DLA's pin can verify any of its signatures, through any number of key rotations, without trusting anyone new. This is the same model PatLang uses for package publishers: "the SHA-256 hash of that record identifies the group for good. This hash is what you pin" (PatLang `packages/README.md`).

**The current key view** answers "which key signs for it now?". It is the membership view at the DLA's current epoch: the public keys, their slots and the quorum needed for identity decisions. Ordinary federation messages are signed by the operational key named in the current view; identity changes are signed by a quorum (section 2.3.2).

In a peer's model, a DLA is a DLA entity (Ontology chapter 2, section 2.1.2) with these fields populated:

| Field | Value for `dla.reading-cop-01` as held by `dla.pat-01` |
|-------|-----------|
| `id` | `dla.pat-01/dla/0000018450` (local identifier, from the `PeerDiscovered` event) |
| `dla_id` | `dla.reading-cop-01` |
| `is_self` | false |
| `owner` | `dla.pat-01/person/0000000377` (Rowan, who operates it for the reading group) |
| `endpoint` | the federation endpoint (Chapter 4, section 4.8) |
| `public_key` | the current operational Ed25519 public key |
| `external_refs` | `[("dla-pin", "<64 hex digits>"), ("dla-epoch", "2")]` |

Local records about a peer are keyed by its pin, not its name. If a second DLA calling itself `dla.reading-cop-01` appears with a different pin, it is a different DLA entity, and the interaction-service shows both with a warning that their names collide.

### 2.1.1 The self entity's identity

A DLA's own identity is recorded the same way, on its self entity `<dla-id>/dla/0000000001`, created by `EventLogInitialised` (Ontology chapter 2, section 2.1.2). The genesis record is made when the federation-gateway is installed, from the external seeds supplied at that installation (section 2.2.2). For an instance installed with federation enabled, that is the same act as installing the DLA; for an instance that has run alone, it is the moment the owner first prepares it for federation (phase P7). The federation-gateway records the genesis in its own log (`IdentityTransitionRecorded`, section 2.3.3), and the identity-service, which owns the self element (Volume 5, README, Additions), records the pin in the self entity's `external_refs` with `IdentityRevised`. Because a DLA can run for years before federating, the identity layer is deliberately separable from the event log's start: a DLA's log can begin long before its keys exist.

## 2.2 Keys

### 2.2.1 Key types and roles

PatLang's `packages/curve25519` provides Ed25519 signatures (RFC 8032) and X25519 key agreement (RFC 7748), implemented on modints so that key making and signing pass PatLang's constant-time check. The DLA uses them as follows.

| Key | Algorithm | Held by | Used for |
|-----|-----------|---------|----------|
| Operational signing key (slot 1) | Ed25519 | the federation-gateway's host | signing federation message envelopes, attestations, revocations, receipts |
| Owner recovery key (slot 2) | Ed25519 | the owner, offline | co-signing identity transitions (rotation, exclusion) |
| Reviewer recovery key (slot 3) | Ed25519 | the human reviewer or a second custodian, offline | co-signing identity transitions when the owner's or the operational key is lost or compromised |
| Session key-agreement key | X25519 | the federation-gateway, per peer agreement | deriving keys for end-to-end payload encryption through relays (Chapter 4, section 4.8.4) |

The three Ed25519 keys form the DLA's identity view with quorum `majority` (two of three). Federation messages are not group decisions, so the operational key signs them alone. Identity changes are group decisions, so they need two signatures. The arrangement means that loss of any one key is recoverable, and compromise of the operational key alone cannot be used to lock the owner out: the attacker cannot reach a quorum for a transition without a second key.

A personal DLA whose owner does not want a reviewer custodian may use a two-key view (operational and owner) with quorum 2. That loses recoverability from the loss of either key, and the federation-gateway's setup procedure says so before accepting it.

### 2.2.2 Key material from external seeds

Key material is made outside the event log, in an installation ceremony. This does not affect deterministic replay, because no identifier or opinion depends on key material: element and event identifiers come from sequence numbers (ADR-015), and keys enter the log only as public keys inside signed records.

An Ed25519 key is made from a 32-byte secret seed, and the seed must be unpredictable. The DLA uses PatLang's random source for secrets only (ADD chapter 1, `01-introduction.md`, constraint C2; section 2.2.4), so **the canonical source of all key material is a seed created at installation**: 32 bytes drawn with `random_bytes` (or, where the owner prefers, generated by a hardware token and imported once). The ADD's roadmap lists this external seeding as part of instance key management in phase P7 (ADD chapter 13, section 13.9), and its gap summary records it as the interim answer to the missing random source (ADD chapter 14, section 14.2).

**Who supplies which seed.** Three seeds are supplied at installation, one for each slot of the identity view, by the people who will hold the keys:

- the **installation seed**, supplied by the owner on the DLA host, from which the operational signing key (slot 1), the per-peer key-agreement keys and the generator seed are all derived;
- the **owner recovery seed** (slot 2), generated by the owner on a separate machine or token and never placed on the DLA host;
- the **reviewer recovery seed** (slot 3), generated likewise by the reviewer or second custodian.

The recovery seeds are deliberately independent of the installation seed. If they were derived from it, anyone who compromised the host would hold all three keys, and the quorum rule of section 2.2.1 would protect nothing. Only their public keys reach the host, to be written into the epoch-0 view.

**Generating a seed outside PatLang.** Each holder generates 32 bytes with an operating-system generator:

- on Windows, in PowerShell: `$b = [byte[]]::new(32); [System.Security.Cryptography.RandomNumberGenerator]::Fill($b); ($b | ForEach-Object { $_.ToString('x2') }) -join ''`;
- on Linux: `head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n'`;
- or a hardware security token's generator, for institutional deployments.

The 64 hex digits are checked by the import procedure: exactly 64 lower-case hex digits; not all one digit; not one of the published test vectors or documentation examples (RFC 8032's seeds and the example seed below are on a deny list, so that a seed copied from documentation is refused). The ceremony prints public keys, never seeds, and records nothing in the event log except, later, the genesis or transition record that contains the public keys.

**Deriving keys from the installation seed.** Each key derived from the installation seed is an HMAC-SHA-256 of a fixed label under the seed, using the `sha256` package's `hmac_sha256`. The label names the purpose, the slot and the epoch, so that each derived key is distinct and none can be computed from another: the operational key at epoch 0 is derived under the label `dla-key/ed25519/slot-1/epoch-0`; a per-peer X25519 key-agreement key under `dla-key/x25519/<peer pin>/<agreement number>`; the generator seed under `dla-drbg/v1`. Derivation is a one-way function of a secret, so a derived key reveals nothing about the installation seed or about its siblings.

**The seeded generator for nonces and other draws.** The federation protocol needs unpredictable values besides keys: nonces for key-possession proofs (section 2.5.2), masks for secret sharing (Chapter 3, section 3.8.2), and noise draws for differential privacy (Chapter 3, section 3.8.1). They come from a deterministic random bit generator keyed by the generator seed. Each output block is `HMAC-SHA-256(generator_seed, purpose ‖ counter)`, where `purpose` is a short label (`peer.hello-nonce`, `smpc-mask`, `dp-noise`) and `counter` is a 64-bit big-endian count. The counter is persisted in the key directory, and the persisted value is advanced *before* a block is used, so a crash can skip a block but never reuse one. The outputs are unpredictable to anyone who does not hold the generator seed, which is all the protocol requires of them. They are not reproducible from the event log, and need not be: a nonce is used once and discarded, and any drawn value that matters later (a released noisy statistic, for instance) is recorded in the log at the moment it is drawn (Chapter 3, section 3.8.1). A vetted generator construction with reseeding belongs in PatLang's libraries rather than in the DLA (GAP-14).

The following program carries out the derivations from a documentation example seed: the epoch-0 operational public key, and generator blocks for two counter values and two purposes.

```patlang
include "D:/PatLang/packages/trust/trust.patlang"

# Installation seed: in a real DLA, 32 bytes generated outside PatLang and
# imported once at installation. This fixed value is a documentation example.
let installation_seed = hex_to_bytes("4f1c7a9e2b6d03f58c1e7a4b9d2f60c83e5a17b4d9c2f06e8a3b5d71c4e9f20a")

make a function called derive takes seed, label returns out
  return hmac_sha256(seed, utf8_encode(label))
end

# An 8-byte big-endian counter.
make a function called be8 takes n returns bytes
  let rev = []
  let i = 0
  while i < 8 do
    let b = n % 256
    let rev = list_push(rev, b)
    let n = (n - b) / 256
    let i = i + 1
  end
  let out = []
  let j = 7
  while j >= 0 do
    let out = list_push(out, rev[j])
    let j = j - 1
  end
  return out
end

make a function called concat takes a, b returns c
  let c = a
  let i = 0
  while i < list_len(b) do
    let c = list_push(c, b[i])
    let i = i + 1
  end
  return c
end

# Key material for the operational signing key at epoch 0.
let op_seed_hex = bytes_to_hex(derive(installation_seed, "dla-key/ed25519/slot-1/epoch-0"))
print("operational public key, epoch 0: " + tp_seed_public(op_seed_hex))

# Generator seed for nonces, masks and noise draws.
let gen_seed = derive(installation_seed, "dla-drbg/v1")

make a function called block takes gseed, purpose, counter returns out
  return hmac_sha256_hex(gseed, concat(utf8_encode(purpose), be8(counter)))
end

print("nonce, counter 41: " + block(gen_seed, "peer.hello-nonce", 41))
print("nonce, counter 42: " + block(gen_seed, "peer.hello-nonce", 42))
print("nonce, counter 42 again: " + block(gen_seed, "peer.hello-nonce", 42))
print("dp-noise, counter 42: " + block(gen_seed, "dp-noise", 42))
```

Run with `D:\PatLang\self_hosting\build\v2_interp.exe seeds.patlang < /dev/null` from Git Bash, it prints:

```
operational public key, epoch 0: ca26e0a7303e45280a1130f7aa2bcaa59a311219f34d682e96295b0ce45a31f1
nonce, counter 41: 2a5fff90be1688d4c4ad2a57646f2f1a9c70d95533b77fccdb4bf228572b2f05
nonce, counter 42: 44202d583c564c6ce26eba7bec173da5e3c6bdf702d55898b8d0d9f0b0174507
nonce, counter 42 again: 44202d583c564c6ce26eba7bec173da5e3c6bdf702d55898b8d0d9f0b0174507
dp-noise, counter 42: c398652a325950126e13abb94a938f187a16169ecf590deab7b2d10f9d797caf
```

The generator blocks agree with Python's `hmac` module computing the same HMACs, which checks the derivation independently of PatLang. Successive counters give unrelated blocks; the same counter and purpose give the same block, which is exactly why the counter must never be reused; and different purposes at the same counter give unrelated blocks, so a value drawn for noise cannot be predicted from a nonce sent in the clear.

**Rotation and recovery need fresh seeds.** Scheduled rotation of the operational key (section 2.3.2) uses a fresh external seed supplied at the rotation ceremony, treated as the installation seed for the new epoch: the new operational key is derived under `dla-key/ed25519/slot-1/epoch-<e>` and the generator is rekeyed from it, with its counter reset. Deriving the new key from the old installation seed would be simpler but would defeat the purpose of rotation, since anyone who had copied the old seed could compute every future key. The same applies, with more force, after a compromise: a host that has been compromised is assumed to have leaked its installation seed, so recovery always starts from a new external seed and new derived keys, admitted by a transition the recovery keys sign.

### 2.2.3 Storing keys

Keys live in the DLA's `data/keys/` directory, which only the event-service (for verification) and the federation-gateway (for signing) can read (ADD chapter 12, `12-deployment.md`, section 12.2). The DLA uses the trust package's key file format for compatibility: a file holding "the secret seed in plain hex, with no passphrase: anyone who reads it can sign releases as you" (PatLang `packages/README.md`). Operational requirements follow from that: recovery keys are never on the DLA host but kept offline (removable media in a safe, or a printed hex seed); keys are backed up separately and encrypted (ADD chapter 12, section 12.7); and no key appears in the event log, a snapshot, a projection or a log backup. The installation seed is the most valuable file of all, since every host-held key and the generator derive from it; it is held in `data/keys/` beside the derived operational key file, with the generator's persisted counter, and backed up with the same care as the keys. Restoring a host from backup restores the counter only to the backed-up value, so the restore procedure advances it by a margin larger than any number of blocks that could have been drawn since the backup (by default one million), which keeps the never-reuse rule of section 2.2.2 intact. A passphrase-protected or operating-system key store would be better; PatLang has neither yet (GAP-07).

### 2.2.4 Status of a runtime random source

PatLang's runtime specification and top-level README document `random_bytes(n)` as giving bytes from the system's random source, fit for a secret, and the interpreter provides it (the signals package already calls it). The DLA uses it for the installation seed and nothing else that is security-relevant: nonces, masks and noise still come from the seeded counter generator of section 2.2.2, so that each value is accounted for and never reused. Owner and reviewer recovery seeds are still generated off the host, because their purpose is to survive the loss of the host. Using `random_bytes` changes only where the installation seed's bytes come from: the derivations, the generator, the records and the protocol are unchanged, because every value the protocol draws is either a secret that never enters the log or a value recorded in the log at the moment it is drawn.

## 2.3 Identity records and key rotation

### 2.3.1 Genesis

A DLA's identity begins with two records in the trust package's format (PatLang `packages/trust`): an epoch-0 **view** listing the founding keys and the quorum, and a **genesis** record naming that view. The trust package's record form is printable ASCII, one `key value` field a line, with a single byte form so that a record's SHA-256 hash names it. The genesis must be signed by every founding key.

The trust package's records were designed for package publishers, and their `package` field accepts only lower-case letters, digits and underscores. A DLA identifier such as `dla.pat-01` is therefore written in the genesis in package-name form, `dla_pat_01`, with the mapping (dots and hyphens to underscores) fixed by the federation specification (Volume 5). A dedicated record kind would be cleaner; that is part of GAP-06.

The following program makes a one-key identity, signs the genesis, checks it with the trust package's own genesis check, and then signs and verifies a federation envelope digest. It uses a fixed seed (RFC 8032's first test vector) so that its output can be reproduced; a real DLA uses an externally generated seed (section 2.2.2), and a real view has three keys.

```patlang
include "D:/PatLang/packages/trust/trust.patlang"

# A fixed seed (RFC 8032 section 7.1, TEST 1) so the output is reproducible.
# A real DLA key is made once, outside the event log (section 2.2.2).
let seed_hex = "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"
let pub_hex = tp_seed_public(seed_hex)
print("public key: " + pub_hex)

# Epoch-0 view: one member, slot 1, quorum 1.
let vr = trust_write_view("", 0, "1", [[1, "ed25519", pub_hex]])
let view_bytes = vr[1]
let view_hash = sha256_hex(view_bytes)

# Genesis: the record's package field carries the DLA id in package-name form.
let gr = trust_write_genesis("dla_pat_01", view_hash, "2026-12-07")
let gen_bytes = gr[1]
let identity_pin = sha256_hex(gen_bytes)
print("identity pin (genesis hash): " + identity_pin)

let sr = trust_write_sigs([[1, tp_sign_hex(seed_hex, identity_pin)]])
let sig_bytes = sr[1]
let verify = trust_ed25519_verifier()
let check = trust_check_genesis(gen_bytes, sig_bytes, view_bytes, identity_pin, verify)
print("genesis check: " + check[0])

# Sign a federation envelope by its digest.
let envelope = "{\"type\":\"FederatedMessageSent\",\"from\":\"dla.pat-01\",\"to\":\"dla.reading-cop-01\",\"msg_seq\":17,\"body_hash\":\"0c1f\"}"
let digest = sha256_string_hex(envelope)
let sig = tp_sign_hex(seed_hex, digest)
print("envelope signature verifies: " + to_s(trust_ed25519_check("ed25519", pub_hex, digest, sig)))
let tampered = sha256_string_hex(envelope + " ")
print("tampered envelope verifies: " + to_s(trust_ed25519_check("ed25519", pub_hex, tampered, sig)))
```

Run with `D:\PatLang\self_hosting\build\v2_interp.exe identity.patlang < /dev/null` from Git Bash, it prints:

```
public key: d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a
identity pin (genesis hash): 3f63572b2f08fe3a4f8e8173db8d6a8f1ce3d22ae6bf48a03b0c0a71804ae4b0
genesis check: ok
envelope signature verifies: true
tampered envelope verifies: false
```

The public key matches RFC 8032's published value for that seed, which confirms the key derivation. The genesis check is the trust package's own: it confirms that the genesis is the pinned one, that it names the epoch-0 view, and that every founder signed it. The last two lines show the property the federation protocol depends on: a signature over an envelope's digest verifies, and any change to the envelope (here, one trailing space) makes it fail. The interpreted run takes about 17 seconds, almost all in Ed25519 arithmetic; the compiled federation-gateway is the performance target, and signing cost is one reason the protocol signs a digest of each message rather than verifying many small parts (Chapter 4, section 4.2.3).

### 2.3.2 Rotation and exclusion

Keys change for three reasons: scheduled rotation (the operational key is replaced every twelve months by default, limiting the exposure of any one key), custodian change (the reviewer changes, so slot 3's key changes), and compromise or loss. Each change is a **transition** record in the trust package's format, with fields `group` (the pin), `from-epoch`, `from-view`, `to-epoch`, `to-view`, `reason` (`admit`, `depart`, `exclude` or `rekey`), `subject`, optional `evidence` (for `exclude`) and optional `revoke-from`. A transition is valid when it starts from the epoch before it and is signed by a quorum of that epoch's members (PatLang `packages/README.md`, "What `pkg` checks").

| Event in the DLA's life | Transition | Signed by |
|---|---|---|
| Scheduled rotation of the operational key | `rekey`, subject slot 1 | slots 1 and 2 |
| Reviewer custodian changes | `rekey`, subject slot 3 | slots 2 and 3 (old key) |
| Operational key stolen | `exclude`, subject slot 1, `evidence` naming the incident, `revoke-from` the point of compromise; followed by `admit` of a new slot-1 key | slots 2 and 3 |
| Owner's recovery key lost | `exclude`, subject slot 2; then `admit` of a new key | slots 1 and 3 |

A peer that pinned the genesis follows the chain of transitions to the current view, exactly as a PatLang package consumer does, and refuses a chain that goes backwards (a log shorter than the highest epoch it has already seen for that DLA). The DLA publishes its full transition chain at its endpoint and includes its current epoch in every message envelope (Chapter 4, section 4.2), so a peer that sees an epoch higher than its own record knows to fetch the new transitions before trusting the signature.

`revoke-from` matters for federation more than for packages. When an operational key is excluded with `revoke-from`, every message, attestation and receipt signed by that key after the revocation point is void. Each peer's federation-gateway re-examines the attestations it accepted from that DLA in the window and emits `AttestationRevoked` locally for any that fall after the point (section 2.8.3). Messages already processed are not erased from the peer's log, which is append-only; their effects are withdrawn by new events, in the same way that rejected evidence stays in the log and contributes nothing (Ontology chapter 3, section 3.4.2).

The trust package checks transitions but its `pkg` tool cannot yet make them ("a group keeps its founding members", PatLang `packages/README.md`). The federation-gateway needs a transition-making function; this is part of GAP-06.

### 2.3.3 Recording identity changes locally

A DLA records its own identity changes in its own log by a federation-gateway event carrying the new record's bytes and hash. The canonical catalogue has no event for this. The README's Additions propose `IdentityTransitionRecorded`, emitted by the federation-gateway for its own transitions and for each peer transition it verifies, so that a DLA's log shows which key it believed a peer held at any sequence number. Without such an event, signature verification during replay would depend on records outside the log, which would break replay sovereignty (Chapter 1, section 1.3.2).

## 2.4 Peer discovery

Discovery is how a DLA comes to know that a peer exists, how to reach it, and what its pin is. The pin is the critical piece: the endpoint can be learned from anywhere, because a wrong endpoint fails verification, but the pin must come from somewhere the owner trusts. As PatLang's package documentation puts it, "a package cannot vouch for its own genesis hash"; the same holds for a DLA.

### 2.4.1 Discovery channels

| Channel | How the pin arrives | Initial standing |
|---------|---------------------|------------------|
| **Direct introduction** | The owners exchange pins through a channel they trust: in person, on an institutional web page, in a signed email. Rowan tells Pat the reading group's DLA pin at a seminar. | Strongest. The owner may assign initial trust (section 2.6.1). |
| **Introduction by a trusted peer** | A peer the DLA already trusts sends a signed `peer.introduce` message containing the third DLA's pin, endpoint and the introducer's attestation (Chapter 4, section 4.3). | Attested: weighed by recommender trust in the introducer. |
| **Community hub directory** | A hub DLA publishes, to its member DLAs, the pins of members who have agreed to be listed. | Attested by the hub. |
| **Well-known endpoint document** | The DLA's host publishes a signed identity document (the genesis, the transition chain and the endpoint) at a fixed path on its web host. | The document proves key continuity but not that the host is the one the owner meant; pin on first use only. |
| **First contact** | An unknown DLA sends `peer.hello`. | Unknown. Trust `(0, 0, 1)`, gating weight 0; nothing beyond public material is shared until the owner or policy decides otherwise. |

**Pinning on first use** (the analogue of `pkg install --pin-first-use`) records the pin of whichever DLA answers first at an endpoint. It catches any later substitution and nothing before it. The federation-gateway accepts it only when the owner's policy allows, and marks the peer `pin_basis: first-use` so that the interaction-service can show it and the trust-service weighs it as weaker evidence of identity.

### 2.4.2 What discovery records

When a peer becomes known, the federation-gateway emits `PeerDiscovered`, which creates the peer's DLA entity. Its payload records the dla-id, pin, epoch and view hash verified, endpoint, discovery channel, pin basis (`introduced`, `attested`, `directory`, `first-use`), and the event identifier of any introduction or attestation used. `PeerDiscovered` is a state-change event owned by the federation-gateway, preceded by the `FederatedMessageReceived` observation of whatever message revealed the peer (or, for a direct introduction, by the owner's instruction through the interaction-service).

Discovery does not imply negotiation. A DLA may know of many peers and federate with few. Discovered peers with no agreement can receive only public Claims in response to explicit requests, and their messages contribute nothing to learned updates until trust is earned.

## 2.5 The trust negotiation protocol

Trust negotiation is the exchange through which two DLAs that know each other's pins prove possession of their keys, state their policies, propose the scope of their federation, present any attestations, and reach (or fail to reach) an agreement. It never transfers trust: each side computes its own trust in the other from evidence it accepts, and the protocol only supplies that evidence and records the terms.

### 2.5.1 Message sequence

**Figure 2.1: Trust negotiation between `dla.pat-01` and `dla.reading-cop-01`.**

```mermaid
sequenceDiagram
    autonumber
    participant PO as Pat (owner)
    participant P as dla.pat-01 federation-gateway
    participant R as dla.reading-cop-01 federation-gateway
    participant RO as Rowan (owner)
    PO->>P: pin of dla.reading-cop-01 (direct introduction)
    P->>R: peer.hello (pin, epoch, view, versions, nonce_P)
    R->>R: verify chain to pin if pinned, else per policy
    R->>P: peer.hello (pin, epoch, view, versions, nonce_R, sig over nonce_P)
    P->>P: verify chain to pin; verify sig over nonce_P
    P->>R: peer.proof (sig over nonce_R)
    Note over P,R: both record PeerDiscovered
    P->>R: policy.statement (domains, classes offered, retention, purposes, controller)
    R->>P: policy.statement
    P->>R: trust.propose (scope, message types, rate limits, attestations held)
    R->>RO: owner approval needed (new agreement)
    RO->>R: approve with narrower scope
    R->>P: trust.counter (narrowed scope)
    P->>P: policy check of counter-proposal
    P->>R: trust.accept (agreement hash)
    R->>P: trust.accept (agreement hash)
    Note over P,R: both record PeerTrustNegotiated with the agreement and local initial trust
```

The figure shows the full sequence for a new agreement in which one owner narrows the scope. Steps 1 to 6 establish identity, steps 7 and 8 exchange policies, and steps 9 to 15 negotiate the agreement. The prose below walks through each phase.

### 2.5.2 Phase 1: identity and key possession (steps 1–6)

`peer.hello` carries the sender's dla-id, pin, current epoch, current view hash, the transition chain (or the part the recipient is missing, if it has said which epoch it holds), the federation protocol versions supported, and a fresh nonce: 32 bytes from the generator of section 2.2.2, written in hex. The receiver verifies the transition chain against the pin it holds. If it holds no pin for the sender, it applies its discovery policy (refuse, or pin on first use). It replies with its own `peer.hello`, which also carries a signature over the first nonce. The initiator verifies that signature with the responder's current operational key and answers with `peer.proof`, its signature over the responder's nonce.

The nonces make the proof fresh: a recorded `peer.hello` from last month cannot be replayed to impersonate a DLA whose key has since been rotated, because the replayer cannot sign today's nonce. Both sides now know that the other holds the operational key named in a view that chains to the pin. Each records `PeerDiscovered` if it had not already.

Protocol version is settled here: each side lists the versions it supports, and both use the highest version both support (Chapter 4, section 4.9). If there is none, each sends `error` with code `version-unsupported` and the exchange ends.

### 2.5.3 Phase 2: policy statements (steps 7–8)

Each side sends a `policy.statement`: a signed summary of how it will treat what it receives. It states:

- the domains (Concepts or Roles) it wants to exchange Claims in;
- the disclosure classes it is prepared to offer (`public`, and `community` for named communities);
- the granularities it supports for personal data under grants (claim, summary, statistic);
- its retention commitments for received material (for example "federated public Claims retained while referenced, then two years"; "personal data received under grant deleted at grant expiry or erasure notice");
- the purposes for which it will use received personal data;
- the controller (the person or Organisation responsible for it under data protection law) and contact route;
- whether it forwards messages for others, and its hop limit;
- whether it uses external language-model APIs, and if so that federated personal data is never sent to them without the data subject's consent (ADR-010);
- its rate limits.

A policy statement is a set of commitments, not proof of behaviour. Its value is that it makes later behaviour checkable: a peer that commits to preserving attribution and then strips it has broken a stated commitment, which is integrity evidence (section 2.6.3). The receiving DLA records the statement as a set of norm Claims with the peer as claimant (modality `norm`), so they can be cited in Activities' `rules` and in integrity assessments.

### 2.5.4 Phase 3: proposal, counter-proposal and acceptance (steps 9–15)

`trust.propose` states the agreement the initiator wants:

| Term | Example |
|------|---------|
| Scope: domains | `trust-systems`, `learning-science` |
| Scope: message types | `claim.offer`, `claim.request`, `gap.help_request`, `gap.help_response`, `attestation.issue`, `attestation.revoke` |
| Personal data | none, or named grant references |
| Rate limits | 200 messages a day each way; at most 20 `claim.offer` an hour |
| Forwarding | permitted with hop limit 1 |
| Duration | 12 months, renewable |
| Attestations presented | e.g. an attestation from `dla.ben-01` vouching for `dla.pat-01` in `recommender:learning-science` |

The recipient's policy-service checks the proposal against its owner's federation policy. Some proposals can be accepted automatically (public-only agreements in domains the owner has pre-approved, with a peer whose pin basis is `introduced`); others need the owner's approval, which the interaction-service requests. Here Rowan's policy requires owner approval for new agreements; Rowan approves but removes `learning-science`, since the reading group's DLA does not want to be a source in that domain. The responder sends `trust.counter` with the narrowed scope.

Either side may counter as often as it likes; each counter is a new proposal. Acceptance happens when both sides have sent `trust.accept` naming the hash of the same agreement text. The agreement's canonical serialisation is hashed, so both sides can show they accepted the identical terms. Either side may instead send `trust.decline` with a reason code (`scope-not-acceptable`, `owner-declined`, `insufficient-trust`, `policy-incompatible`); declining is not an error and records nothing negative about the peer.

On acceptance, each side's federation-gateway emits `PeerTrustNegotiated`, carrying the agreement hash, the agreed terms, the protocol version, and references to the trust events that set initial trust (section 2.6). Initial trust itself is recorded by the trust-service (`TrustAssigned`, `TrustPropagated`, or `TrustRevised` from attestation evidence), because only the trust-service owns Trust relations. `PeerTrustNegotiated` records that negotiation concluded and on what terms; it does not set an opinion.

### 2.5.5 What negotiation never does

Negotiation never copies one side's trust opinions into the other. It never grants access to personal data by itself: grant references in an agreement point to `DisclosureGranted` events made by the data subjects, and the agreement only records that those grants exist. It never obliges either side to accept any Claim. And it never creates a permanent relationship: agreements expire, can be renegotiated, and can be ended unilaterally (section 2.9).

## 2.6 Trust in peers

### 2.6.1 Initial trust for a new peer

A newly negotiated peer starts with whatever evidence its trustor has. There are three derivations available at the start (Ontology chapter 4, section 4.6), and they combine.

**Assigned.** If the owner introduced the peer directly and knows its operator, the owner may assign initial trust through the interaction-service, recorded as `TrustAssigned` with an attributable assigner and `u ≥ 0.1` (Ontology chapter 4, section 4.6.6). Pat knows Rowan and the reading group, and assigns `dla.pat-01`'s trust in `dla.reading-cop-01` in the general domain, integrity facet, at `(0.50, 0.00, 0.50)`. Assignment is converted to equivalent evidence weights (`r = W·b/u = 2`, `s = 0`) and will be confirmed or overturned by experience.

**Attested.** If the peer presents attestations from DLAs the trustor already trusts as recommenders, each attestation contributes recommender evidence, discounted by that trust. `dla.ben-01`, which `dla.pat-01` has federated with since the spring of 2026 (shortly after its genesis on 2026-03-02), attests that it trusts `dla.reading-cop-01` in `trust-systems`, ability facet, at `(0.70, 0.10, 0.20)`. `dla.pat-01`'s recommender trust in `dla.ben-01` for `recommender:trust-systems` is `(0.60, 0.10, 0.30)`. Discounting (Ontology chapter 1, section 1.5.3): `b = 0.60 × 0.70 = 0.42`, `d = 0.60 × 0.10 = 0.06`, `u = 0.10 + 0.30 + 0.60 × 0.20 = 0.52`. The attested estimate is `(0.42, 0.06, 0.52)`.

**Propagated.** If the trustor has no attestation but has peers who hold trust in the new peer, the trust-service may propagate along paths of up to three hops (Ontology chapter 4, section 4.6.2). Propagation in federation runs over attestations the trustor already holds; it never queries peers for their trust in a third party on the fly, because that would make every propagation a disclosure request.

**Gating weight.** What matters most for a new peer is how much it can influence what the trustor learns. The gating weight (Ontology chapter 4, section 4.9) is the belief mass of integrity-discounted ability trust. With integrity `(0.50, 0, 0.50)` and ability in `trust-systems` `(0.42, 0.06, 0.52)`:

```
ω_gate = (0.50, 0, 0.50) ⊗ (0.42, 0.06, 0.52)
b = 0.50 × 0.42 = 0.21     d = 0.50 × 0.06 = 0.03     u = 0 + 0.50 + 0.50 × 0.52 = 0.76
g = 0.21
```

Each contribution from the reading group's DLA to learned updates in `trust-systems` counts 0.21 of a trusted contribution. A peer that arrived by first contact, with no assignment or attestation, has `(0, 0, 1)` in both facets and `g = 0`: it can send public Claims, which are recorded with attribution, but nothing it says changes what `dla.pat-01` learns until it has earned committed positive evidence.

**After experience.** Three months later, `dla.pat-01` has checked ten Claims received from the peer in `trust-systems` and found nine corroborated and one refuted. Direct evidence with `α = 1`, `β = 2`: `r = 9`, `s = 2`, opinion `(9/13, 2/13, 2/13) ≈ (0.692, 0.154, 0.154)`, ignoring decay for clarity. With ability-facet decay (`k = 0.998` a day, Ontology chapter 1, section 1.5.2) applied to the outcomes by date, the opinion is a little less committed: about `(0.68, 0.15, 0.16)` if the ten outcomes are spread evenly over the three months. The trust-service fuses the direct relation with the attested estimate for decisions; as direct evidence grows, the attested estimate's higher uncertainty makes its influence fall automatically (Ontology chapter 4, section 4.6.4).

### 2.6.2 Trust in a peer is per domain and facet

A peer DLA is a trustee like any other, keyed by `(trustor, trustee, domain, facet)`. Different decisions about the same peer use different relations.

**Table 2.1: Trust relations held about a peer DLA.**

| Relation | Domain | Facet | What it governs | Evidence that moves it |
|----------|--------|-------|-----------------|------------------------|
| Source ability | each Concept the peer shares Claims in (`java`, `trust-systems`) | ability | weight of the peer's relayed testimony in confidence | the peer's Claims later corroborated or refuted locally |
| Recommender | `recommender:<D>` | ability | weight of the peer's attestations about third parties in D | the attested parties' later direct performance |
| Relay fidelity | `general` | integrity | discount on all testimony from the peer; gating | attribution preserved or stripped; evidence references that resolve to what they claim; commitments in the policy statement honoured; revocations honoured |
| Discretion | `general` | benevolence | whether to disclose to the peer under grants that permit it; whether to act on its requests | grants respected; no onward sharing beyond terms; requests that serve the trustor's learners rather than only the peer's community |
| Availability | `role:federation-peer` | integrity | retry and timeout policy; whether to route time-sensitive requests to it | receipts arriving within agreed times |

Each facet fails independently (Ontology chapter 4, section 4.3). A community hub DLA can be an excellent source on its community's practices (high ability), scrupulous with attribution (high integrity), and still pursue its own community's interest over the trustor's learners (moderate benevolence), for example by offering only Claims that promote its own reading list. Collapsing these would make the trustor either too guarded with good information or too open with personal data.

### 2.6.3 Where trust evidence about peers comes from

Every change to trust in a peer is a `TrustObserved` event with a `cause` (Ontology chapter 4, section 4.6.1). The federation-specific causes are:

- **Claim fate.** A received Claim later corroborated (positive) or refuted (negative) by local evidence: ability, in the Claim's domain.
- **Evidence reference fidelity.** An evidence reference whose excerpt hash resolves to a passage that says what was claimed (positive) or does not (negative): integrity, general.
- **Attribution.** A relayed Claim whose claimant chain is intact (positive) or whose attribution was stripped or replaced so that the peer appears as originator of material it received (negative, weight β): integrity, general. This is Bob's re-share without credit, in federation form (Ontology chapter 2, section 2.2.3).
- **Commitment.** A stated commitment honoured or broken: a revocation applied within the agreed time; an erasure notice acknowledged; a rate limit kept.
- **Attestation outcome.** An attested third party whose later direct performance matches (positive) or contradicts (negative) the attestation: recommender ability in the domain.
- **Grant respect.** Evidence that personal data disclosed under a grant was used outside its terms (for example, a learner reports being contacted by a party they never granted): benevolence and integrity, negative, and an immediate review.

The last cause is rare and serious. A single confirmed breach of a grant moves benevolence and integrity sharply because of `β = 2`, and the policy-service's rules stop all personal-data disclosure to the peer as soon as integrity `b` falls below the agreement's threshold, pending owner review.

## 2.7 Attestations: issuance and revocation

An **attestation** is a signed statement by an issuer that it trusts a subject in a domain and facet to a degree, or that the subject holds a credential. Attestations are the federation's main way of passing trust evidence between DLAs without passing raw history.

### 2.7.1 Content

An attestation carries: issuer (dla-id and pin), subject (an identifier the recipient can resolve: a peer DLA's pin, a Resource's external reference such as a DOI, a Method name, or, only under the person's grant, a pairwise pseudonym for a person; Chapter 7, section 7.2.3), domain, facet, the issuer's opinion at the time of issue, the evidence basis in summary (counts and kinds, never the underlying events), issue time, expiry, and an attestation identifier equal to the issuer's `AttestationIssued` event identifier. It is signed by the issuer's operational key at its current epoch. Chapter 4, section 4.3.6 gives the message form.

Credential attestations ("this person completed the OOP module in 2026–27") have the same shape with a credential in place of an opinion. They are issued mainly by institutional DLAs, and only with the person's consent.

### 2.7.2 Issuance

The issuer's federation-gateway emits `AttestationIssued` when it signs an attestation, with the attestation's bytes and hash. Issuance is a deliberate act with policy checks: an attestation about a person requires that person's grant naming the recipient; an attestation about a peer DLA or Resource requires that the issuer's opinion meet a minimum evidence level (by default `u ≤ 0.4`), so that DLAs do not vouch on thin evidence; and every attestation has an expiry (default 6 months), after which recipients drop its contribution unless it is renewed.

### 2.7.3 Receipt and use

The recipient's gateway verifies the signature and the issuer's key epoch, records `FederatedMessageReceived`, and then emits `AttestationIssued` in its own log with issuer = the peer. The trust-service treats it as recommender evidence about the subject, discounted by the recipient's recommender trust in the issuer in that domain (Ontology chapter 4, section 4.6.5), and records the result with an explanation record listing the attestation. The attestation's stated opinion is an input, never the result.

### 2.7.4 Revocation

An issuer revokes an attestation when its own trust in the subject has dropped materially (by default, projected probability down by more than 0.15 since issue, or `d` up past 0.3), when the subject asks (for credential attestations about a person, the person may withdraw consent), when the attestation was issued in error, or when the issuing key is compromised. Revocation is a signed `attestation.revoke` message naming the attestation identifier and a reason code. The issuer emits `AttestationRevoked`; each recipient, on verification, emits its own `AttestationRevoked`, and its trust-service removes the attestation's contribution and recomputes (Ontology chapter 4, section 4.7, triggered review).

## 2.8 Revocations as high-stakes events

The calculus of trust singles out revocations and formal attestations as the events that justify heavier machinery: "revocations and formal attestations benefit from an immutable, shared record that all nodes can verify independently". A missed revocation means a DLA goes on trusting a subject its issuer has disowned, possibly a compromised key or a discredited source; a forged revocation means a DLA stops trusting a sound one. Both are worse than the ordinary failure modes of federation, so revocations get stronger guarantees.

### 2.8.1 Guarantees

1. **Signed and append-only.** A revocation is signed by the issuer at the issuer's current epoch (or by the identity quorum, for key exclusions) and recorded in the issuer's log and in every recipient's log. Neither record can be removed. Because each DLA's log is append-only and replayable, each DLA's view of which attestations it accepted and which were revoked is itself an immutable, verifiable record, which is the property the calculus asks of a ledger, provided per DLA rather than shared.
2. **Delivered to every recipient.** The issuer's federation-gateway keeps, as a projection of its own `FederatedMessageSent` events, the list of peers that received each attestation (and, for forwarded attestations, the forwarding peers that declared onward delivery). A revocation is sent to all of them, and the gateway retries until each acknowledges with a signed `receipt` or the agreement with that peer ends. Undelivered revocations appear on the reviewer console.
3. **Order-independent.** A revocation dominates its attestation whatever order they arrive in. If a revocation arrives first (possible with relays and retries), the recipient records a tombstone; a later-arriving attestation with that identifier is recorded as received and immediately treated as revoked.
4. **Idempotent.** Receiving the same revocation twice has no further effect (Chapter 4, section 4.6).
5. **Checked against the attestation's own issuer.** Only the issuer, or the issuer's identity quorum, can revoke an attestation. A third party's claim that an attestation is invalid is a Claim, weighed like any other, not a revocation.

### 2.8.2 Revocation lists

Each DLA publishes, at its endpoint, a signed revocation list: the identifiers of every attestation it has revoked that has not yet expired, with reason codes, and the epoch and sequence position at which the list was produced. A peer that has been offline can fetch the list and catch up without relying on having received every individual message. The list is a convenience; the individual signed revocations remain authoritative, and a list that omits a revocation the peer already holds is evidence of a fault or of tampering.

### 2.8.3 Key compromise

The highest-stakes revocation is of a key. When an issuer's operational key is excluded with `revoke-from` (section 2.3.2), every attestation signed by that key after the revocation point is void, and every recipient must find and revoke them locally without waiting for individual messages, because the compromised key's holder may have issued attestations the legitimate owner does not know about. Each recipient's gateway scans its record of received attestations from that issuer, emits `AttestationRevoked` for each signed after the point, and flags any Claims accepted on the strength of messages signed in the window for review by the reflection-service. Messages from before the point remain valid.

### 2.8.4 When agreement among several DLAs is needed

Most revocations are one issuer's statement and need no agreement among others. A different case arises when a set of DLAs must hold one shared fact, for example a community hub group of three DLAs that jointly maintain a community's list of excluded sybil peers. Such shared state is represented as a jointly signed record in the trust package's format, certified by a quorum of the group's members, exactly as a package release is certified by a quorum of its publishers. Full Byzantine fault tolerant consensus (Castro and Liskov, 1999), tolerating up to ⌊(n−1)/3⌋ arbitrarily faulty members, is needed only when such a group must also agree on the *order* of many concurrent updates to mutable shared state. Version 1 has no such state, and Chapter 7, section 7.6 explains where that boundary lies.

## 2.9 Suspending and ending a federation

Either side may suspend or end an agreement at any time, unilaterally. Suspension stops sending non-essential messages and stops acting on received requests, while continuing to deliver revocations and erasure notices, which are owed whatever the state of the relationship. Ending an agreement sends `peer.goodbye` with a reason code and leads both sides to apply their retention commitments to received material: public Claims already recorded remain (they are attributed, and the receiving DLA's knowledge does not become false because a relationship ended), while personal data received under grants is deleted according to the grants' terms. Ending is recorded by a new `PeerTrustNegotiated` event whose agreement has status `ended`. Trust relations about the former peer are kept, since a strongly negative or positive relation remains useful knowledge (Ontology chapter 7, section 7.5).

## 2.10 Summary

A DLA's identity is a pin (the hash of its genesis record) and a chain of quorum-signed transitions, in the format of PatLang's trust package, with the dla-id as a display name. Key material comes from external seeds supplied at installation (and afresh at each rotation or recovery), never from a PatLang random source; keys are derived from those seeds outside the log and protected operationally, and a seeded deterministic generator supplies nonces, masks and noise draws without ever reusing an output. Discovery is about getting a pin from somewhere trusted. Negotiation proves key possession with fresh nonces, exchanges policy statements as checkable commitments, and settles an agreement by hash, while each side sets its own initial trust from assignment, attestation and propagation, with gating weight zero for any peer that has earned nothing. Trust in a peer is held per domain and facet and moved by the fate of its Claims, the fidelity of its attributions and the commitments it keeps. Attestations carry trust evidence between DLAs, and revocations of them are signed, append-only, delivered to every recipient, order-independent and idempotent.
