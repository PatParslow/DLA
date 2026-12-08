# Chapter 1: The Federation Model

This chapter defines what federation means for the DLA: which parties federate, what each owns, what may and may not cross an ownership boundary, and the shapes a federation can take. Later chapters build on it: Chapter 2 describes how two DLAs come to know and trust each other, Chapter 3 what they may disclose, Chapter 4 the messages they exchange, Chapters 5 and 6 the communities that span them, and Chapter 7 the identities and risks involved.

## 1.1 Federation defined

**Federation** is interaction between separately owned DLAs, and through them between their people and communities, under negotiated trust and selective disclosure (glossary). Three words in that definition carry the design.

*Separately owned.* A federation is not a cluster. Two DLAs in a federation have different owners (a student, a lecturer, a research group, a department), different human reviewers, different policies, different event logs and different interests. Neither can command the other. Each can decline any request, and each decides for itself what it believes about anything the other tells it.

*Negotiated trust.* Each DLA holds Trust relations about the other, in particular domains and facets, derived from evidence (Ontology chapter 4). Trust is established step by step, not granted by membership of the federation, and it changes with experience.

*Selective disclosure.* What one DLA tells another is a chosen subset of its model elements, at a chosen granularity, under a recorded grant or under general policy for public material. Nothing is shared by default because the other party is trusted (AP7: trust never implies access).

Federation is therefore a relationship between autonomous model maintainers. It is closer to the relationship between two researchers who correspond than to the relationship between two database replicas. Researchers exchange findings with their sources and evidence; each weighs what the other says by their experience of the other's reliability; neither edits the other's notebook; each keeps confidences entrusted to them by third parties. The DLA federation model takes each of those properties and makes it a mechanism.

### 1.1.1 The three federating relationships

Earlier DLA material named the relationships the architecture anticipates: Human↔DLA, Human↔Human, DLA↔DLA and Community↔Community. Human↔Human interaction happens with or without the DLA; the DLA models it (Activities, Relationships, modelled trust between other parties, Ontology chapter 4, section 4.5.4) but does not mediate it. The three relationships federation must handle are the other three.

**Human↔DLA across an ownership boundary.** A person interacts with a DLA that is not theirs. Ben, who uses `dla.ben-01`, posts in the trust-research reading group whose community DLA is `dla.reading-cop-01`. Ben is a principal of `dla.ben-01` and a non-principal participant as far as `dla.reading-cop-01` is concerned. The reading group's DLA can attribute Ben's contributions and weigh them, but it holds no learner model of Ben unless Ben consents to one, and it cannot obtain Ben's learner model from `dla.ben-01` without Ben's grant. This relationship is federated even though only one DLA is directly involved, because the person's identity, data and consent are anchored elsewhere.

**DLA↔DLA.** Two DLAs exchange messages directly: offers of Claims, requests for help with a Gap, attestations about third parties, revocations, participation summaries under grants. Every exchange is signed by the sender, recorded as an event in the sender's log (`FederatedMessageSent`) and, if it arrives, in the receiver's log (`FederatedMessageReceived`), and interpreted by each side under its own trust and policy.

**Community↔Community.** Two communities, each modelled by one or more DLAs, interact: a first-year programming study group and a department's coding club share members and vocabulary; a reading group borrows a practice from another. A community has no event log of its own. Community↔Community relationships are carried by the DLAs that model those communities, usually a community hub DLA for each (section 1.6.2), and are represented as Relationships between Community elements (`affinity`, `influence`) with their evidence. When the DLAs involved belong to different owners, the relationship is federated.

### 1.1.2 What federation is not

Federation is not a shared database. No component writes to another DLA's storage. Federation is not a synchronisation protocol that keeps two DLAs' models identical; their models are expected to differ, because their evidence, trust and owners differ, and the difference is information. Federation is not delegation of judgement: a DLA never adopts a peer's confidence in a Claim, a peer's Belief, or a peer's trust opinion as its own (Rationale chapter 6; Ontology chapter 3, section 3.1). Federation is not a social network in which the DLA broadcasts its owner's activity. And federation is not a deployment mode added late to a centralised design. Section 1.2 explains why.

## 1.2 Federation is part of the conceptual model

It would be possible to build the DLA as a single-user system and add a sharing feature later. The architecture does not do that, even though federation is the last phase of the roadmap (P7, ADD chapter 13, `13-roadmap.md`; ADR-016). Federation shapes the conceptual model from the start, for four reasons.

**Knowledge is social before it is shared.** The DLA's central hypothesis is that cognition consists mainly of model maintenance (ADR-001), and its most important models (of learners, of communities, of trust) are models of social situations. A learner's competence is evidenced in Activities with peers; a Concept's meaning emerges from the Claims of the communities that use it (Ontology chapter 1, section 1.1.1); trust is relational by definition. Single-DLA operation is the special case of a federation with one member, not the other way round.

**Every element is already attributable and exchangeable.** Because every element is attributed (`claimant`, `holder`, `asserted_by`, `actor`), carries provenance with an `origin` value of `federated` and an `origin_id` field, carries a content hash where the kind defines one, and has a disclosure class, the data model needs no change when federation is switched on (Ontology chapter 1, sections 1.3.3, 1.6, 1.8). A Claim received from a peer is the same kind of element as a Claim extracted from a textbook: it has a claimant, evidence and a confidence computed locally.

**Trust is designed for peers.** The Trust relation already admits DLAs as trustees, with ability, integrity and benevolence facets, attested derivations, and recommender domains (Ontology chapter 4, sections 4.3, 4.6.2, 4.6.5). The Trust model would be over-built for a closed system and is correctly built for an open one.

**Privacy constraints must be designed in.** Disclosure has to be enforced per element (Ontology chapter 1, section 1.1.2). If disclosure classes and grants were added only when federation arrived, every element recorded before then would have an undetermined class, and every projection built before then would have to be audited. Because classes are set at creation from the first event, a DLA that has run alone for two years can join a federation with a correct, explainable account of what it may share.

### 1.2.1 Consequences

- **Storage.** Every element carries a disclosure class from creation. Elements received from peers carry `origin = federated` and `origin_id`. Peers are DLA entities (Ontology chapter 2, section 2.1.2) with `endpoint` and `public_key` fields, and their Trust relations sit in the ordinary Trust model.
- **Events.** The six federation events (`PeerDiscovered`, `PeerTrustNegotiated`, `FederatedMessageSent`, `FederatedMessageReceived`, `AttestationIssued`, `AttestationRevoked`) are in the canonical catalogue from the start, even though the federation-gateway that emits them arrives in P7. Nothing else in the catalogue changes when federation is enabled.
- **Trust.** Trust-gated learning (Ontology chapter 4, section 4.9) treats a peer DLA like any other source: a peer with no history has gating weight zero.
- **Privacy.** Policy rules over disclosure classes and grants are evaluated for every outbound element, by the policy-service, whether the recipient is a peer DLA, a person viewing a model, or an external language-model API (ADD chapter 11, `11-security-privacy-safety-audit.md`).
- **Interaction.** The interaction-service can tell a person where a piece of knowledge came from, including "this Claim reached me from the reading group's DLA, which got it from a review article; I checked two of the five studies it cites".
- **Reasoning.** Confidence computation already discounts evidence by source trust. Federated evidence enters the same algorithm (Ontology chapter 3, section 3.5) with the peer as a source.

## 1.3 Ownership and sovereignty

### 1.3.1 Each DLA owns its log

The per-DLA event log is the system of record (ADR-004). It has a single sequencer inside the event-service (ADR-005), and every model is a projection of it. In federation this has a precise and strict meaning: **a DLA's log contains only events that DLA's own services emitted, sequenced by its own event-service.** No event is ever written into another DLA's log. A peer cannot append, amend, retract or reorder anything in it. There is no shared log, no cross-DLA sequence number, and no global order.

When `dla.reading-cop-01` sends a Claim to `dla.pat-01`, the following happens and nothing else:

1. In `dla.reading-cop-01`'s log, its federation-gateway records `FederatedMessageSent`, carrying the signed message's hash, recipient and type.
2. The message travels outbound from `dla.reading-cop-01`'s federation-gateway directly over PatLang's TLS client (the gateway declares `tcp_allow_remote()`), and arrives at `dla.pat-01` through its transport bridge, which forwards it to the gateway on 127.0.0.1. Only the inbound leg needs a bridge, and a DLA whose messages are all sealed end to end may take that leg on the gateway's own listener instead (Chapter 4, sections 4.8 and 4.8.5).
3. In `dla.pat-01`'s log, its federation-gateway records `FederatedMessageReceived`, an observation that a message with this content arrived from that peer and passed (or failed) verification.
4. `dla.pat-01`'s federation-gateway emits proposals (`ClaimProposed`, `EvidenceProposed`) derived from the message.
5. `dla.pat-01`'s model-service decides whether to accept them, and if so emits `ClaimRecorded` and `EvidenceAttached` events that are entirely its own, with local identifiers.

The sender's event and the receiver's event describe the same exchange from two sides. They are related by the message identifier, which is the sender's event identifier for `FederatedMessageSent` (Chapter 4, section 4.2), but neither DLA's log depends on the other's for its integrity or replay. Replaying `dla.pat-01`'s log reproduces its models exactly, without contacting any peer, because everything it learned from peers is in its own log as observations.

### 1.3.2 Why sovereignty is absolute

A weaker rule (for example, "trusted peers may append to a shared section of the log") would break four properties the architecture relies on.

- **Deterministic replay.** Projections are rebuilt from the log alone. A section written by another party could change between replays, or be unavailable, and replay would no longer be reproducible (`DLA-EVT` requirements).
- **Single ownership of state changes.** Only the owning service may emit state-change events for its element kinds (ADD chapter 6, `06-event-architecture.md`). A peer writing state changes would be an owner outside the DLA, accountable to no one inside it.
- **Auditability.** The human reviewer must be able to account for every element by tracing events to observations and decisions made inside the DLA (AP9). An element written by a peer could not be traced to a local decision.
- **Freeze and rollback.** A reviewer can freeze learning and roll back to a checkpoint (ADR-014). If peers could write into the log, a rollback could not be complete, and a freeze could not stop knowledge changing.

The rule also matches the calculus of trust's architectural warning against centralising every entity's trust history in one store: "a single point of failure and a single party trusted with everyone's history is an awkward position for a trust system to put itself in." Each DLA is a local trust node in the calculus's sense: it "maintains its own local store ... and performs its own local trust evaluations rather than querying a central authority for every decision."

### 1.3.3 Sovereignty over interpretation

Owning the log means owning interpretation. A message from a peer is recorded as what it is: a signed statement that the peer said something. What follows from it locally is decided by local rules, local trust and local policy. Concretely:

- A Claim offered by a peer becomes, at most, a local Claim attributed to its original claimant, with the peer's relaying recorded as testimony Evidence whose source is the peer (Chapter 4, section 4.4). Its confidence is computed by the receiver.
- An attestation from a peer ("we trust Dara as a peer explainer in recursion at `(0.70, 0.10, 0.20)`") becomes recommender evidence, discounted by the receiver's recommender trust in the attester (Ontology chapter 4, section 4.6.5). The receiver never stores Dara's trust as the peer's number.
- A revocation from a peer removes the contribution of the revoked attestation from the receiver's computations, which the receiver performs and records itself (`AttestationRevoked`, then `TrustRevised` by its own trust-service).
- A request from a peer ("help with this Gap", "share participation summaries") is a request. The receiver's agenda-service schedules any response under its own priorities, and its policy-service decides what may be disclosed.

### 1.3.4 Ownership of people's data

A DLA also holds models of people it is not owned by: learners who consented to be modelled, non-principal participants it attributes. Sovereignty over the log does not mean sovereignty over those people. A learner's data is personal data with the learner as data subject (UK GDPR; Chapter 3, section 3.7). The DLA's owner (or the institution operating it) is the controller of what it holds, and the learner's grants and rights constrain every federated use of it. In particular, a learner's erasure request must be honoured in the DLA's own log (by the mechanism of ADD chapter 11) and passed on as an erasure notice to any peer that received the learner's data under a grant (Chapter 3, section 3.7.4). The asymmetry is deliberate: a DLA is sovereign against other DLAs, and accountable to the people its data is about.

## 1.4 What can and cannot be federated

The disclosure class of an element (Ontology chapter 1, section 1.8) and its kind together decide whether it can leave the DLA at all, and under what conditions. Table 1.1 gives the position for each kind. "Federable" means "may be disclosed to a peer if policy and grants allow", never "is disclosed".

**Table 1.1: Federability by element kind.**

| Kind | Typical class | Federable? | Conditions and form |
|------|---------------|-----------|----------------------|
| Concept | public | Yes | By preferred label, definition Claims and content hash, for alignment (section 1.4.2). |
| Relationship (concept graph) | public | Yes | With its asserter and opinion; the receiver records it as an attributed proposal. |
| Claim about published material or general knowledge | public | Yes | By reference and content hash, with attribution and evidence references (Chapter 4, section 4.4). Never with a confidence the receiver must adopt. |
| Claim about a person (competence, interest, stance) | personal | Only under the person's grant | At the granted granularity: the Claim itself, a summary, or a statistic (Chapter 3, section 3.5). |
| Stance of a person | personal | Only under the person's grant | Rarely useful outside the learner's own DLA; normally shared only as aggregate statistics. |
| The DLA's own Belief | public or community | Yes, as information | Sent as "the sender holds position P", never as an instruction. The receiver may record it as a Stance with the peer as holder. |
| Evidence | follows the Claim and its content | Partly | Evidence references (kind, direction, excerpt locator and hash, source) may be shared with public Claims. Evidence whose content is an observation of a person is personal. |
| Trust relation about a Resource, Method or Organisation | public or community | Yes, as an attestation | Signed, domain- and facet-scoped, revocable (Chapter 2, section 2.7). |
| Trust relation about a person | personal | Only under the person's grant, and only as an attestation | Never in bulk; never as a ranking (Chapter 3, section 3.6). |
| Self-trust and self model | internal or community | Selectively | Capability Claims ("I can explain recursion at introductory level") may be shared in policy exchange; self-predictions and operating state are internal. |
| Goal | personal (learner), community, internal (DLA) | Community goals yes; learner goals only under grant; the DLA's internal goals no | |
| Question and Gap | public or personal | Public ones yes | For distributed discovery (Chapter 4, section 4.5). Learner-prerequisite and misconception Gaps are personal and are never sent. |
| Method | public | Yes | Method descriptions and outcome-based trust as attestations. |
| Community and Participation | community | Partly | Community-level descriptions yes; individual Participation only under the participant's grant (Chapter 5, section 5.6). |
| Activity | personal or community | Rarely | Activities are evidence context; they are referenced by hash, not sent. |
| Ephemeral Claims | any | No | Ephemeral knowledge is never shared in federation (Ontology chapter 7, section 7.9.3). |
| Agenda, model-call logs, policy state, instrumentation | internal | No | Auditors only. |
| Events | any | No | Events are never sent as events. Messages are derived from them, and the receiver records its own events. |

### 1.4.1 The principle behind the table

Two principles produce the table. First, **knowledge about the world is federable and knowledge about people is not, except by the person's choice.** A Claim about Java semantics or about a published study can be shared with anyone under general policy; a Claim about Ama's understanding of recursion can be shared only if Ama has granted it to that recipient for that purpose at that granularity. Second, **what is shared is information for the receiver to weigh, never state for the receiver to adopt.** This is why confidence, Beliefs and trust opinions cross the boundary only as attributed statements.

### 1.4.2 Federation by reference

The single shared concept graph with a reified, attributed layer (Ontology chapter 1, section 1.1.1) is what makes federation tractable. Two DLAs do not need to reconcile ontologies before exchanging knowledge. They align Concepts by content hash of definition Claims, by preferred labels, and by `same_as` Relationships that each records separately, with its own opinion. When `dla.ben-01` refers to its Concept `dla.ben-01/concept/0000000437` with preferred label "object reference semantics", `dla.pat-01` looks for a local Concept whose labels or definition Claims match, and if confidence is adequate records a `same_as` Relationship between its own Concept and the external identifier. If confidence is low it records the external Concept as a candidate and proposes alignment later. Neither DLA changes its concept graph to suit the other.

The folksonomological reification work described the alternative (representing each person's knowledge as a separate ontology and connecting them) and its defects: shared knowledge stranded behind incompatible identifiers, loss of individual fuzziness, redundancy. Federation by reference avoids those defects at the level of DLAs in the way the single-ontology design avoids them within one DLA.

## 1.5 Roles in a federation

Each DLA in a federation plays one or more roles, which are patterns of behaviour, not configuration switches.

- **Personal DLA.** Serves one principal or a few (`dla.pat-01`, `dla.ben-01`). Holds learner models and personal identity strands. Shares little, and mostly public Claims; responds to its principal's grants.
- **Community hub DLA.** Serves a community rather than an individual (`dla.reading-cop-01` serves the trust-research reading group). Its principals are the community's organisers, and its models are mainly community models, community Goals and a knowledge model of the community's domain. It aggregates participation and statistics from members' DLAs where members consent (Chapter 5, section 5.6).
- **Institutional DLA.** Operated by an Organisation (a department, a library). Typically issues attestations ("this person completed module X") and serves as a recommender for Resources. Institutional DLAs are an expected deployment, not a separate kind; the design treats them as DLAs with an Organisation as owner.
- **Relay.** Not a DLA role in the cognitive sense: a relay is transport infrastructure that stores and forwards signed messages for DLAs that do not accept inbound connections, such as one on a laptop with no public address (Chapter 4, section 4.8). A relay is untrusted for integrity (it cannot forge or alter signed messages) and trusted only for availability.

## 1.6 Federation topologies

Three topologies occur, and real federations mix them.

**Figure 1.1: Federation topologies.**

```mermaid
flowchart TB
    subgraph Bilateral
        P1[dla.pat-01] <-->|signed messages| B1[dla.ben-01]
    end
    subgraph Hub["Community hub"]
        H[dla.reading-cop-01]
        P2[dla.pat-01] <--> H
        B2[dla.ben-01] <--> H
        X2[member DLA] <--> H
    end
    subgraph Mesh
        M1[dla.pat-01] <--> M2[dla.ben-01]
        M2 <--> M3[dla.reading-cop-01]
        M3 <--> M1
        M3 <--> M4[peer DLA]
    end
```

The figure shows each topology as a pattern of signed, bilateral message exchanges. In every case the arrows are pairwise relationships with their own negotiated trust and agreement; a hub or a mesh is a set of bilateral relationships with a particular shape, not a different protocol. The following sections walk through each.

### 1.6.1 Bilateral

Two DLAs federate directly. This is the simplest and most common topology: Pat's DLA and Ben's DLA exchange Claims about Java and trust-research papers they have each read, and help each other with Gaps.

Properties:

- **Trust:** one relationship in each direction, each held separately (`dla.pat-01`'s trust in `dla.ben-01`; `dla.ben-01`'s trust in `dla.pat-01`). They need not be symmetric (Ontology chapter 4, section 4.1).
- **Disclosure:** each side applies its own policy. A grant from Ama to share their recursion competence with `dla.ben-01` (so that Ben's DLA can suggest Ama as a study partner for Ben) applies only to that recipient.
- **Failure:** if one side is unavailable, the other loses nothing it had; messages wait in the sender's outbox and are retried (Chapter 4, section 4.7).
- **Cost:** low. No consensus, no aggregation, no third party.

### 1.6.2 Community hub

A community hub DLA sits at the centre of a community whose members use different DLAs. Members' DLAs federate bilaterally with the hub. The hub aggregates, with consent, a community-level view: which Concepts the community works on, its vocabulary, its norms, participation summaries for consenting members, and community-level statistics.

Properties:

- **Trust:** each member DLA trusts the hub in particular domains: as a source on the community's practices (ability), as a faithful aggregator that respects grants (integrity), and as acting in the community's interest (benevolence). The hub trusts each member DLA as a source of participation summaries.
- **Disclosure:** the hub receives only what members' grants allow, typically participation modes and roles rather than raw activity. It publishes community statistics with differential privacy (Chapter 3, section 3.8.1) and a minimum cohort size.
- **Power:** a hub has more influence than any member DLA, because it sees more. That influence is bounded: the hub cannot write into members' logs, cannot see what members do not grant, and its outputs are weighed by each member under its own trust. Members can leave by revoking grants and ending the agreement.
- **Failure:** the hub is a single point of failure for community-level views but not for members' own models. Members continue with their partial views (Chapter 5, section 5.6.1) while it is unavailable.

The hub topology is the federation counterpart of the technology steward role in Communities of Practice (Chapter 6, section 6.5.1): a component that serves a community, chosen and configured for the community's benefit.

### 1.6.3 Mesh

Many DLAs each federate with several others, without a centre. Meshes arise as federations grow: Pat's DLA federates with Ben's and with the reading group's; the reading group's DLA also federates with another reading group's DLA.

Properties:

- **Trust propagation:** in a mesh, a DLA can estimate trust in a peer it has not negotiated with through peers it has (Ontology chapter 4, section 4.6.2), subject to the maximum path length of 3, recommender discounting and the rule that paths sharing an intermediary are not double counted.
- **Discovery:** a request for help with a Gap can be forwarded, with a hop limit, so that a DLA can benefit from peers of peers without contacting them directly (Chapter 4, section 4.5.3).
- **Risks:** meshes are where sybil and collusion attacks are most effective, because an attacker can create many peers that vouch for each other (Chapter 7, section 7.5). The defences (gating weight zero for unknown peers, independence checks, path limits, and quorum-signed records for shared revocations) are designed for the mesh case.
- **Consistency:** a mesh has no shared state by default. Where a set of DLAs must agree on a fact that affects all of them (most often a revocation), a quorum-signed record or, in the rare cases that need it, a Byzantine-fault-tolerant protocol is used (Chapter 7, section 7.6).

### 1.6.4 Choosing a topology

The topology is not chosen centrally; it is the result of bilateral decisions by each DLA's owner. The design supports all three with one protocol, and gives owners guidance:

| Situation | Recommended shape |
|-----------|-------------------|
| Two people who study or research together | Bilateral |
| A course cohort, reading group or project team with an organiser willing to operate a DLA for it | Community hub |
| A network of research groups or communities that collaborate without a central body | Mesh of hubs, each hub serving one community |
| A person who wants their DLA to help their communities without sharing personal data | Bilateral with the community's hub, public Claims only, no participation grants |

## 1.7 Federation and the four layers

Federation belongs to the social layer of cognition, above the operational, epistemic and reflective layers, with the substrate underneath (ADD chapter 2, `02-vision-and-thesis.md`). Each layer has a federation consequence.

- **Substrate.** The event-service records federation events like any others. The policy-service evaluates disclosure rules for every outbound element. The audit-service exposes federation activity to the human reviewer. The agenda-service schedules outbound retries, scheduled policy exchanges and revocation checks.
- **Operational.** Language models are never called on federated personal data without consent, and the model-broker-service never sends a peer's messages to an external API unless the disclosure policy for each element in them allows it (ADR-010).
- **Epistemic.** Federated Claims and attestations are weighed by local trust. Peers are trustees with facets and domains like any other source.
- **Reflective.** The reflection-service watches for coordination signatures across peers (many low-trust peers pushing the same content), reviews trust in peers after contradictions, and schedules recomputation when a peer's trust drops sharply (Ontology chapter 4, section 4.7).
- **Social.** The federation-gateway owns peers, negotiation, signed exchange and selective disclosure enforcement at the boundary; the community-service owns Community and Participation models, including cross-DLA communities.

## 1.8 Worked example: one exchange in a bilateral federation

`dla.pat-01` (which holds `dla.ben-01` as its local DLA entity `dla.pat-01/dla/0000024610`) and `dla.ben-01` have negotiated a federation agreement covering the domains `java` and `trust-systems` and the message types `claim.offer`, `claim.request` and `gap.help_request`. `dla.pat-01` has just completed an investigation into whether Java records can declare instance fields beyond their components, and recorded:

- Claim `dla.pat-01/claim/0000031177`, text "A Java record cannot declare instance fields other than its components", structured form `declares_instance_fields(java-record, non-component, false)`, claimant the *Java Language Specification* (Resource `dla.pat-01/resource/0000000522`), domain `java`, classification operational, disclosure `public`, confidence `(0.83, 0.02, 0.15)`.
- Evidence: a document excerpt from the specification (locator: section 8.10.3, content hash of the excerpt), and an experiment the DLA ran by compiling a test file (kind `experiment`, source the DLA itself).

The sequence:

1. `dla.pat-01`'s agenda-service notices that `dla.ben-01` raised a public Question in the `java` domain last week, shared under the agreement: "Can records have extra fields?". The discovery-service proposes offering the Claim.
2. The policy-service evaluates the disclosure rules. The Claim is `public`, its evidence references are public (the specification excerpt) and self-generated (the experiment), the agreement covers `claim.offer` in `java`, and no personal data is involved. Disclosure is allowed at claim granularity.
3. The federation-gateway builds the message: the proposition, content hash, claimant reference (with the specification's external reference), domain, modality, evidence references, and `sender_confidence` labelled informative. It records `FederatedMessageSent`, committed as event 31204, so the message identifier is `dla.pat-01/event/0000031204`; only then does it sign the envelope, because the identifier is part of what is signed (Volume 5, chapter 7).
4. `dla.ben-01`'s gateway receives it, verifies the signature against `dla.pat-01`'s current key, checks the agreement and the replay window, and records `FederatedMessageReceived`.
5. It emits `ClaimProposed` with claimant the specification, `origin = federated`, `origin_id = dla.pat-01/claim/0000031177`, and `EvidenceProposed` for each evidence reference, plus a testimony item whose source is `dla.pat-01`.
6. `dla.ben-01`'s model-service finds that it holds the specification as a Resource, resolves the excerpt hash, and confirms the passage. That evidence item becomes local document evidence, weighed by `dla.ben-01`'s own trust in the specification. The experiment cannot be checked locally, so it enters only through the testimony item, discounted by `dla.ben-01`'s trust in `dla.pat-01`.
7. `dla.ben-01` computes its own confidence. It never sees `(0.83, 0.02, 0.15)` as anything more than a label on the incoming message.
8. Later, if the Claim is corroborated by `dla.ben-01`'s own evidence, its trust-service records positive `TrustObserved` evidence for `dla.pat-01` in `java`, ability facet. If it had been refuted, the evidence would be negative, with weight β = 2.

At no point did either DLA write into the other's log, adopt the other's confidence, or disclose anything about a person.

## 1.9 Summary

Federation is interaction between sovereign model maintainers. Each DLA owns its log absolutely and interprets everything it receives under its own trust and policy. Knowledge about the world is federable by reference and content hash; knowledge about people crosses a boundary only by the person's grant; confidence, beliefs and trust cross only as attributed statements for the receiver to weigh. Bilateral, hub and mesh topologies are shapes of the same bilateral relationships. Federation is in the conceptual model from the first event, which is why a DLA can join a federation late with nothing to retrofit.
