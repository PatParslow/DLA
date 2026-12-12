# Volume 1: Software Requirements Specification

This volume states what the Digital Learning Assistant (DLA) must do and how well, as numbered, verifiable requirements with acceptance scenarios, and traces each requirement to the Ontology (Volume 4), the Architecture Description (Volume 2), the Interface Specification (Volume 5), the decision records (Volume 9), the scenarios (Volume 8) and the roadmap's exit gates (ADD chapter 13). It is one of the three places in the suite where normative statements appear (conventions, section 1).

## Purpose and scope

The DLA is a persistent socio-cognitive system whose primary activity is the maintenance of interconnected models of knowledge, trust, identity, goals, relationships, communities and discovery processes. The architecture explains how it is built; this volume states the obligations any faithful implementation must meet, so that "done" is decidable for each phase of the roadmap and so that drift towards a language-model wrapper (ADD chapter 14, risk R1) fails tests rather than passing unnoticed. The scope is a single DLA instance serving one owner and a bounded set of consenting learners, through all eight roadmap phases, ending with federation between separately owned DLAs. Chapter 1 sets out scope, user classes, operating environment, constraints, assumptions and dependencies in full.

## How to read a requirement

Every requirement has the same parts:

- **Identifier and title**, `DLA-<AREA>-<NNN>`, with the sixteen areas of the conventions (section 2): EPI, TRU, GOL, DIS, REF, IDN, COM, FED, EVT, DEP, AUD, LMI, INT, PRV, SAF, PER.
- **Statement**, using SHALL, SHOULD and MAY (and their negations) in the sense of RFC 2119 and RFC 8174, only in capitals. A statement says what the system must do or what property it must have, not how it is designed; where it names a service, ownership is itself the requirement.
- **Rationale**, with the reason and the source of the obligation.
- **Priority**: **Must** (the phase's exit gate fails without it), **Should** (expected; omission needs a recorded reason), **Could** (desirable, may be deferred).
- **Phase**: the roadmap phase P0 to P7 in which it must first pass (P0 Foundations; P1 Core substrate; P2 Trust; P3 Goals and discovery; P4 Language models and interaction; P5 Identity, learners and reflection, with privacy and safety completion and then a supervised pilot; P6 Communities; P7 Federation). A requirement, once passed, must keep passing in every later phase.
- **Verification**: Test (an automated scenario or benchmark), Inspection (of code, configuration or documents), Analysis (of measurements or reasoning) or Demonstration (an observed operation).
- **Gate**: the ADD chapter 13 exit-gate criteria the requirement implements, labelled `P<n>-AC<m>` (traceability, section T.2).
- **Sources**, **Interfaces** and **Scenarios**: Ontology and ADD sections, principles, decision records and anti-patterns; event types and Volume 5 clauses; Volume 8 scenarios.
- **Acceptance scenarios**: at least one for every Must, in Gherkin, tagged with the requirement identifier and phase, and `@negative` where the scenario states what must not happen.

Numerical values in requirements are policy defaults (Ontology chapter 1, section 1.5.1). A requirement that names a default requires the value to be held as a policy Claim and cited in explanation records; changing it is a recorded policy decision, and the scenario's expected values change with it.

## Acceptance scenarios

Scenarios are written to run on PatLang's Gherkin runner (`self_hosting/lib/gherkin.patlang`), so they use only what it supports: `Feature`, `Background`, `Scenario`, `Given`/`When`/`Then`/`And`, `@tag` lines and doc strings. They use no scenario outlines and no data tables; values a step needs are written in double quotes so that step templates with `{placeholders}` capture them. Each area begins with a feature header whose Background sets the fixture log and parameters; the area's scenarios, in order, complete its feature file. All 298 scenarios have been run through the runner with no step definitions registered; every step was reported as undefined and none failed to parse (traceability, section T.5).

Scenarios use the suite's example world: learners Ama, Ben, Chen, Dara and Eli; the researcher Rowan; the lecturer and owner Sam; the instance `dla.pat-01`; peers `dla.reading-cop-01` and `dla.ben-01`; and unconsented forum accounts named `forum-user-<n>`. Opinions are the Ontology's worked values (for example the spaced-practice confidence `(0.233, 0.018, 0.748)`, Rowan's discount `(0.56, 0.08, 0.36)`, the Dara propagation `(0.645, 0.065, 0.290)`, the gating weight 0.72) or new values computed with the Ontology's operators and stated with their derivation where they first appear.

Scenarios start from named fixture logs, which the phase P0 test harness provides:

| Fixture | Content |
|---|---|
| `genesis` | `EventLogInitialised`, default policy parameters as Claims, value Claims, the method catalogue. |
| `trust-base` | `genesis` plus assigned trust for Sam, Rowan, the set texts and the Java Language Specification. |
| `spaced-practice` | `trust-base` plus the four evidence items of Ontology chapter 3, section 3.5.2, with e4 from Eli. |
| `ama-term-1` | A term's learner-model history for Ama, Ben, Dara and Eli on the OOP module. |
| `reference-term` | A generated term at reference scale. |
| `extraction-groups` | A text corpus with known content whose contributors belong to declared, consented groups (first language, declared disability affecting writing), for DLA-VAL-004. |
| `synthetic-term` | A term of synthetic learners with known competence in declared groups, generated by Volume 10's test double TD-10, for DLA-VAL-005. |
| `forum-open` | An observed open forum with recorded community agreement and a signed bootstrapping review. |
| `community-base` | Observed interaction in several study groups over a term. |
| `federation-base` | `reference-term` with federation enabled and two peers negotiated. |
| others | Named in the scenarios that use them (`trust-history`, `poisoning-episode`, `all-versions`, `planted-4x75`, `self-model-year-1`). |

## Chapters

| Chapter | Content |
|---|---|
| [1. Introduction](01-introduction.md) | Purpose, scope, stakeholders and user classes (learner, owner and lecturer, reviewer, researcher, community member, peer DLA operator), product functions, operating environment, constraints C1–C9, assumptions and dependencies. |
| [2. Epistemic and trust requirements](02-epistemic-and-trust.md) | EPI: Claims, Stances and Beliefs, Evidence, the confidence algorithm, classification and migration, contradiction. TRU: trust relations, asymmetric update and decay, propagation, transfer, assignment, attestation, self and method trust, review and withdrawal of influence. |
| [3. Goals, discovery and reflection](03-goals-discovery-reflection.md) | GOL: persistent goals, adoption against values, progress and regression, the agenda, budgets and continuous operation. DIS: gaps, questions, the method catalogue, planning, people-involving methods, method learning, enquiry to resolution. REF: reflection timescales, the nightly sweep, self-predictions recorded as data. |
| [4. Identity, community and federation](04-identity-community-federation.md) | IDN: the self entity, Persons, consent-gated learner models, inferred stances, the self model and reasoning access. COM: inferred communities, conservative deterministic detection, participation trajectories, protection of non-principals. FED: signed exchange, re-weighing, selective disclosure, attestations, isolation. |
| [5. Event log, deployment and audit](05-events-and-substrate.md) | EVT: the single sequencer, validation, ownership, hash chain, delivery, replay, snapshots, rollback, versioning. DEP: build, start-up, supervision, localhost binding, backup and restore, the power-loss limitation. AUD: instrumentation, audit separate from cognition, explanation, the reviewer console. |
| [6. Language models and interaction](06-language-models-and-interaction.md) | LMI: the broker as only caller, prompt contracts, validation, recorded outputs, consented escalation, injection, degraded operation. INT: model-driven response planning, traceable speech, the open learner model, contests, owner views. |
| [7. Privacy and safety](07-privacy-and-safety.md) | PRV: consent, default-deny disclosure, grants, erasure in the append-only log, data subject rights, retention. SAF: claims discipline, trust-gated learning, coordination detection, freeze and rollback, bootstrapping, isolation, safeguarding. |
| [8. Performance and other qualities](08-non-functional.md) | PER: reference-scale capacity, latency, recovery, bounded memory, benchmarks at four sizes (including the sequencer and subject-index benchmarks), evolvability, portability, usability of the open learner model. |
| [9. Values](09-values.md) | VAL: the stakeholder panel's values review at every exit gate, recorded decisions with dissent, proxies and their limits, extraction and learner-model fairness across groups without profiling learners, WCAG 2.2 AA views, reading level, measured reliance, no pressure techniques, visible values, and a route for values concerns. |
| [Traceability](traceability.md) | Forward matrix of all 336 requirements; reverse coverage of decision records, principles, anti-patterns, scenarios and exit-gate criteria; findings. |

## Requirement counts

| Area | Requirements | Must | Area | Requirements | Must |
|---|---|---|---|---|---|
| EPI | 27 | 22 | EVT | 25 | 24 |
| TRU | 25 | 19 | DEP | 18 | 11 |
| GOL | 19 | 13 | AUD | 15 | 15 |
| DIS | 20 | 15 | LMI | 20 | 15 |
| REF | 17 | 9 | INT | 18 | 16 |
| IDN | 19 | 13 | PRV | 19 | 16 |
| COM | 16 | 12 | SAF | 19 | 19 |
| FED | 19 | 16 | PER | 24 | 19 |
| VAL | 12 | 10 | | | |

In all, 336 requirements (268 Must, 62 Should, 6 Could) with 298 acceptance scenarios.

## Additions

The following are introduced by this volume for integration into the core.

1. **Exit-gate labels.** The acceptance criteria of ADD chapter 13 are labelled `P<n>-AC<m>` in the order the ADD lists them (traceability, section T.2). Justification: requirements and scenarios need a stable way to name the criterion they implement; the ADD could adopt the labels beside each criterion.
2. **Targets set by this volume** where the core gives a quality without a number: incremental reflection within 5 seconds of the causing event at reference load (DLA-REF-001); adjusted Rand index of at least 0.8 for planted community recovery (DLA-COM-006); propagation queries under 100 ms at the 95th percentile (DLA-PER-011); open learner model usability targets for the pilot (DLA-PER-020); per-item cost within a factor of 1.5 across four doubling sizes as the operational meaning of "roughly linear" (DLA-PER-009). Each is policy for its test and should be confirmed or revised by the evaluation design (OQ-10).
3. **Sequencer and subject-index benchmarks as P1 and P2 acceptance criteria** (DLA-PER-022, DLA-PER-023), adopting Volume 6's proposals.
4. **Configuration refusals** that the core implies but does not state as behaviours: enrolment refused without a registered reviewer (DLA-SAF-017), open channels refused before bootstrapping sign-off (DLA-SAF-013), safeguard weakening refused without a signed decision (DLA-SAF-018), and a split fabric refused by the supervisor (DLA-DEP-017).

No new event types or envelope fields are proposed.
