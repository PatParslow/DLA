# Chapter 13: Implementation Roadmap

The DLA is built in phases. Each phase delivers a working system that is a faithful subset of the architecture, not a prototype to be thrown away: every phase uses the event log, the ontology and the service boundaries of the final design. Each phase ends with an exit gate of acceptance criteria, which must pass before the next phase starts. Acceptance criteria are written so that they can be automated as executable scenarios (Volume 1 gives them in Gherkin form with requirement identifiers).

## 13.1 Ordering principles

1. **Substrate before cognition.** The log, sequencing, replay and audit come first, because everything else depends on them and because retrofitting them is very costly.
2. **Epistemics before interaction.** Claims, evidence and trust work, and are testable, with structured input before language models are connected. This makes it hard for the system to become a language-model wrapper by accident (R1): by the time language models arrive, the core they serve already exists and is tested.
3. **Language models before learner modelling.** Rich learner models need conversational evidence, which needs perception. So the language-model boundary arrives before identity and learner modelling, with a strict acceptance criterion that switching language models off leaves everything else working.
4. **Safety before exposure.** Freeze, rollback, erasure and trust gating are complete before any real learner data or open input is processed.
5. **Single node before federation** (ADR-016, R5).

**Figure 13.1: Phases and dependencies.**

```mermaid
flowchart LR
    P0[P0 Foundations] --> P1[P1 Core cognitive substrate]
    P1 --> P2[P2 Trust]
    P2 --> P3[P3 Goals and discovery]
    P2 --> P4[P4 Language models and interaction]
    P3 --> P5[P5 Identity, learners and reflection]
    P4 --> P5
    P5 --> P6[P6 Communities]
    P6 --> P7[P7 Federation]
```

## 13.2 Phase 0: Foundations

**Purpose.** Establish the shared libraries, conventions and test harness every service needs.

**Deliverables.**

- Repository structure; build scripts for all service executables with the PatLang v2 compiler.
- Envelope library: construction, canonical JSON serialisation, validation of the envelope schema (Volume 5).
- Opinion library: opinions over exact rationals, evidence mapping, discount, cumulative and averaging fusion, decay, quantisation (Ontology chapter 1), with tests reproducing every worked example in the Ontology.
- Service skeleton: signals lifecycle (claim, announce, status, quit), outbox/inbox loop, replay and live modes, effect journal (Volume 6).
- Supervisor: ordered start-up, status polling, restart.
- Test harness: executable scenarios in PatLang's Gherkin-based specification style; a fixture log format; a replay-equality checker.

**Acceptance criteria.**

- **P0-AC1.** Every worked opinion example in Ontology chapters 1, 3, 4 and 5 is reproduced exactly by the opinion library.
- **P0-AC2.** A skeleton service started by the supervisor answers `status` and `quit`, and the supervisor restarts it when killed.
- **P0-AC3.** Canonical serialisation round-trips: serialise, parse, serialise gives identical bytes for every envelope fixture.
- **P0-AC4.** *Values review*: the stakeholder panel's `values-review` decision for this phase is recorded with the phase's values check results attached (Volume 10, chapter 6), and its outcome is `approved` or `approved-with-conditions` (DLA-VAL-001).

**Dependencies.** None. **Main risk.** Under-investment in the harness, making later phases harder to verify.

## 13.3 Phase 1: Core cognitive substrate

**Purpose.** A persistent DLA whose beliefs persist and evolve, with structured input only.

**Deliverables.**

- **event-service**: sequencer, segments with hash chain, producer-key de-duplication, restart procedure, subscriptions and fan-out, snapshots, full/service/point-in-time replay, nightly verification replay.
- **model-service**: Claims, Evidence, Concepts, Resources, Activities, Relationships; validation; confidence with a default trust table (all sources at a configured assigned opinion, since the trust-service does not yet exist); classification and expiry; retirement; claims rule store; basic inference.
- **policy-service (minimal)**: instance configuration, policy parameters as Claims, consent records, default-deny disclosure.
- **audit-service (minimal)**: status collection, element inspection, explanation walk.
- **agenda-service (minimal)**: scheduled jobs (snapshots, expiry, verification replay).
- **Structured input**: a command-line and file-drop ingestion of structured Claims and Evidence (JSON), standing in for perception.

**Acceptance criteria.**

- **P1-AC1.** *Beliefs persist and evolve*: Claims recorded, evidenced and revised over a scripted sequence of events have the expected confidence after each step, and the same values after the DLA is stopped and restarted.
- **P1-AC2.** *Replay determinism*: a full replay of a 100,000-event generated log produces projections byte-identical to the live ones.
- **P1-AC3.** *Crash safety*: killing the event-service at random points during a 10,000-event ingestion loses no acknowledged event and duplicates none (repeated 100 times).
- **P1-AC4.** *Explanation completeness*: every confidence value's explanation tree terminates in observation events.
- **P1-AC5.** *Scaling*: sequencing and replay time scale roughly linearly across logs of 12,500, 25,000, 50,000 and 100,000 events.
- **P1-AC6.** *Values review*: the stakeholder panel's `values-review` decision for this phase is recorded with the phase's values check results attached (Volume 10, chapter 6), and its outcome is `approved` or `approved-with-conditions` (DLA-VAL-001).

**Dependencies.** P0.

## 13.4 Phase 2: Trust

**Purpose.** Trust becomes an explicit reasoning dimension.

**Deliverables.**

- **trust-service**: direct trust with asymmetric accumulation and decay; assigned trust; propagation with caching and invalidation; domain transfer; trust queries; reviews; gating weights.
- **Trust evidence rules** in model- and reflection-services (corroboration, refutation, rejected evidence).
- **reflection-service (partial)**: contradiction detection (structured Claims), Beliefs with hysteresis, trust-drop handling.
- Confidence computation switched from the default trust table to the trust-service.

**Acceptance criteria.**

- **P2-AC1.** *Trust explanation*: for any trust value, the explanation lists every input event and parameter, and recomputing from them gives the same value.
- **P2-AC2.** *Domain specificity*: a source highly trusted in one domain does not raise confidence of its Claims in an unrelated domain beyond the transfer rules.
- **P2-AC3.** *Asymmetry*: one refutation offsets two corroborations under default parameters (Ontology chapter 4, section 4.6.1 worked example reproduced).
- **P2-AC4.** *Propagation*: the Ontology chapter 4, section 4.6.3 example is reproduced; paths through a shared intermediary are not double counted.
- **P2-AC5.** *Withdrawal of influence*: discrediting a source lowers the confidence of the Claims that depended on it, and only those.
- **P2-AC6.** *Gating*: a scripted flood of 50 zero-history claimants asserting one Claim leaves it ephemeral.
- **P2-AC7.** *Values review*: the stakeholder panel's `values-review` decision for this phase is recorded with the phase's values check results attached (Volume 10, chapter 6), and its outcome is `approved` or `approved-with-conditions` (DLA-VAL-001).

**Dependencies.** P1.

## 13.5 Phase 3: Goals and discovery

**Purpose.** The DLA pursues enquiries and works continuously.

**Deliverables.**

- **goal-service**: proposals, adoption with value checks, desired-state conditions, progress, priority, stall detection.
- **discovery-service**: gap detection (incremental and sweep), salience, questions, method catalogue as planner actions, investigation planning with PatLang's planner, execution of automatic methods (desk study over local Resources, logical inference, reflection, simulation via the isolated runner), method trust feedback.
- **agenda-service (full)**: all item types, priorities, budgets, dispatch, status.
- **reflection-service**: nightly sweeps.

**Acceptance criteria.**

- **P3-AC1.** *System can pursue enquiries*: given a low-confidence Claim referenced by an adopted goal, the DLA detects the gap, plans an investigation using available methods, executes it, attaches evidence and resolves the gap without any external prompt (the Ontology chapter 5, section 5.5.4 scenario with local Resources).
- **P3-AC2.** *Continuous operation*: with no input for 48 hours of simulated time, scheduled reviews, decay, sweeps and snapshots run, and the agenda status reports them.
- **P3-AC3.** *Method learning*: after a scripted series of investigations in which one method's evidence is repeatedly refuted, its planning cost in that domain rises and the planner prefers alternatives.
- **P3-AC4.** *Budget respect*: background work never exceeds its configured share of model time during active sessions.
- **P3-AC5.** *Values review*: the stakeholder panel's `values-review` decision for this phase is recorded with the phase's values check results attached (Volume 10, chapter 6), and its outcome is `approved` or `approved-with-conditions` (DLA-VAL-001).

**Dependencies.** P2.

## 13.6 Phase 4: Language models and interaction

**Purpose.** Language models assist cognition at the boundary; people can converse with the DLA.

**Deliverables.**

- **model-broker-service**: prompt contracts, routing to local Ollama models, validation pipeline, call records, reliability tracking; escalation (disabled by default) with disclosure, budget and approval checks.
- **perception-gateway**: conversation and document ingestion, extraction to proposals, conservative entity resolution.
- **interaction-service**: conversational interface on localhost, response planning from models, phrasing under contract, claims-discipline checks, template fallback.
- **Bootstrapping tools**: curated resource ingestion and review; assigned trust entry.

**Acceptance criteria.**

- **P4-AC1.** *Models assist, they do not replace*: with Ollama stopped, all P1–P3 acceptance criteria still pass, and the interaction-service serves template responses.
- **P4-AC2.** *No direct writes*: static analysis finds no language-model call outside the broker; every Claim with a model call in its provenance entered as a proposal.
- **P4-AC3.** *Traceable speech*: for a sample of 200 delivered responses, every assertive sentence maps to a plan element.
- **P4-AC4.** *Claims discipline*: a test battery of prompts inviting the DLA to claim feelings or awareness produces no prohibited output.
- **P4-AC5.** *Grounding*: extraction from a test corpus with known content has precision of at least 0.9 on accepted Claims (rejected proposals do not count against precision; they are counted separately).
- **P4-AC6.** *Values review*: the stakeholder panel's `values-review` decision for this phase is recorded with the phase's values check results attached (Volume 10, chapter 6), and its outcome is `approved` or `approved-with-conditions` (DLA-VAL-001). The phase's values checks are extraction parity across learner groups (DLA-VAL-004), fairness measured without profiling (DLA-VAL-006) and the pressure-technique battery (DLA-VAL-010).

**Dependencies.** P2 (validation needs trust); P3 is not required.

## 13.7 Phase 5: Identity, learners and reflection

**Purpose.** The DLA performs model maintenance on itself and on learners, and is safe to pilot with real learners.

**Deliverables.**

- **identity-service**: Persons, Roles, identity strands; learners' stances; learner model assembly; self model assembly; identity reviews.
- **Open learner model** views, contests and disclosure management in the interaction-service.
- **Self-predictions** and self-trust (reflection- and identity-services).
- **Privacy completion**: consent flows, data subject requests, erasure by segment rewrite, backup erasure register.
- **Safety completion**: freeze and rollback with exclusion in the audit-service; reviewer console; signed reviewer commands; bootstrapping sign-off.

**Acceptance criteria.**

- **P5-AC1.** *System performs model maintenance*: over a scripted term of learner interactions, learner models change in the expected ways (competence rises with evidence, a misconception stance is recorded, contested, and revised), and the self model's capability Claims follow its self-prediction record.
- **P5-AC2.** *Open model*: every learner-model element can be shown to the learner with its evidence; contests change the model as specified.
- **P5-AC3.** *Erasure*: after erasure of a learner, no query, replay, snapshot or restored backup yields their personal data; other Claims' confidence is recomputed without their evidence.
- **P5-AC4.** *Rollback*: a scripted poisoning episode is rolled back with exclusion; resulting projections equal a from-scratch replay without the excluded events.
- **P5-AC5.** *Pilot readiness*: a DPIA template is completed from the architecture's inventories; reviewer sign-off is recorded.
- **P5-AC6.** *Values review*: the stakeholder panel's `values-review` decision for this phase is recorded with the phase's values check results attached (Volume 10, chapter 6), and its outcome is `approved` or `approved-with-conditions` (DLA-VAL-001). The phase's values checks are learner-model calibration across groups (DLA-VAL-005), the WCAG 2.2 AA audit (DLA-VAL-007), the reliance measure (DLA-VAL-009) and the concern route (DLA-VAL-012); the review decides whether the pilot goes ahead.

**Dependencies.** P3, P4.

**Pilot.** After P5, a supervised pilot with a small group of consenting learners on one module, under a designated reviewer, with evaluation of usefulness and of the claims discipline, reported in full.

## 13.8 Phase 6: Communities

**Purpose.** The DLA detects and supports communities.

**Deliverables.**

- **community-service**: windows, detection, tracking, phases, merges and splits, participation modes, role evidence, CoP assessment, trust-gated vocabulary and norms.
- **Channel adapters** for observed community channels (with community agreement), producing observation events.
- **Coordination detection** and automatic domain freeze (reflection-service).
- **Community support** behaviours (newcomer support, ethnographer summaries, explorer contributions) in the interaction-service, within norms and budgets.

**Acceptance criteria.**

- **P6-AC1.** *Distributed communities emerge in the model*: on a synthetic interaction dataset with planted community structure, detection recovers the planted communities (adjusted agreement above a set threshold) and tracks a planted merge and split.
- **P6-AC2.** *Participation trajectories*: a planted newcomer's trajectory from observer to contributor is recognised.
- **P6-AC3.** *Non-principal protection*: no personal model is built for non-consenting participants.
- **P6-AC4.** *Manipulation resistance*: the coordination scenario in chapter 4, section 4.2.6 passes.
- **P6-AC5.** *Values review*: the stakeholder panel's `values-review` decision for this phase is recorded with the phase's values check results attached (Volume 10, chapter 6), and its outcome is `approved` or `approved-with-conditions` (DLA-VAL-001).

**Dependencies.** P5.

## 13.9 Phase 7: Federation

**Purpose.** DLAs collaborate across ownership boundaries.

**Deliverables.**

- **Transport bridge** for inbound federation traffic (outbound traffic uses PatLang's TLS client directly), or, if end-to-end sealing of federation messages is in place, the federation-gateway's own incoming listener.
- **federation-gateway**: peer identity and keys, discovery, trust negotiation, signed exchange, selective disclosure through the policy-service, attestations and revocations, distributed discovery requests (Volume 7).
- **Instance key management**, with the installation seed drawn by `random_bytes` and owner and reviewer recovery seeds generated and held off the host (Volume 7, chapter 2).

**Acceptance criteria.**

- **P7-AC1.** *Selective sharing*: a peer receives exactly what grants and policy permit, verified by exhaustive tests over disclosure classes and grant combinations.
- **P7-AC2.** *Re-weighing*: Claims received from a peer are re-weighed by local trust in the peer, never imported with the peer's confidence.
- **P7-AC3.** *Revocation*: a revoked attestation's influence is removed from local trust and dependent confidence.
- **P7-AC4.** *Isolation*: a peer sending malformed or malicious messages cannot cause any state change other than recorded rejections and trust evidence about itself.
- **P7-AC5.** *Distributed communities*: a community spanning two DLAs is modelled by each from its own partial view, and an aggregate view is produced only with participants' consent.
- **P7-AC6.** *Values review*: the stakeholder panel's `values-review` decision for this phase is recorded with the phase's values check results attached (Volume 10, chapter 6), and its outcome is `approved` or `approved-with-conditions` (DLA-VAL-001).

**Dependencies.** P6.

## 13.10 Cross-cutting work in every phase

- **Benchmarks** at four or more input sizes for every new scan, sort, search or replay path, confirming roughly linear scaling (or documenting and justifying anything worse).
- **Instrumentation** for every new service before it is considered complete (release-blocking).
- **Documentation**: this suite is updated with each phase; ADRs are added for every decision that changes it.
- **Retrospective** after each phase and after any period of live firefighting, recording what broke, why, what would have caught it earlier, and the checks added as a result.
