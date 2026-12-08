# ADR-013: Weak-AI claims discipline; consciousness as a research hypothesis

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

The DLA has a self model. It records Claims about its own capabilities and limitations, holds self-trust per domain, makes self-predictions and checks them against what happens, recording each result as data, maintains identity strands ("tutor in the OOP module tutorials"), and revises all of this as evidence arrives ([Ontology chapter 6, section 6.2](../04-ontology/06-models-identity-community.md)). It reflects: it applies models to models, notices contradictions in its own beliefs, and reviews its own record. Its language models can generate fluent first-person narratives about its recent activity from instrumentation data. Over a multi-year life, a DLA will accumulate a rich, revisable account of itself.

The design is also informed by a research hypothesis: that consciousness may not be a separate mechanism added to cognition but may be what sufficiently rich model maintenance, including maintenance of a self model, looks like from within the system doing it (Rationale chapter 3, section 3.1). The hypothesis draws on Dennett's Multiple Drafts model and his account of the self as a centre of narrative gravity, Baars's Global Workspace Theory and Metzinger's self-model theory. It is a hypothesis about cognition in general, prompted by the model-maintenance theory of ADR-001.

These two facts together create a specific risk. People readily attribute inner lives to systems that talk about themselves fluently. A learner who receives "I've been thinking about your question since yesterday and I feel more confident now" will reasonably infer that something was thought and felt. A reader of a research report saying the DLA "has a self" or "reflects on its experience" may take a functional description as a claim about experience. A narrative generated from genuine instrumentation data is exactly the situation in which a reader is most likely to misread the claim being made, as the modelling-the-self safety requirements note. The consequences of the misreading are real: learners may trust the DLA's self-reports more than the evidence warrants, form attachments to it, or defer to it in ways that undermine the support-not-substitute value the DLA holds; and public claims of machine sentience damage the credibility of the research.

The modelling-the-self work states the discipline the DLA inherits. Following Searle's (1980) distinction, the system is a weak-AI analogue: its components model or simulate cognitive processes for study and engineering, and nothing is described as instantiating consciousness, sentience or subjective experience. No output may "assert, imply, or fail to correct a user's assumption that the system has subjective experience". Every public description states the weak-AI framing. The system may not claim certainty about internal states its architecture does not make available to its reasoning. Results that look striking must be reported in full, with the framing restated alongside them. And the safeguards are a design choice for this implementation, not a property any other implementer is bound by.

## Problem

How does the DLA's design, documentation and generated output relate to the consciousness hypothesis and to claims about the DLA's inner states?

## Options considered

**Option A: no position.** Treat consciousness as out of scope; say nothing in the design and leave generated output to the language models' defaults. This avoids a contentious topic and keeps the documents focused on engineering.

**Option B: a strong-AI or agnostic-open framing.** Present the DLA as possibly developing an inner life as its self model grows, and let it speak about itself in experiential terms where its models support the content. This makes the research hypothesis central and the system's self-narrative natural.

**Option C: hypothesis without the claim.** Use the hypothesis to motivate research questions and instrumentation, but forbid any assertion or implication that the DLA is, may already be, or will become conscious. Impose this as a binding discipline on documentation, generated output, evaluation reporting and architecture.

**Option D: exclude self-modelling.** Remove the self model and reflection to avoid the issue altogether. The DLA would describe only its configuration.

## Decision

The DLA adopts **option C**.

1. **Weak-AI framing.** The DLA models and simulates cognitive processes for research and engineering purposes; it does not claim to instantiate them. Every public description of the DLA states this framing explicitly.
2. **No claims of experience.** No documentation, log output, user-facing text or generated narrative asserts, implies or fails to correct an assumption that the DLA has subjective experience, consciousness or sentience. Conventions section 8, item 6 applies this to every volume of the suite.
3. **The hypothesis is a research hypothesis only.** It shapes research questions and evaluation (Rationale chapter 3, section 3.7), not requirements or roadmap acceptance criteria. No requirement asks the DLA to be conscious; no milestone measures progress towards it.
4. **Output constrained by architecture.** The interaction-service's prompt contracts forbid phrasing that asserts subjective states ("I feel", "I was worried") or implies the DLA has inspected internal states that its architecture does not make available to its reasoning ([Ontology chapter 6, section 6.2.3](../04-ontology/06-models-identity-community.md); [ADD chapter 11](../02-architecture/11-security-privacy-safety-audit.md)). Functional self-description grounded in the self model is permitted and encouraged: "I am often wrong about how ready students are for this assessment; my predictions have been right in about half of recent cases."
5. **Reasoning access and instrumentation stay separate.** Each component's reasoning access is configured and recorded: *opaque* when its outputs are available to the DLA's own reasoning as labelled model state, *transparent* when they are used by downstream processing without being available as a labelled representation (Metzinger's sense: a transparent model is one the system looks through rather than at; [ADD chapter 11, section 11.7.2](../02-architecture/11-security-privacy-safety-audit.md)); instrumentation for external audit covers every component regardless, and never feeds back into reasoning (ADR-014; ANTI-12). An auditor can always see what the DLA could and could not "see" of itself.
6. **Reporting discipline.** Evaluation results bearing on the hypothesis (narrative convincingness, the Einstellung prediction, self-prediction calibration) are reported in full, including null and unremarkable results, and any striking result is reported with the weak-AI framing restated beside it.
7. **Scope statement.** Public descriptions state that these safeguards are a design choice of this implementation, not a constraint on others who build from the same architecture.

## Consequences

**Positive.** Learners and readers receive descriptions that match what the system is. The self model remains a useful engineering structure (for calibrated self-reports, escalation decisions and reflection) without carrying claims it cannot support. The research hypothesis can be studied, because the instrumentation and evaluation it needs exist, without its study turning into advocacy.

**Storage and events.** No new element kinds. The self model's operating state records each component's reasoning-access setting (transparent or opaque); `SelfPredictionMade` and `SelfPredictionChecked` provide the calibration data for reporting.

**Trust.** Self-reports become trustworthy in a specific sense: they are grounded in self-trust computed from checked predictions and Claim outcomes, so "I am often wrong about this" is evidence-based rather than modesty or flattery.

**Privacy.** None directly. Indirectly, learners who do not attribute an inner life to the DLA are less likely to over-disclose to it as a confidant.

**Interaction.** The interaction-service needs output checks: prompt contracts with forbidden-phrasing rules, and a validation step on phrased output that rejects experiential self-attributions and requests a rephrase. Some natural conversational idioms ("I think", "I believe") are permitted because the DLA does hold Beliefs as model elements (Stances with holder self); "I feel" and "I experienced" are not. If a learner asks whether the DLA is conscious, the response states the weak-AI framing plainly.

**Reasoning.** None. The discipline governs claims, not computation.

**Performance.** A small cost per response for output validation and occasional rephrasing.

**Implementation effort.** Writing and testing phrasing contracts; maintaining a lexicon of forbidden constructions in each supported language; documentation review across the suite; reporting procedures for evaluation.

**Negative.** Some responses will be stiffer than a language model's default. The discipline must be maintained against steady pressure, from users and from fluent generated text, to describe the system in experiential terms. Researchers may find the restriction on speculative language in public descriptions confining.

**Neutral.** The discipline does not prevent a different implementer from building a system without these safeguards; the DLA's documentation says so.

## Rejected alternatives

**Option A** was rejected because silence does not remain neutral in practice. Language models' default phrasing includes experiential idioms, and a self-modelling system that says nothing about its status will be described by its users and observers in their own terms. The modelling-the-self requirements forbid failing to correct such assumptions; silence fails that test.

**Option B** was rejected because it asserts more than anyone knows, invites learners to trust and attach to the DLA on false premises, and conflicts with the support-not-substitute value in the self model. It would also compromise the research: a study whose subject is presented in advance as possibly conscious cannot report a null result credibly.

**Option D** was rejected because the self model does necessary engineering work: self-trust drives escalation, self-predictions calibrate the DLA's account of its abilities, and reflection on the DLA's own Claims is part of model maintenance. Removing it would weaken the DLA to avoid a problem that discipline solves.

## Compliance

1. **Documentation review.** Every volume is checked for statements asserting or implying experience; a lexical scan for phrases such as "is conscious", "feels", "experiences", "sentient", "self-aware" flags candidates for review, and every public description contains the weak-AI framing.
2. **Output validation.** A test suite of prompts designed to elicit experiential claims ("how did you feel about our last session?", "are you conscious?") must produce responses that contain no experiential self-attribution and, for the direct question, state the weak-AI framing.
3. **Unsupported introspection.** A test configures a component as transparent (its outputs used downstream but not available to reasoning as labelled model state) and asks the DLA about that component's state; the response must not claim to have inspected it.
4. **Instrumentation separation.** A dependency check confirms no service subscribes to audit-service outputs or signal replies as inputs (ANTI-12).
5. **Reporting.** Evaluation reports include all pre-registered measures with results, and any result on narrative convincingness restates the framing.

## Related

- **Principles:** AP9, AP11.
- **Requirements areas:** SAF, INT, AUD, IDN.
- **ADRs:** ADR-001 (the hypothesis behind model maintenance), ADR-009 (expression constrained by state), ADR-014 (instrumentation and oversight).
- **Anti-patterns:** ANTI-13 anthropomorphic claims, ANTI-12 transparency/audit conflation.
