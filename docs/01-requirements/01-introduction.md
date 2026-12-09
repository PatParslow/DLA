# Chapter 1: Introduction

## 1.1 Purpose

This Software Requirements Specification states what the Digital Learning Assistant (DLA) must do and how well it must do it. It is the normative companion to the Architecture Description (Volume 2): the architecture explains how the DLA is built, and this volume states the obligations any faithful implementation has to meet, in a form that can be checked. Every requirement is numbered, carries a priority and a roadmap phase, names the sections of the Ontology (Volume 4), the Architecture Description (ADD) and the Interface Specification (Volume 5) it derives from, and states how it is verified. Every requirement of priority Must has at least one acceptance scenario written in Gherkin, using the fictional people and the DLA instance `dla.pat-01` that every volume of the suite shares, with the numbers the Ontology's worked examples produce.

The specification serves four purposes.

1. **Acceptance.** The roadmap in ADD chapter 13 divides construction into eight phases, each closed by an exit gate. The scenarios here are those gates written down as executable tests. A phase is complete when every Must requirement assigned to it, and to every earlier phase, passes.
2. **Protection against drift.** The most likely failure of the DLA is gradual collapse into a language-model wrapper (ADD chapter 14, risk R1). Requirements turn the architectural principles into statements a test can fail. "Language-model output never becomes state without validation" is a principle in ADD chapter 3; DLA-LMI-002 makes it a test that fails the build.
3. **Traceability.** The traceability matrix (`traceability.md`) links each requirement to the ontology section that defines its subject, the ADD section that realises it, the event types and contract clauses that carry it, the decision record that justifies it, the scenario in Volume 8 that exercises it, and the exit gate it belongs to. Reverse checks confirm that every principle, decision, scenario and exit-gate criterion is covered by at least one requirement.
4. **Shared vocabulary for verification.** Reviewers, researchers and implementers (including coding agents) need to agree what "done" means. A requirement such as DLA-TRU-003 fixes that one refutation offsets two corroborations under default parameters, and gives the opinion `(0.667, 0.167, 0.167)` that the trust-service must produce after eight corroborations and one refutation. There is then nothing left to interpret.

## 1.2 Scope

### 1.2.1 The system specified

The DLA is a persistent socio-cognitive system whose primary activity is the maintenance and evolution of interconnected models of knowledge, trust, identity, goals, relationships, communities and discovery processes, built up through long-term participation in human learning (ADD chapter 1, section 1.3). It may perform the functions of a tutor, a research assistant, a reading companion or a community helper, but none of those functions defines it. This specification covers a single DLA instance serving one owner and a bounded set of consenting learners, running on one machine or a small number of machines under one operator, and, in the final phase, its federation with separately owned DLAs.

The requirements cover:

- the epistemic core: Claims, Stances, Evidence, confidence, classification and contradiction (chapter 2, area EPI);
- trust: representation, update, decay, propagation, review and explanation (chapter 2, area TRU);
- goals and the agenda, discovery, and reflection (chapter 3, areas GOL, DIS, REF);
- identity and learner models, communities, and federation (chapter 4, areas IDN, COM, FED);
- the event log and its delivery, deployment and operation, and instrumentation and audit (chapter 5, areas EVT, DEP, AUD);
- language-model integration and interaction with people (chapter 6, areas LMI, INT);
- privacy and safety (chapter 7, areas PRV, SAF);
- performance, capacity and the other quality attributes (chapter 8, area PER).

### 1.2.2 Outside the scope of this specification

The following are excluded, as in ADD chapter 1, section 1.5:

- hosting many owners' DLAs in one multi-tenant installation;
- integration with particular institutional systems (a virtual learning environment, a student records system) beyond the generic ingestion interfaces;
- learned experiential embeddings for trust, which ADR-012 defers to a later version;
- any requirement that the DLA be, become or appear to be conscious or sentient. The consciousness hypothesis (ADR-013) is a research hypothesis about what rich model maintenance might give rise to. No requirement in this volume depends on it, and several (area SAF) forbid the DLA or its documentation to suggest it.

### 1.2.3 What a requirement in this volume is

A requirement states an obligation on the system's observable behaviour or on its construction, in a form a test, an inspection, an analysis or a demonstration can settle. It does not restate design. Where the architecture has made a choice (a single sequencer, subjective-logic opinions, a modularity-based community detector), the requirement states the property the choice must deliver (a total order with no lost events; opinions that never become dogmatic and replay identically; communities detected deterministically from ordered input) and cites the ADD section where the choice is made. An implementation that delivers the property another way would satisfy the requirement, though it would then need an ADR because it departs from the architecture.

Some requirements name a service, because ownership of an element kind is itself a requirement: if any service other than the model-service could record a Claim, the single-writer discipline that keeps authority clear would fail. Some name a numerical parameter, because the parameter's default is part of the specified behaviour and the worked examples depend on it. All such parameters are policy (Ontology chapter 1, section 1.5.1); a requirement that names a default value also requires that the value be held as a policy Claim and cited in explanation records, so that changing it is a recorded decision rather than an edit to code.

## 1.3 Stakeholders and user classes

The DLA's environment is human learning, and its users are participants in its cognition rather than consumers of an interface (AP11). Six classes of user are distinguished. Each has its own needs, its own exposure to risk, and its own set of requirements. The classes follow ADD chapter 4, section 4.1.1, with the peer DLA represented here by the person who operates it.

### 1.3.1 Learner

A learner is a consenting person the DLA supports: in the reference deployment, a student on one of the owner's modules. Ama, Ben, Chen, Dara and Eli are the learners in the suite's examples. A learner is a principal: the DLA builds a learner model for them, made of Claims about their competence, the Stances they hold (stated or inferred), their Goals, their questions, their participation in communities and their preferences.

Learners need help with learning that is accurate about its own confidence; a model of themselves they can see, understand and contest; control over who sees what; and not to be pestered. They are also the people most exposed to the system's failures: an inferred misconception wrongly attributed, a competence judgement treated as authoritative, a disclosure to the wrong party, or a conversational manner that invites them to believe the system cares for them as a person would. Requirements most relevant to learners are in areas IDN (learner models), INT (interaction and the open learner model), PRV (consent, disclosure, erasure) and SAF (claims discipline, safeguarding).

Typical tasks: ask a question about a programming concept; work through a probe exercise the DLA offers; open the "what the DLA thinks you believe" view and contest an inferred stance; grant a tutor access to their progress summary; export their data; withdraw consent and request erasure.

### 1.3.2 Owner and lecturer

The owner is the person or organisation that runs the DLA instance. In the reference deployment the owner is a lecturer, Sam, using the DLA to support the learners on their modules and their own teaching and research. The owner is a principal with goals of their own, controls policy (escalation budgets, outreach limits, which channels are observed), and is usually also the controller for data protection purposes or acts for the institution that is.

The owner needs support for their goals; visibility of learners' progress, but only what learners have granted; control of policy and budgets; and explanations of what the DLA is doing and why. The owner is also a potential source of misuse (ADD chapter 11, Table 11.1, insider misuse), so owner views pass through the same disclosure decisions as anyone else's. Requirements most relevant to the owner are in areas GOL (agenda status and budgets), INT (owner views), PRV (lawful basis, grants), DEP (operation, backup) and LMI (escalation policy).

### 1.3.3 Human reviewer

A reviewer is a designated person with oversight authority (constraint C9). In a personal deployment the reviewer may be the owner; in any deployment involving students the reviewer should be a separate person, so that the owner's access to learner data is itself overseen (ADD chapter 11, section 11.2; ADD chapter 14, OQ-08). The reviewer inspects any state, freezes learning, releases or discards held proposals, rolls back to a snapshot with exclusions, approves escalations of owner-marked classes and consolidations into foundational knowledge, and signs off the bootstrapping review before the DLA is exposed to open input.

Reviewers need complete, out-of-band visibility; commands that take effect quickly and are recorded; alerts that carry the statistics that triggered them; and a workload that does not grow until reviews become cursory (risk R10). Requirements most relevant to reviewers are in areas AUD, SAF and EVT (rollback).

### 1.3.4 Researcher

A researcher studies the DLA's behaviour or uses it in their own enquiries. Rowan is the researcher in the suite's examples: they investigate claims about trust systems and use the DLA's discovery machinery to do so (Volume 8, SCN-02). The owner may also be a researcher studying their own DLA.

Researchers need access to logs, explanations and evaluation measures; reproducibility (a replayed log must yield the same values); and results reported under the claims discipline, including negative and unremarkable results. Requirements most relevant to researchers are in areas EPI, TRU and DIS (the epistemic machinery they rely on), EVT (replay), AUD (explanations) and SAF (reporting discipline).

### 1.3.5 Community member

A community member participates in a community the DLA observes, such as a module forum or a study group's channel, without necessarily being a principal. Many community members never consent to personal modelling and may not interact with the DLA at all. They appear as claimants (what they say is recorded and attributed) and in aggregate community statistics.

Community members need observation to follow the community's agreed terms, and not to be modelled personally without consent. They are the people most likely to be affected by the DLA without having chosen it, which is why the requirements on non-principals are strict: no competence or stance inference, aggregate or pseudonymous participation only, and observation only where both the owner and the community have agreed (areas COM, PRV, IDN).

### 1.3.6 Peer DLA operator

A peer DLA operator runs another DLA, separately owned, with which `dla.pat-01` federates in the final phase: `dla.reading-cop-01` serving a reading Community of Practice, or `dla.ben-01`, the personal DLA of the learner Ben. The operator needs trust negotiation on clear terms; selective, consented sharing; signed and verifiable exchange; attestations that can be revoked; and assurance that their DLA's content will be weighed by the receiver's own trust rather than imported as truth. Requirements most relevant to peer operators are in area FED, with PRV for disclosure.

### 1.3.7 Other stakeholders

Two further stakeholders have requirements placed on their behalf without being users:

- **The institution**, where the DLA is deployed for students, is the controller or joint controller of learners' personal data, sets safeguarding and reporting policy, and needs a data protection impact assessment before deployment (DLA-PRV-014, DLA-SAF-015).
- **Implementers**, human or coding agents, need requirements precise enough that "done" is decidable. The verification method on each requirement, and the scenario for each Must, exist for them.

## 1.4 Product perspective and functions

The DLA is a set of fifteen services, each a PatLang program, communicating through a durable file-based message fabric around a single event log (ADD chapter 5). The log is the system of record; every model is a projection rebuilt by replay; language models are reached only through the model-broker-service and only at the boundary. Figure 4.1 in ADD chapter 4 shows the system context: owner, learners, reviewer and community members on one side; local Ollama, optional Claude escalation, local and web resources, messaging channels, an isolated code runner and, in phase P7, peer DLAs on the other.

In outline, the DLA:

1. records everything it observes (conversation turns, documents, activity, participation) as observation events, and everything anyone or anything suggests as proposal events;
2. maintains attributed Claims with evidence and computed confidence, and the DLA's own Stances on them (Beliefs);
3. maintains directed, domain-scoped, faceted Trust relations, updated from outcomes and propagated through recommenders;
4. represents what it does not know as Gaps, Questions and Contradictions, and plans investigations to reduce uncertainty using Methods that themselves accumulate trust;
5. holds persistent Goals for itself, its learners and its communities, and works towards adopted ones through an agenda that runs whether or not anyone is talking to it;
6. maintains a self model, learner models and community models, open to inspection and, for learners, to contest;
7. detects communities and Communities of Practice from interaction patterns;
8. converses with people, deciding what to say from its models and using language models only to phrase it;
9. protects personal data through consent, element-level disclosure, data subject rights and erasure;
10. gives reviewers inspection, freeze and rollback; and
11. in phase P7, federates with peer DLAs under negotiated trust and selective disclosure.

## 1.5 Operating environment

**Hardware.** The reference hardware (ADD chapter 4, section 4.3) is a laptop or workstation with eight or more cores, 32 GB of memory, solid-state storage, and a GPU or Apple-silicon-class accelerator able to run a 7–8 billion parameter language model locally. The workstation profile adds 32–64 GB of memory and a GPU sized for the chosen local models (ADD chapter 12, section 12.5.2).

**Operating system and toolchain.** Services are compiled with the PatLang v2 compiler to native Windows x64 executables. PatLang's WebAssembly target runs under Node on other operating systems, with lower performance, and Linux native builds exist in the toolchain; both are subject to the same tests as the Windows build before use (DLA-DEP-016).

**Language models.** Ollama runs on the DLA's host (or, in the multi-machine profile, on a GPU server reached through a bridge pair on untrusted networks) with instruction-tuned models from the Qwen and Llama families. Claude escalation, when enabled, is an outbound HTTPS call from the model-broker-service using PatLang's TLS client.

**Network.** PatLang's listeners bind 127.0.0.1 unless a program declares `tcp_allow_incoming()`, and the DLA terminates TLS at a bridge rather than with PatLang's TLS server, whose handshakes are slow. All services listen on localhost; only the interaction-service and the federation-gateway may also declare incoming connections. Remote access by learners and the reviewer passes through a TLS-terminating, authenticating transport bridge on the same host, and so does inbound federation traffic until federation messages are sealed end to end. Outbound connections (escalation, web retrieval, outbound federation) are made directly after `tcp_allow_remote()`.

**Storage.** The data directory holds the log segments, snapshots, queue topics, effect journals, replay workspaces and keys (ADD chapter 12, section 12.2). Only the DLA's service account can write it.

**Scale.** The reference scale is one owner and 40 learners, up to 10 observed communities with up to 300 observed people, about 200 conversations a week averaging 20 turns, 2,000 documents in the first year, about 30,000 events a week (1.5 million a year), about 250,000 active Claims and 20,000 Trust relations after a year. These are design targets, not limits; chapter 8 states the performance requirements against them.

## 1.6 Constraints

The constraints C1–C9 of ADD chapter 1, section 1.6 bind every requirement in this volume. Each is restated with the requirements it most directly gives rise to.

**C1. PatLang is the implementation language (ADR-011).** Services are PatLang programs built with the v2 toolchain. Requirements that depend on a PatLang capability the language lacks cite the gap and its interim approach rather than assuming the capability. DLA-DEP-001 and DLA-DEP-016 state the build obligations; DLA-PER-015 states the byte-list obligation that follows from PatLang's per-call cost of string indexing.

**C2. Randomness is used only for secrets.** PatLang's `random_bytes` is used only for secret material; identifiers are deterministic (DLA-EVT-010, ADR-015) and random choices that affect state are recorded in events. Federation key material derives from an installation seed drawn at installation (DLA-FED-015). Erasure uses segment rewriting rather than crypto-shredding until PatLang publishes its authenticated encryption as a package separate from `tls` (DLA-PRV-009, DLA-PRV-018).

**C3. Incoming connections are declared; TLS ends at the bridge.** Services listen on localhost, and only two may declare incoming connections (DLA-DEP-002). Remote access, and inbound federation until messages are sealed end to end, need the transport bridge (DLA-FED-003). The fabric is file-based, so services that share it share a file system (DLA-DEP-017).

**C4. PatLang has no sandbox.** Code supplied by learners, peers or language models never runs inside a DLA service; any such execution uses the isolated runner (DLA-SAF-014, DLA-DEP-014).

**C5. The durable message queue is single-writer per topic.** Every service has its own outbox topic, and exactly one sequencer writes the log (DLA-EVT-002).

**C6. Local-first operation (ADR-010).** The DLA runs fully on its owner's hardware with local language models and works without external network access (DLA-DEP-007, DLA-LMI-008). Escalation is optional, consented, budgeted and logged (DLA-LMI-009, DLA-LMI-010).

**C7. Learner data is personal data under UK GDPR and the Data Protection Act 2018.** Consent and lawful-basis records, purpose limitation, data subject rights including erasure, retention limits and disclosure control are required (area PRV).

**C8. Claims discipline (ADR-013).** No documentation, interface or generated output asserts or implies that the DLA has subjective experience (DLA-SAF-001 to DLA-SAF-004).

**C9. Human oversight.** Any deployment involving real learners has a designated reviewer with authority to inspect, freeze learning and roll back (DLA-SAF-010 to DLA-SAF-013, DLA-SAF-017).

## 1.7 Assumptions

The requirements assume the following. If an assumption fails, the requirements that depend on it must be revisited, and the dependency is named.

- **A1. A single operator controls the host.** The DLA's service account, data directory and keys are under one operator's control, and the host's file-system permissions are effective. The integrity of the log (DLA-EVT-006) and the separation of the isolated runner (DLA-SAF-014) depend on it.
- **A2. Host clocks are approximately correct.** Timestamps drive decay, expiry and scheduling, but never ordering (DLA-EVT-023). A clock that steps backwards is tolerated by the sequencer's non-decreasing `recorded_at` rule; a clock that is wrong by days would distort decay and expiry, which depend on `occurred_at`.
- **A3. A local language model of the 7–8B class is available for normal operation.** The DLA must still work without one (DLA-LMI-015), but the responsiveness requirement (DLA-PER-003) and the extraction precision requirement (DLA-LMI-017) assume one.
- **A4. The controller establishes a lawful basis.** The architecture supports whatever basis the controller chooses for each processing purpose; choosing it is the controller's responsibility (ADD chapter 11, section 11.4.1). Area PRV assumes consent is the basis for most learner modelling.
- **A5. A reviewer is available in deployments with real learners.** The safety requirements assume a designated reviewer who reads alerts and acts on held proposals within days, not months. Risk R10 covers the case where this assumption weakens.
- **A6. Observed communities have agreed to observation.** The DLA cannot verify that a community's members were told it is observed; it requires the owner to record the community's agreement (DLA-COM-010) and acts on that record.
- **A7. Policy parameter defaults are reasoned starting points.** Evidence weights, asymmetry, decay and thresholds are not measured values (ADD chapter 14, OQ-02, OQ-03). Requirements fix the defaults so that behaviour is reproducible, and require that they be revisable as recorded policy changes (DLA-REF-005).

## 1.8 Dependencies

- **D1. PatLang v2 toolchain** (`v2.exe`, `v2_interp.exe`) and its libraries: the durable queue, signals and task registry, JSON, exact rationals, logic rule stores, the goal-oriented action planner, the TLS 1.3 client, SHA-256 and Ed25519 (packages `sha256`, `curve25519`, `trust`). Capability gaps are registered in Volume 6.
- **D2. PatLang's Gherkin runner** (`self_hosting/lib/gherkin.patlang`), which runs the acceptance scenarios in this volume (README, section "Acceptance scenarios").
- **D3. Ollama** with at least one instruction-tuned local model for routine language tasks.
- **D4. Claude API**, optional, for escalation.
- **D5. The transport bridge**, a TLS-terminating, authenticating reverse proxy outside PatLang, required for remote access, and for inbound federation until federation messages are sealed end to end (ADD chapter 12, section 12.5.2; Volume 7, chapter 4, section 4.8).
- **D6. The isolated code runner**, a separate operating-system account and launcher with resource limits enforced by the operating system.
- **D7. Institutional single sign-on**, where available, for authenticating learners and the owner at the bridge; otherwise per-person credentials issued at enrolment.

## 1.9 Requirement areas and their relationships

The sixteen areas follow the conventions (section 2). They are grouped into chapters by the layer of the architecture they mostly concern, but they are not independent. Three dependencies run through the whole volume and are worth stating once.

First, **the event log underlies everything**. Almost every requirement in other areas is verified by inspecting events: an EPI requirement that confidence is recomputed when evidence is rejected is checked by finding the `EvidenceRejected` event and the `ConfidenceUpdated` event it caused, with the explanation record. Area EVT is therefore the precondition for testing anything else, which is why it falls in phases P0 and P1.

Second, **trust and privacy cross every boundary**. Trust weighs evidence (EPI), gates learning (SAF), selects methods (DIS), informs disclosure (PRV) and decides federation (FED). Privacy constrains what can be recorded about whom (IDN, COM), what can be sent to a language model (LMI) and what can be shown to whom (INT). Requirements in these areas are cited from many others; the traceability matrix shows the links.

Third, **language models are confined by requirements in several areas**. LMI-002 forbids model output becoming state without validation; EVT-011 forbids re-calling models during replay; INT-002 makes response content a product of the models, not of the language model; SAF-001 constrains what generated text may say about the DLA itself. Together these are the main defence against risk R1.
