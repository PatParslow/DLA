# Chapter 1: Introduction

## 1.1 Purpose of this document

This Architecture Definition Document (ADD) defines the architecture of the Digital Learning Assistant (DLA): its components, how they interact, the data they maintain, how it is deployed, and the order in which it is built. It answers two questions: *what is the DLA?* and *how is the DLA constructed?*

The ADD is one volume of a suite (see [`../README.md`](../README.md)). It relies on the Ontology (Volume 4) for the definition of every data structure, on the Interface Specification (Volume 5) for exact event schemas and service contracts, and on the Rationale (Volume 3) and the Architecture Decision Records (Volume 9) for the reasons behind its decisions. Where this document summarises something another volume defines, the other volume governs.

The ADD is intended to be sufficient, together with the Ontology and the Interface Specification, for a competent engineering team that has never seen the discussions behind the DLA to build a faithful implementation, and to understand why it differs from conventional agent frameworks.

## 1.2 Audience

- **Architects and reviewers**, who need the whole structure and its justification. Chapters 2 to 5 give the structure; chapter 14 gives the risks and open questions.
- **Implementers**, including coding agents, who need precise responsibilities, flows and constraints. Chapters 5 to 12, read with Volumes 4, 5 and 6.
- **Researchers**, who need to know what the architecture makes possible and what it leaves open. Chapters 2, 7 to 9 and 14.
- **Operators and reviewers of a deployment**, who need to know how it runs, how it is monitored and how a human intervenes. Chapters 11 and 12.

## 1.3 What the DLA is

The DLA is a persistent socio-cognitive system. Its primary activity is the maintenance and evolution of interconnected models of knowledge, trust, identity, goals, relationships, communities and discovery processes, built up through long-term participation in human learning activities.

Each part of that sentence carries architectural weight:

- **Persistent.** A DLA instance lives for years. It keeps its models between conversations, continues working when nobody is talking to it, and must be able to explain, years later, why it holds any position it holds. Persistence drives the event-sourced design (chapter 6) and the agenda (chapter 8).
- **Socio-cognitive.** The DLA's cognition is bound up with the people and communities it participates in. It models people, groups and practices as first-class entities (Ontology chapters 2 and 6), and expects much of its development to come from relationships (AP11).
- **Maintenance and evolution of models.** The system exists to keep models: create them, revise them, connect them, challenge them, retire them. Answering a question is one occasion for model maintenance, not the system's purpose (AP1, ADR-001).
- **Interconnected.** The models are not separate stores. A learner's competence Claim is evidence in a community model; trust in a source weighs a Claim's confidence; a contradiction becomes a gap that drives an investigation that updates trust in a method. Connections are first-class (Ontology chapter 2).
- **Knowledge, trust, identity, goals, relationships, communities, discovery processes.** These are the DLA's subject matter. Each has a defined place in the ontology and an owning service (chapter 5).
- **Long-term participation in human learning.** The DLA's environment is learning: individual learners, teaching, research, Communities of Practice. It participates in that environment rather than serving content into it.

## 1.4 What the DLA is not

The DLA is not a chatbot, a teaching assistant, a recommendation engine, a retrieval-augmented generation (RAG) system, a personal knowledge manager or a conventional agent framework, although it may perform the functions of all of these. The distinction is architectural, not a matter of branding:

| System type | What it is organised around | What the DLA does differently |
|-------------|----------------------------|-------------------------------|
| Chatbot | Conversation turns | Conversation is one source of events among many; the DLA works between conversations. |
| RAG system | Retrieving passages to condition a language model's answer | Knowledge is held as attributed Claims with evidence and confidence, not as passages; language models work only at the boundary. |
| Recommender | Predicting what a user will engage with | The DLA models what learners understand and believe, and plans discovery to reduce uncertainty. |
| Personal knowledge manager | A user's notes and links | The DLA maintains its own models, weighs sources by trust, and models communities and other people. |
| Agent framework | Planning and executing actions towards a task | Action is a consequence of model maintenance. Goals persist for months; the system's question is "how are models maintained?" rather than "how is the task done?". |

The most likely failure of a DLA project is gradual collapse into one of these, especially "language model plus vector database plus tools plus chat interface", while keeping the DLA's vocabulary. The anti-patterns in Volume 9 describe how that happens and how to detect it.

## 1.5 Scope of this version of the architecture

This ADD defines the complete target architecture, and a phased roadmap (chapter 13) for reaching it. The architecture covers:

- a single DLA instance serving one owner and a bounded set of consenting learners (for example, a lecturer and the students on their modules), running on one machine or a small number of machines under one operator;
- the full cognitive substrate: event log, models, trust, goals, discovery, reflection, identity and community modelling;
- integration with local language models through Ollama and logged escalation to Claude;
- interaction with people through conversation, notifications and open learner model views;
- federation between separately owned DLAs (the final roadmap phase).

Out of scope for this version:

- deployment as a multi-tenant service hosting many owners' DLAs in one installation;
- integration with specific institutional systems (virtual learning environments, student records), beyond the generic ingestion interfaces in chapter 5;
- learned experiential embeddings for trust (ADR-012; a later extension designed for in Ontology chapter 4, section 4.10);
- any claim, goal or requirement that the DLA be conscious or sentient (ADR-013). The consciousness hypothesis (Rationale chapter 3) shapes research questions, not deliverables.

## 1.6 Constraints

The architecture is shaped by the following constraints. Each is stated with its source and its main consequences.

**C1. PatLang is the implementation language (ADR-011).** Services are PatLang programs built with the v2 toolchain. Consequences: the design uses PatLang's native constructs (rule stores, the planner, `when`/`emit` events, contracts, the message queue, signals, exact rationals) where they fit, and where PatLang lacks something the design names a capability gap (Volume 6) rather than assuming it exists.

**C2. Randomness is used only for secrets.** PatLang provides `random_bytes(n)`, which draws from the operating system's random source and is fit for secrets, but replay must reproduce every state change exactly. Consequences: identifiers are deterministic (ADR-015); random bytes are used only for secret material that never enters the log as a value to be recomputed (keys, nonces, per-person erasure keys); any random choice that affects state (for example a sampled exercise or a tie-break) is recorded in the event that makes it and reused on replay, never drawn again. Federation key material is derived from an installation seed drawn with `random_bytes`, with recovery seeds held off the host (Volume 7).

**C3. PatLang's network reach is declared in the source, and TLS is terminated at the bridge.** A listener binds 127.0.0.1 unless the program declares `tcp_allow_incoming()` and makes it with `tcp_listen_incoming(port)`; `tcp_disallow_incoming()` withdraws the permission. Outbound connections to other hosts need the declaration `tcp_allow_remote()`. A service can therefore be reached from another machine. PatLang's `tls` package has a TLS 1.3 server as well as its client, but a handshake costs the server about 3 seconds with no resumption (GAP-28 in Volume 6), so the DLA does not terminate TLS in its services (ADR-019; OQ-15). Consequences: only the interaction-service and the federation-gateway may declare incoming connections, and every other service listens on 127.0.0.1 only. Traffic that carries personal data from another machine arrives through a TLS-terminating transport bridge that forwards to loopback ports (chapter 12, Volume 7). That covers remote learners and reviewers, and federation until its messages are sealed end to end (ADR-019; Volume 7, chapter 4, section 4.8.5). Services share a file-based fabric, so all DLA services run on one host in the base deployment (constraint on the fabric, GAP-03).

**C4. PatLang has no sandbox.** A PatLang program can run processes and read and write any file the user can. Consequences: the DLA never executes code supplied by learners, peers or language models inside its own services; any such execution (for example running a learner's program as a measurement method) goes through a separately isolated runner with its own constraints (chapter 11).

**C5. PatLang's durable message queue is single-writer per topic.** Its documentation states that two concurrent writers to the same topic can race on id allocation, and that the mitigation is a separate topic per writer. Consequences: every service has its own outbox topic, and exactly one sequencer writes the event log (ADR-005, chapter 6).

**C6. Local-first operation (ADR-010).** The DLA must run fully on its owner's hardware, with local language models, and work without network access to external services. External escalation is optional, logged and subject to consent. Consequences: the model broker's routing (chapter 10); no external dependency in the critical path.

**C7. Learner data is personal data.** In the UK, processing it falls under UK GDPR and the Data Protection Act 2018. Consequences: consent and lawful basis records, purpose limitation, data subject rights including erasure in an event-sourced log, retention limits, disclosure control (chapter 11).

**C8. Claims discipline (ADR-013).** No documentation, interface or generated output may assert or imply that the DLA has subjective experience. Consequences: constraints on the interaction-service's output, on the self model's presentation, and on how evaluation results are reported (chapter 11).

**C9. Human oversight.** Any deployment involving real learners has a designated human reviewer with authority to inspect, freeze learning and roll back (ADR-014). Consequences: the audit-service and reviewer console (chapter 11), checkpointing (chapter 6).

## 1.7 Structure of this document

| Chapter | Content |
|---------|---------|
| 1 | This introduction. |
| 2 | Vision and architectural thesis: the DLA as a model ecology, its substrates and layers, and the role of people. |
| 3 | Architectural principles AP1–AP11, each with rationale, consequences, examples and violations. |
| 4 | System context and quality attributes: actors, external systems and the measurable qualities the architecture must deliver. |
| 5 | Logical architecture: layers, the service catalogue, ownership and topology. |
| 6 | Event architecture: the log, sequencing, delivery, proposals, projections, snapshots, replay, versioning and retention, with the key flows. |
| 7 | Epistemic and trust runtime: how confidence and trust are computed, propagated, reviewed and explained at run time. |
| 8 | Goals, discovery and reflection runtime: the agenda, the goal engine, gap detection, investigation planning and execution, reflection cycles. |
| 9 | Identity, learner and community runtime: the self model, learner models and the open learner model, community detection. |
| 10 | Language model integration: the model broker, prompt contracts, proposal validation, local models and escalation. |
| 11 | Security, privacy, safety and audit. |
| 12 | Deployment architecture. |
| 13 | Implementation roadmap. |
| 14 | Risks, capability gaps and open questions. |

## 1.8 Terms and conventions

Terms are used as defined in the [glossary](../00-conventions/glossary.md). Identifier formats, naming rules, diagram conventions and normative language follow [conventions](../00-conventions/conventions.md). In particular, "model" in this document always means a maintained structure of model elements; a statistical language model is always called a "language model".
