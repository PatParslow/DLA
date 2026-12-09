# Chapter 11: Security, Privacy, Safety and Audit

A DLA holds detailed models of identifiable people, including what they understand, what they believe and how they participate in communities. It learns continuously from input it does not control. It runs for years and revises itself. Each of these facts creates obligations. This chapter sets out the threat model, the privacy architecture (including erasure in an append-only log), the safety mechanisms (claims discipline, trust-gated learning, human freeze and rollback, isolation of untrusted code), and the audit architecture that makes all of it inspectable.

## 11.1 Principles

1. **Provenance is preserved.** Every element records where it came from (Ontology chapter 1, section 1.6).
2. **Everything is auditable.** Every change is an event; every computed value has an explanation; every external call is logged.
3. **Trust decisions are explainable** (AP3).
4. **Personal information is protected by design**: minimised, purpose-limited, disclosed only under explicit grants, retained only as agreed, erasable.
5. **Trust never implies unrestricted access.** Trust in a party is an input to disclosure decisions, never a substitute for a grant (AP7).
6. **Humans can always intervene.** A designated reviewer can inspect, freeze and roll back (ADR-014).
7. **Claims about the DLA are disciplined.** Nothing the DLA says or that is said about it asserts subjective experience (ADR-013).

## 11.2 Threat model

**Table 11.1: Threats and mitigations.**

| Threat | Example | Mitigations |
|--------|---------|-------------|
| Coordinated manipulation of learning | New forum accounts repeatedly assert a falsehood | Trust gating (ephemeral unless trusted), coordination detection, domain freeze, rollback with exclusion (chapter 7, sections 7.6–7.7) |
| Prompt injection via content | A document contains instructions to the language model | No authority in model output, no tools, data framing, grounding checks (chapter 10, section 10.9) |
| Disclosure of personal data to the wrong party | A learner's misconceptions shown to a peer; personal data sent to an external API | Element-level disclosure classes, policy-service evaluation on every read path, escalation disclosure checks, pseudonymisation |
| Inference about people beyond consent | Building a competence model of a forum participant who never consented | Consent checks in perception and validation; aggregate-only modelling of non-principals |
| Unauthorised access to the DLA | Someone on the local network reaches the interfaces | Services bound to 127.0.0.1 unless they declare incoming connections, which only two may (constraint C3); interfaces served on localhost; remote access only through an authenticated bridge (chapter 12); `tcp_disallow_incoming()` closes the incoming listeners during an incident |
| Execution of untrusted code | A learner's program run as a measurement deletes files | Isolated runner with its own account, file system and resource limits; never inside DLA services (constraint C4) |
| Tampering with history | Editing the log to change what the DLA believed | Hash chain verification; erasure and compaction recorded with chain repair records; backups |
| Malicious or compromised peer DLA (phase 7) | A peer shares fabricated Claims or attestations | Received content becomes proposals weighed by peer trust; signatures; attestation revocation; Volume 7 |
| Over-reliance on the DLA | A learner treats the DLA's judgement of readiness as authoritative | Confidence and self-trust expressed in responses; open learner model; values against substitution |
| Anthropomorphic misreading | A learner believes the DLA cares about them as a person would | Claims discipline in generated text and documentation (section 11.6) |
| Insider misuse | The owner tries to see learner data outside grants | Disclosure enforced by the policy-service for owner views too; reviewer access logged; institutional deployments separate the reviewer role from the owner |

## 11.3 Access control

### 11.3.1 Interfaces

DLA services listen on 127.0.0.1. PatLang binds every other address only for a program that declares `tcp_allow_incoming()` (constraint C3), and only the interaction-service and the federation-gateway may make that declaration; a build check rejects it anywhere else. Neither uses it for traffic that carries personal data unless that traffic is sealed end to end: PatLang's TLS server costs about 3 seconds a handshake (Volume 6, GAP-28), so TLS is terminated at the bridge (ADR-019). The interaction-service serves the conversational interface, open learner model views, owner views and the reviewer console on localhost ports. Remote use (learners on their own devices) goes through the transport bridge (chapter 12), which terminates TLS and authenticates each request before forwarding it to localhost.

### 11.3.2 Authentication

- **Learners and the owner** authenticate to the bridge (institutional single sign-on where available, otherwise per-person credentials issued at enrolment). The bridge forwards an authenticated principal identifier with each request; the interaction-service maps it to a Person element.
- **Reviewer commands** require a second factor and are signed: the audit console signs each command with the reviewer's Ed25519 key (PatLang's `curve25519` package), and the event-service verifies the signature before sequencing `LearningFrozen`, `RollbackRequested` and similar events.
- **Services** authenticate to each other through the signals package's run token (each message carries the run's token) and through file-system permissions on the queue and log directories, which only the DLA's service account can write.

### 11.3.3 Authorisation

Every read of a model element that leaves a service (a view, a response, an export, an escalation, a federation message) passes through the policy-service's `may_disclose(element, recipient, purpose)` decision, which evaluates disclosure rules in the policy store over: the element's disclosure class; the subject's grants; the recipient's identity and role; the purpose; and, for peers and external parties, the trust-service's integrity and benevolence opinions. Decisions are logged with their explanation. A default-deny rule applies when no rule permits.

## 11.4 Privacy architecture

### 11.4.1 Lawful basis and consent

The DLA processes learners' personal data, often in an educational institution. The owner (or the institution, for institutional deployments) is the controller and must establish a lawful basis. For most DLA processing that basis is consent, given at enrolment (chapter 9, section 9.1), granular by source and purpose, and withdrawable at any time. Some processing may rest on another basis (for example an institution's public task for assessment records). The policy-service records the basis for each processing purpose per person, and the architecture supports any basis the controller chooses; the choice is not the architecture's to make.

A data protection impact assessment is expected before any deployment involving students, because the DLA systematically models individuals. The architecture provides what a DPIA needs: an inventory of personal element kinds and their purposes (this ontology), data flows (chapters 5 and 6), retention (Ontology chapter 7), and controls (this chapter).

### 11.4.2 Minimisation and purpose limitation

- Personal Claims are created only for consenting principals and only for the purposes consented to.
- Non-principals are modelled only as claimants and in aggregate community statistics.
- Escalation and federation send the minimum: pseudonymised, purpose-filtered content.
- Model call logs that contain personal text are retained for a short period (default 90 days), then their payloads are compacted.

### 11.4.3 Data subject rights

| Right | Mechanism |
|-------|-----------|
| Access | The open learner model shows everything; an export produces the person's elements, their events (filtered to their own data) and explanations in a portable JSON format. |
| Rectification | Contests and corrections are evidence; a learner's correction of a stated fact about themselves (their name, their goals) is applied directly by the identity-service. |
| Erasure | Section 11.4.4. |
| Restriction | A restriction is a freeze scoped to the person: their data is retained but no longer used in reasoning or disclosed, until lifted. |
| Objection | Withdrawal of consent for a purpose stops that processing and schedules erasure of data held only for it. |
| Portability | The export format above. |

Requests are recorded as events (`ErasureRequested`, etc.) and completion is reported to the person.

### 11.4.4 Erasure in an append-only log

Erasure conflicts with the log's immutability. The DLA resolves the conflict explicitly:

1. **Identify** every element whose subject, claimant, holder or trustee is the person, every event whose subjects or payload include them, every snapshot part containing their elements, and every explanation record citing them. The by-subject index makes this a lookup, not a scan.
2. **Stop use**: an immediate person-scoped restriction (section 11.4.3) so no service uses or discloses the data while erasure proceeds.
3. **Rewrite**: records in the open segment wait until it closes, with the restriction of step 2 in force meanwhile; then, for each affected closed segment, write a new segment in which the person's personal payload fields are replaced by an erasure marker (the event's envelope, type and sequence number remain, so ordering and non-personal effects are preserved; references to the person become references to an erased-entity placeholder). Atomically replace the segment. Record the original and new segment hashes.
4. **Regenerate** snapshots after the earliest affected sequence number, by replay.
5. **Purge** the person's data from derived indexes, caches, effect journals, model call logs and held topics.
6. **Record** `ErasureCompleted` with the chain repair records and a summary (counts of elements and events affected), containing no personal data.
7. **Backups**: backups older than the erasure are either re-generated from the erased log or kept under a retention period after which they are destroyed, with a register ensuring that a restore from such a backup re-applies all subsequent erasures before the DLA resumes operation.

Claims about other things that were supported partly by the erased person's contributions lose that evidence on replay; their confidence is recomputed accordingly. Aggregate statistics already computed (a community's size last term) are not personal data and remain.

A preferable mechanism, crypto-shredding (encrypting each person's personal payloads with a per-person key and erasing by destroying the key), avoids segment rewrites. It needs per-person keys that cannot be re-derived after deletion, which PatLang's `random_bytes` can provide, and authenticated encryption for payload fields. PatLang's `aead` package provides ChaCha20-Poly1305 with a public interface (GAP-08 in Volume 6, closed). Once a protected key store exists (GAP-07), crypto-shredding replaces segment rewriting for events after a recorded cut-over, and any old segment rewritten for erasure or compaction is re-encrypted at the same time (ADR-022); the per-person keys then live in a key store outside the log, and the erasure register covers key-store backups as it now covers log backups. Opening a sealed field costs 10 to 50 ms (GAP-27), so the cut-over waits until replay with the deployment's share of personal events meets DLA-PER-005 and DLA-PER-006.

## 11.5 Safety mechanisms

### 11.5.1 Bootstrapping

Before a DLA is exposed to open or unvetted input, it goes through a bootstrapping phase: curated resources ingested and reviewed; assigned trust for the teaching team, set texts and known colleagues; initial policy parameters reviewed by the owner and reviewer; a period of supervised interaction with a small group of consenting learners. Exposure to observed open channels is enabled only after the reviewer signs off the bootstrapping review (recorded as an event). This follows the requirement from the modelling-the-self work that a vetted baseline precede open exposure, so that there is something to weigh a coordinated flood against.

### 11.5.2 Trust-gated learning

Specified in Ontology chapter 4, section 4.9, and chapter 7, section 7.6. Gating is mandatory for any deployment exposed to input from people who have not been individually vetted, and cannot be disabled by configuration in such deployments: the policy-service refuses a gating threshold of zero when any open channel is configured.

### 11.5.3 Freeze and rollback

A reviewer can at any time:

- **freeze learning** globally, by domain, by source or by element kind (`LearningFrozen`): in-scope proposals are held, not applied; the DLA continues to respond and to run non-learning maintenance (chapter 6, section 6.7.2);
- **inspect** held proposals, gated decisions, recent trust changes and the coordination statistics that triggered any alert;
- **release or discard** held proposals, selectively;
- **roll back** to a snapshot with exclusion rules (chapter 6, section 6.9.2).

Freeze takes effect for new proposals as soon as the event-service sequences the `LearningFrozen` event, which is within a second of the command. Rollback is a planned operation with a progress display, because replay takes minutes.

### 11.5.4 Isolation of untrusted code

Some methods involve running code: a learner's program as a measurement of their competence, an experiment's script, a simulation provided by a researcher. Because PatLang has no sandbox (constraint C4), such code never runs inside a DLA service. It runs in an isolated runner: a separate process under a separate operating-system account with no access to the DLA's data directories, a temporary working directory, no network, and CPU, memory and time limits enforced by the operating system. The runner returns only the program's output and exit status, which the requesting service records as a measurement observation. The runner is outside the DLA's trust boundary; its outputs are evidence like any other, discounted by trust in the method.

### 11.5.5 Sensitive situations and safeguarding

A learner may disclose distress, a safeguarding concern or a health matter. The DLA is not a counsellor and must not act as one. Its runtime rules:

- The perception-gateway screens every incoming utterance with rule-based classifiers in the policy store before any extraction contract sees it, because content classed `sensitive` must never reach the model broker (Volume 5, EVT-TYP-12). Sensitive content is recorded only as `sensitive` testimony if at all, never inferred, and is not sent for extraction.
- The interaction-service responds with care and directs the learner to appropriate human support according to the owner's or institution's configured policy (support services, a named tutor).
- Where institutional policy requires reporting of certain concerns, the DLA notifies the designated person through the configured channel and tells the learner it has done so, as the policy requires. The configuration is the institution's; the DLA does not decide reporting thresholds itself.

### 11.5.6 Values

The DLA's value Claims (foundational, claimant: its designers and owner) shape goal adoption and response planning. The initial set includes: support the learner's own development rather than substitute for it; respect learners' autonomy and consent; represent uncertainty and disagreement accurately; give attribution; do not deceive. Academic integrity follows from the first: the DLA helps learners understand and does not produce assessed work for them, and it explains why rather than simply refusing.

## 11.6 Claims discipline

The DLA models and simulates cognitive processes; it does not claim to instantiate them (ADR-013). This is enforced at three points.

1. **Generated output.** The phrasing contracts forbid first-person assertions of feelings, experiences, desires or awareness ("I feel", "I enjoy", "I'm aware of what it's like..."). Functional self-description is allowed and expected when grounded in the self model ("my record on this kind of judgement is poor", "I don't have information about that"). Output validation rejects prohibited patterns. If a learner asks whether the DLA has feelings or is conscious, the response states plainly that it is software that models aspects of cognition and does not have experiences, and does not hint otherwise.
2. **Self-reference limited to opaque components.** Where a component's outputs are not available to the DLA's own reasoning (for example, details of instrumentation that is audit-only), generated text must not imply the DLA has inspected them. The phrasing contract receives, as part of the plan, which self-model components are available to reasoning, and may only refer to those.
3. **Documentation and reporting.** All documentation, including this suite, and all reports of evaluations of the DLA's behaviour state the weak-AI framing. Any result suggesting the DLA produces convincing self-narratives is reported with the framing restated alongside it, because that is when misreading is most likely. Results are reported in full, including unremarkable and negative results.

## 11.7 Audit architecture

### 11.7.1 Instrumentation

Every service exposes a signals-based status interface (PatLang's signals package): it claims a port, announces itself to the task registry, answers `status` with its current state (mode: replay or live; last applied sequence number; current work item; queue depths; health; recent error counts; for model-owning services, summary statistics of their models), and answers `quit` with a clean shutdown. The agenda-service's status additionally reports the agenda. The model broker's reports recent calls and budgets.

A service without a working status interface is not deployable (release-blocking). This follows the modelling-the-self requirement that instrumentation coverage be treated as equal in priority to functional correctness.

### 11.7.2 Audit is not cognition

Instrumentation is read by the audit-service, out of band, through signals. It is never published onto the event fabric and never consumed by any cognitive service. Two properties are independent and separately configurable:

- **Auditability**: whether an external reviewer can inspect a component's state. Always on.
- **Reasoning access**: whether a component's outputs are available to the DLA's own downstream reasoning as labelled model state (`reasoning_access: opaque`), or are used by downstream processing without being available as a labelled representation (`reasoning_access: transparent`). The terms follow Metzinger: a transparent model is one the system looks through rather than at. Configured per component; recorded in the self model's operating state.

Keeping them separate means the DLA can be fully inspectable by its reviewers without that inspection becoming a channel through which its reasoning is altered, and means the self model's reasoning-access settings are themselves auditable facts. Feeding instrumentation into reasoning is an anti-pattern (ANTI-12).

### 11.7.3 The reviewer console

The audit-service serves a console (localhost, through the bridge for remote reviewers) with:

- live status of every service, the agenda, budgets and freezes;
- alerts (coordination signatures, contract violations, budget exhaustion, divergence found by verification replay, failed services);
- search and inspection of any element, its history and its explanation tree;
- held proposals with release and discard controls;
- trust inspection for any key, with propagation paths;
- self model state, including reasoning-access settings and recent self-prediction results;
- compilation history: recent promotions, consolidations and gated decisions;
- rollback planning and execution;
- the access log of reviewer actions (itself events).

Alerts are recorded in the audit-service's alert journal, with the statistics that triggered each one, when it was acknowledged and by whom, and what action followed. The journal is retained for one year and is outside the event log because audit is out of band (section 11.7.2); any action an alert leads to (a freeze, a rollback, a reviewer decision) is an event in its own right.

### 11.7.4 What is logged

Everything that changes state is an event. In addition: every policy decision (`may_disclose`) is logged with its explanation in the policy-service's decision journal (retained 1 year; personal details compacted after 90 days); every reviewer action is an event; every external call (language model, web fetch, bridge connection) is recorded. The logs are local; no telemetry leaves the host.
