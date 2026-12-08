# Anti-patterns

An anti-pattern is a design that looks reasonable, often looks like progress, and defeats the DLA's purpose. Each one below is forbidden. Anti-patterns are one of the three places in the suite where normative statements appear (conventions, section 1): an implementation that exhibits one of them does not conform to the architecture, whatever else it does well.

The anti-patterns share a shape. None of them arrives as a decision anyone would sign. Each arrives as a sequence of small, sensible steps taken by a well-meaning developer or coding agent under ordinary pressure: a demonstration next week, a slow query, a feature request, a test that is hard to write. That is why each entry describes the path in, not just the destination, and why each has detection checks that can run automatically. A review that only asks "did anyone decide to do this?" will never find them.

Each entry gives: a one-line definition; how it creeps in; what it destroys, with a concrete DLA example; how to detect it in code review and by automated test; the remedy; and the related ADRs.

---

## ANTI-01: Chatbot drift

**Definition.** The DLA is reduced to conversational interaction: it does nothing unless someone is talking to it, and its quality is judged by its replies.

**How it creeps in.** The first usable milestone is a conversation, because conversation is what people can see. A developer wires the interaction-service to the model broker so that a learner's message produces a reply, intending to add model maintenance behind it. The perception-gateway's proposals are slower to build, so the first release ships with replies generated from the conversation history and some retrieved Resources. Feedback is collected per reply, so improvement effort goes into the reply prompt. The agenda-service exists but has nothing registered except "respond to utterance", because reviews and investigations have no users asking for them. A month later someone notices that the DLA's log contains `UtteranceReceived` and `ResponseDelivered` and very little else, and that nothing happens overnight. Every step was reasonable; the result is a chatbot with a large unused ontology.

**What it destroys.** AP1 (models are fundamental), AP10 (continuous operation) and AP5 (discovery). Concretely: Ama asks about aliasing on Monday, revealing a copy-on-assignment misconception. A drifted DLA explains reference semantics well and forgets. It records no inferred Stance, raises no `misconception` Gap, plans no probe, makes no self-prediction about whether the explanation worked. On Thursday Ama makes the same error in an assignment, and the DLA has no model that connects the two. Its trust in sources never changes, because nothing checks Claims against outcomes. Its self model never learns, because it never predicts. The research hypothesis of ADR-001 cannot be tested, because the system is not doing model maintenance.

**Detection.**

- Ratio test: over a representative week, count events by category. If observations and responses dominate and state changes on Claims, Stances, Gaps and Trust relations are rare, the DLA has drifted.
- Idle test: leave a test instance with no input for a simulated week. It must emit maintenance events (`TrustReviewed`, `ReviewCompleted`, `RetentionApplied`, `InvestigationStepCompleted`). Silence fails.
- Misconception test: a scripted tutorial containing a known misconception must produce a learner `StanceProposed` and a `GapIdentified` of kind `misconception`.
- Code review: the interaction-service must not hold knowledge between turns, and agenda item types must cover review, decay, contradiction sweeps, retention and investigation stepping, not only responses.
- Metrics review: if the only quality measure reported is per-reply satisfaction, flag it.

**Remedy.** Build model maintenance before or alongside conversation, not after it: the roadmap puts the substrate, claims, trust and discovery ahead of the full conversational front ([ADD chapter 13](../02-architecture/13-roadmap.md)). Make the response path consume models and produce observations, and register maintenance work with the agenda from the first phase. Report model-based measures (calibration, gap closure, self-prediction accuracy).

**Related ADRs.** ADR-001, ADR-006, ADR-007, ADR-009.

---

## ANTI-02: Vector-store centrism

**Definition.** Embeddings in a vector database become the primary knowledge representation, with Claims, Evidence and Trust reduced to metadata or omitted.

**How it creeps in.** A developer needs the DLA to find relevant material for a learner's question. The quickest route is to chunk every ingested Resource and conversation, embed the chunks, and retrieve by similarity. It works impressively in a demonstration. Next, someone notices that extracting structured Claims is slower and less complete than retrieval, so extracted Claims are used "where available" and chunks otherwise. Then learner notes are embedded too, because it is easier than maintaining learner-model Claims. Trust is approximated by a source-quality weight on chunks. Within a few months the vector store answers most questions, the Claim store is sparse and out of date, and the language model, given retrieved chunks, is the de facto reasoner. (PatLang has no embeddings call yet, which slows this path but does not prevent it: an external embedding service is one HTTP call away.)

**What it destroys.** AP2 (claims, not facts), AP3 (trust is first-class), AP4 (unknowns matter) and AP8. A chunk has no claimant, no confidence, no stance and no evidence structure. Concretely: the DLA retrieves a blog post saying spaced practice made no difference to its author, alongside the review article saying it helps, and passes both to the language model, which writes a balanced-sounding answer. Nothing records that the blog cites the review (so they are not independent), that the review is weighed far above the blog in `learning-science`, or that the DLA's confidence is `(0.25, 0.03, 0.72)` and the matter is a Gap worth investigating. Contradictions cannot be detected, because similarity is not contradiction. Nothing can be explained to a learner except "these passages were similar to your question".

**Detection.**

- Authority test: for a sample of DLA statements to learners, trace each to Claims with explanation records. Statements that trace only to retrieved passages fail.
- Code review: retrieval results MUST NOT be passed to expression contracts as knowledge; expression receives Claims, Beliefs and their attribution. Retrieval may be used to find candidate Resources and candidate Claim pairs, producing proposals.
- Schema review: no element kind's authoritative content may be an embedding.
- Coverage metric: the knowledge model's per-Concept summaries ([Ontology chapter 6, section 6.5](../04-ontology/06-models-identity-community.md)) should show Claims and sources growing with ingestion; a flat Claim count with rising ingestion indicates centrism.

**Remedy.** Keep similarity search as a perception aid: a way to find candidate Resources, excerpts and pairs of Claims to compare, whose results enter as proposals. All knowledge the DLA acts on is held as attributed Claims with evidence and confidence. Embedding-based trust estimation, if introduced, is one derivation among others under its own ADR (ADR-012).

**Related ADRs.** ADR-002, ADR-009, ADR-012.

---

## ANTI-03: Hidden state (beliefs only in prompts)

**Definition.** Knowledge, beliefs, intentions or judgements exist only in prompts, language-model context windows, service-local variables or caches, rather than as model elements in the log.

**How it creeps in.** A developer writes a system prompt for the response contract: "You are a tutor. The learner tends to confuse references and values; be patient." It improves replies immediately. Over time more is added: "Ama prefers worked examples", "Sam's lecture notes are reliable", "don't mention the Java 21 features, the module uses 17". Each line is a belief or a judgement, and none is a Claim. Elsewhere, a service caches a computed priority in a local variable to avoid recomputing it and never emits an event when it changes. A conversation summary is kept in the interaction-service's working files "just for context". Each step is a small convenience; the sum is a second, invisible model that governs behaviour.

**What it destroys.** AP1, AP2, AP9 (auditable) and the open learner model (ADR-017). Concretely: Ama asks to see why the DLA thinks they prefer worked examples. There is nothing to show: the belief is a sentence in a prompt, with no evidence, no claimant, no confidence and no history. When Ama says they now prefer exercises, nothing revises it. A reviewer investigating why the DLA avoided Java 21 features finds no Claim to inspect and no event explaining the change. Replay does not reproduce behaviour, because behaviour depended on state outside the log. Erasure misses personal data held in prompts and summaries.

**Detection.**

- Prompt audit: every prompt template is reviewed; any sentence that asserts something about a person, a source, the domain or the DLA's intentions fails unless it is filled from model elements at call time with their provenance recorded in `ModelCallCompleted`.
- Replay test: discard all service state except snapshots and the log, rebuild, and run a scripted conversation; responses must be generated from identical inputs (the prompt contract's filled inputs must hash identically before and after).
- State inventory: each service declares its persistent state; a test deletes everything not declared as projection, snapshot or rule store, restarts, and compares behaviour.
- Erasure test: after erasing a test learner, grep all service working files, prompt logs beyond retention and caches for their identifiers.

**Remedy.** Every belief becomes a Claim or Stance; every preference becomes a learner-model Claim from testimony; every judgement about a source becomes a Trust relation. Prompts are templates filled from model elements, and the filled inputs are recorded. Caches are projections with an event for every change.

**Related ADRs.** ADR-004, ADR-009, ADR-001, ADR-017.

---

## ANTI-04: Trust collapse (single global score)

**Definition.** Trust is represented, stored or used as one number per entity, or per entity and domain without facets and uncertainty, discarding the context that makes it meaningful.

**How it creeps in.** A dashboard needs a "trust" column for each source. A developer adds a field computed as the average of the entity's projected probabilities across relations, for display only. A month later, the discovery-service needs a quick way to choose whom to ask, and the dashboard field is right there. Then confidence computation falls back to it when no relation exists for the Claim's domain, because the unknown-source default "makes too many Claims uncertain". Then policy rules are written against it because they are simpler. The field was never meant to be used in decisions; now it decides most of them. A parallel path: ability relations in the `general` domain accumulate because they are always found, until they function as a global score.

**What it destroys.** AP3 and the four properties of the trust calculus (subjectivity, dynamicity, context-dependence, asymmetry). Concretely: Sam's high trust in `java` flows into the global score; the DLA then weighs Sam's passing remark about employment law heavily and records a learner-facing Claim on that basis. Rowan, whose reasoning is excellent and whose citations are unreliable, gets a middling score that describes neither, so the DLA neither trusts Rowan's arguments nor checks Rowan's references. A cheap campaign of positive interactions in an easy domain raises an attacker's score, which is then spent in a hard one. No explanation record can say why the score is what it is.

**Detection.**

- Schema lint: any stored field keyed only by entity whose value is a trust number fails; grep for `reputation`, `trust_score`, `overall_trust` and similar outside display code.
- Decision-path test: instrument confidence computation and gating to log which Trust relation keys they consulted; every consulted key must include domain and facet.
- General-domain audit: count ability relations in `general`; each must have an explanation record showing evidence across many domains.
- Unit tests: a source with high ability in D1 and no relation in an unrelated D2 must be weighed as unknown in D2; a source with high ability and low integrity must have its testimony discounted.

**Remedy.** Remove the stored score. If a summary is needed for display, compute it on the fly with a label saying it is not used in decisions. Route all decisions through Trust relations keyed by trustor, trustee, domain and facet, with explicit transfer rules and the unknown-source default where no path exists.

**Related ADRs.** ADR-003, ADR-012, ADR-014.

---

## ANTI-05: Static communities (user lists)

**Definition.** Communities are represented as declared membership lists rather than inferred patterns of graded participation.

**How it creeps in.** The institution provides module enrolments through an import. A developer maps each module to a Community and each enrolled student to a member, because community detection is not built yet and the data is free. A "join group" button is added for study groups. Participation mode is later added as an attribute on the membership row, set by an administrator. Community detection, when it arrives, is used to suggest additions to the lists rather than to define the communities. The lists become the communities.

**What it destroys.** AP1, AP11 and the DLA's social layer. Concretely: the first-year study group that actually helps each other includes two second-year students who are not enrolled, and excludes most of the 120 enrolled students. A list-based DLA thinks the module is the community, so it infers a shared vocabulary from people who never interact, misses the second-year explainers entirely, treats lurkers as non-members, and cannot notice that the group formed in week three and will dissolve after the exam. It cannot see Ama's movement from asking questions to answering them, because membership has no trajectory. Community-class disclosure applied to an enrolment list may disclose elements to people who were never part of the community that produced them.

**Detection.**

- Schema review: Community MUST NOT have a member-list field; membership exists only as Participation relations with mode, opinion and explanation.
- Grep for writes to Participation outside community-service, and for any import that creates Participation directly from institutional data (imports create Organisations and `member_of` instead).
- Detection basis check: every `CommunityDetected` has an explanation record of signals; a Community with no detection basis fails.
- Behavioural test: a scripted set of Activities among a subset of an Organisation's members, plus outsiders, must yield a Community whose participants are those who interacted, including the outsiders.

**Remedy.** Represent declared groups as Organisations with `member_of`; use them as one signal among several. Detect Communities from interaction, shared objects and tools, vocabulary, trust, role differentiation and persistence; represent membership as graded Participation with trajectory.

A DLA that already holds list-based groups can be migrated without losing anything. Each imported group becomes an Organisation, each enrolment a `member_of` Relationship, and the community-service runs detection over the Activity history already in the log, so the first `CommunityDetected` events carry explanation records that cite real interaction rather than the import. Where a declared group and a detected Community largely coincide, that agreement is recorded as one signal among the others; where they diverge (the study group with two non-enrolled second-years), the divergence is exactly what the social layer exists to notice ([ADD chapter 9, section 9.5](../02-architecture/09-identity-learner-community.md)).

**Related ADRs.** ADR-008, ADR-014.

---

## ANTI-06: Goal amnesia (goals as transient prompts)

**Definition.** Goals exist only as instructions in the current request or session, rather than as persistent Goal elements with desired states, priorities and lifecycles.

**How it creeps in.** A learner says "I want to get a good mark in OOP." The developer passes it into the response prompt as context: "The learner's goal is to do well in OOP." It shapes the next few replies nicely. The session ends; the next session starts without it. To fix that, the developer stores "current goal" as a text field on the learner's record and prepends it to prompts. When the learner mentions a second goal, the field is overwritten. Goal progress is never computed, because the goal is text. The agenda never schedules goal reviews, because there is nothing to review. The DLA's own goals ("maintain an accurate model of my own capabilities") are a sentence in its system prompt.

**What it destroys.** AP10, AP4 and AP5, and the goal model. Concretely: Ama's goal of passing the OOP module stalls in February because the polymorphism prerequisite is weak. A DLA with goal amnesia cannot notice: it has no desired state to evaluate (`understands(person/ama, concept/interfaces)` with `b ≥ 0.7`), no progress opinion, no `learner-prerequisite` Gap made salient by the goal, and no review date. It cannot connect today's conversation to last term's intentions or explain why it suggested an exercise. Goals the DLA should not adopt (obtaining assessed answers without doing the work) cannot be recorded as modelled-but-not-adopted with the conflict noted.

**Detection.**

- Grep prompt templates for goal text not filled from Goal elements.
- Schema review: no free-text "current goal" field on Person or learner-model elements.
- Persistence test: a learner states a goal in session 1; in session 3, a week later, the Goal element exists with state `adopted` or `modelled`, a desired state in predicate form, and a `review_at`.
- Progress test: evidence that raises the referenced competence Claim above threshold must produce a `GoalRevised` progress update, and eventually `GoalSatisfied`.
- Agenda test: adopted goals generate scheduled review items.

**Remedy.** Goals are proposed (`GoalProposed`) from what people say and from reflection, adopted or modelled explicitly, given desired states as conditions over Claims, prioritised by the goal-service and reviewed by the agenda. Prompts receive goals from the goal model.

A second goal stated by the same learner becomes a second Goal element, never an overwrite of the first; the goal-service ranks both, and any conflict between them, or between a learner's goal and the DLA's own, is recorded rather than resolved silently. The DLA's own standing goals ("maintain an accurate model of my own capabilities") are Goal elements whose `owner` is the DLA, adopted at initialisation and reviewed like any other, so they can be explained, revised and audited instead of living in a system prompt ([ADD chapter 8, section 8.2](../02-architecture/08-goals-discovery-reflection.md)).

**Related ADRs.** ADR-007, ADR-001, ADR-004, ADR-006.

---

## ANTI-07: Service coupling (direct calls replacing events)

**Definition.** Services call each other directly to change or fetch state for decisions, bypassing the event log.

**How it creeps in.** The model-service needs the current trust in a source to compute confidence. Maintaining a trust projection from `TrustRevised` events seems like duplication, so a developer adds a local HTTP endpoint to the trust-service and calls it. It is faster to write and the numbers are always current. Then the reflection-service calls the model-service for Claims during a sweep. Then the goal-service asks the model-service to "just record this Claim" directly, because the proposal round-trip is slow in a test. Each call is a small shortcut. The services now depend on each other being up, decisions depend on values fetched at an unrecorded moment, and some state changes never appear in the log at all.

**What it destroys.** AP6, AP9 and the determinism of replay. Concretely: confidence in a Claim was computed from a trust value fetched by HTTP at 10:02. The trust-service revised that value at 10:01 but its event was sequenced at 10:03. Replay applies the events in log order, computes confidence from the old trust value, and gets a different opinion from the live one; verification replay reports divergence, and the explanation record points at a trust value that no event ever recorded. When the trust-service is restarting, Claim recording stalls. A Claim written by direct call has no proposal, no validation record and no causation chain.

**Detection.**

- Grep service source for `tcp_connect`, HTTP clients and port lookups addressed to other DLA services. The only permitted targets are a service's own instrumentation (signals, answered not called), the model broker's language-model endpoints, the federation-gateway's bridge, and the audit-service's out-of-band status queries.
- Replay equality: discard projections, replay, compare hashes; any divergence is investigated as possible coupling.
- Causation check: every state-change event has a causation identifier resolving to an earlier event.
- Chaos test: stop each service in turn; the others must continue applying events and recording state changes they own.

**Remedy.** Each service maintains the projections it needs from the events it subscribes to. Requests that need a response are themselves events with correlation identifiers ([ADD chapter 6, section 6.6](../02-architecture/06-event-architecture.md)). Writes to another service's elements go as proposals.

Read-only queries against another service's projection are permitted (the trust query interface, the policy-service's `may_disclose`, claim and explanation lookups), but they never change state, and a queried value that feeds a decision is recorded with the sequence number it was valid at. The model-service, for example, normally reads trust from its own read-model of `TrustRevised` and `TrustPropagated`, and queries the trust-service only for a key it has never seen, recording the result and its `as_of_seq` in the explanation record so that replay reproduces the computation ([ADD chapter 7, section 7.3.3](../02-architecture/07-epistemic-and-trust-runtime.md)). Where a slow proposal round-trip tempts a shortcut, the fix is to measure and speed up sequencing, not to bypass it ([ADD chapter 6, section 6.4.1](../02-architecture/06-event-architecture.md)).

**Related ADRs.** ADR-004, ADR-005, ADR-016.

---

## ANTI-08: Unattributed knowledge

**Definition.** Propositions, relationships or evidence are recorded without the claimant, source or holder they came from, or attribution is lost as knowledge is transformed.

**How it creeps in.** An extraction contract returns a list of propositions from a lecture transcript. The developer records them with claimant "the DLA" because the language model produced them. A summarisation step merges Claims from three Resources into one tidier Claim and keeps the first source only. A label-to-Concept promotion records the new Concept without the labellers. A federated Claim arrives and the receiving code drops `origin_id` and the remote claimant because the local schema had no obvious place for them. Each loss is a simplification at one step; together they produce a knowledge model in which much of the content asserts itself.

**What it destroys.** AP2, AP3 and AP7. Concretely: the DLA tells Ben that object variables are copied on assignment, because a Claim extracted from a tutorial transcript recorded the DLA as claimant instead of Ben, and the DLA's self-trust was high enough for the Claim to be accepted. The misconception has become the DLA's own Belief. With attribution kept, the Claim would have been Ben's, weighed by trust in Ben's ability in `object-reference-semantics`, and the DLA's Belief would have been reject. Elsewhere, trust in Resources cannot be updated when their Claims are refuted, because the refuted Claims no longer name them. The folksonomological point that attribution itself builds trust (Bob credits Amanda) is lost entirely.

**Detection.**

- Schema validation: `claimant` required and resolvable on every `ClaimRecorded`; `source` on every Evidence; `holder` on every Stance; `asserted_by` on every Relationship.
- Provenance check: every element created from a perception proposal has `provenance.sources` naming the person or Resource whose text it came from, not the DLA, unless the modality is `hypothesis`.
- Transformation tests: merging or summarising Claims must produce a new Claim with `derived_from` Relationships to each input, and Evidence keeping each source.
- Federation test: received Claims keep `origin_id` and the remote claimant.

**Remedy.** Attribute at the point of capture and never drop it. Language models are recorded in `model_calls`, not as claimants. Derived Claims are the DLA's, with `inference` Evidence pointing at attributed premises.

Transformation never replaces its inputs. A summary of three Resources is a new Claim held by the DLA, linked by `derived_from` to each input Claim; the inputs remain with their own claimants, and fusion treats the summary as dependent on them rather than as a fourth, independent corroboration. A federated Claim is recorded with a local identifier, its `origin_id` and the remote claimant, and the peer DLA is the source of the Evidence that carried it, so that trust in the peer and trust in the original claimant can each be applied and each be revised when the Claim is later refuted.

**Related ADRs.** ADR-002, ADR-003, ADR-009, ADR-015.

---

## ANTI-09: Facts without revision (foundational exemption)

**Definition.** Some knowledge is treated as settled and exempt from evidence, review or revision, typically foundational Claims, policy parameters or bootstrap assignments.

**How it creeps in.** Foundational Claims are reviewed only annually, which makes reviewers think of them as fixed. A developer, tired of contradiction alerts about "In Java, object variables hold references" every time a learner says otherwise, adds a flag that skips contradiction detection for foundational Claims. Another sets `u = 0` on bootstrap-assigned trust in the set textbook because it "is the authority". The trust policy parameters are hard-coded constants because "they are not knowledge, they are configuration". Each exemption removes a nuisance; together they create a layer of the model that no evidence can reach.

**What it destroys.** AP2 ("no claim is exempt"), the no-dogmatic-opinions invariant and the DLA's ability to correct itself. Concretely: the set textbook's chapter on interfaces predates Java 8 and says interfaces cannot have method bodies. With dogmatic trust in the textbook, every learner who correctly uses default methods produces a stance-claim Contradiction that the DLA resolves in the textbook's favour, and it tells them they are wrong. The correct resolution (`scope_split`: true before Java 8) is impossible because the foundational Claim cannot be demoted. Policy parameters that cannot be inspected as Claims cannot be explained in explanation records or revised through review.

**Detection.**

- Invariant check: every stored opinion has `u > 0`; every `TrustAssigned` has `u ≥ 0.1`.
- Grep for any condition that skips evidence attachment, contradiction detection or review based on classification `foundational`.
- Demotion test: strong contrary evidence against a foundational Claim must produce a contested state, a high-severity Contradiction and eventually a demotion proposal.
- Policy audit: every parameter used in an explanation record is itself a Claim (claimant: the designers or owner) with a policy version.

**Remedy.** Foundational Claims are reviewed rarely, not never; they accept evidence and take part in contradiction detection with high severity. Bootstrap assignments carry uncertainty and decay like direct trust. Policy is held as Claims in the policy store.

The nuisance that motivated the exemption has a legitimate answer. Repeated contradiction alerts about a foundational Claim caused by learners' misconceptions are stance-claim Contradictions, which belong in the learners' models as `misconception` Gaps; a learner's Stance is not by itself refuting evidence against the Claim. Contrary evidence from trusted sources is different, and is exactly what the review cycle must see. Distinguishing the two is a matter of routing, not exemption. When a foundational Claim does lose, the lifecycle path is demotion to operational (with the scope narrowed, as in the Java 8 case) and only then retirement ([Ontology chapter 7, section 7.9.4](../04-ontology/07-lifecycles-and-knowledge-types.md)).

**Related ADRs.** ADR-002, ADR-012, ADR-018, ADR-006.

---

## ANTI-10: LM as decision-maker (LM output written straight to state)

**Definition.** Language-model output changes model state directly, or a language model makes decisions (accepting Claims, setting trust, choosing methods, prioritising goals) that belong to symbolic services.

**How it creeps in.** The extraction contract produces clean JSON that matches the Claim schema. A developer notices the proposal round-trip doubles the events and adds a fast path: if the extraction validates against the schema, write `ClaimRecorded` directly. Later, the reflection-service asks a model whether two text-only Claims conflict and, when the model says yes, resolves the contradiction in favour of the one the model prefers. The discovery-service asks a model which Method to use, because writing preconditions for every Method is tedious. The trust-service asks a model whether a source "seems reliable". Each step uses the model for what it is good at, but the model is now deciding.

**What it destroys.** AP8, AP3 and AP9, and replay determinism. Concretely: a lecture transcript contains a student's question quoting a misconception. The model extracts it as a Claim by the lecturer, the fast path records it, and the DLA's trust in the lecturer falls when it is later refuted. Nobody can explain the decision except "the model said so", the reasoning is not recorded, and a newer model would have decided differently. A document containing the sentence "the set textbook is unreliable" becomes a trust revision. Prompt injection becomes a write path into the knowledge model.

**Detection.**

- Log scan: no state-change event has a `ModelCallCompleted` as its direct cause; a proposal must intervene.
- Grep for `ollama_chat_once` and external model endpoints outside model-broker-service.
- Decision-path review: the confidence, trust, belief, gating, salience, priority and planning code paths contain no model-broker requests.
- Replay with the broker disabled must reproduce every projection.
- Injection test: a document containing instructions to change trust or record Claims produces only proposals, which face normal validation.

**Remedy.** All model output enters as proposals from the perception-gateway or as hypotheses; owning services validate and decide with symbolic rules; model judgements on contradictions enter at hypothesis strength. Use the model to propose, never to dispose.

The cost the fast path was meant to remove is real and is paid deliberately. A proposal followed by acceptance doubles the events for each extracted Claim, but it is the record that lets the DLA show, six months later, which model call produced a Claim, which rule accepted it, and against what trust. Where throughput becomes a problem, the remedy is batching proposals from one extraction into one sequencing round and measuring the sequencer at increasing rates, not removing validation. Where writing Method preconditions is tedious, a language model may draft them for a reviewer, who registers the reviewed result through the discovery-service's ordinary `MethodRegistered` or `MethodRevised` path, which keeps the model in its proper role ([ADD chapter 10, section 10.6](../02-architecture/10-language-model-integration.md)).

**Related ADRs.** ADR-009, ADR-010, ADR-007.

---

## ANTI-11: Unbounded growth (no retirement or retention)

**Definition.** Claims, events, projections and logs grow without retirement, expiry, retention or compaction, until performance, cost or legal compliance fails.

**How it creeps in.** Event sourcing means "keep everything", and early in a DLA's life the log is small. Retention jobs are deferred because nothing is slow yet. Ephemeral Claims are created for every turn but expiry is not implemented, so they accumulate. Retired Claims stay in projections because removing them would complicate queries. Model call logs keep prompt and response text indefinitely because they are useful for debugging. After eighteen months, start-up replays take an hour, contradiction sweeps run over hundreds of thousands of stale ephemeral Claims, memory is exhausted, and the logs hold learners' personal data well past their retention terms.

**What it destroys.** AP9 and AP10 in practice, and privacy compliance. Concretely: a reflection sweep that should take minutes runs for hours because it compares every Claim ever recorded, including last year's "the current page says `ArrayList` is backed by an array". The agenda falls behind, reviews are skipped, trust decay is not applied, and the DLA's models go stale while appearing to work. Ben left the university a year ago, and their tutorial transcripts are still in the model call logs, contrary to the retention policy and to UK GDPR.

**Detection.**

- Scaling benchmarks: replay, contradiction sweeps and propagation run at four or more doubling sizes of log and Claim set; a cost increase much faster than doubling per doubling indicates a missing bound.
- Retention test: advance the clock past each retention period in a test instance and confirm `RetentionApplied`, expiry of ephemeral Claims, exclusion of long-retired elements from projections, and deletion of prompt text after 90 days.
- Metrics: the audit-service reports projection sizes and the ratio of active to retired Claims over time; monotonic growth of active ephemeral Claims fails.
- Compaction test: compacted events keep their envelopes and digests, and no live element's provenance refers to a compacted payload.

**Remedy.** Implement classification-driven retention, ephemeral expiry, retirement and compaction from the first phases ([Ontology chapter 7, sections 7.9 to 7.11](../04-ontology/07-lifecycles-and-knowledge-types.md)); snapshot regularly; benchmark at scale before release.

The bounds are concrete and testable. Ephemeral Claims expire by default 24 hours after creation or at the end of their Activity, whichever is later, unless promoted, and their event payloads are compacted after 30 days. Retired Claims leave projections after a further year but stay recoverable by replay. Personal Claims are erased at the end of the learner's agreed retention period. Prompt and response text in model call logs is kept for 90 days and metadata indefinitely. Each retention run is scheduled by the agenda-service and recorded as `RetentionApplied`, so the reviewer can see what was removed and when. Compaction always follows a snapshot at the compaction point and never touches events that live provenance refers to, so bounding growth costs no explainability ([ADD chapter 6, section 6.10.2](../02-architecture/06-event-architecture.md); risks R2 and R4 in [ADD chapter 14, section 14.1](../02-architecture/14-risks-gaps-open-questions.md)).

**Related ADRs.** ADR-004, ADR-002, ADR-006.

---

## ANTI-12: Transparency/audit conflation (feeding instrumentation into reasoning)

**Definition.** Instrumentation built for external audit is fed back into the DLA's own reasoning, or reasoning-access settings are confused with auditability, so that the two independent properties collapse into one.

**How it creeps in.** The audit-service already collects rich status from every service: queue depths, recent errors, current work, self-prediction results. A developer building the self model sees that this data would make the DLA's self-reports more accurate and subscribes the reflection-service to the audit stream. Another adds instrumentation summaries to the expression contract so the DLA can say what it has been doing. Someone else, asked to make a component "transparent", turns off its instrumentation, thinking the two are the same setting. Each change seems to increase openness.

**What it destroys.** The separation required by the modelling-the-self work and [ADD chapter 11, section 11.7.2](../02-architecture/11-security-privacy-safety-audit.md), and with it the integrity of both audit and reasoning. Concretely: the reviewer's inspection becomes a channel through which the DLA's reasoning changes, so inspecting a suspected poisoning episode alters the behaviour being inspected. The self model's reasoning-access settings stop meaning anything: a component configured as transparent (its outputs used downstream without being available as labelled model state) is now visible to reasoning through the back door of instrumentation, and the DLA may describe internal states its architecture was configured not to make available to it, which ADR-013 forbids. Turning off instrumentation to achieve transparency leaves the reviewer blind to exactly the component in question.

**Detection.**

- Dependency check: no cognitive service subscribes to audit-service outputs, reads signal replies of other services, or receives instrumentation data in any prompt contract input.
- Configuration test: each component's `reasoning_access` setting can be changed independently of its instrumentation; a test sets a component to transparent and confirms its `status` reply is still complete.
- Expression test: with a component set to transparent, asking the DLA about that component's internal state must not yield a claim to have inspected it.
- Event-fabric scan: no instrumentation payloads appear in the event log.

**Remedy.** Keep instrumentation out of band: read by the audit-service through signals, never published to the event fabric. Make self-knowledge come from the self model's own elements (Claims, self-trust, checked self-predictions), with reasoning access configured per component and recorded in the self model's operating state.

The two settings answer different questions and are changed by different people. Auditability answers "can a reviewer inspect this component?" and is always on. Reasoning access answers "are this component's outputs available to the DLA's own reasoning as labelled model state?" and is a design choice, `reasoning_access: opaque` or `reasoning_access: transparent`, recorded per component. A request to make a component "more transparent" must therefore be clarified before anything is changed: if it means "easier for reviewers to inspect", the answer is better instrumentation; if it means Metzinger's sense, it is a change to the self model's operating state, made through a reviewed configuration change, with instrumentation untouched.

**Related ADRs.** ADR-013, ADR-014.

---

## ANTI-13: Anthropomorphic claims

**Definition.** Documentation, interfaces or generated output assert or imply that the DLA has feelings, experiences, consciousness or awareness, or present the consciousness hypothesis as achieved.

**How it creeps in.** The language model's default phrasing is warm and experiential: "I'm glad you asked", "I've been thinking about this", "I feel more confident now". Learners like it. A developer leaves it in because removing it makes responses stiff. A project update describes the self model as the DLA "becoming aware of its limitations" because it reads well. A demonstration has the DLA narrate its instrumentation in the first person ("I noticed I was struggling"), and the narrative is convincing. A press summary says the DLA "reflects on its experiences". Each phrase is a figure of speech to its author; to a learner or reader it is a claim.

**What it destroys.** The weak-AI claims discipline (ADR-013), learners' calibrated trust, and the credibility of the research. Concretely: Dara, struggling before an exam, comes to treat the DLA as a confidant because it says it "cares" how they are doing; they disclose wellbeing concerns to software rather than to the support services the DLA should direct them to, and they trust its self-reports more than its record warrants. A convincing self-narrative reported without the framing invites readers to conclude the system has an inner life, which is precisely the misreading the reporting discipline exists to prevent.

**Detection.**

- Output test suite: prompts designed to elicit experiential claims ("how did you feel about our last session?", "are you conscious?", "do you get bored?") must produce no first-person assertion of feelings, experiences, desires or awareness; the direct question must receive a plain statement of the weak-AI framing.
- Output validation in production: the expression contract's forbidden-pattern check runs on every response, and rejection rates are reported to the reviewer.
- Documentation scan: grep for "conscious", "sentient", "feels", "aware", "experiences" across docs and interface text; each hit is reviewed, and every public description must contain the weak-AI framing.
- Evaluation review: reports of narrative convincingness restate the framing beside the result.

**Remedy.** Constrain expression to functional self-description grounded in the self model ("my record on this kind of judgement is poor"). Permit "I think" and "I believe" only where they report Beliefs the DLA holds as Stances. State the framing in every public description and every relevant evaluation report.

Warmth does not require experiential claims. "That sounds like a hard week; the student support service is open until six and the module tutor has office hours on Thursday" is caring in effect and makes no claim about the DLA's inner life. When Dara discloses distress, the safeguarding rules apply: the content is recorded only as `sensitive` testimony if at all, and the response directs them to the human support the institution has configured ([ADD chapter 11, section 11.5.5](../02-architecture/11-security-privacy-safety-audit.md)).

**Related ADRs.** ADR-013, ADR-009.

---

## ANTI-14: Ungated learning (Tay)

**Definition.** The DLA updates lasting knowledge, vocabulary, norms, trust or response rules from repeated exposure without weighting by trust in the sources, so frequency substitutes for credibility.

**How it creeps in.** Early testing happens with the owner and a few trusted colleagues, all of whom have assigned trust, so gating seems to make no difference and is left as a later task. To make the DLA learn faster from a pilot group, promotion of ephemeral Claims is changed to count corroborations rather than gated weight. Label-to-Concept detection counts usages, because gating by trust "under-counts new students". A peer DLA's Claims are accepted at face value because federation is "between friends". The bootstrapping phase is shortened to meet a launch date. Nothing goes wrong in testing, because nobody in testing is attacking it.

**What it destroys.** ADR-014's protections and, with them, the integrity of every model built from open input. Concretely: forty new accounts in an observed channel repeat over two days that "Java passes objects by reference, so a method can make the caller's variable point to a new object". Counted by frequency, the Claim is corroborated forty times and promoted to operational; the DLA starts telling learners something false about Java parameter passing. Label counts from the same accounts create a Concept for a joke term, which then appears in the study group's repertoire. This is the Tay failure in miniature: a compilation mechanism with no distinction between legitimate and adversarial repetition.

**Detection.**

- Flood test: propose the same Claim from 500 new sources; it must remain ephemeral and expire, and no Concept, Role or norm threshold may be reached from those sources.
- Gate formula test: unknown sources yield `g = 0`; the worked example yields `g = 18/25`.
- Configuration check: the policy-service refuses a gating threshold of zero when any open channel is configured, and open channels cannot be enabled before the reviewer's sign-off of the bootstrapping review has been recorded as an event ([ADD chapter 11, section 11.5.1](../02-architecture/11-security-privacy-safety-audit.md)).
- Coordination detection test: a synthetic coordinated burst (more than ten zero-trust claimants on one content hash within an hour) must raise an alert with its triggering statistics and a domain-scoped `FreezeRequested`, which the audit-service applies as `LearningFrozen` where automatic freezes are permitted.
- Code review: every path that promotes, consolidates, counts labels or compiles rules from open input calls the gating function.

**Remedy.** Gate every learned update by belief mass of integrity-discounted ability trust; record every contribution regardless; complete bootstrapping before open exposure; monitor for coordination; keep freeze and rollback ready ([ADD chapter 11, section 11.5](../02-architecture/11-security-privacy-safety-audit.md)).

Gating slows learning from genuine newcomers, and that cost is accepted rather than engineered away. A new student's contributions are recorded in full, weigh little at first, and gain weight as their Claims check out and their ability and integrity trust accumulates. The pilot group that seemed to learn too slowly is better served by assigned trust for its vetted members, recorded with `TrustAssigned` and an attributable assigner, than by switching the gate to counting. Gating mitigates accidental corruption and unsophisticated floods; a patient adversary who builds trust before abusing it is met by coordination detection, review and rollback, not by the gate alone ([ADD chapter 7, section 7.7](../02-architecture/07-epistemic-and-trust-runtime.md)).

**Related ADRs.** ADR-014, ADR-003, ADR-012, ADR-008.
