# Chapter 7: Traceability and Gate Reports

This chapter specifies how tests are linked to what they verify, how coverage is measured, and what a gate report contains. A gate report is the document the exit gate of each phase is decided on: the acceptance criteria are passed or not from it, and the stakeholder panel reads its values section before its review.

## 7.1 Linking tests to the specification

Every test names what it verifies, so that a requirement, a contract clause or a gate criterion can be followed to its tests and back.

- **Acceptance scenarios** carry their requirement's identifier and phase as tags (`@DLA-VAL-005 @P5`), as Volume 1's scenarios already do. Step definitions are shared across scenarios and carry no identifiers of their own.
- **Contract tests** are named by the clause they check: an event type and version (`ClaimRecorded-1.0`), a query (`trust-service.gating_weight`), or a clause identifier (`SVC-ALL-04`, `EVT-SUB-13`). Generated contract tests take their names from the schemas.
- **Component, integration and system tests** name the clauses, requirements or gate criteria they check in a tag line at the head of the test, in the same form as the Gherkin tags (`# @SVC-MOD-01 @DLA-EPI-012`).
- **Values checks** name the VAL requirement they serve and carry their proxy statement (chapter 6, Table 6.2) as data, so that the gate report can print it next to the result.
- **Unit and property tests** name the Ontology section or Volume 6 section whose definition is their oracle.

`tools/traceability.py` builds the requirements matrix from Volume 1's metadata today. The implementation extends it, in phase P0, to read the tags of every test and add a test column to the forward matrix: for each requirement, the tests that verify it and their latest results.

## 7.2 Coverage

Coverage is measured against the specification as well as the code.

**Specification coverage.** Every Must requirement has at least one passing acceptance scenario (Volume 1 already gives each one a scenario; the measure is whether the scenario runs green). Every normative clause of Volume 5 (EVT-, SVC- identifiers) is named by at least one test. Every event type has a producer test and at least one consumer fixture. Every query has a contract test for each status it can return. Every fault point declared by the skeleton and the sequencer is reached by the fault injector (TD-09). Every exit-gate criterion is checked by a named test or a named record.

**Code coverage.** Branch coverage of each service is reported per build, as a guide to untested paths rather than as a target. A branch that no test reaches is either tested or explained.

**Double coverage.** Every double that plays a service runs that service's contract tests, and the gate report lists the results (chapter 4, section 4.2).

## 7.3 The gate report

A gate report is produced by the pipeline at the end of a phase, from a run in which every stage passed (chapter 5, section 5.6). It is a document in the repository, generated, signed by the reviewer when presented to the panel, and cited by the panel's `ReviewerDecisionRecorded` as its `target`. It has four parts, which are kept separate so that one kind of result cannot stand in for another.

**Part 1: Verification.** For each acceptance criterion of the phase: the tests that check it, their results, and for measured criteria the figure with its sample size. For each earlier phase: confirmation that its scenarios still pass. Specification coverage (section 7.2), the state of the free-form field list (chapter 3, section 3.4) against the phase's deadline, and benchmark results at four sizes for every algorithm the phase added.

**Part 2: Validation.** What has been learnt about whether the DLA described by the specification is the right one: results of evaluations against corpora (chapter 2, section 2.8), the observations of anyone who has used the system in the phase, and, from P5, the pilot's findings. Specification changes made during the phase, with the reason for each.

**Part 3: Values.** For each values check due at this gate or earlier (Volume 1, chapter 9; chapter 6, Table 6.2): its result, its proxy and threshold, and what the proxy misses. The conditions of the previous values review and the evidence that each was met. The values concerns raised since the last gate and their answers. The questions of chapter 6, Table 6.1 that the phase's changes bear on.

**Part 4: Open items.** Known defects with their tests, gaps in PatLang (Volume 6, chapter 9) that the phase worked around, and risks from ADD chapter 14 whose likelihood or impact the phase changed.

## 7.4 Passing a gate

A gate passes when, in a single pipeline run:

1. every acceptance criterion of the phase passes, and every earlier phase's scenarios pass;
2. every specification check in `tools/` passes;
3. every free-form field due by the phase is typed (chapter 3, Table 3.2);
4. the gate report is produced; and
5. the panel's values review for the phase is recorded with outcome `approved` or `approved-with-conditions` (DLA-VAL-001).

A gate that fails on item 5 is not overridden by items 1 to 4. A gate whose values review approves with conditions passes, and the conditions become tests or records in the next phase's plan.

## 7.5 Retrospectives

After each gate, and after any period of live firefighting, a retrospective records what broke, what the fix was, what made the problem slow or fast to diagnose, and which check would have caught it earlier (ADD chapter 13, section 13.10). Its last section lists the checks added as a result, at whichever level of the V they belong, so that each lesson is recorded as a check.
