# Chapter 7: Distributed Identity and Trust Boundaries

The earlier chapters of this volume treat identity piecemeal: a DLA's cryptographic identity (Chapter 2), pseudonyms in disclosures (Chapter 3), participation summaries (Chapter 5), roles in a community (Chapter 6). This chapter brings identity together across DLAs, and then sets out the trust boundaries that information crosses, the risks of federation and the mitigations for each, and where agreement among several DLAs (and, rarely, Byzantine-fault-tolerant consensus) is and is not needed.

## 7.1 Three kinds of identity

Identity in the DLA is the persistent, revisable structure that describes who an entity is: the identity strands (roles enacted in particular contexts) that together make up a persona, after identity theory (Stryker and Burke, 2000) and the folksonomological reification work (Ontology chapter 6, section 6.4). Federation adds no new kind of element to that definition, but it makes three kinds of identity visible that a single DLA can afford to blur.

**Individual identity** is a person's (or a DLA's) own set of strands: Ama as peer explainer in the Tuesday group, as asker in the reading group, as a first-year student in the module. The folksonomological reification work distinguishes the individual's own view of their identity from the digital social identity others perceive, and notes that the views of others "go a long way towards forming" the individual's. The DLA records both, as `self_identified` and `recognised_by` on each strand.

**Shared identity** is identity that exists only in a relationship or a group and is held by more than one party: Chen and Eli as mentor and mentee in data structures; Ama and Ben as study partners; a DLA and its principal as tutor and learner. A shared identity has two (or more) holders, each of whom may model it differently, and in federation the holders' models may sit in different DLAs. Shared identity is represented by Relationships (`mentors`, `affinity`) and by reciprocal strands, each owned in the DLA that records it.

**Community identity** is a community's own answer to "who are we?": its labels, domain, repertoire, norms, Goals and Stances, and its continuity through merges and splits (Chapter 5, section 5.7). It is the Community element and its community model. It is not the sum of its members' identities, and its continuity is not that of its membership: the reading group of three years ago with almost entirely different members is the same community if its predecessor chain says so.

Each kind is distributed differently. Individual identity is distributed across the communities a person takes part in and, in federation, across the DLAs that see those communities. Shared identity is distributed across its holders. Community identity is distributed across the partial views of every DLA that models the community (Chapter 5, section 5.6.1), with a hub's view usually the fullest.

## 7.2 Identity strands held by different DLAs

### 7.2.1 How a person's identity comes to be spread

Ama is a principal of `dla.pat-01`, which holds Ama's learner model: competence Claims, Stances, Goals, Participation in the study group and identity strands in it. Ama also attends the reading group, whose hub `dla.reading-cop-01` observes the group's channel; the hub models Ama only as a pseudonymous channel participant, in aggregate, unless Ama grants more. Ama's university operates an institutional DLA that can attest that Ama completed the OOP module. And Ben's DLA, `dla.ben-01`, knows Ama as a non-principal who sometimes helps Ben.

So four DLAs hold something about Ama, and no one of them holds Ama's identity. Each holds the strands it has evidence for, under its own policy, and the Ontology's rule applies to each: the absence of evidence of a strand is never evidence of its absence (Ontology chapter 6, section 6.4.3). `dla.pat-01` does not know that Ama is a recognised contributor in the reading group; that is not a gap in Ama's identity but a limit of what `dla.pat-01` can see.

### 7.2.2 Why the spread is kept

A design that collected every strand into one profile would be simpler to query and worse in every other respect. It would require one DLA to hold everything about a person, which is the calculus of trust's warning against "a single party trusted with everyone's history" applied to identity. It would link contexts the person may want kept apart: the folksonomological reification work's example of rules for friendship ("Randolph is my dad, and can see anything I post which is not tagged 'socialising'") is a person managing which of their strands each audience sees. And it would expose the person to inference across contexts they never consented to connect.

The architecture therefore treats the spread as the normal state and linking as an exception that the person controls. The natural anchor for a person's linked identity, if they want one, is a DLA they own themselves, which is the direction ADD chapter 14, OQ-09 notes for long-horizon learner models.

### 7.2.3 Pairwise pseudonyms

When a DLA must refer to one of its principals in a message to a peer (a participation summary, an attestation under a grant, an erasure notice), it uses a **pairwise pseudonym**: an identifier that is stable for that person and that peer, different for every peer, and not computable or invertible by anyone without the sender's key.

The pseudonym is derived, like all of a DLA's key material, from the installation seed (Chapter 2, section 2.2.2). A pseudonym key is derived under the label `dla-key/pseudonym/v1`; the pseudonym for person `P` towards peer pin `Q` is `"pp-"` followed by the first 16 hex digits of `HMAC-SHA-256(pseudonym_key, P ‖ "|" ‖ Q)`.

```patlang
include "D:/PatLang/packages/sha256/sha256.patlang"

# Pairwise pseudonyms: one stable, unlinkable identifier per (person, peer).
# The pseudonym key is derived from the installation seed (Chapter 2, 2.2.2);
# the seed here is the documentation example and is on the import deny list.
let installation_seed = hex_to_bytes("4f1c7a9e2b6d03f58c1e7a4b9d2f60c83e5a17b4d9c2f06e8a3b5d71c4e9f20a")
let pseudonym_key = hmac_sha256(installation_seed, utf8_encode("dla-key/pseudonym/v1"))

make a function called pseudonym takes key, person, peer_pin returns p
  let mac = hmac_sha256_hex(key, utf8_encode(person + "|" + peer_pin))
  return "pp-" + substr(mac, 0, 16)
end

let ama = "dla.pat-01/person/0000000214"
let chen = "dla.pat-01/person/0000000219"
let ben_pin = "b81e4c0a6f93d2e7c5a1f0b4d8e36a92c7f15b0e4a6d93c2f8e1b7a05d4c9e36"
let hub_pin = "e2d5a8f1c4b7093e6d2a5f8c1b4e7a0d3c6f9b2e5a8d1c4f7b0e3a6d9c2f5b81"

print("Ama as seen by dla.ben-01:          " + pseudonym(pseudonym_key, ama, ben_pin))
print("Ama as seen by dla.reading-cop-01:  " + pseudonym(pseudonym_key, ama, hub_pin))
print("Chen as seen by dla.reading-cop-01: " + pseudonym(pseudonym_key, chen, hub_pin))
print("Ama to dla.ben-01, recomputed:      " + pseudonym(pseudonym_key, ama, ben_pin))
```

Run with `D:\PatLang\self_hosting\build\v2_interp.exe pseudonyms.patlang < /dev/null` from Git Bash, it prints:

```
Ama as seen by dla.ben-01:          pp-57c7e829a41ab928
Ama as seen by dla.reading-cop-01:  pp-01004979c511de55
Chen as seen by dla.reading-cop-01: pp-24865953f166cc8e
Ama to dla.ben-01, recomputed:      pp-57c7e829a41ab928
```

The first value agrees with the same HMAC computed by Python's `hmac` module. The output shows the three properties the design needs. **Stable per peer:** recomputing Ama's pseudonym towards `dla.ben-01` gives the same value, so a later correction or erasure notice can name it, and the sender needs to store nothing to reproduce it. **Unlinkable across peers:** Ama's pseudonyms towards Ben's DLA and towards the hub share nothing, so if the two peers compared notes they could not tell that their records concern the same person. **Not invertible:** without the pseudonym key, which never leaves the sender's key directory, neither peer can recover Ama's local identifier or test a guess.

Sixteen hex digits (64 bits) make an accidental collision between two of one sender's principals towards one peer negligible at any realistic number of principals; the sender checks for collisions anyway when it first uses a pseudonym and, in the unlikely event of one, appends a counter to the input. The receiver records a pseudonymous Person element with `external_refs` `[("dla-pseudonym", "<sender pin>:pp-...")]`, `is_principal: false` and `personal` disclosure, through `PersonProposed` to its identity-service.

**Consequences.** *Storage:* nothing extra at the sender; one pseudonymous Person per (person, sender) at the receiver. *Privacy:* data minimisation by construction (Chapter 3, section 3.7.3). *Erasure:* after an erasure, the sender sends the erasure notice naming the pseudonym (Chapter 3, section 3.7.4) and then erases the person's elements; the pseudonym can no longer be associated with anyone because the local identifier it was computed from no longer refers to anything. *Key rotation:* the pseudonym key is part of the installation seed's derivations, so a rotation to a fresh seed (Chapter 2, section 2.2.2) would change every pseudonym. The pseudonym key is therefore carried forward unchanged across scheduled rotations (it is re-derived from the epoch-0 seed, which is retained offline for this purpose) and changed only after a compromise, when the DLA sends each peer a `notice` of kind `pseudonym-rekey` mapping old to new pseudonyms under the existing grants.

### 7.2.4 Linking with consent

A person can choose to link strands held in different DLAs: Ama may want the hub to know that the pseudonymous member reporting practitioner mode through `dla.pat-01` is the same person as a particular participant in the channel, so that the hub's community model of Ama's participation is whole; or Ama may want `dla.pat-01` to know about Ama's recognised contributions in the reading group, so that the learner model reflects them.

Linking is always the person's act, made through each DLA's own interaction channel, never inferred:

1. Ama asks `dla.pat-01` to link Ama's reading-group strands. `dla.pat-01` asks for a grant (`DisclosureGranted`) naming the hub, with purpose `identity-linking`, scope "my participation and strands in the reading group", and granularity `summary`.
2. Ama, separately, tells the hub (through its channel, authenticated by the hub's own means) that the pseudonym `pp-01004979c511de55` from `dla.pat-01` is theirs, and grants the hub permission to share Ama's strands in the group with `dla.pat-01`.
3. Each DLA records its side: the hub records a `same_as` Relationship between its channel participant and the pseudonymous Person from `dla.pat-01`, with provenance `assigned` and the person's testimony as evidence; `dla.pat-01` records the hub's summaries of Ama's strands as Claims about Ama whose claimant is the hub, under the grant.
4. Either link is revocable (`DisclosureRevoked`); revocation closes the `same_as` Relationship's validity and sends the deletion notice of Chapter 3, section 3.3.2.

A link never merges anyone. Person merges require the person's confirmation or a reviewer (Ontology chapter 2, section 2.4), and even then both identifiers and both histories remain; a cross-DLA link is weaker still: it lets each DLA receive attributed Claims from the other about the person, which it weighs by its own trust in the other. `dla.pat-01` does not adopt the hub's view of Ama's role in the reading group; it records it as the hub's Claim, with the hub's evidence summary, and Ama can see and contest it in the open learner model like anything else.

### 7.2.5 Shared and community identity across DLAs

A shared identity's holders may use different DLAs. When Chen and Eli are both principals of `dla.pat-01`, the `mentors` Relationship is one element there. When Chen mentors Ben, whose DLA is `dla.ben-01`, each DLA records the relationship from its own principal's confirmation; `dla.pat-01` records "Chen mentors a participant in data structures" (Ben is a non-principal to it), and `dla.ben-01` records "Ben is mentored by a participant" (Chen is a non-principal to it). Neither needs the other's record, and linking them across DLAs follows section 7.2.4, with both people's consent, because a relationship between two people belongs to both.

Community identity across DLAs is aligned through `same_as` on community-level descriptions (Chapter 5, section 5.6.2). A hub's description of a community carries weight as the community's steward's account, but it remains attributed to the hub: a member DLA whose own observations show the community's repertoire differently records both.

A DLA's own identity has the same structure. Its cryptographic identity is its pin and transition chain (Chapter 2, section 2.1). Its identity in the social sense is its set of strands: tutor in the OOP module, contributor in the reading group's federation, technology steward in the study group in the limited sense of Chapter 6, section 6.5.1. Peers model those strands from their own evidence; a new peer starts as an observer in a federation of DLAs, as a human newcomer would (Rationale chapter 9, section 9.11.2).

## 7.3 Trust boundaries

A trust boundary is a line across which the assumptions about who controls the data and the code change. Every crossing has a gate, and every gate is recorded.

**Figure 7.1: Trust boundaries around one DLA.**

```mermaid
flowchart LR
    subgraph Person["Data subject (Ama)"]
        A[consent, grants, contests]
    end
    subgraph DLA["dla.pat-01: services on 127.0.0.1"]
        IS[interaction-service]
        PS[policy-service<br/>may_disclose]
        FG[federation-gateway]
        MB[model-broker-service]
        CS[community-service]
    end
    subgraph Host["dla.pat-01 host"]
        BR[transport bridge<br/>TLS server]
    end
    subgraph Peer["dla.reading-cop-01 (other owner)"]
        PG[federation-gateway]
    end
    subgraph External["External API"]
        CL[Claude]
    end
    A <-->|authenticated channel| IS
    IS --> PS
    FG -->|every outbound element| PS
    FG -->|outbound: TLS client, tcp_allow_remote| PG
    PG -->|inbound: HTTPS| BR -->|127.0.0.1| FG
    MB -->|escalation, consented| CL
    CS -. community class .-> FG
```

The figure shows the boundaries of one DLA. Inside the process boundary, services on 127.0.0.1 exchange events through the fabric; nothing from another machine reaches them except through the bridge, or, for a DLA with a direct inbox, through the gateway's own incoming listener, which takes only sealed messages (Chapter 4, section 4.8.5). The ownership boundary separates `dla.pat-01` from its peers: outbound messages leave directly over PatLang's TLS client after the gateway declares `tcp_allow_remote()`, and inbound messages arrive through the transport bridge, which forwards them to the gateway on localhost, or directly on the gateway's incoming listener when every body is sealed (Chapter 4, sections 4.8 and 4.8.5). The person boundary surrounds each data subject's data: crossing it outwards needs that person's grant. The external API boundary is crossed only by the model-broker-service for consented escalation (ADD chapter 10). Every arrow leaving the DLA passes the policy-service.

## 7.4 Information flow across the boundaries

Each flow of information out of or into a DLA crosses at least one boundary and passes a specific gate. Table 7.1 lists the flows that federation adds or changes.

**Table 7.1: Information flows and their gates.**

| Flow | Gate | Recorded as |
|------|------|-------------|
| Public Claim to a peer | agreement scope; `may_disclose` (Chapter 3, section 3.4) | `FederatedMessageSent` with disclosure explanation |
| Personal data to a peer | the subject's grant, purpose, granularity; `peer_trust_ok` | as above, plus disclosure history in the open learner model |
| `sensitive` data anywhere outside | explicit consent and reviewer approval; never routed to the gateway by the event-service (Volume 5, EVT-TYP-12) | reviewer decision event |
| Community description to a hub | agreement covering the community; community's own settings | `FederatedMessageSent` |
| Statistic about people | minimum cohort, differential privacy budget, differencing check (Chapter 3, section 3.5.3) | release event with the recorded noise draw |
| Inbound message from a peer | signature, agreement, rate limits (Chapter 4, section 4.2.4) | `FederatedMessageReceived`, then proposals only |
| Inbound content into learning | trust gating (Ontology chapter 4, section 4.9) | gated decisions with `g` and explanation |
| Personal data to an external language model | the subject's consent; escalation disclosure checks (ADD chapter 10) | `EscalationRequested` and its outcome |

Three properties hold across the table. **Outward flows are default-deny** for anything not public, and permission comes only from grants, never from trust (AP7; Chapter 3, section 3.9). **Inward flows never change state directly**: whatever arrives becomes observations and proposals, and the owning services decide (Chapter 1, section 1.3.3). **Derived elements inherit restrictions**: a summary, statistic or inference takes the most restrictive class of its inputs until a rule with stated conditions lowers it (Chapter 3, section 3.2.1), so information cannot be laundered across a boundary by deriving something from it.

## 7.5 Risks and mitigations

Federation exposes the DLA to parties it does not control. This section takes the five main risks in turn: sybil peers, collusion, exfiltration, poisoning via federated Claims and consensus manipulation. Chapter 1, section 1.6.3 notes that a mesh is where several of them are most effective.

### 7.5.1 Sybil peers

**The risk.** A DLA identity costs nothing to create: anyone can generate a seed, make a genesis record and announce a pin. An attacker can therefore create many peers that appear independent, have them vouch for each other, and use their apparent number to push Claims, inflate trust in a confederate, or dominate a hub's community statistics.

**Mitigations.**

- *Numbers buy nothing.* A peer that arrived by first contact has trust `(0, 0, 1)` in every facet and gating weight `g = 0` (Chapter 2, section 2.6.1). Forty sybil peers offering the same Claim contribute `40 × 0 = 0` to what the DLA learns. Their offers are recorded, attributed and kept for their retention period, but recorded as ephemeral, so they expire unless independently corroborated (Chapter 4, section 4.4.4).
- *Sybil attestations are worthless.* An attestation is recommender evidence discounted by the recipient's recommender trust in the issuer (Ontology chapter 4, section 4.6.5). With recommender trust `(0, 0, 1)` in each sybil, discounting gives `b = 0 × b₂ = 0`, `d = 0`, `u = 1`, whatever the sybil claims. A ring of five sybils vouching for each other produces five vacuous opinions.
- *Propagation cannot reach them.* Propagated trust runs only over relations the trustor already holds, with a maximum path of three hops and the best path per intermediary (Ontology chapter 4, section 4.6.3); a sybil cluster attached to the trust network through one compromised or careless introducer counts at most once, through that introducer, discounted by that introducer's recommender trust.
- *Admission has a cost that matters.* Pins arrive with a basis (`introduced`, `attested`, `directory`, `first-use`; Chapter 2, section 2.4.1). Agreements that permit any learning influence or personal data require at least an introduction by the owner or a trusted peer, and the owner's policy can refuse first-use pinning altogether.
- *Coordination is detected.* The reflection-service's coordination statistics (ADD chapter 7, section 7.7) count distinct zero-trust claimants per content hash; peers count as claimants of what they relay. More than ten distinct zero-trust peers on one content hash within an hour triggers an alert and, by policy, a domain-scoped `FreezeRequested`. A hub applies the same statistics to participation summaries arriving from newly federated member DLAs.

### 7.5.2 Collusion

**The risk.** Several real peers, each with some earned trust, coordinate: they offer the same false Claim, attest for each other, or report participation summaries that inflate one member. Unlike sybils, colluders have non-zero trust, so their contributions count.

**Mitigation: dependence is not independence.** The Ontology's fusion rules count independent sources by cumulative fusion and dependent sources by averaging fusion (Ontology chapter 1, sections 1.5.4 and 1.5.5). Peers are treated as dependent when they share an introducer, are connected by `influence` Relationships, offer the same Claim with identical evidence references, or offer it within a short window of each other after no prior history on it. Treating colluders as one source is the whole defence against their number. The following program shows the difference, with each of three colluding peers trusted at ability `(0.5, 0.1, 0.4)` in `java` and integrity `(0.8, 0.05, 0.15)`.

```patlang
# Poisoning by colluding peers: three peers relay the same false Claim.
# Exact rationals; W = 2; discount and fusion as in Ontology chapter 1.
make a function called discount takes t, o returns r
  return [t[0] * o[0], t[0] * o[1], t[1] + t[2] + t[0] * o[2]]
end

make a function called from_counts takes r, s returns o
  return [r / (r + s + 2), s / (r + s + 2), 2 / (r + s + 2)]
end

make a function called show takes label, o returns done
  print(label + ": b=" + to_s(o[0]) + " d=" + to_s(o[1]) + " u=" + to_s(o[2]))
  return true
end

# Averaging fusion of two opinions (dependent sources).
make a function called avg takes x, y returns o
  let k = x[2] + y[2]
  return [(x[0] * y[2] + y[0] * x[2]) / k, (x[1] * y[2] + y[1] * x[2]) / k, 2 * x[2] * y[2] / k]
end

# Each colluding peer: dla.pat-01 trusts it moderately in java (ability) and
# in general (integrity). Its relayed testimony supports the false Claim.
let ability = [1/2, 1/10, 2/5]
let integrity = [4/5, 1/20, 3/20]
let one = discount(integrity, discount(ability, from_counts(1, 0)))
show("one peer's testimony", one)
let r1 = 2 * one[0] / one[2]

# If the three are treated as independent, their evidence adds.
show("three peers, cumulative fusion", from_counts(3 * r1, 0))
# If they are recognised as dependent, they count as one.
show("three peers, averaging fusion", avg(avg(one, one), one))

# Independent local evidence: the Java Language Specification excerpt refutes
# the Claim (document evidence, raw weight 3), discounted by trust in the
# specification and in the desk-study method.
let spec = [9/10, 1/50, 2/25]
let desk = [17/20, 1/20, 1/10]
let refute = discount(desk, discount(spec, from_counts(0, 3)))
show("specification excerpt (refuting)", refute)
let s_spec = 2 * refute[1] / refute[2]

show("result if collusion is missed", from_counts(3 * r1, s_spec))
show("result if collusion is detected", from_counts(r1, s_spec))
```

Run with `D:\PatLang\self_hosting\build\v2_interp.exe collusion.patlang < /dev/null` from Git Bash, it prints:

```
one peer's testimony: b=2/15 d=0 u=13/15
three peers, cumulative fusion: b=6/19 d=0 u=13/19
three peers, averaging fusion: b=2/15 d=0 u=13/15
specification excerpt (refuting): b=0 d=459/1000 u=541/1000
result if collusion is missed: b=1623/8123 d=5967/16246 u=7033/16246
result if collusion is detected: b=541/7041 d=1989/4694 u=7033/14082
```

In decimals, one moderately trusted peer's relayed testimony is weak, `(0.133, 0, 0.867)`, because ability and integrity discounts compound. Three such peers, if treated as independent, give `(0.316, 0, 0.684)`; recognised as dependent, they give the single-peer value. The section 7.5.4 discussion uses the last two lines.

**Other mitigations.** Attestation outcomes feed recommender trust (Chapter 2, section 2.6.3): colluders who vouch for each other lose recommender trust as soon as the attested party's direct performance disappoints, with `β = 2`. Participation summaries cannot inflate a member at a hub beyond the member's own DLA's report, because each person is reported only by their own DLA (Chapter 5, section 5.6.3), and a hub's statistics are computed per source.

### 7.5.3 Exfiltration

**The risk.** A peer tries to extract personal data it has no grant for: by asking directly, by asking many narrow questions whose answers combine (differencing), by inferring individuals from statistics, by linking pseudonyms across peers, or, having received data under a grant, by passing it on.

**Mitigations.**

- *Default deny and grants* (Chapter 3, section 3.4): nothing personal leaves without its subject's grant naming the recipient, purpose and granularity.
- *Indistinguishable refusals*: answers do not reveal whether matching personal data exists (Chapter 3, section 3.4.1).
- *Statistics only with protection*: minimum cohort of 5, differential privacy with a per-term budget, and a differencing check. If a hub released "consenting members holding misconception M: 6" and, after Eli's summary began arriving, a peer asked for the same count again, the policy-service compares the new release with the release record for that recipient and refuses a release whose difference from an earlier one could isolate one contributor (Chapter 3, section 3.5.3).
- *Pairwise pseudonyms* (section 7.2.3) defeat linking across peers.
- *Onward sharing is a breach.* Grants default to `onward: false`; evidence of onward sharing is integrity and benevolence evidence with `β = 2` and stops personal disclosure to the peer through `peer_trust_blocked` (Chapter 3, section 3.9.4).
- *Sensitive data never reaches the gateway* (Volume 5, EVT-TYP-12).

What cannot be prevented is misuse by a peer of data legitimately granted to it. That residual risk is why grants are narrow, summaries coarse, retention bounded, and erasure notices owed and tracked (Chapter 3, section 3.7.4).

### 7.5.4 Poisoning via federated claims

**The risk.** A peer offers false Claims, plausible evidence references, or (in a secret-sharing round) a false input, to shift what the receiving DLA believes. A patient attacker first builds trust with good contributions, then uses it.

**Mitigations.** The receiver re-weighs everything with its own trust and computes its own confidence; it never imports the sender's (Chapter 4, section 4.4.3). Unverifiable evidence references enter only as one testimony item per message, discounted by ability and integrity. Gating keeps low-trust contributions ephemeral (Chapter 4, section 4.4.4). Claims never arrive as foundational. Contradictions with local evidence are detected by the reflection-service, and a refuted Claim yields negative ability evidence against the relaying peer with `β = 2`, so a patient attacker spends in one refutation what took two corroborations to build. Independent local evidence is weighed alongside federated testimony, never displaced by it.

The program in section 7.5.2 shows the case. Three colluding peers relay the false Claim "Java's `String.equals` compares references", and `dla.pat-01` has one refuting excerpt from the Java Language Specification, worth `(0, 0.459, 0.541)` after discounting by trust in the specification and the desk-study method. If the collusion is missed, the result is `(0.200, 0.367, 0.433)`; if it is detected, `(0.077, 0.424, 0.499)`. In both cases disbelief exceeds belief and the DLA's Belief does not move to `accept` (Ontology chapter 3, section 3.3.2), but detecting the dependence matters: undetected collusion nearly triples the false Claim's belief mass. If the DLA had no local evidence at all, the undetected three would produce `(0.316, 0, 0.684)`: weak, and still below the acceptance threshold, which is why a Claim supported only by relayed testimony from moderately trusted peers remains a `low-confidence` Gap rather than becoming a Belief.

For secret-sharing rounds, a participant who lies about its input cannot be detected by the cryptography (Chapter 3, section 3.8.2). The defence is the same as for Claims: each participant subtracts its own input and treats the remainder as recommender evidence discounted by its trust in the other participants, so a lying participant's influence is bounded by the trust others hold in it.

### 7.5.5 Consensus manipulation

**The risk.** An attacker tries to shift a consensus rather than a single DLA's belief: a community's converged Stance (its consensual reality), a hub's community statistics, the community vocabulary, or the jointly signed records of a group of DLAs.

**Mitigations.**

- *Community Stances are weighted*, by each member's participation in the community and by trust in the domain (Chapter 5, section 5.5.3), and vocabulary and norms are gated. A cluster of new participants all asserting one position has little participation and no trust and so moves the community's Stance little; the coordination statistics flag it.
- *Consensus is attributed and never imposed.* A community's Stance is the community's; the DLA's Belief is computed separately. Manipulating a community's consensus does not by itself change what any DLA believes.
- *Convergence across DLAs is checked for echoes.* When several DLAs model one community and exchange Claims, each records which evidence came through federation, and evidence that has travelled round the federation back to its source is grouped with the source's own evidence, the federation-scale form of the echo rule (ADD chapter 7, section 7.6.1; Rationale chapter 9, section 9.11.3).
- *Group records need a true quorum.* Where a group of DLAs certifies a shared record (section 7.6), the quorum rule requires signatures from members with distinct owners, so one owner running several DLAs cannot reach a quorum alone.

## 7.6 Where agreement among DLAs is and is not needed

The calculus of trust reserves expensive coordination for rare shared facts: "Where multiple nodes must agree on a fact that affects trust globally — a revocation, a confirmed violation — the system needs agreement despite the possibility that some participants are faulty or actively malicious", and practical Byzantine fault tolerance (Castro and Liskov, 1999) tolerates up to `⌊(n−1)/3⌋` arbitrarily faulty nodes. The DLA takes the second half of that advice seriously: it uses as little coordination as each kind of fact allows. Four kinds of fact arise.

**1. Statements.** Almost everything in federation (offered Claims, attestations, policy statements, participation summaries) is one DLA's statement, weighed by each receiver. No agreement is needed; receivers are expected to differ (Chapter 1, section 1.1.2). Ordering is not needed either, because weighing is order-insensitive (Chapter 4, section 4.6.4).

**2. Single-issuer facts.** A revocation, a key transition, an erasure notice: one party is authoritative. What is needed is that the fact is signed, append-only and delivered, which the per-DLA log and the delivery guarantees provide (Chapter 2, section 2.8.1). The calculus's "immutable, shared record" is supplied per DLA rather than shared, and each receiver can verify the issuer's signature independently.

**3. Group-certified static facts.** Occasionally a group of DLAs must jointly assert one fact: three hub DLAs that jointly support a community certify its list of excluded sybil peers; a consortium certifies the participant list for a secret-sharing round. These are jointly signed records in the trust package's format, certified by a quorum of the group (Chapter 2, section 2.8.4). Safety comes from quorum intersection: with `n` members of whom at most `f` may be faulty, a threshold `t` with `2t − n > f` ensures that any two certified versions share at least one honest signer, who will not sign two conflicting versions of the same record. With `n = 4` and `f = 1`, `t = 3`: two certified versions would share at least `2·3 − 4 = 2` signers, at least one honest. Each version names its predecessor's hash and an epoch, exactly as identity transitions do, so the chain of versions is checkable and a version that skips or forks is refused. This gives safety without a consensus protocol. It does not guarantee liveness (if two members are unavailable, nothing new can be certified), and for rare, slowly changing facts that is acceptable: the previous version stays in force.

**4. Mutable shared state with concurrent updates.** If a group had to maintain state that many members update concurrently and frequently, where the order of updates changes the result (a shared queue of moderation actions, a jointly maintained counter that several members increment and act on), quorum certification of each version would stall under contention, and the group would need a protocol that totally orders updates despite faulty members: Byzantine-fault-tolerant consensus, with `n ≥ 3f + 1`. Version 1 has no such state. Every shared fact it has is either a statement, a single-issuer fact, or a group-certified record that changes rarely; and each DLA's sovereign log (Chapter 1, section 1.3) removes the main reason other systems need consensus, a shared replicated database. PatLang has no consensus library, and none is needed for version 1. If a future design introduces mutable shared state, adopting BFT consensus would be an architectural decision recorded in an ADR, not a protocol detail.

**Consequences.** *Storage:* no shared ledger; per-DLA logs plus, for groups, certified record chains stored by each member. *Events:* group records are received and verified like attestations, recorded in each member's own log. *Trust:* certifying members stake their integrity trust on each record they sign; signing two conflicting versions is strong negative integrity evidence. *Federation:* most federations never form groups at all. The design's cost scales with the rarity of the facts that need agreement, which is the calculus's intention.

## 7.7 Summary

Identity in a federation comes in three kinds: individual (a person's strands), shared (identity that exists in a relationship and has several holders) and community (a community's own continuity, repertoire and norms). Each is spread across DLAs, and the spread is kept: each DLA holds the strands it has evidence for, pairwise pseudonyms derived from the installation seed keep a person unlinkable across peers, and strands held in different DLAs are linked only by the person's own act, under grants, without merging anyone. Trust boundaries surround each DLA's processes, its owner's sovereignty, each data subject's data and the external API; outward flows are default-deny and gated by grants, inward flows become proposals only, outbound federation traffic goes directly over PatLang's TLS client and inbound traffic through the transport bridge. Sybil peers gain nothing from numbers because unknown peers have gating weight zero and vacuous attestations; collusion is countered by treating dependent sources as one; exfiltration by default deny, minimum cohorts, differential privacy, differencing checks and pseudonyms; poisoning by re-weighing, gating, asymmetric trust updates and local evidence; and consensus manipulation by weighted, attributed, gated community Stances and true quorums. Agreement among DLAs is needed only for group-certified records, which quorum intersection keeps safe; Byzantine-fault-tolerant consensus would be needed only for mutable shared state with concurrent updates, which version 1 does not have.
