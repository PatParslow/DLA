# SCN-04: Three DLAs Federating

This scenario follows `dla.pat-01` as it federates with two peers: `dla.reading-cop-01`, the community hub DLA that Rowan operates for the trust-research reading group, and `dla.ben-01`, Ben's personal DLA, with which `dla.pat-01` already has a bilateral agreement. It covers peer discovery, trust negotiation with a counter-proposal, selective disclosure (including two refusals that trust could not override), a Claim exchanged and re-weighed by local trust, an attestation issued, an attribution failure, and the revocation of a third party's attestation. Federation is phase P7 of the roadmap and is off by default (DLA-FED-001); in this deployment Pat has enabled it, and inbound traffic arrives through the transport bridge because PatLang listeners bind only to 127.0.0.1 (GAP-01, GAP-02), while outbound messages use PatLang's TLS client directly. Volume 7 specifies the model, protocol and disclosure rules; this scenario shows them acting together, event by event, from `dla.pat-01`'s log. All opinions are exact rationals shown to three places; trust decays lazily at the defaults of Ontology chapter 1, section 1.5.2 (`k = 0.998` a day for ability, `0.999` for integrity and benevolence).

## 1. Actors

| Actor | Identifier in `dla.pat-01`'s log | Role |
|-------|----------------------------------|------|
| `dla.pat-01` | `dla.pat-01/dla/0000000001` | Personal DLA serving Pat and Pat's learners. |
| `dla.reading-cop-01` | `dla.pat-01/dla/0000018450` | Community hub DLA for the trust-research reading group; owner Rowan. |
| `dla.ben-01` | `dla.pat-01/dla/0000024610` | Ben's personal DLA; long-standing bilateral peer. |
| Pat | owner of `dla.pat-01` | Introduces the hub, assigns initial trust, grants participation summaries. |
| Rowan | `dla.pat-01/person/0000000377` | Owner of `dla.reading-cop-01`; approves its agreements. |
| Ama, Chen, Dara | `person/0000000214`, `0000000221`, `0000000224` | Learners asked for a peer-matching grant. |
| Sam | `person/0000000203` | Reviewer; sees all federation activity at the console. |

## 2. Preconditions

- `dla.pat-01` and `dla.ben-01` have an agreement in force covering `java` (`concept/0000000410`) and `trust-systems` (`concept/0000001102`). `dla.pat-01`'s trust in `dla.ben-01`: recommender in `recommender:trust-systems` `(0.60, 0.10, 0.30)`; integrity, `general`, `(0.88, 0.02, 0.10)`; benevolence, `general`, `(0.80, 0.03, 0.17)` (Volume 7, chapter 2, section 2.6.1 and chapter 3, section 3.9.1).
- The policy store holds Pat's federation policy: new agreements need Pat's approval; public `claim.request` from discovered peers without agreement are answered at a low rate; personal data only under grants, with `peer_trust_ok` (integrity `b ≥ 0.6`, `u ≤ 0.3`; benevolence `b ≥ 0.5`, `u ≤ 0.4`) and `peer_trust_blocked` (integrity `d ≥ 0.3`) as in Volume 7, chapter 3, section 3.4.
- Instance key material was seeded at installation outside the log and is protected operationally (DLA-FED-015; GAP-07). `random_bytes` is used only for secrets such as handshake nonces and keys, never for anything replay depends on.
- `dla.pat-01` holds the paper *The Beta Reputation System* (Jøsang and Ismail, 2002) as a Resource, with ability trust in `trust-systems` assigned at `(0.85, 0.05, 0.10)` during bootstrapping.

## 3. Phase 1: discovery by direct introduction (Friday 30 October 2026)

At a seminar Rowan gives Pat the reading group DLA's pin, the SHA-256 of its genesis record. Pat enters it in the owner view. A direct introduction is the strongest discovery channel because the pin comes from a person the owner trusts, through a channel the owner chose (Volume 7, chapter 2, section 2.4.1). The federation-gateway sends `peer.hello` with a fresh 32-byte nonce, receives the hub's `peer.hello` carrying its identity chain and a signature over Pat's nonce, verifies the chain against the pin and the signature against the current operational key, and answers with `peer.proof`. Both sides now know the other holds the key named in a view that chains to its pin. `PeerDiscovered` creates the peer's `dla` element; `IdentityTransitionRecorded` records the key epoch verified, so that a replay of `dla.pat-01`'s log can check later signatures without consulting anything outside the log.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 18444 | `UtteranceReceived` | interaction-service | Pat (owner view): pin and endpoint for `dla.reading-cop-01` | none |
| 18446 | `FederatedMessageSent` | federation-gateway | `msg_type: peer.hello`, `to: {pin}`, `agreement: null` | 18444 |
| 18448 | `FederatedMessageReceived` | federation-gateway | `msg_type: peer.hello`, `accepted: true`, `sig` over Pat's nonce verified | none (arrival) |
| 18449 | `FederatedMessageSent` | federation-gateway | `msg_type: peer.proof` | 18448 |
| 18450 | `PeerDiscovered` | federation-gateway | `peer: @self`, `dla_id: dla.reading-cop-01`, `pin`, `epoch: 1`, `channel: direct-introduction`, `pin_basis: introduced`, `public_key` | 18448 |
| 18451 | `IdentityTransitionRecorded` | federation-gateway | `dla: 18450`, `record_kind: genesis+transitions`, `epoch: 1`, `verified: true` | 18450 |

At this point `dla.pat-01` knows the hub exists and can prove who it is. It trusts it in nothing: every facet and domain is at the default `(0, 0, 1)`, and its gating weight is 0. Discovery does not imply negotiation (Volume 7, chapter 2, section 2.4.2).

## 4. Phase 2: introduction, initial trust and negotiation (Wednesday 2 December)

At 08:26 `dla.ben-01` sends a signed `peer.introduce` for the hub, carrying its attestation (attestation id `dla.ben-01/event/0000044017`) that it trusts `dla.reading-cop-01` in `trust-systems`, ability facet, at `(7/10, 1/10, 1/5)`, with a basis of 14 positive and 2 negative claim-fate outcomes. The pin in the introduction matches the one Pat entered, which is itself corroboration of identity. The gateway records the message, then records the attestation in `dla.pat-01`'s own log with `dla.ben-01` as issuer, and the trust-service treats it as recommender evidence: it discounts the attested opinion by `dla.pat-01`'s recommender trust in `dla.ben-01` (Ontology chapter 4, section 4.6.5):

```
(0.60, 0.10, 0.30) ⊗ (0.70, 0.10, 0.20) = (0.42, 0.06, 0.52)   exactly (21/50, 3/50, 13/25)
```

The attested estimate is stored as a relation with derivation `attested`, which `TrustPropagated` records (the payload's `derivation` field), with an explanation listing the attestation. The attestation's own number `(0.70, 0.10, 0.20)` is an input, never the result.

Pat, who knows Rowan and the group, then assigns initial trust through the owner view: integrity, `general`, `(1/2, 0, 1/2)`, and benevolence, `general`, `(3/5, 0, 2/5)`. Both satisfy `u ≥ 0.1`. Assigned trust converts to evidence weights (`r = W·b/u`: 2 and 3) and will decay and accumulate like direct trust.

Policy statements are exchanged and recorded as norm Claims with each peer as claimant. `dla.pat-01` proposes an agreement for `trust-systems` and `learning-science`, the message types `claim.offer`, `claim.request`, `claim.share`, `gap.help_request`, `gap.help_response`, `attestation.issue`, `attestation.revoke`, `participation.summary`, `notice`, `receipt` and `error`, 200 messages a day, forwarding with hop limit 1, twelve months. Rowan's policy needs owner approval; Rowan approves without `learning-science`, which the hub does not want to be a source in. The hub counters; `dla.pat-01`'s policy-service checks the counter against Pat's pre-approved scope and accepts it automatically; both sides send `trust.accept` naming the same agreement hash.

**Table 4.1: Introduction and negotiation.**

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 31181 | `FederatedMessageReceived` | federation-gateway | `peer: 24610`, `msg_type: peer.introduce`, `accepted: true` | none |
| 31182 | `AttestationIssued` | federation-gateway | `attestation: dla.ben-01/event/0000044017`, `issuer: 24610`, `subject: 18450`, `domain: trust-systems`, `facet: ability`, `opinion: (7/10, 1/10, 1/5)`, `basis: {positive: 14, negative: 2}`, `received_in: 31181` | 31181 |
| 31183 | `TrustPropagated` | trust-service | `trust: @self`, `derivation: attested`, `opinion: (21/50, 3/50, 13/25)`, `explanation` (recommender relation, attestation) | 31182 |
| 31185 / 31186 | `TrustAssignmentProposed` / `TrustAssigned` | interaction-service / trust-service | integrity `general` `(1/2, 0, 1/2)`, `assigner: Pat` | 31184 |
| 31187 / 31188 | `TrustAssignmentProposed` / `TrustAssigned` | interaction-service / trust-service | benevolence `general` `(3/5, 0, 2/5)` | 31184 |
| 31189 | `FederatedMessageSent` | federation-gateway | `policy.statement` | 31188 |
| 31190 | `FederatedMessageReceived` | federation-gateway | `policy.statement` from hub | none |
| 31191 | `ClaimProposed` (one per commitment, abridged) | federation-gateway | norm Claims, claimant 18450 | 31190 |
| 31192 | `FederatedMessageSent` | federation-gateway | `trust.propose` (trust-systems, learning-science) | 31190 |
| 31194 | `FederatedMessageReceived` | federation-gateway | `trust.counter` (trust-systems only) | none |
| 31195 | `FederatedMessageSent` | federation-gateway | `trust.accept`, `agreement_hash` | 31194 |
| 31197 | `FederatedMessageReceived` | federation-gateway | `trust.accept`, same hash | none |
| 31198 | `PeerTrustNegotiated` | federation-gateway | `peer: 18450`, `agreement_hash`, `status: in-force`, `terms`, `initial_trust: [31183, 31186, 31188]` | 31197 |

**State snapshot after negotiation.**

| Relation (`dla.pat-01` → hub) | Derivation | Opinion |
|-------------------------------|-----------|---------|
| `trust-systems`, ability | attested | (0.420, 0.060, 0.520) |
| `general`, integrity | assigned | (0.500, 0, 0.500) |
| `general`, benevolence | assigned | (0.600, 0, 0.400) |
| Gating weight in `trust-systems` | `b((1/2,0,1/2) ⊗ (21/50,3/50,13/25))` | 21/100 = 0.21 |

`PeerTrustNegotiated` records that negotiation concluded and on what terms; it sets no opinion. Only the trust-service owns Trust relations, and nothing from the hub's side of the negotiation was copied into them (Volume 7, chapter 2, section 2.5.5).

## 5. Phase 3: a Claim exchanged and re-weighed (Wednesday 9 December)

The hub offers a Claim its members have discussed: "In the Beta reputation system, an entity with `r` positive and `s` negative ratings has expected reputation `(r + 1)/(r + s + 2)`." The federated view carries the proposition with a content hash, the claimant (the 2002 paper, with its external reference), the domain, evidence references (an excerpt locator and excerpt hash from the paper, and a summary of a simulation the hub ran), and `sender_confidence` `(81/100, 3/100, 4/25)` labelled informative.

The receiving pipeline checks size, version, pins, signature, body hash, expiry, duplication and scope, in that order (Volume 7, chapter 4, section 4.2.4); everything passes. The gateway turns the message into proposals: one `ClaimProposed` with the original claimant (the paper, resolved to `dla.pat-01`'s own Resource element), `provenance.origin = federated`, `origin_id = dla.reading-cop-01/claim/0000052211`, and `provenance.sources` naming the hub; one `EvidenceProposed` for the excerpt reference; and one `EvidenceProposed` of kind `testimony` whose source is the hub, which carries every reference `dla.pat-01` cannot check (here the simulation summary) in one independence group.

The model-service validates. The hub's gating weight is 0.21, below the operational threshold 0.3, so the Claim is recorded `ephemeral`: attributed, evidenced, and due to expire unless corroborated (Volume 7, chapter 4, section 4.4.4). The excerpt is checkable: `dla.pat-01` holds the paper, resolves the locator, hashes the passage, and finds that it matches. That item becomes ordinary local document evidence, source the paper, method `desk-study`. The testimony item is discounted first by ability then by integrity (Ontology chapter 4, section 4.3.1):

| Item | Computation | Opinion | Evidence `r` |
|------|-------------|---------|--------------|
| Relayed testimony | `(1/2,0,1/2) ⊗ ((21/50,3/50,13/25) ⊗ (1/3,0,2/3))` | (7/100, 0, 93/100) | 0.151 |
| Paper excerpt | `desk-study (0.75,0.05,0.20) ⊗ (paper (0.85,0.05,0.10) ⊗ (1/3,0,2/3))` | (0.212, 0, 0.787) | 0.540 |
| Both | cumulative fusion | (0.257, 0, 0.743) | 0.690 |

The Claim's structured form matches a pattern the claims rule store can evaluate from the DLA's own foundational definitions: with `W = 2` and base rate 1/2, the projected probability `b + a·u` of the opinion from counts `r, s` is `r/(r+s+2) + 1/(r+s+2) = (r+1)/(r+s+2)`. The model-service's inference rule fires and attaches `inference` evidence, raw weight the minimum of its premises' weights (1), source the DLA (self-trust in `trust-systems:reasoning` `(17/20, 1/20, 1/10)`), method `logical-inference` `(4/5, 0, 1/5)`: `(0.227, 0, 0.773)`. The Claim's confidence becomes `(0.390, 0, 0.610)`. The sender's `(0.81, 0.03, 0.16)` played no part (DLA-FED-005). The Belief stays `suspend`.

Independent local evidence corroborates the Claim, so it is promoted to `operational` (Ontology chapter 7, section 7.9.4), and two trust rules fire: a received Claim corroborated by local evidence is positive ability evidence for the peer in the Claim's domain, and an evidence reference whose excerpt hash resolved to what was claimed is positive integrity evidence (Volume 7, chapter 2, section 2.6.3).

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 31620 | `FederatedMessageReceived` | federation-gateway | `msg_type: claim.offer`, `sender_confidence`, `accepted: true` | none |
| 31621 | `ActivityStarted` | federation-gateway | `activity_type: federation-exchange` | 31620 |
| 31622 | `ClaimProposed` | federation-gateway | claimant paper, `origin: federated`, `origin_id` | 31620 |
| 31623 / 31624 | `EvidenceProposed` ×2 | federation-gateway | document excerpt; testimony (source 18450) | 31620 |
| 31625 | `ClaimRecorded` | model-service | `classification: ephemeral`, `gating: {g: 21/100}`, `expires_at` | 31622 |
| 31626 / 31627 | `EvidenceAttached` ×2 | model-service | excerpt hash verified; testimony | 31623 / 31624 |
| 31628 | `ConfidenceUpdated` | model-service | (0.257, 0, 0.743) | 31627 |
| 31630 | `EvidenceAttached` | model-service | `evidence_kind: inference` | 31629 (rule firing) |
| 31631 | `ConfidenceUpdated` | model-service | (0.390, 0, 0.610) | 31630 |
| 31632 | `ClaimClassified` | model-service | `from: ephemeral`, `migration: promotion`, reason: independent local evidence | 31631 |
| 31633 / 31634 | `TrustObserved` ×2 | model-service | hub ability `trust-systems` positive (claim fate); hub integrity `general` positive (excerpt fidelity) | 31632 |
| 31635 | `TrustRevised` | trust-service | direct ability `(1/3, 0, 2/3)` | 31633 |
| 31636 | `TrustRevised` | trust-service | integrity `(0.599, 0, 0.401)` after 7 days' decay of the assigned weight | 31634 |
| 31638 | `FederatedMessageSent` | federation-gateway | `receipt`, `status: processed` | 31632 |

The effective ability trust used in decisions is now the cumulative fusion of the direct relation and the attested one, `(0.540, 0.048, 0.413)`; the direct evidence is never double counted with propagated evidence derived from it (Ontology chapter 4, section 4.2).

## 6. Phase 4: selective disclosure (January to March 2027)

**A peer-matching request from `dla.ben-01` (11 January).** Ben's DLA asks for "learners of Pat's at Ben's level on recursion" to suggest a study partner. `dla.pat-01` does not answer from its learner models. It asks each learner who might fit, through its own channel to them, in plain words (Volume 7, chapter 3, section 3.3.3). Ama agrees; Chen does not answer; Dara declines. Ama's grant: summary granularity, purpose `peer-matching`, recipient `dla.ben-01` by pin, no onward sharing, expiring 2 March, condition "recipient uses a pairwise pseudonym". Dara's refusal is recorded as `ConsentRecorded` with `outcome: declined`, so the DLA will not ask again for that purpose this term.

For each competence Claim the policy-service runs `disclose(E, R, G, P)`. Chen's and Dara's fail at `grant(...)`. Ama's passes: the grant is in force, the Claim is in scope, summary is within the granted granularity, and `peer_trust_ok(dla.ben-01)` holds (integrity `b = 0.88 ≥ 0.6`, `u = 0.10 ≤ 0.3`; benevolence `b = 0.80 ≥ 0.5`, `u = 0.17 ≤ 0.4`). The summary maps Ama's recursion confidence at the time, `(0.62, 0.08, 0.30)` with projected probability 0.77, to the band "introductory-to-intermediate" (0.55 to 0.80); no number is sent. The `claim.share` reply carries Ama's summary under the pseudonym `dla.pat-01` uses with `dla.ben-01`, and a statement at the level of kinds: "personal data is shared only under its subject's grant", which reveals nothing about whether Chen or Dara exist. `dla.ben-01`'s high trust played exactly one part: it satisfied `peer_trust_ok` for Ama's grant.

**A participation request from the hub refused (1 February).** The agreement schedules a termly `participation.summary` from members to the hub. Pat has granted the hub a participation summary for Pat's own reading-group participation. The policy-service evaluates: grant in force, in scope; `peer_trust_ok(hub)`: integrity, by now with evidence from five corroborated Claims and their faithful attribution, is `(0.771, 0, 0.229)` and passes; benevolence has received no evidence since Pat assigned it, has decayed for 61 days to `r = 2.822384`, and is `(0.585, 0, 0.415)`. Its uncertainty, 0.415, exceeds 0.4, so the rule fails and nothing is sent. The interaction-service tells Pat why: "I haven't sent your participation summary to the reading group's DLA, because I have too little recent evidence that it acts in our interest; my assigned starting trust has aged. It has done nothing wrong." The safeguard decayed exactly as designed: an assignment is a starting point that experience must confirm (Ontology chapter 4, section 4.6.6).

On 10 and 24 February the hub answers two of `dla.pat-01`'s `gap.help_request` messages with material that helped Pat's learners; each is positive benevolence evidence. On 3 March benevolence is `(0.702, 0, 0.298)` and the scheduled summary is sent: Pat's mode `practitioner`. Nothing about Rowan is sent. Rowan is also a principal of `dla.pat-01` (SCN-02), but Rowan has made no grant naming the hub, and trust in the recipient cannot stand in for one (AP7).

**Ama's grant expires (2 March).** At expiry `dla.pat-01` stops disclosing at once and sends a `notice` of kind `grant-revoked` to `dla.ben-01`, which deletes what it held under the grant and answers with a `receipt`, status `completed`. Delivery of such notices is guaranteed: the gateway retries until the receipt arrives, whatever the state of the agreement (Volume 7, chapter 2, section 2.9).

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 33208 | `FederatedMessageReceived` | federation-gateway | `claim.request` from 24610, `purpose: peer-matching` | none |
| 33209 | `AgendaItemScheduled` | agenda-service | outreach to three learners, within budgets | 33208 |
| 33260 | `DisclosureGranted` | policy-service | `grantor: Ama`, `recipient: {dla pin}`, `granularity: summary`, `purpose: peer-matching`, `expires_at: 1803945600000` | 33259 (`PrivacyRequestReceived`) |
| 33264 | `ConsentRecorded` | policy-service | Dara, `outcome: declined`, `purposes: [peer-matching]` | 33263 |
| 33301 | `ClaimRecorded` | model-service | Ama's summary Claim, claimant self, `derived_from` the competence Claim | 33300 |
| 33302 | `FederatedMessageSent` | federation-gateway | `claim.share`, `grants: [33260]`, `disclosure_explanation` | 33301 |
| 38202 | `AgendaItemDispatched` | agenda-service | participation summary to hub | 38201 |
| 38203 | `AgendaItemCompleted` | federation-gateway | `outcome: refused`, policy explanation: benevolence `u = 0.415 > 0.4` | 38202 |
| 40110 | `FederatedMessageSent` | federation-gateway | `notice: grant-revoked` to 24610 | 40109 |
| 41117 | `FederatedMessageSent` | federation-gateway | `participation.summary`, Pat, `mode: practitioner` | 41116 |

## 7. Phase 5: experience, and an attestation issued (3 March)

By 3 March `dla.pat-01` has checked ten of the hub's Claims in `trust-systems`: nine corroborated, one refuted (27 January). With asymmetric accumulation and lazy daily decay applied at each outcome's own timestamp, the direct ability relation is `r = 8.391255`, `s = 1.864656`, `(0.685, 0.152, 0.163)`. Without decay it would be `(9/13, 2/13, 2/13)` ≈ (0.692, 0.154, 0.154), the figure Volume 7, chapter 2, section 2.6.1 gives. Fused with the attested estimate, effective ability is `(0.710, 0.149, 0.142)`, projected probability 0.780. Integrity, with ten positive outcomes, is `(0.852, 0, 0.148)`. The gating weight is now 0.604, and the hub's new offers are recorded as operational from the start when nothing else stands against them.

The hub asks `dla.pat-01` how far it trusts the 2002 paper. `dla.pat-01` issues an attestation. Its trust in the paper, assigned in bootstrapping and corroborated four times since, is `r = 17.853282`, `s = 0.83345`, `(0.863, 0.040, 0.097)`; `u ≤ 0.4` meets the minimum evidence level for issuing (Volume 7, chapter 2, section 2.7.2). The attestation is signed with the instance's federation key, expires in six months, and is recorded before it is sent; its identifier is its own `AttestationIssued` event.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 41130 | `AttestationIssued` | federation-gateway | `attestation: @self:event`, `issuer: self`, `subject: paper (doi)`, `domain: trust-systems`, `facet: ability`, `opinion: (0.863, 0.040, 0.097)`, `basis: {assigned: 1, positive: 4}`, signed | 41129 |
| 41131 | `FederatedMessageSent` | federation-gateway | `attestation.issue` to 18450 | 41130 |

## 8. Phase 6: an attribution failure and a revocation (April)

**Attribution stripped (7 April).** The hub offers a Claim with itself as claimant. Its content hash matches a Claim `dla.pat-01` already holds, extracted from a published paper. The hub has presented a finding it received as its own: Bob's re-share without credit, in federation form (Ontology chapter 2, section 2.2.3). The model-service records the incoming Claim with the original claimant restored, linked `same_as` to the existing one, and the integrity rule fires with weight `β`: integrity becomes `r = 11.083085`, `s = 2`, `(0.735, 0.133, 0.133)`, projected probability down from 0.924 (after decay to 7 April) to 0.801. The drop, 0.122, is below the 0.15 significant-drop threshold. `peer_trust_ok` still holds and `peer_trust_blocked` (`d ≥ 0.3`) does not fire. The gateway sends an `error` naming the attribution problem. On 9 April the hub sends a correction `notice` restoring the claimant; a commitment honoured is positive integrity evidence, and integrity becomes `(0.751, 0.124, 0.125)`.

**Revocation by a third party (14 April).** `dla.ben-01`'s own trust in the hub has dropped (it too saw the stripped attribution, and two of the hub's Claims failed its own checks), and it revokes attestation 44017 with reason `trust-dropped`. `dla.pat-01` verifies the signed revocation, records its own `AttestationRevoked`, and the trust-service removes the attestation's contribution and recomputes (DLA-TRU-013). Effective ability moves from `(0.703, 0.147, 0.151)` (direct fused with attested, as of 14 April) to the direct relation alone, `(0.675, 0.150, 0.175)`. Projected probability moves by 0.016, below the recomputation threshold of 0.02, but uncertainty moves by 0.024, above it, so the model-service recomputes the dependent Claims at once rather than marking them stale (ADD chapter 7, section 7.3.2). For the Beta-reputation Claim, the relayed-testimony item weakens from `(0.176, 0, 0.824)` to `(0.169, 0, 0.831)` and the Claim's confidence from `(0.437, 0, 0.563)` to `(0.434, 0, 0.566)`. Every component moves by less than the emission threshold of 0.005, so no `ConfidenceUpdated` is emitted; the change is folded into the next emission. The revocation removed exactly the attestation's influence and nothing more. The gating weight falls to 0.507.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 45012 | `FederatedMessageReceived` | federation-gateway | `claim.offer`, claimant hub | none |
| 45015 | `ClaimRecorded` | model-service | claimant restored to the paper's authors; `same_as` proposal | 45013 |
| 45016 / 45017 | `TrustObserved` / `TrustRevised` | model-service / trust-service | integrity negative, `weight: 1` (`s += β`); `(0.735, 0.133, 0.133)`, `significant_drop: false` | 45015 |
| 45018 | `FederatedMessageSent` | federation-gateway | `error`, `code: attribution` | 45015 |
| 45204 | `FederatedMessageReceived` | federation-gateway | `notice: correction` | none |
| 45206 / 45207 | `TrustObserved` / `TrustRevised` | federation-gateway / trust-service | commitment honoured; `(0.751, 0.124, 0.125)` | 45204 |
| 45480 | `FederatedMessageReceived` | federation-gateway | `attestation.revoke` from 24610, `revokes: dla.ben-01/event/0000044017` | none |
| 45481 | `AttestationRevoked` | federation-gateway | `attestation`, `issuer: 24610`, `reason: trust-dropped`, `received_in: 45480` | 45480 |
| 45482 | `TrustPropagated` | trust-service | attested relation removed; effective `(0.675, 0.150, 0.175)`; `explanation` | 45481 |
| 45483 | `FederatedMessageSent` | federation-gateway | `receipt`, `status: processed` | 45481 |

**State snapshot, 14 April.**

| Relation (`dla.pat-01` → hub) | Opinion |
|-------------------------------|---------|
| `trust-systems`, ability (direct only) | (0.675, 0.150, 0.175) |
| `general`, integrity | (0.751, 0.124, 0.125) (at 9 April) |
| `general`, benevolence | (0.702, 0, 0.298) (at 3 March) |
| Gating weight | 0.507 |

## 9. What each party sees

**Pat (owner view).** The peers, their agreements and scopes; trust in each peer per facet, in words and with the explanation; every disclosure decision, including the refused participation summary and why; the attestation issued; the revocation received and its small effect.

**Ama.** In the open learner model's sharing view: the grant to `dla.ben-01`, exactly what was sent ("working on recursion at an introductory-to-intermediate level"), under which pseudonym, its expiry, and the notice and receipt confirming deletion.

**Rowan (as `dla.reading-cop-01`'s owner).** Only what `dla.pat-01` sent: public Claims, receipts, errors, Pat's participation summary after 3 March, the attestation. `dla.pat-01`'s trust in the hub is never disclosed to it as a number.

**Sam (reviewer console).** All federation events; rejected messages with transport metadata only; the policy decision journal for every outbound element; undelivered revocations and notices (none outstanding).

## 10. Failure branches

| Branch | Trigger | Handling | Trust consequence |
|--------|---------|----------|-------------------|
| Invalid signature | a message claiming to be from the hub fails check 5 | rejected; only metadata and payload hash recorded | none against the hub: anyone can put another's name on a message |
| Out of scope | the hub offers a `learning-science` Claim | `error`, `code: out-of-scope` | integrity negative only if repeated after errors |
| First-contact peer | an unknown DLA sends `peer.hello` and public offers | recorded with attribution; `g = 0`; public `claim.request` answered at low rate | nothing it says changes what `dla.pat-01` learns |
| Hub unreachable | transport errors | retries with backoff until expiry; revocations and notices retried until the agreement ends | availability evidence only for overdue receipts |
| Key compromise at the hub | the hub excludes its old key from a point in time | every attestation signed after the point is revoked locally; Claims accepted on the strength of messages in the window are flagged for review | per Volume 7, chapter 2, section 2.8.3 |
| Integrity collapse | two confirmed grant breaches | `peer_trust_blocked` stops all personal disclosure at once; grantors told | sharply negative (`β = 2` each) |
| Ending the agreement | Pat ends it | `peer.goodbye`; `PeerTrustNegotiated` with `status: ended`; public Claims kept; grant data deleted per terms | relations kept |

## 11. Postconditions

- Agreement with the hub in force for `trust-systems`; trust in the hub held separately per facet, derived from evidence of its conduct; attested contribution removed after revocation.
- One federated Claim recorded with its original claimant, re-weighed locally to `(0.434, 0, 0.566)`, operational on local corroboration.
- Ama's summary disclosed once under a grant, then deleted by the recipient on expiry, confirmed by receipt. Chen's and Dara's data never left.
- One attestation issued by `dla.pat-01`, signed and recorded.
- `dla.pat-01`'s log alone reproduces every value above on replay; no peer is consulted.

## 12. Requirements and design exercised

- **Requirements (Volume 1).** DLA-FED-001 to DLA-FED-019 (federation last and opt-in; keys and signatures; bridge for inbound; received content only as proposals; re-weighing; exact disclosure; trust never implies access; no ephemeral federation; origin identifiers; signed revocable attestations; malicious peers limited to rejections and evidence; trust earned from conduct; partial community views; gating of federated Claims; instance keys; concept alignment; idempotent exchange; ending; data subject rights across the federation); DLA-TRU-002, DLA-TRU-003, DLA-TRU-004, DLA-TRU-013, DLA-TRU-015; DLA-IDN-019; DLA-PRV-002, DLA-PRV-003, DLA-PRV-004, DLA-PRV-005; DLA-AUD-007.
- **Ontology.** Chapter 1, sections 1.3.3, 1.5.1–1.5.4, 1.8; chapter 2, section 2.2.3; chapter 3, sections 3.2.4, 3.5.1; chapter 4, sections 4.2, 4.3.1, 4.6.1, 4.6.5, 4.6.6, 4.9; chapter 7, section 7.9.4.
- **ADD.** Chapter 7, sections 7.3.2, 7.4.1, 7.4.2; chapter 11, sections 11.3.3, 11.4.2; chapter 12 (transport bridge); chapter 13, section 13.9 (P7 acceptance criteria: selective sharing, re-weighing, revocation, isolation).
- **Volume 7.** Chapter 1, sections 1.3, 1.4; chapter 2, sections 2.4–2.9; chapter 3, sections 3.3–3.5, 3.9; chapter 4, sections 4.2–4.4, 4.6, 4.7. **Volume 5.** Chapter 7, section 7.5 (federation events), section 7.3 (consent and grants). **Volume 6.** Chapter 9 (GAP-02, GAP-05, GAP-07, GAP-08).
- **Principles and decisions.** AP3, AP7, AP9; ADR-003, ADR-014, ADR-016, ADR-018; ANTI-04 (no global score: the hub's trust differs by facet and domain), ANTI-14.
