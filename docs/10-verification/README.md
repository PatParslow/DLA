# Volume 10: Verification, Validation and Values

This volume specifies how the DLA is shown to be built as specified (verification), to be the right system (validation), and to be a system that should exist and act as it does (values). It applies the V model with a third stroke for values: every decision on the way down the V has a check designed with it, and every level has a values question with its own check, decided at the top by a stakeholder panel. It defines the test levels, the contract tests generated from Volume 5, the test doubles the implementation needs, the test-first plan for each roadmap phase, the values stroke and its panel, and the gate reports from which exit gates are decided.

## Chapters

| Chapter | Content |
|---|---|
| [1. The V3 model](01-the-v3-model.md) | The classic V and its pairing discipline; the third stroke for values; the levels mapped onto the suite's volumes with their oracles and values questions; verification, validation and values kept apart; the stakeholder panel at the top of the values stroke; five working rules for the implementation. |
| [2. Test levels](02-test-levels.md) | Rules for every level (determinism, real dependencies first, one oracle per check, scaling as correctness); unit and property tests, including the missing property-testing library (GAP-29); component tests of one service against Volume 5's obligations; contract, integration, system and acceptance tests; evaluations against corpora; coverage by component. |
| [3. Contract testing](03-contract-testing.md) | Every contract between components and its oracle; the payload schemas generated from Volume 5 and what they cannot express; producer tests and consumer expectation files; the 28 fields still typed only as `object` and the phase by which each must be typed; query, status and prompt contracts; version changes. |
| [4. Test doubles](04-test-doubles.md) | When a double is used and when the real component is; rules every double follows, including being tested against the contract it plays; the seams the skeleton adds; the catalogue TD-01 to TD-14, from the fake fabric to synthetic learners and a peer DLA; corpora and test batteries. |
| [5. Test-first implementation](05-test-first-implementation.md) | The BDD outer loop and TDD inner loop; rules; definition of done; keeping specification and implementation together; the plan for phases P0 to P7, with what is written first, the doubles built, the order of work and the gate; the pipeline. |
| [6. The values stroke](06-the-values-stroke.md) | Why the DLA needs it; the values questions level by level with their checks; each check's proxy and what it misses; the stakeholder panel's membership, inputs, decisions and separation; the tensions the panel weighs; what is not automated. |
| [7. Traceability and gate reports](07-traceability-and-gate-reports.md) | Linking tests to requirements, clauses and criteria; specification, code and double coverage; the four-part gate report; the conditions for passing a gate; retrospectives. |

## Related material

- Volume 1, chapter 9: the values requirements (area VAL, DLA-VAL-001 to DLA-VAL-012).
- ADD chapter 13: the exit gates, each with a values-review criterion (P0-AC4, P1-AC6, P2-AC7, P3-AC5, P4-AC6, P5-AC6, P6-AC5, P7-AC6).
- `schemas/`: the payload schemas generated from Volume 5 by `tools/payload_schemas.py`.
- `tools/README.md`: the checks that run on every change to the suite.

## Additions

This volume introduced the following into other volumes, each integrated where it belongs:

- **Area VAL** in Volume 1 (chapter 9) and the conventions' area table; `tools/traceability.py` and `tools/gherkin_check.py` read it.
- **`values-review`** as a `decision_kind` of `ReviewerDecisionRecorded` (Volume 5, chapter 7, section 7.4.7), for the panel's decisions and the reviewer's answers to concerns.
- **`values-review`** as an agenda item type owned by the audit-service (ADD chapter 8, Table 8.1; Volume 5, `AgendaItemRequested`), for concerns raised between gates.
- **A values-review criterion in every exit gate** (ADD chapter 13; Volume 1, traceability section T.2).
- **Fixtures** `extraction-groups` and `synthetic-term` (Volume 1, README).
- **GAP-29**, no property-based testing library (Volume 6, chapter 9).
- **Test double identifiers** `TD-<NN>` (conventions, section 2).
- **Payload schema corrections** in Volume 5 found by the schema generator (chapter 3, section 3.2).
