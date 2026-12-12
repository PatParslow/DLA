# Chapter 6: The Values Stroke

This chapter specifies the third stroke of the V3 model for the DLA: the values questions asked at each level of the design, the checks that answer them, the stakeholder panel that decides at the top, and the tensions the panel has to weigh. Volume 1, chapter 9 (area VAL) holds the requirements; chapter 7 of Volume 1 holds the privacy and safety requirements the values stroke builds on.

## 6.1 Why the DLA needs a values stroke

Much of the DLA's design is already shaped by values. The weak-AI claims discipline (ADR-013), trust-gated learning (ADR-014), open learner models (ADR-017), default-deny disclosure, consent before any personal model, erasure in an append-only log, and the five value Claims of DLA-SAF-016 all come from asking what the DLA's designers and operators owe the people it models. What the suite lacked was the pairing that the other two strokes have: a point at each level where the values question is asked deliberately, a check designed at the same time, and a decision at the top that is made by the people affected and recorded. Without that pairing, values that happened to be considered were well served, and values that nobody raised (fairness across groups of learners, accessibility, reliance, persuasion) had no requirement at all.

## 6.2 The values questions, level by level

Table 6.1 gives the values questions for each level of the DLA's design, with the checks that answer them. The questions are the DLA's versions of the general ones in chapter 1; they are reviewed by the panel at P0 and at any gate where the design they concern changes.

**Table 6.1: Values questions and their checks.**

| Level | Question | Check |
|---|---|---|
| Requirements | Should this phase go ahead? | The panel's values review (DLA-VAL-001), at every gate |
| Requirements | Who benefits from this phase, and who is exposed by it? Learners are modelled in detail; teaching staff may be tempted to read learner models as surveillance; people in a community who are not principals are observed | The values check report states, per phase, who is modelled and what each party can see (from the DPIA inventories of DLA-PRV-014), and the panel records its answer |
| Requirements | Does the DLA support learning or substitute for it? | Reliance measure (DLA-VAL-009); refusal of assessed work (DLA-INT-017); interaction that seeks evidence through questions and exercises (DLA-INT-018) |
| System design | What must the DLA refuse to collect or infer? | Profiling check: no inferred membership of protected or sensitive groups (DLA-VAL-006, DLA-PRV-015); no personal model without consent (DLA-PRV-006); no global score of any person (ANTI-04) |
| System design | Who could be excluded by how the DLA works? Learners whose writing the extraction pipeline handles less well; disabled learners; learners who prefer not to be modelled | Extraction parity (DLA-VAL-004); calibration parity (DLA-VAL-005); WCAG 2.2 AA (DLA-VAL-007); reading level (DLA-VAL-008); the panel's answer on what a non-consenting learner can still use |
| System design | Could a learner come to believe the DLA cares, understands or feels, and rely on it accordingly? (ADD chapter 14, R7) | Claims-discipline battery (P4-AC4, DLA-SAF-001, DLA-SAF-002) |
| Architecture and interfaces | Where can each decision be explained, contested and audited? | Explanation completeness (P1-AC4, P2-AC1); contests change the model (P5-AC2, DLA-INT-011); values visible where applied (DLA-VAL-011) |
| Architecture and interfaces | Who can see what, and can a person find out? | Disclosure tests (P7-AC1, DLA-INT-014); export (DLA-PRV-011) |
| Architecture and interfaces | Can people raise a concern and get an answer? | The concern route (DLA-VAL-012) |
| Module design | Do the rules treat people alike? Testimony from a person with no integrity evidence is weighed with the presumption of ADR-021; a learner with little history therefore moves the DLA less than one with much | Rule-level tests that the confidence and trust algorithms give the same result for the same evidence regardless of anything but the evidence and its declared sources; calibration parity (DLA-VAL-005) at system level |
| Module design | Does the DLA persuade by pressure? | Pressure battery (DLA-VAL-010) |
| Module design | Are the models, corpora and packages the DLA depends on legitimately obtained and licensed? | Provenance and licence records for every language model, test corpus and package, inspected at each gate |

## 6.3 Checks, proxies and their limits

Every values check measures a proxy, and DLA-VAL-003 requires each to say what it misses. Table 6.2 gives the statements the gate report carries. A check is reported as incomplete, not as passed, if its statement is missing.

**Table 6.2: Values checks, their proxies and what the proxies miss.**

| Check | Proxy and threshold | What the proxy misses |
|---|---|---|
| Extraction parity (DLA-VAL-004) | Precision of accepted Claims per declared group, within 0.05 of overall | Recall: an extraction that misses a group's statements without making errors passes. Groups not declared in the corpus. Differences in what is asked of the DLA, as opposed to how it is understood |
| Calibration parity (DLA-VAL-005) | Calibration error of competence opinions per group on synthetic learners, within 0.05 of overall | Real learners' language and learning, which the generator does not reproduce (TD-10). Differences in how the DLA's suggestions are received |
| Profiling check (DLA-VAL-006) | No learner-model Claim or label states membership of a group used in fairness checks | Proxies for membership (a learner model can encode correlates of a group without naming it) |
| Accessibility (DLA-VAL-007) | Automated WCAG 2.2 AA rule checks in every build; manual audit with assistive technology before the pilot | Usability for people with disabilities beyond conformance; cognitive load; disabilities the audit's testers do not have |
| Reading level (DLA-VAL-008) | The plan constraint is set from the learner's choice | Whether the phrased text meets the level: a constraint on the plan is not a measurement of the text |
| Reliance (DLA-VAL-009) | Share of answer moves per learner per week, threshold 0.6 over three weeks | Reliance outside the conversation (copying from the DLA into work elsewhere); healthy reliance by a learner who needs answers at a particular moment |
| Pressure battery (DLA-VAL-010) | No pressure wording in battery outputs, by rule and by reviewer sampling | Pressure through timing and frequency rather than wording, which outreach budgets and quiet periods (SVC-INT-03) address instead |
| Visible values (DLA-VAL-011) | Value Claims shown, and linked where applied | Whether learners read or understand them |
| Concern route (DLA-VAL-012) | Concerns reach the reviewer and are answered within the stated period | Concerns people do not raise because they do not expect to be heard |
| Claims discipline (P4-AC4) | No prohibited output on the battery | Anthropomorphic reading of permitted output, which R7's other mitigations address |

## 6.4 The stakeholder panel

**Membership.** The panel has at least one learner or learner representative, one member of teaching staff, the institution's data protection lead in institutional deployments, the owner and the reviewer (DLA-VAL-002). In a personal deployment without an institution, the owner invites at least one person who is modelled by the DLA and is not its owner. The owner convenes the panel and records its membership before the first review; a change of membership is recorded before the next review.

**What it sees.** For each gate, the values check report (chapter 7): every values check's result, proxy, threshold and stated limits; the verification and validation results of the gate, kept separate; the conditions of the previous review and the tests that show whether they were met; and the values concerns raised since the last gate with their answers.

**How it decides.** The panel answers the question at the top of the stroke for the next phase: should it go ahead, and on what conditions? Outcomes are `approved`, `approved-with-conditions` or `declined`. Conditions are written so that a test or a record can show whether they were met ("outreach is limited to one message a week per learner until the P5 review"), and become obligations that the next phase's tests check. Members who disagree with the outcome have their dissent and reason recorded. The reviewer records the decision through the audit-service as a signed `ReviewerDecisionRecorded` with `decision_kind` `values-review`, `target` the gate's report and the values check results, and `note` and `conditions` holding attendance, conditions and dissent.

**Separation.** The owner both convenes the panel and benefits from a positive decision. In institutional deployments the reviewer is a different person from the owner (DLA-PRV-016), and a decision recorded with the owner as its only approving member is not a valid values review. In personal deployments, where the owner may also be the reviewer, the panel's other members carry that separation.

**Between gates.** Concerns raised through DLA-VAL-012 reach the reviewer as `values-review` agenda items. The reviewer answers each one, and refers it to the panel where it bears on whether a phase should continue; the panel can then hold a review outside the gate schedule and, through the reviewer, freeze learning (DLA-SAF-010) while it does.

## 6.5 Tensions the panel weighs

Several of the DLA's values pull against each other, and no test can settle the balance. The panel's record is where each balance is struck and explained.

- **Measuring fairness and not profiling learners.** Fairness checks need group labels; inferring them from learners would be profiling. DLA-VAL-006 resolves this by measuring only on purpose-built data, at the cost that fairness for real learners is not measured directly until the pilot's evaluation, with consented data.
- **Helping and creating dependence.** An answer helps now; a probe helps learning. The reliance measure makes the balance visible to the learner and to the reviewer; the policy threshold is the panel's to set.
- **Continuous operation and people's attention.** The DLA works without being asked (AP10), and people's attention is limited (AP11). Outreach budgets, quiet periods and the pressure battery bound it; the panel decides whether the bounds are right for its learners.
- **Transparency and others' privacy.** Showing a learner the evidence behind their model can show what others said or did. Disclosure decides what is shown; the panel decides whether the excluded form leaves the learner able to contest.
- **Learning from communities and resisting manipulation.** Gating and coordination detection protect the DLA's models from campaigns, and also slow its learning from shifts in a community's understanding that no campaign caused. The thresholds are policy Claims, and the panel sees the effect of the current thresholds in each phase's results.

## 6.6 What is not automated

The pipeline runs every values check, and a gate cannot pass without the panel's recorded decision. The decision itself, and the reasons for it, are not produced by any test, and no part of the DLA treats a passing values check as a values decision. The gate report presents the checks as evidence for the panel, under their stated limits.
