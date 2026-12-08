# Volume 2: Architecture Description

This volume describes the architecture of the Digital Learning Assistant: what the system is for, the principles that shape it, its services and how they communicate, how each kind of cognitive work runs, how it is secured, deployed and built, and what could go wrong.

It is written for three kinds of reader: implementers (human or coding agents), who need to know what each service owns and how services interact; reviewers, who need to judge whether the design meets its aims and keeps people safe; and researchers, who need to see how the theory in Volume 3 becomes running structure.

## Chapters

| Chapter | Content |
|---------|---------|
| [1. Introduction](01-introduction.md) | Purpose, scope, stakeholders, constraints C1–C9, how to read the volume. |
| [2. Vision and architectural thesis](02-vision-and-thesis.md) | The DLA as a persistent socio-cognitive system that maintains models; what it is not. |
| [3. Architectural principles](03-architectural-principles.md) | AP1–AP11, with rationale, consequences and the tensions between them. |
| [4. System context and quality attributes](04-system-context-and-quality.md) | External actors and systems, quality scenarios, the reference scale. |
| [5. Logical architecture](05-logical-architecture.md) | The four layers, the fifteen services, ownership of every element kind, rule stores. |
| [6. Event architecture](06-event-architecture.md) | The log, sequencing, topics, delivery, replay, snapshots, rollback, schema evolution. |
| [7. Epistemic and trust runtime](07-epistemic-and-trust-runtime.md) | Confidence and trust computation, explanation records, beliefs, trust-gated learning, coordination detection. |
| [8. Goals, discovery and reflection runtime](08-goals-discovery-reflection.md) | The agenda, the goal engine, gaps and investigations, reflection and self-predictions. |
| [9. Identity, learner and community runtime](09-identity-learner-community.md) | Consent, learner models, the open learner model, the self model, community detection and support. |
| [10. Language model integration](10-language-model-integration.md) | The model broker, prompt contracts, validation, escalation, prompt injection, degraded operation. |
| [11. Security, privacy, safety and audit](11-security-privacy-safety-audit.md) | Threat model, access control, privacy and erasure, safety mechanisms, claims discipline, audit. |
| [12. Deployment architecture](12-deployment.md) | Processes, storage, ports, supervision, deployment profiles, sizing, backup, upgrades. |
| [13. Implementation roadmap](13-roadmap.md) | Phases P0–P7 with deliverables and exit-gate acceptance criteria. |
| [14. Risks, gaps and open questions](14-risks-gaps-open-questions.md) | Risks R1–R11, PatLang capability gaps, open questions OQ-01–OQ-12. |

## Reading paths

- **Overview**: chapters 2, 3 and 5, then the scenarios in Volume 8.
- **Implementing a service**: chapter 5 for its responsibilities and ownership, chapter 6 for the fabric, the runtime chapter for its domain (7–10), then Volume 5 for its event schemas and Volume 6 for PatLang patterns.
- **Reviewing safety and privacy**: chapters 11, 7 (sections 7.6–7.7), 10 (section 10.9) and 14.
- **Planning the build**: chapters 13 and 14, with Volume 1 for the requirements each phase must satisfy.

## Relationship to other volumes

The Ontology (Volume 4) defines the element kinds, opinions and operators this volume computes over; this volume does not redefine them. Volume 5 gives exact event and interface schemas. Volume 3 explains why the architecture takes this shape, and Volume 9 records each decision as an ADR. Requirements in Volume 1 trace to sections of this volume through the traceability matrix.
