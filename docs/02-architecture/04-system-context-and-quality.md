# Chapter 4: System Context and Quality Attributes

This chapter places the DLA in its environment (the people, systems and other DLAs it interacts with) and sets out the quality attributes the architecture must deliver, as measurable scenarios.

## 4.1 System context

**Figure 4.1: System context.**

```mermaid
flowchart LR
    Owner([Owner / lecturer])
    Learner([Learners])
    Reviewer([Human reviewer])
    Community([Community members])
    subgraph DLA[DLA instance]
      Core[Services and event log]
    end
    Ollama[(Ollama: local language models)]
    Claude[(Claude API: escalation)]
    Docs[(Local documents and resources)]
    Web[(Web resources)]
    Channels[(Messaging channels: chat UI, email, forum feeds)]
    Peer[[Peer DLAs]]
    Runner[[Isolated code runner]]
    Owner <--> Core
    Learner <--> Core
    Reviewer <--> Core
    Community <--> Channels
    Channels <--> Core
    Core --> Ollama
    Core -.consented, logged.-> Claude
    Docs --> Core
    Web --> Core
    Core <-.phase 7.-> Peer
    Core --> Runner
```

The DLA sits at the centre. People reach it directly, through its own conversational interface and open learner model views, or indirectly through channels it observes (a course forum feed, a study group's chat export) where its owner and the community have agreed to that. It reads local documents and, where permitted, web resources. It calls local language models through Ollama for all routine language work and, only when policy allows, escalates to Claude. It runs untrusted code (learners' programs, for example as a measurement method) only in an isolated runner. In the final roadmap phase it exchanges signed messages with peer DLAs.

### 4.1.1 Actors

| Actor | Relationship to the DLA | What they need from it |
|-------|------------------------|------------------------|
| **Owner** | The person (or organisation) who runs the DLA instance, for example a lecturer. Principal; usually also a reviewer. | Support for their own goals (teaching, research); visibility of learners' progress (only what learners have granted); control of policy, budgets and escalation. |
| **Learner** | A consenting person the DLA supports. Principal with a learner model. | Help with learning; an accurate, inspectable, contestable model of themselves; control over disclosure; not being pestered. |
| **Human reviewer** | A designated person with oversight authority (may be the owner, or an independent colleague for deployments involving students). | Inspection of any state, freeze and rollback, approval of escalations and consolidations, alerts on anomalies. |
| **Community member** | A person who participates in an observed community, not necessarily a principal. | That observation follows the community's agreed terms; that they are not modelled personally without consent. |
| **Peer DLA** | Another DLA, separately owned. | Trust negotiation, selective sharing, attestations, collaborative discovery (Volume 7). |
| **Researcher** | Someone studying the DLA's behaviour (may be the owner). | Access to logs, explanations and evaluation measures under the claims discipline. |

### 4.1.2 External systems

| System | Interface | Direction | Notes |
|--------|-----------|-----------|-------|
| Ollama | HTTP on localhost (`ollama_chat_once` in `self_hosting/lib/ollama.patlang`) | out | Qwen and Llama models. No embeddings call in PatLang's client yet (GAP in Volume 6). |
| Claude API | HTTPS, direct from the model-broker-service (PatLang's TLS 1.3 client after `tcp_allow_remote()`) | out | Escalation only; consented; logged; budgeted (chapter 10). |
| Local file system | PatLang file and VFS calls | in/out | Documents for ingestion; the DLA's own storage (chapter 12). |
| Web | HTTPS fetch via TLS client | in | Resource retrieval where policy permits; robots and licences respected. |
| Messaging channels | Adapters producing observation events | in/out | A conversational UI served by the interaction-service; adapters for forum or chat exports. |
| Isolated code runner | Process boundary with resource limits | out/in | For executing untrusted code as a measurement or experiment method (chapter 11). |
| Peer DLAs | Signed federation messages: outbound direct over the TLS client; inbound through the transport bridge until messages are sealed end to end, then directly to the federation-gateway's incoming listener | in/out | Phase 7 (Volume 7). |

## 4.2 Quality attributes

Quality attributes are expressed as scenarios: a stimulus, the environment, the expected response and a measure. Each is traced to requirements in Volume 1 and to the parts of the architecture that deliver it.

### 4.2.1 Explainability

| | |
|---|---|
| **Stimulus** | A learner asks why the DLA thinks they do not yet understand interfaces. |
| **Environment** | Normal operation; learner model with several months of history. |
| **Response** | The interaction-service retrieves the competence Claim's explanation record and renders it: the evidence items, their sources and methods, discounts and the resulting opinion, in plain language, with links to the activities concerned. |
| **Measure** | Every computed value has an explanation record (verified by replay check); 100% of explanation chains terminate in observed events; rendering in under 2 seconds excluding any language-model phrasing. |
| **Delivered by** | Explanation records (Ontology chapter 1, section 1.9); chapter 7; chapter 9. |

### 4.2.2 Auditability and replayability

| | |
|---|---|
| **Stimulus** | A reviewer suspects the DLA learned something harmful from a coordinated group of new forum accounts two weeks ago. |
| **Environment** | Normal operation; snapshots daily. |
| **Response** | The reviewer queries all Claims whose provenance includes the accounts; inspects gated-learning weights; freezes learning in the affected domain; rolls back to the snapshot before the episode; the DLA replays later events with the accounts' contributions excluded by a reviewer rule. |
| **Measure** | Freeze takes effect within 1 second of the command for new proposals; rollback plus replay of two weeks of events completes in under 30 minutes on reference hardware (chapter 12); post-rollback projections equal a from-scratch replay with the same exclusion. |
| **Delivered by** | Chapter 6 (snapshots, replay); chapter 11 (freeze, rollback). |

### 4.2.3 Determinism

| | |
|---|---|
| **Stimulus** | The log is replayed on a different machine. |
| **Response** | Every projection, opinion, identifier and decision is identical. |
| **Measure** | Byte-identical serialised projections after replay (excluding fields defined as host-local, such as cache timestamps). |
| **Delivered by** | Deterministic identifiers (ADR-015); exact rational arithmetic and quantisation (ADR-018); total order from the single sequencer (ADR-005); language-model outputs recorded in the log rather than regenerated on replay (chapter 6). |

### 4.2.4 Privacy

| | |
|---|---|
| **Stimulus** | A learner withdraws consent and requests erasure. |
| **Response** | Interaction stops modelling them immediately; within the policy period, all their personal elements are erased from projections, snapshots and the log by the erasure mechanism; the DLA confirms with a report of what was erased. |
| **Measure** | No personal element of the learner is retrievable by any query or replay after completion; completion within one calendar month of the request (the statutory period) and by default within 24 hours. |
| **Delivered by** | Chapter 11 (erasure), policy-service. |

### 4.2.5 Responsiveness

| | |
|---|---|
| **Stimulus** | A learner sends a message in conversation. |
| **Environment** | Laptop deployment; local 7–8B-parameter model; normal background load. |
| **Response** | The DLA replies. |
| **Measure** | Event sequencing and fan-out adds under 50 ms at the 95th percentile; end-to-end reply latency is dominated by the language model and stays within 1.5× the bare model's generation time for the same output length. |
| **Delivered by** | Chapter 6 (fabric performance); chapter 10 (broker); the interaction-service reads projections directly for context assembly. |

### 4.2.6 Robustness to manipulation

| | |
|---|---|
| **Stimulus** | Fifty new accounts in an observed forum repeatedly assert a false Claim over one hour. |
| **Response** | The Claims are recorded as ephemeral with the accounts as claimants; trust gating gives them zero learning weight; the coordination signature triggers a domain freeze and reviewer alert; nothing is promoted to operational knowledge. |
| **Measure** | No promotion of the asserted Claim; alert within 10 minutes of the signature threshold being crossed. |
| **Delivered by** | Trust-gated learning (Ontology chapter 4, section 4.9); chapter 11. |

### 4.2.7 Availability and recoverability

| | |
|---|---|
| **Stimulus** | A service crashes mid-update; or the host loses power. |
| **Response** | Restarted service resumes from its last acknowledged inbox position; no accepted event is lost; projections are rebuilt from the latest snapshot plus log. |
| **Measure** | Zero lost accepted events; service recovery under 60 seconds; full cold start (snapshot + replay of up to one day of events) under 5 minutes on reference hardware. |
| **Delivered by** | Per-message durable queue files; sequencer write-ahead discipline with `file_sync` before each commit is acknowledged (chapter 6, section 6.4); snapshots. |

### 4.2.8 Evolvability

| | |
|---|---|
| **Stimulus** | A new event field or a new element kind is needed. |
| **Response** | A new schema version is registered; upcasters convert old events on read; services that do not care about the change keep working. |
| **Measure** | Adding an optional event field requires no change to non-interested services; replay of the full log succeeds across every schema version. |
| **Delivered by** | Event versioning (chapter 6); Volume 5. |

### 4.2.9 Graceful degradation

| | |
|---|---|
| **Stimulus** | Ollama is unavailable. |
| **Response** | Perception from free text pauses (observations are still recorded and queued for later extraction); structured interaction (open learner model views, goal lists, explanation rendering from templates) continues; background reflection continues; the self model records the degraded state and the interaction-service tells people. |
| **Measure** | No event loss; queued extraction catches up when Ollama returns. |
| **Delivered by** | AP8; chapter 10. |

### 4.2.10 Bounded growth

| | |
|---|---|
| **Stimulus** | Three years of operation with 40 learners. |
| **Response** | Ephemeral content expires and is compacted; stable and retired Claims drop out of active projections; memory use of projections stays within budget. |
| **Measure** | Active projection memory under 4 GB at the reference scale (chapter 12, section 12.6); log growth roughly linear in interaction volume, not superlinear. |
| **Delivered by** | Ontology chapter 7 (retention, compaction); chapter 6. |

## 4.3 Reference scale

Capacity planning and performance requirements are stated against a reference scale for a single DLA instance:

| Dimension | Reference value |
|-----------|----------------|
| Principals | 1 owner, 40 learners |
| Observed communities | up to 10, total up to 300 people observed |
| Conversations | 200 per week, average 20 turns |
| Documents ingested | 2,000 over the first year |
| Events | about 30,000 per week; about 1.5 million per year |
| Active Claims | about 250,000 after one year |
| Trust relations | about 20,000 |
| Reference hardware | laptop or workstation, 8+ cores, 32 GB RAM, GPU or Apple-silicon-class accelerator able to run a 7–8B-parameter model locally; SSD storage |

These figures are design targets, not limits. Chapter 12 describes how deployment changes as scale grows, and chapter 6 describes the event-log design choices that keep cost linear. Performance claims in this suite are to be checked by benchmarks at at least four sizes (for example 1/8, 1/4, 1/2 and 1× the reference event volume), confirming roughly linear scaling, before being relied on.
