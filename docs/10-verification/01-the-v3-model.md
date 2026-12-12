# Chapter 1: The V3 Model for the DLA

This chapter sets out the model the DLA's verification, validation and values work follows, and maps it onto the volumes of the suite. Later chapters fill in each part: the test levels (chapter 2), contract tests derived from Volume 5 (chapter 3), the test doubles (chapter 4), the test-first implementation plan (chapter 5), the values stroke (chapter 6) and the gate reports that tie them together (chapter 7).

## 1.1 The classic V

The V model folds a sequential development process at the point of coding, so that each level of decomposition on the way down is paired with a level of verification on the way up (Forsberg and Mooz, 1991). Requirements are paired with acceptance testing, system design with system testing, architecture with integration testing, and module design with unit testing. The pairing is the model's substance. It says that the tests for a level are designed when that level is decided, not after the code exists: if an acceptance test cannot be written for a requirement, the requirement is defective, and that is the cheapest time to find out.

The V's poor reputation comes from applying it as a single pass, in which nothing is built until everything is specified and nothing is tested until everything is built. The DLA does not use it that way. Each roadmap phase (ADD chapter 13) is a complete, if small, V: the phase's requirements and exit-gate criteria are its top, the services it builds are its middle, and the red-green cycle of test-driven development is its point. What the DLA takes from the V is the pairing discipline: no decision without its check, designed at the same time.

## 1.2 The third stroke: values

The classic V pairs engineering decisions with engineering checks. A system that models identifiable people, speaks to them in the first person and runs for years also makes ethical decisions at every level, and those usually get neither a decision point nor a check. The V3 model draws a third stroke for values. At each level of the descent there is a values question, asked when the engineering decision is made, and on the ascent a values check, run when the engineering check is run (Parslow, *The V Model — with a Third V for Values*). This follows the move IEEE 7000-2021 standardises: stakeholders' values are elicited early and translated into value requirements that are traced through the design alongside functional ones.

The top of the values stroke differs from every other point on the three strokes. The question "should this be built, who benefits and who is exposed?" is answered by people, on the record. It is never automated, and passing tests are not an answer to it. In the DLA that question is put to a stakeholder panel at every exit gate (section 1.5; chapter 6).

**Figure 1.1: The three strokes for the DLA.**

```mermaid
flowchart TB
    subgraph Descent["Decide (left stroke)"]
        R["Requirements<br/>Volume 1"] --> S["System design<br/>ADD, Ontology"]
        S --> A["Architecture and interfaces<br/>Volume 5, schemas/"]
        A --> M["Module design<br/>Volume 6"]
    end
    subgraph Values["Values questions"]
        VQ1["Should this phase go ahead?<br/>Who benefits, who is exposed?"]
        VQ2["What must the design refuse to do?<br/>Who could be excluded?"]
        VQ3["Where can decisions be explained,<br/>contested and audited?"]
        VQ4["Do the rules treat groups alike?<br/>Are dependencies legitimate?"]
    end
    M --> C["Code (red, green, refactor)"]
    C --> UT["Unit tests"]
    UT --> IT["Contract and integration tests"]
    IT --> ST["System and scenario tests"]
    ST --> AT["Acceptance tests<br/>exit-gate criteria"]
    AT --> VR["Values review<br/>stakeholder panel"]
    R -.- AT
    S -.- ST
    A -.- IT
    M -.- UT
    VQ1 -.- VR
    VQ2 -.- ST
    VQ3 -.- IT
    VQ4 -.- UT
```

## 1.3 The levels, mapped onto the suite

The suite was written top down, and its volumes fall onto the left stroke without rearrangement. Table 1.1 names, for each level, the volume that decides it, the check that verifies it, the artefact that serves as the check's oracle, and the values question and check that accompany it.

**Table 1.1: The three strokes, level by level.**

| Level | Decided in | Engineering check | Oracle | Values question | Values check |
|---|---|---|---|---|---|
| Requirements | Volume 1 (336 requirements); ADD chapter 13 (exit gates) | Acceptance tests: Volume 1's 298 Gherkin scenarios, exit-gate criteria | The scenarios' Then steps; the gate criteria | Should this phase go ahead? Who benefits, who is exposed? | Values review by the stakeholder panel (DLA-VAL-001), recorded as `ReviewerDecisionRecorded` (`values-review`) |
| System design | ADD chapters 4 to 11; Ontology; Volume 8 scenarios | System tests: the reference scenarios SCN-01 to SCN-07 run end to end; replay determinism; crash safety; scaling | Volume 8's narrated event sequences and computed opinions; `tools/derivations/` | What must the DLA refuse to collect or infer? Who could be excluded by how it works? | Fairness checks across learner groups (DLA-VAL-004, DLA-VAL-005), profiling check (DLA-VAL-006), accessibility audit (DLA-VAL-007), privacy inventories (DLA-PRV-014) |
| Architecture and interfaces | Volume 5; `schemas/v1/`; ADR-004, ADR-005 | Contract tests (chapter 3) and integration tests (chapter 2, section 2.5) | The payload schemas, the service contracts of Volume 5 chapter 9, the subscription table | Where can a decision be explained, contested and audited? Who can see what? | Explanation completeness (P1-AC4, P2-AC1), disclosure tests over every class and grant (P7-AC1), traceable speech (P4-AC3), the concern route (DLA-VAL-012) |
| Module design | Volume 6 | Unit tests, property tests | The Ontology's operator definitions and worked examples; Volume 6's listings and runs | Do the rules treat people alike? Do dependencies and data have a legitimate provenance? | Rule-level fairness tests on the confidence and trust algorithms; licence and provenance checks for models, corpora and packages; the pressure-technique battery (DLA-VAL-010) |

Two features of the mapping matter for everything that follows.

The first is that every level already has an oracle in the suite. The acceptance scenarios exist and parse (`tools/gherkin_check.py`). The interfaces exist as machine-checkable schemas (`schemas/v1/`, built by `tools/payload_schemas.py`, chapter 3). The module-level arithmetic has exact expected values (`tools/derivations/`). Nothing in the implementation plan has to invent what "correct" means; it only has to make the oracle executable.

The second is that the values checks run with the engineering checks. Each values check sits at a level, uses that level's test machinery, and reports at that level's gate. The fairness check on learner models (DLA-VAL-005) is a system test with a synthetic population; the pressure-technique battery (DLA-VAL-010) is a test battery of the same kind as the claims-discipline battery of P4-AC4; the accessibility audit (DLA-VAL-007) runs in every build, with a manual audit before the pilot. Only the top of the stroke is a meeting.

## 1.4 Verification, validation and values

The three strokes answer three different questions, and a gate report keeps them apart.

- **Verification** asks whether the DLA was built as specified. Unit, contract, integration and system tests verify: each compares the implementation with a decision recorded on the left stroke.
- **Validation** asks whether the specification describes the right system. Acceptance tests validate in part, because they are written in the stakeholders' terms, but full validation comes from use: the pilot of phase P5 and the evaluations planned with it.
- **Values** asks whether the system should exist and act as it does, and whether it treats the people it touches as they are entitled to be treated. Values checks measure proxies for that; the panel decides it.

A phase can pass verification and fail its values review. The gate report (chapter 7) shows the three results separately, so that a strong verification result cannot be read as a values result.

## 1.5 Who decides at the top of each stroke

At the top of the engineering strokes, the acceptance criteria decide: a gate passes when its criteria pass. At the top of the values stroke, people decide. The DLA's owner convenes a stakeholder panel with at least a learner or learner representative, a member of teaching staff, the institution's data protection lead in institutional deployments, the owner and the reviewer (DLA-VAL-002). At every exit gate the panel reviews the phase's values check results, with each check's statement of what its proxy misses (DLA-VAL-003), and decides whether the next phase goes ahead. Its decision is a signed `ReviewerDecisionRecorded` with `decision_kind` `values-review`, recorded by the audit-service like any other reviewer decision, with members present, conditions and dissent (Volume 5, chapter 7, section 7.4.7). Each phase's exit gate has a values-review criterion (P0-AC4, P1-AC6, P2-AC7, P3-AC5, P4-AC6, P5-AC6, P6-AC5, P7-AC6), so a gate cannot pass on engineering results alone.

The panel's decision is data in the DLA's own log. That has two consequences. A later reviewer can replay the log to see which values checks the panel saw and what it decided, in the same way as any other decision. And the decision can be cited: a condition the panel attaches ("enable outreach only with weekly digests") becomes an obligation that the next phase's tests check.

Between gates, values concerns arrive from the people the DLA serves (DLA-VAL-012). The interaction-service requests an agenda item of type `values-review` with the reviewer's attention (ADD chapter 8, Table 8.1), and the reviewer answers, referring the concern to the panel where it bears on a phase decision.

## 1.6 What the model requires of the implementation

The V3 model turns into five working rules for the implementation, which chapters 2 to 7 develop.

1. **No decision without its check.** A new requirement, interface field, service obligation or algorithm enters the suite with its check, at its level. A field added to a payload table changes `schemas/v1/` (chapter 3); a new obligation in Volume 5 chapter 9 gets a contract test; a new requirement gets a Gherkin scenario, or is marked for inspection with the record that will be inspected.
2. **Tests before code, at every level.** Within a phase, the acceptance scenarios' step definitions, the contract tests and the unit tests are written red before the code that makes them green (chapter 5).
3. **Real dependencies where they are available, doubles where they are not.** The event-service, the queue and the interpreter are local and fast, and the tests use them. Test doubles stand in for what is slow, external, non-deterministic or not yet built, and every double is itself tested against the same contracts as the component it replaces (chapter 4).
4. **Every values question has a check, and every check names its limits.** Chapter 6 lists the values questions and the checks that answer them, with the proxy each check uses and what it misses.
5. **Gates report three results.** Verification, validation and values results are reported separately, and the values review is decided by the panel (chapter 7).

## References

- Forsberg, K., & Mooz, H. (1991). The relationship of system engineering to the project cycle. *INCOSE International Symposium*, 1(1), 57–65. https://doi.org/10.1002/j.2334-5837.1991.tb01484.x
- IEEE (2021). *IEEE 7000-2021: IEEE Standard Model Process for Addressing Ethical Concerns during System Design.* https://standards.ieee.org/ieee/7000/6781/
- Parslow, P. *The V Model — with a Third V for Values.* parslow.net. https://parslow.net/teaching/learning/se/v-model.html
