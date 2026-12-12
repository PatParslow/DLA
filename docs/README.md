# Digital Learning Assistant: Architecture and Specification Suite

The Digital Learning Assistant (DLA) is a persistent socio-cognitive system. Its main activity is maintaining and evolving connected models of knowledge, trust, identity, goals, communities and discovery processes, through long-term participation in human learning.

This suite is the design authority for the DLA. It defines what the system is, how it is built, why it is built that way, and how to tell whether an implementation is faithful to the design.

## The suite

| # | Volume | Answers | Location |
|---|--------|---------|----------|
| 0 | Conventions and Glossary | How the suite is written; what every term means | [`00-conventions/`](00-conventions/) |
| 1 | Requirements Specification (SRS) | What must the DLA do, and how is each requirement accepted? | [`01-requirements/`](01-requirements/) |
| 2 | Architecture Definition Document (ADD) | What is the DLA, and how is it constructed? | [`02-architecture/`](02-architecture/) |
| 3 | Cognitive Foundations and Architecture Rationale | Why is the DLA designed this way? | [`03-rationale/`](03-rationale/) |
| 4 | Ontology and Epistemic Framework | What kinds of thing does the DLA represent, and how do they relate and change? | [`04-ontology/`](04-ontology/) |
| 5 | Event and Service Interface Specification | What exactly do services exchange, and on what contracts? | [`05-interfaces/`](05-interfaces/) |
| 6 | PatLang Mapping and Implementation Architecture | How does each DLA concept become PatLang code? | [`06-patlang/`](06-patlang/) |
| 7 | Federation and Community Architecture | How do DLAs, people and communities interact across boundaries? | [`07-federation-community/`](07-federation-community/) |
| 8 | Worked Examples and Reference Scenarios | What does the DLA actually do, step by step, over time? | [`08-scenarios/`](08-scenarios/) |
| 9 | Architecture Decision Records and Anti-Patterns | Which decisions were taken, what was rejected, and which designs are forbidden? | [`09-adr/`](09-adr/) |
| 10 | Verification, Validation and Values | How is the DLA shown to be built as specified, to be the right system, and to be a system that should exist? | [`10-verification/`](10-verification/) |

A requirements traceability matrix, linking every requirement to the architecture, the interfaces, the scenarios and the roadmap, is in [`01-requirements/traceability.md`](01-requirements/traceability.md).

## Reading order

- **Architects and reviewers:** Glossary, ADD chapters 1–5, Rationale, the ADRs, then the rest of the ADD.
- **Implementers:** Glossary, ADD, Ontology, Interface Specification, PatLang Mapping, Scenarios, then Verification, Validation and Values before writing the first test. Keep the SRS open for acceptance criteria.
- **Researchers:** Rationale, Ontology chapters 1, 4 and 6, Federation and Community, Scenarios 3 and 5, then the open questions in ADD chapter 14.
- **Coding agents:** read [`00-conventions/conventions.md`](00-conventions/conventions.md) and the anti-patterns in [`09-adr/anti-patterns.md`](09-adr/anti-patterns.md) before writing any code. They are binding.

## The one-sentence test

Any implementation, extension or simplification can be checked against this statement:

> The DLA is a persistent participant in a distributed socio-cognitive ecology whose primary activity is the maintenance, revision and extension of interconnected models of knowledge, trust, identity, goals, relationships, communities and discovery processes.

A change that turns the DLA into a chatbot with a memory store, an LLM wrapped around a vector database, or an agent framework that only acts on request fails this test, even if it keeps the DLA's vocabulary.
