# Volume 9: Architecture Decision Records and Anti-Patterns

This volume records the decisions that give the Digital Learning Assistant its shape, and the designs that would quietly undo them. The Architecture Description (Volume 2) says what the architecture is; the Rationale (Volume 3) argues why the underlying ideas are worth building on. The records here sit between the two. Each one takes a single fork in the road, states the problem that forced a choice, lays out the real alternatives with their costs, and says which was taken, what follows from it, and how anyone can check that the implementation still honours it.

## Why the suite keeps decision records

The DLA is meant to run for years, and its design will be extended by people and coding agents who were not present when it was made. Most of its decisions look expensive in isolation. Recording every change as an event rather than updating a row, attributing every proposition to a claimant, keeping trust as a faceted opinion instead of a score, refusing to let a language model write to state: each costs effort that a simpler design would save, and each will be questioned by someone under deadline pressure. Without a record of what was weighed, the cheaper option looks like an oversight waiting to be corrected. With one, the person proposing the change can see what it would cost and can argue against the actual reasons, not a guess at them.

The records serve three further purposes.

- **Traceability.** Requirements in Volume 1, principles in ADD chapter 3 and scenarios in Volume 8 cite ADRs by number. An ADR is the place where a principle becomes a concrete commitment about element kinds, events, services and tests.
- **Conformance.** Every ADR ends with compliance checks: grep rules, schema validations, replay tests, behavioural tests. Together they form a checklist that a reviewer, or an automated suite, can run against an implementation.
- **Controlled change.** Accepted decisions are not edited to say something new. A changed decision is a new ADR that supersedes the old one, so the history of the design is kept in the same way the DLA keeps the history of its own models. When facts in an accepted record's Context change without changing its decision, or a later ADR replaces part of it, a dated **Notes since acceptance** section is appended at the end. It states what changed and where, and the text above it is left as accepted.

Anti-patterns are the complement. An ADR says what to do; an anti-pattern describes the plausible sequence of small steps by which an implementation drifts away from it, and gives the checks that catch the drift early. Under the conventions (section 1), the anti-patterns are one of the three places in the suite where normative statements appear: an implementation that exhibits one does not conform to the architecture. The ADRs themselves explain and justify; where they say that something must happen, the requirement or contract clause that makes it binding is in Volume 1 or Volume 5.

## Structure of a record

Every ADR in this volume has the same sections, in the same order.

| Section | Content |
|---------|---------|
| Title | `ADR-NNN: <decision as a short phrase>` |
| Status, Date, Deciders | A table. Status is one of `Proposed`, `Accepted`, `Superseded by ADR-NNN`, `Deprecated`. |
| Context | The forces at work: what the DLA must do, the constraints (ADD chapter 1, section 1.6), the sources that bear on the choice, and a concrete example. |
| Problem | The question that has to be answered, in one or two paragraphs. |
| Options considered | At least three real alternatives, each described well enough that a reasonable team could have chosen it. |
| Decision | What was chosen, stated in terms of element kinds, events, services and parameters, citing the Ontology and ADD sections that specify it. |
| Consequences | Positive, negative and neutral, with costs, organised by the concerns that apply: storage, events, trust, privacy, interaction, federation, reasoning, performance, implementation effort. |
| Rejected alternatives | Why each option not taken was rejected, and under what changed circumstances it might be reconsidered. |
| Compliance | Numbered, concrete checks that show whether an implementation honours the decision. |
| Related | Principles, requirement areas, other ADRs and anti-patterns. |

## Proposing a new ADR

A new decision is needed when a change would alter an element kind, an event's meaning, a service's ownership, a cross-cutting parameter, a deployment constraint, or anything an existing ADR's compliance checks would detect. Changes that only refine an implementation within an existing decision (a faster index, a better prompt contract) do not need one.

The procedure is:

1. **Take the next number.** Numbers are never reused. A withdrawn proposal keeps its number with status `Deprecated`.
2. **Write the record with status `Proposed`,** using the template below. Options must be real: if no serious alternative to the proposal exists, the matter probably does not need an ADR. Consider at least two serious alternatives besides the chosen option, as the template's options A to C show, and more where more exist. Do not add a token option to reach a count. When a serious alternative is recognised only after acceptance, record it as an open question (ADD chapter 14) or a superseding ADR, not by editing the accepted record.
3. **Check it against the core.** The decision must agree with the conventions, the glossary, the Ontology and the ADD, or say explicitly which part of them it changes. New event types, fields or element kinds are listed in the record and integrated into Volume 5 and the Ontology when the record is accepted.
4. **Review by the DLA architecture group.** The group checks the options, the stated costs and the compliance checks, and in particular whether the proposal reintroduces any anti-pattern.
5. **Accept or reject.** On acceptance, status becomes `Accepted` with the date. If it replaces an earlier decision, the earlier record's status becomes `Superseded by ADR-NNN`; its text is otherwise left unchanged.
6. **Wire in the checks.** Compliance checks are added to the conformance suite in the same change that accepts the record, so that the decision is enforced from the day it is made.

### Template

```markdown
# ADR-NNN: <decision as a short phrase>

| Field | Value |
|-------|-------|
| Status | Proposed |
| Date | YYYY-MM-DD |
| Deciders | DLA architecture group |

## Context

<Forces, constraints, sources, and a concrete example with real element
identifiers, events or values.>

## Problem

<The question to be answered.>

## Options considered

**Option A: <name>.** <Description, strengths, weaknesses.>

**Option B: <name>.** <...>

**Option C: <name>.** <...>

## Decision

The DLA adopts **option X** (<Ontology and ADD section citations>).

- <The decision in terms of element kinds, events, services, parameters.>

## Consequences

**Positive.** <...>

**Storage / Events / Trust / Privacy / Interaction / Federation / Reasoning /
Performance.** <Each concern that applies.>

**Implementation effort.** <Cost in work.>

**Negative.** <What is lost or made harder.>

**Neutral.** <What the decision does not change.>

## Rejected alternatives

**Option A** was rejected because <...>; it would be reconsidered if <...>.

## Compliance

1. **<Check name>.** <Concrete test, grep rule, schema validation or replay check.>

## Related

- **Principles:** APn.
- **Requirements areas:** <AREA>.
- **ADRs:** ADR-NNN (<relationship>).
- **Anti-patterns:** ANTI-NN.
```

## Index of decisions

All twenty-two records are accepted by the DLA architecture group: ADR-001 to ADR-018 on 2026-12-07, and ADR-019 to ADR-022 on 2026-12-08. ADR-019 replaces the first compliance check of ADR-016, and ADR-021 replaces the integrity term of ADR-014's gating formula; the rest of both stands.

| ADR | Title | Decision in one sentence |
|-----|-------|--------------------------|
| ADR-001 | [Model maintenance as the primary activity](ADR-001-model-maintenance.md) | The DLA is organised around building, revising and reviewing explicit models of knowledge, trust, goals, people, communities and itself, and answering a person is one kind of work among the maintenance the agenda dispatches. |
| ADR-002 | [Claims, not facts: attributed claims with separate stances](ADR-002-claims-not-facts.md) | Every proposition is a Claim with a required claimant, evidence and a computed confidence, and every position on it (including the DLA's own Beliefs and learners' misconceptions) is a separate Stance. |
| ADR-003 | [Trust as a first-class, contextual, faceted opinion (no global scalar)](ADR-003-faceted-contextual-trust.md) | Trust is a relation keyed by trustor, trustee, domain and facet (ability, integrity, benevolence), holding a subjective-logic opinion derived from evidence, with a derivation type and an explanation record, and no global score is stored or used in decisions. |
| ADR-004 | [Events, not calls: event-sourced log as the system of record](ADR-004-event-sourced-log.md) | The per-DLA append-only event log is the only authoritative state, every model is a projection rebuilt by replay, and services coordinate only through observation, proposal and state-change events. |
| ADR-005 | [One sequencer per DLA with per-service outbox topics](ADR-005-single-sequencer-outboxes.md) | Each service publishes to its own outbox topic, and a single sequencer in event-service validates, numbers, appends and fans out every event to subscribers' inboxes, giving one total order per DLA. |
| ADR-006 | [Explicit gaps, questions and contradictions](ADR-006-explicit-gaps-questions-contradictions.md) | Unknowns and conflicts are first-class model elements (Gap, Question, Contradiction) with kinds, salience and lifecycles, detected by rules and resolved only by explicit, explained events. |
| ADR-007 | [Discovery as a core activity; methods as planner actions](ADR-007-discovery-methods-as-actions.md) | Discovery pursues salient Gaps through Investigations planned by PatLang's planner over a catalogue of trusted Methods, each an action with preconditions, effects and cost, whose trust is updated from outcomes. |
| ADR-008 | [Communities as inferred, dynamic patterns](ADR-008-inferred-dynamic-communities.md) | Communities are detected from interaction, shared objects, vocabulary, trust and persistence, and membership is graded Participation with mode and trajectory, while declared groups are Organisations used as one signal. |
| ADR-009 | [Language models at the boundary; their output enters as proposals](ADR-009-language-models-at-boundary.md) | Language models are used only for perception, expression and hypothesis generation, only through the model-broker-service, and everything they produce enters the log as proposals that owning services validate symbolically. |
| ADR-010 | [Local-first operation with logged, consented Claude escalation](ADR-010-local-first-escalation.md) | The DLA runs fully on its owner's hardware with local Ollama models, and escalation to Claude is off by default, logged, budgeted and permitted only under disclosure policy and consent. |
| ADR-011 | [PatLang as the implementation language](ADR-011-patlang.md) | All services are PatLang programs using its rule stores, planner, rationals, contracts, queue and signals, with capability gaps named and bridged rather than worked around silently. |
| ADR-012 | [Subjective-logic opinions in version 1; experiential embeddings later](ADR-012-subjective-logic-opinions.md) | Every uncertain value is a subjective-logic opinion `(b, d, u; a)` derived from evidence counts and combined by a fixed operator set, with experiential embeddings deferred to a later extension. |
| ADR-013 | [Weak-AI claims discipline; consciousness as a research hypothesis](ADR-013-weak-ai-claims-discipline.md) | The DLA models and simulates aspects of cognition without claiming to have experiences, the consciousness hypothesis is treated only as a research hypothesis, and output, documentation and reporting are constrained accordingly. |
| ADR-014 | [Trust-gated learning, bootstrapping, and human freeze/rollback](ADR-014-trust-gated-learning.md) | Every lasting update learned from open input is weighted by the belief mass of integrity-discounted ability trust in its sources, after a vetted bootstrapping phase, with coordination monitoring and a human reviewer able to freeze learning and roll back. |
| ADR-015 | [Deterministic identifiers](ADR-015-deterministic-identifiers.md) | Element identifiers have the form `<dla-id>/<kind>/<seq10>`, derived from the sequence number of the creating event, so replay reproduces every identifier without a random source. |
| ADR-016 | [Single node before federation](ADR-016-single-node-first.md) | Each DLA is first built and evaluated as a complete system on one host, designed to be federation-ready, with federation through a transport bridge in the final roadmap phase, P7. |
| ADR-017 | [Open learner models](ADR-017-open-learner-models.md) | Learners can view their models with the evidence behind each judgement and contest them, and a contest is recorded as testimony evidence weighted by the DLA's trust in the learner's self-knowledge. |
| ADR-018 | [Exact rational arithmetic for opinions](ADR-018-exact-rational-arithmetic.md) | Opinions and policy parameters are exact rationals, with stored evidence weights deterministically quantised, so that every replay on every machine produces identical values and decisions. |
| ADR-019 | [Declared incoming listeners, with TLS at the bridge](ADR-019-declared-incoming-listeners.md) | Only the interaction-service and the federation-gateway may declare `tcp_allow_incoming()`; browser traffic keeps the TLS bridge, and a federation inbox may take connections directly only when every message body is sealed end to end. |
| ADR-020 | [Commits are synced to stable storage before acknowledgement](ADR-020-synced-commits.md) | The sequencer syncs each commit batch's segment, directory, `head` and key index with `file_sync` before acknowledging any message in it, and halts if a sync is refused. |
| ADR-021 | [Domain-scoped integrity, with the general record as prior](ADR-021-domain-scoped-integrity.md) | Integrity is recorded in the domain where conduct occurred and combined across domains with the general record as a prior. It discounts testimony in full and reviewed publications on doubt only, and it is never inferred from association. |
| ADR-022 | [Crypto-shredding by cut-over, with opportunistic re-encryption](ADR-022-crypto-shredding-transition.md) | When PatLang's encryption package is adopted, events after a recorded cut-over seal personal fields under per-person keys and are erased by destroying the key; older data keeps segment rewriting, and any segment rewritten anyway is re-encrypted. |

### Decisions by concern

The records cluster around a few concerns, and reading them in these groups is often easier than reading them in number order.

- **What the DLA is for and what it is made of:** ADR-001, ADR-002, ADR-006, ADR-007, ADR-008.
- **Confidence and trust:** ADR-003, ADR-012, ADR-014, ADR-018, ADR-021.
- **The substrate:** ADR-004, ADR-005, ADR-011, ADR-015, ADR-016, ADR-019, ADR-020, ADR-022.
- **Language models:** ADR-009, ADR-010.
- **People and claims about the DLA:** ADR-013, ADR-017.

## Index of anti-patterns

All fourteen anti-patterns are in [anti-patterns.md](anti-patterns.md). Each gives a definition, how it creeps in, what it destroys (with a concrete DLA example), detection checks, the remedy and the related ADRs.

| Anti-pattern | Name | In one sentence | Principal ADRs |
|--------------|------|-----------------|----------------|
| ANTI-01 | [Chatbot drift](anti-patterns.md#anti-01-chatbot-drift) | The DLA is reduced to conversational interaction: it does nothing unless someone is talking to it, and is judged only by its replies. | ADR-001, ADR-006 |
| ANTI-02 | [Vector-store centrism](anti-patterns.md#anti-02-vector-store-centrism) | Retrieval over embedded text replaces attributed Claims, confidence and trust as the DLA's knowledge. | ADR-002, ADR-009 |
| ANTI-03 | [Hidden state (beliefs only in prompts)](anti-patterns.md#anti-03-hidden-state-beliefs-only-in-prompts) | Knowledge, beliefs or judgements exist only in prompts, context windows, local variables or caches instead of as model elements in the log. | ADR-004, ADR-009 |
| ANTI-04 | [Trust collapse (single global score)](anti-patterns.md#anti-04-trust-collapse-single-global-score) | Contextual, faceted trust is reduced to one number per entity. | ADR-003, ADR-012 |
| ANTI-05 | [Static communities (user lists)](anti-patterns.md#anti-05-static-communities-user-lists) | Enrolment lists and declared groups stand in for detected Communities and graded Participation. | ADR-008 |
| ANTI-06 | [Goal amnesia (goals as transient prompts)](anti-patterns.md#anti-06-goal-amnesia-goals-as-transient-prompts) | Goals exist only as prompt text in a session rather than as persistent Goal elements. | ADR-007, ADR-001 |
| ANTI-07 | [Service coupling (direct calls replacing events)](anti-patterns.md#anti-07-service-coupling-direct-calls-replacing-events) | Services call each other to change or fetch state for decisions, bypassing the log. | ADR-004, ADR-005 |
| ANTI-08 | [Unattributed knowledge](anti-patterns.md#anti-08-unattributed-knowledge) | Claims, evidence or relationships lose the claimant or source they came from. | ADR-002, ADR-003 |
| ANTI-09 | [Facts without revision (foundational exemption)](anti-patterns.md#anti-09-facts-without-revision-foundational-exemption) | Some knowledge or policy is exempted from evidence, review or revision. | ADR-002, ADR-012 |
| ANTI-10 | [LM as decision-maker (LM output written straight to state)](anti-patterns.md#anti-10-lm-as-decision-maker-lm-output-written-straight-to-state) | Language-model output changes state directly or makes decisions that belong to symbolic services. | ADR-009, ADR-010 |
| ANTI-11 | [Unbounded growth (no retirement or retention)](anti-patterns.md#anti-11-unbounded-growth-no-retirement-or-retention) | Claims, events and logs grow without expiry, retention or compaction until performance or compliance fails. | ADR-004 |
| ANTI-12 | [Transparency/audit conflation (feeding instrumentation into reasoning)](anti-patterns.md#anti-12-transparencyaudit-conflation-feeding-instrumentation-into-reasoning) | Audit instrumentation is fed into the DLA's reasoning, or reasoning access is confused with auditability. | ADR-013, ADR-014 |
| ANTI-13 | [Anthropomorphic claims](anti-patterns.md#anti-13-anthropomorphic-claims) | Output or documentation implies the DLA has feelings, experiences or awareness. | ADR-013 |
| ANTI-14 | [Ungated learning (Tay)](anti-patterns.md#anti-14-ungated-learning-tay) | Repetition substitutes for credibility because learned updates are not weighted by trust. | ADR-014 |

## How the two halves connect

Most anti-patterns are the shortest path away from one ADR, and most ADRs exist partly to block one or two anti-patterns. A few connections are worth stating because they are not obvious from the titles.

ADR-004 and ADR-005 together block ANTI-07, but the same event-sourced design produces ANTI-11 if retention and compaction are left for later; the log that makes every decision explainable is also the store that grows without bound. ADR-009 blocks ANTI-10 directly and ANTI-03 indirectly, since the easiest place to hide state is in the prompts a language model receives. ADR-013 and ADR-014 share ANTI-12: instrumentation that leaks into reasoning both undermines the claims discipline (the DLA describing internal states it was configured not to have access to) and weakens the reviewer's ability to inspect a poisoning episode without altering it. ADR-003, ADR-012 and ADR-018 all guard against ANTI-04 and ANTI-09 from different directions: faceted relations, three-component opinions with `u > 0`, and exact arithmetic that makes any divergence between replays a real defect.

When a proposed change makes a compliance check of an ADR fail, the matching anti-pattern usually describes the change, its motivation and the damage it would do. That is the intended use: the anti-pattern explains why the check exists, and the ADR says what to do instead.
