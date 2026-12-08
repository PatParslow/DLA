# DLA: Digital Learning Assistant

The Digital Learning Assistant is a long-lived system that keeps explicit, inspectable models of what it knows, the people it learns with, the communities they form and itself. It does not answer each question from scratch. It records every piece of knowledge as a claim attributed to its source, with a measured degree of belief, disbelief and uncertainty held as exact fractions, and that confidence fades unless new evidence renews it. How far a source can move what the DLA believes depends on a calculus of trust that separates a source's integrity from its ability in a domain. Every change is written to a tamper-evident, append-only event log, so any past state can be rebuilt, audited, explained or rolled back. Language models only propose changes, and every proposal is checked before it is accepted. Learners can see and contest what the DLA believes about them. Separate DLAs can federate, sharing knowledge selectively while each keeps its own judgement of whom to trust.

The system is designed to be built in PatLang, whose goals, logic programming, contracts, events, message queue and exact rationals map directly onto the architecture.

## Status

This repository holds the specification. There is no implementation yet. The design is complete enough to build from: requirements with acceptance scenarios, the architecture, event and service schemas, the mapping to PatLang with tested code patterns, worked scenarios and the decision records. The build is planned in eight phases, P0 to P7, from foundations through trust, goals, language models, identity and communities to federation (Architecture Description, chapter 13).

## Layout

| Path | Contents |
|------|----------|
| [`docs/`](docs/) | The specification suite, ten volumes. Start at [`docs/README.md`](docs/README.md), which gives the volumes and reading orders for architects, implementers, researchers and coding agents. |
| [`working/`](working/) | Planning notes, and [`working/sources/`](working/sources/), the source material the design draws on: the calculus-of-trust and folksonomological-reification papers, the modelling-the-self specifications, and the conversation log that set out the original concept. |

### The volumes

| # | Volume | Words |
|---|--------|------:|
| 0 | [Conventions and glossary](docs/00-conventions/) | 5,159 |
| 1 | [Requirements specification](docs/01-requirements/): 320 requirements, 272 Gherkin acceptance scenarios, traceability matrix | 67,310 |
| 2 | [Architecture description](docs/02-architecture/) | 35,016 |
| 3 | [Cognitive foundations and rationale](docs/03-rationale/) | 47,829 |
| 4 | [Ontology and epistemic framework](docs/04-ontology/) | 24,552 |
| 5 | [Event and service interface specification](docs/05-interfaces/): 123 event types | 71,086 |
| 6 | [PatLang mapping](docs/06-patlang/), with the register of PatLang capability gaps | 49,893 |
| 7 | [Federation and community architecture](docs/07-federation-community/) | 51,371 |
| 8 | [Worked scenarios](docs/08-scenarios/) SCN-01 to SCN-07 | 32,621 |
| 9 | [Architecture decision records](docs/09-adr/) ADR-001 to ADR-020, and anti-patterns | 43,621 |

## How the specification is checked

- The PatLang examples in Volumes 3, 6 and 7 were run on the PatLang v2 interpreter, and the output shown is what it printed. Volume 6 reproduces Volume 5's example hashes and Ed25519 signature byte for byte.
- Opinion values in the scenarios are computed with exact rational arithmetic and cross-checked independently.
- Every event example in Volume 5 parses as canonical JSON, and every event type is defined exactly once.
- The acceptance scenarios in Volume 1 parse in PatLang's Gherkin runner (`self_hosting/lib/gherkin.patlang`). Their step definitions are the first implementation task (phase P0).
- Performance claims rest on benchmarks at four doubling input sizes.

## Changing the design

The suite's own rules apply, chiefly these:

- Terms follow the glossary in [`docs/00-conventions/`](docs/00-conventions/).
- An accepted decision is not edited. A changed decision is a new ADR that supersedes or amends the old one ([`docs/09-adr/README.md`](docs/09-adr/README.md)).
- A requirement change updates its metadata, and the traceability matrix is regenerated to match.
- A statement about PatLang cites the PatLang repository or a run of the interpreter. A missing capability is recorded as a gap in Volume 6, chapter 9, not assumed to exist.
