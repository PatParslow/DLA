# DLA: Digital Learning Assistant

The Digital Learning Assistant is a long-lived system that keeps explicit, inspectable models of what it knows, the people it learns with, the communities they form and itself. It does not answer each question from scratch. It records every piece of knowledge as a claim attributed to its source, with a measured degree of belief, disbelief and uncertainty held as exact fractions, and that confidence fades unless new evidence renews it. How far a source can move what the DLA believes depends on a calculus of trust that separates a source's integrity from its ability in a domain. Every change is written to a tamper-evident, append-only event log, so any past state can be rebuilt, audited, explained or rolled back. Language models only propose changes, and every proposal is checked before it is accepted. Learners can see and contest what the DLA believes about them. Separate DLAs can federate, sharing knowledge selectively while each keeps its own judgement of whom to trust.

The system is designed to be built in [PatLang](https://github.com/PatParslow/PatLang), whose goals, logic programming, contracts, events, message queue and exact rationals map directly onto the architecture. PatLang's public repository, with its issue tracker, is on GitHub; a mirror for the University of Reading is at [csgitlab.reading.ac.uk/patparslow/patlang](https://csgitlab.reading.ac.uk/patparslow/patlang). Statements about PatLang in the suite cite paths in that repository.

This specification is public at [github.com/PatParslow/DLA](https://github.com/PatParslow/DLA). Its home and issue tracker are at [csgitlab.reading.ac.uk/patparslow/DLA](https://csgitlab.reading.ac.uk/patparslow/DLA); the issue numbers cited in the commit history and in `working/decision-log.md` refer to that tracker.

## Status

This repository holds the specification. There is no implementation yet. The design is complete enough to build from: requirements with acceptance scenarios, the architecture, event and service schemas, the mapping to PatLang with tested code patterns, worked scenarios and the decision records. The build is planned in eight phases, P0 to P7, from foundations through trust, goals, language models, identity and communities to federation (Architecture Description, chapter 13).

## Layout

| Path | Contents |
|------|----------|
| [`docs/`](docs/) | The specification suite, eleven volumes (0 to 10). Start at [`docs/README.md`](docs/README.md), which gives the volumes and reading orders for architects, implementers, researchers and coding agents. |
| [`schemas/`](schemas/) | JSON Schemas for every event payload and the common types, generated from Volume 5 by `tools/payload_schemas.py`. |
| [`examples/`](examples/) | The PatLang programs whose code and output the docs show, with a manifest of the output each must reproduce. |
| [`tools/`](tools/) | Scripts that check the docs: examples, event schemas and signatures, acceptance scenarios, the traceability matrix; and the derivations of the opinion values. |
| [`working/`](working/) | Planning notes, and [`working/sources/`](working/sources/), the source material the design draws on: the calculus-of-trust and folksonomological-reification papers, the modelling-the-self specifications, and the conversation log that set out the original concept. |

### The volumes

| # | Volume | Words |
|---|--------|------:|
| 0 | [Conventions and glossary](docs/00-conventions/) | 5,395 |
| 1 | [Requirements specification](docs/01-requirements/): 336 requirements, 298 Gherkin acceptance scenarios, traceability matrix | 73,392 |
| 2 | [Architecture description](docs/02-architecture/) | 36,404 |
| 3 | [Cognitive foundations and rationale](docs/03-rationale/) | 47,880 |
| 4 | [Ontology and epistemic framework](docs/04-ontology/) | 27,352 |
| 5 | [Event and service interface specification](docs/05-interfaces/): 123 event types | 72,087 |
| 6 | [PatLang mapping](docs/06-patlang/), with the register of PatLang capability gaps | 53,545 |
| 7 | [Federation and community architecture](docs/07-federation-community/) | 51,770 |
| 8 | [Worked scenarios](docs/08-scenarios/) SCN-01 to SCN-07 | 33,416 |
| 9 | [Architecture decision records](docs/09-adr/) ADR-001 to ADR-022, and anti-patterns | 47,910 |
| 10 | [Verification, validation and values](docs/10-verification/): test levels, contract tests, test doubles TD-01 to TD-14, the test-first plan, the values stroke | 15,850 |

## How the specification is checked

The checks are scripts in [`tools/`](tools/); see [`tools/README.md`](tools/README.md).

- **PatLang examples.** The programs whose code and output appear in Volumes 3, 6, 7 and 9 are in [`examples/`](examples/). `tools/check_examples.py` runs them on the PatLang v2 interpreter and confirms that each reproduces the output its documentation shows. Volume 6 reproduces Volume 5's example hashes and Ed25519 signature byte for byte.
- **Event examples.** `tools/validate_events.py` checks every event example in Volume 5 against the event registry and the canonical-form rules, and verifies every signed example; it also checks every example's payload against the JSON Schemas that `tools/payload_schemas.py` generates from Volume 5 into [`schemas/`](schemas/), and chapter 9's service lists against the registry.
- **Acceptance scenarios.** `tools/gherkin_check.py` confirms that all of Volume 1's scenarios, and all their steps, parse in PatLang's Gherkin runner (`self_hosting/lib/gherkin.patlang`). Their step definitions are the first implementation task (phase P0).
- **Traceability.** `tools/traceability.py --check` confirms that the traceability matrix matches the requirements' metadata.
- **Opinion values.** The values quoted in the Ontology, the ADD and the scenarios were computed with exact rational arithmetic by the scripts in `tools/derivations/`.
- **Performance.** Performance claims rest on benchmarks at four doubling input sizes (`examples/vol06/seq_bench.patlang`, `bench_rules.patlang`).

## Changing the design

The suite's own rules apply, chiefly these:

- Terms follow the glossary in [`docs/00-conventions/`](docs/00-conventions/).
- An accepted decision is not edited. A changed decision is a new ADR that supersedes or amends the old one ([`docs/09-adr/README.md`](docs/09-adr/README.md)).
- A requirement change updates its metadata, and the traceability matrix is regenerated to match.
- A statement about PatLang cites the PatLang repository or a run of the interpreter. A missing capability is recorded as a gap in Volume 6, chapter 9, not assumed to exist.
