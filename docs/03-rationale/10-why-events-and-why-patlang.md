# Chapter 10: Why Events, and Why PatLang

## 10.1 Learning is change

Most software architectures are organised around objects and their current state. A student record holds the student's current enrolment; a document store holds the current version of each document; a profile holds current preferences. Change is something that happens to state, and once it has happened, the previous state is usually gone.

The DLA is organised around change itself. The reason is the theory of Chapter 2: if cognition is model maintenance, then the things the DLA exists to support are all changes.

- **Learning** is change in a learner's models.
- **Belief revision** is change in the DLA's Stances.
- **Trust revision** is change in trust relations as evidence arrives and ages.
- **Identity development** is change in self and learner models.
- **Community formation** is change in patterns of participation.
- **Discovery** is change in uncertainty.

A system whose primary record is current state can describe where things are, but not how they got there. For a learning system, how they got there is the substance: how a misconception formed and was repaired, why trust in a source fell, when a learner moved from the periphery of a community towards its centre. The DLA therefore makes the record of change primary and derives current state from it (AP6, ADR-004).

## 10.2 Event sourcing

### 10.2.1 The pattern

Event sourcing, as Fowler (2005) describes it, captures every change to an application's state as an event object, and stores those events in the sequence in which they were applied. Current state can be rebuilt at any time by replaying the events from the start; past states can be reconstructed by replaying up to a point; and the event sequence can be replayed with corrections or with new logic to answer questions that were not anticipated when the events were recorded.

### 10.2.2 The pattern in the DLA

In the DLA, the per-DLA **event log** is the system of record. Every model (knowledge, trust, goals, identity, communities) is a **projection**: a state computed by applying events from the log in order. Projections can be discarded and rebuilt at any time; they are caches of the log. Snapshots (checkpoints) allow fast start without replaying from the beginning and give a human reviewer points to roll back to (ADD chapter 6, `02-architecture/06-event-architecture.md`).

Every service publishes events to its own outbox topic (`dla.<service>.outbox`). A single sequencer per DLA, inside event-service, consumes all outboxes, validates each event's envelope, assigns a global sequence number, appends it to the log, and fans it out to subscribers' inbox topics (`dla.<service>.inbox`) according to a subscription table (ADR-005). Delivery is at least once, consumers are idempotent by event identifier, and order is total within a DLA. Services do not call each other to change state. They publish events and react to events; direct coupling is an anti-pattern (ANTI-07).

### 10.2.3 Three categories of event

Events fall into three categories, and the categories carry theory:

- **Observations** record that something happened in the world: `UtteranceReceived`, `ResourceIngested`, `InteractionOutcomeObserved`, `ParticipationObserved`. They change no model directly. They are what the DLA perceived.
- **Proposals** record that some component suggested a change: `ClaimProposed`, `StanceProposed`, `GoalProposed`, `CommunityProposed`. All language-model output enters as proposals. A proposal changes nothing; the owning service decides.
- **State changes** record accepted changes, each owned by exactly one service: `ClaimRecorded` and `ConfidenceUpdated` by model-service, `TrustRevised` by trust-service, `GoalAdopted` by goal-service, `LearnerModelRevised` by identity-service, and so on.

The separation mirrors the distinction between perceiving, considering and committing. An observation is not yet a belief; a proposal is not yet a commitment; only the owning service's acceptance changes a model. This is what makes it possible to keep language models at the boundary (AP8, ADR-009): their output is a proposal, and a proposal written straight into state would be ANTI-10.

## 10.3 Events as the reflection of theory

The event architecture is sometimes described as an implementation choice: one way, among several, of building a reliable system. In the DLA it is more than that. It is the theory of Chapter 2 expressed in the architecture.

Each operation of model maintenance is an event type or family:

| Operation | Events |
|---|---|
| Create | `ClaimRecorded`, `StanceRecorded`, `BeliefCreated`, `GoalAdopted`, `CommunityDetected`, `GapIdentified`, `PersonRecorded` |
| Revise | `ClaimRevised`, `ConfidenceUpdated`, `StanceRevised`, `BeliefRevised`, `TrustRevised`, `LearnerModelRevised`, `IdentityRevised`, `CommunityRevised` |
| Connect | `EvidenceAttached`, `RelationshipChanged`, `RoleInferred`, `ParticipationRevised` |
| Evaluate | `ContradictionDetected`, `SelfPredictionChecked`, `TrustReviewed`, `ReviewCompleted`, `ContractChecked` |
| Retire | `ClaimRetired`, `GoalSatisfied`, `GoalAbandoned`, `CommunityDissolved`, `RetentionApplied` |

If cognition is model maintenance, then the DLA's event log is a record of its cognition, in the functional sense this suite uses throughout (Chapter 3). The log is what lets the DLA's development be studied, explained and corrected. A state-based architecture would hold the DLA's current models and lose the process that produced them, which is the very thing the theory says is primary.

## 10.4 Replay

Replay is the ability to rebuild any projection from the log. The DLA depends on it in several ways.

**Recovery and start-up.** A service that crashes, or whose projection is suspected of corruption, discards its projection and rebuilds it from the latest snapshot plus subsequent events. The logic stores are rebuilt the same way on start (ADD chapter 6).

**Determinism.** Replay is only trustworthy if it gives the same result every time and on every machine. Two design decisions guarantee this. Identifiers are deterministic: every model element's identifier is `<dla-id>/<kind>/<seq>`, derived from the sequence number of the event that created it, so replay recreates the same identifiers (ADR-015). And opinion arithmetic uses exact rationals, not floats, so replaying the same evidence gives identical opinions to the last digit (ADR-018). Both follow from deterministic replay being a requirement in its own right (the `DLA-EVT` requirements); PatLang's random source is used only for secrets (section 10.9).

**New projections from old history.** A new kind of model can be computed from the existing log without having been anticipated. If, in a later phase, the DLA adds a model of each learner's help-seeking patterns, it can build that model by replaying years of interactions recorded before the model existed. When experiential embeddings are eventually added to trust (ADR-012), they can be trained on the full history of trust evidence.

**Rollback.** A human reviewer who finds that a period of learning was corrupted, for example by a coordinated flood that got past trust gating, can roll the DLA's models back to a checkpoint (`RollbackPerformed`). The events since the checkpoint remain in the log as history; the projections are rebuilt as if the rejected changes had not been accepted (ADR-014; ADD chapter 11, `02-architecture/11-security-privacy-safety-audit.md`).

## 10.5 Audit

Every event carries an envelope: identifier, sequence number, type, type version, timestamps, producer, actor, causation and correlation identifiers, subjects, payload, provenance and an optional signature (Volume 5). Together these answer the audit questions for any change: what changed, when, which component produced the change, on whose behalf, what directly caused it, and which episode it belonged to.

The human reviewer's console (audit-service) uses the log to inspect any model state at any time, follow causation chains, and see the instrumentation of every service. Audit is out-of-band: what the reviewer sees never feeds back into the DLA's reasoning (ANTI-12; Chapter 3, section 3.3.6). Audit is also continuous. Because the log is the system of record, there is no separate audit trail that could drift from what actually happened.

## 10.6 Explanation

Explanation is audit addressed to the people the DLA works with. When Ama asks why the DLA thinks Ama has not yet mastered parameter passing, the answer is a query over the log: the learner-model Claim, its current confidence, the explanation record of that confidence, the evidence items it combines, and the events (Ama's exercises, Ama's statements) from which the evidence came. When a lecturer asks why the DLA trusts a source, the trust relation's explanation record lists the evidence counts and the events behind them. When anyone asks "what did you believe about this last month, and why did it change?", the log answers by replay.

Explanation in an answer-centric system is reconstruction: the system generates a plausible account after the fact. Explanation in the DLA is retrieval: the account is the record. That difference is why the DLA's explanations can be contested meaningfully. A learner who disputes an explanation is disputing specific evidence, which can be examined.

## 10.7 Costs and risks of the event architecture

The event architecture has real costs, and the design addresses each.

**Storage growth.** An append-only log grows without limit unless managed. The DLA manages it through classification-based retention (ephemeral Claims expire; operational ones are reviewed), snapshots that allow old segments to be archived, and aggregation of high-volume observations (ANTI-11; ADD chapter 6).

**Schema evolution.** Event types change over time, and old events must remain readable. Every event carries a type version, and `SchemaVersionRegistered` records each new version, with upcasting rules for replay (Volume 5).

**Erasure.** Data protection law gives people the right to erasure, and an immutable log seems to conflict with it. The DLA resolves this by crypto-shredding (encrypting personal payloads under per-person keys and destroying the key on erasure) or by tombstoning and projection rebuild, recorded as `ErasureRequested` and `ErasureCompleted` (ADD chapter 11). Immutability is a property of the log's structure, not a refusal to honour rights.

**Complexity.** Event-driven systems are harder to reason about than call-based ones, and the temptation to add a direct call "just this once" is constant. The single-sequencer design (ADR-005) and the rule that only owning services emit state changes keep the system analysable. Each direct call that replaces an event loses an audit record, a replay guarantee and an explanation link, which is why ANTI-07 is forbidden rather than discouraged.

## 10.8 Why PatLang fits

The DLA is implemented in PatLang (ADR-011), a language whose compiler and interpreter are written in PatLang and which covers imperative and functional code, objects with inheritance and traits, events, logic programming with backward chaining, goal-oriented planning, design by contract, threads and fibres. The choice is not incidental. PatLang directly supports several concepts the architecture treats as fundamental, so that the DLA's design maps onto language constructs rather than onto layers of framework code. Each feature below is described as it exists in the current v2 toolchain.

**Goals and planning.** `action_add(name, preconditions, effects, removed, cost)` declares an action, and `plan` finds the cheapest sequence of actions that reaches a goal. `goal`, `pursue` and `activate` name a goal state, plan for it and run the plan, calling a closure bound to each action. The DLA uses this for investigation planning: each Method is a planner action (ADR-007; Chapter 7, section 7.6.3 shows the planner run on a real Gap).

**Backward-chaining logic in named stores.** Rules are solved by backward chaining, as in Prolog, in stores a program can create and name (`logic_store_named`, `rule_add_to`, `solve_in`). The DLA keeps one rule store per projection domain (claims, trust, goals, community, policy), rebuilt from the log on start; contradiction detection and disclosure policy are rules (Volume 6).

**Events.** `when` handlers run each time an event is raised with `emit`, with `event_name` and `event_data` bound, and methods can declare the events they raise. Within a service, the DLA's events can drive handlers directly.

**Contracts.** `require`, `ensure` and `assert` check preconditions, postconditions and assertions. A check that holds is recorded as a `contract_holds` fact that rules and plans can query; a check that fails stops the program with exit code 3. The DLA uses contracts for service boundaries and as the checking machinery for self-predictions (Chapter 8, section 8.3, which also shows why a failed self-prediction must be recorded as data rather than left to stop the service).

**Message queue.** `self_hosting/lib/queue.patlang` provides durable, disk-backed publish, consume and acknowledge. Its own documentation notes that concurrent writers to one topic race, and that the fix is to give each writer its own topic (`queue_writer_topic`) and have a reader consume across the family (`queue_consume_multi`, `queue_pending_multi`). This is exactly the DLA's design: one outbox topic per service, one sequencer consuming them all (ADR-005).

**Signals.** The signals package lets a long-running program claim a port (`signal_claim`), poll it in its main loop (`signal_poll`), and answer queries such as `status` (`signal_reply`), while another process asks (`signal_query`). The task registry (`tr_announce`, `tr_discover_all`) lets services announce themselves. Every DLA service uses this lifecycle for instrumentation, and agenda-service, the DLA's central tick manager, uses it to answer "what are you doing now?" at any time (AP9; ADD chapter 11).

**Exact rationals.** Integers overflow to bigints rather than wrapping, and dividing integers gives a rational when the result is not whole. Opinion arithmetic is therefore exact without any library, which is what makes replay of trust and confidence deterministic (ADR-018; Chapter 6, section 6.7, shows the arithmetic).

**Self-hosting.** PatLang's compiler compiles itself, and two generations are byte-identical; a bootstrap of under a thousand lines of Python rebuilds the compiler from a specified IR. For the DLA this means the whole stack, from the language to the cognitive services, is inspectable and reproducible, which supports the local-first, auditable stance (AP9).

### 10.8.1 A small demonstration

The following program, run with the PatLang v2 interpreter, shows events updating a named rule store, a rule detecting a learner Stance that conflicts with the DLA's own Belief, and a contract leaving a `contract_holds` fact. It is a toy, a single process with no queue or log, but each construct is the one the DLA's services use.

```patlang
# A toy projection: events update a named rule store; a rule detects a
# learner stance that conflicts with the DLA's own belief; a self-prediction
# is checked as a contract and leaves a contract_holds fact.
let log = vec_new()

when ClaimRecorded do
  vec_push(log, ["ClaimRecorded", event_data])
  rule_add_to(logic_store_named("claims"), "claim", event_data, [])
end

when StanceRecorded do
  vec_push(log, ["StanceRecorded", event_data])
  rule_add_to(logic_store_named("claims"), "stance", event_data, [])
end

let H = logic_var("H")
let C = logic_var("C")
rule_add_to(logic_store_named("claims"), "conflict", [H, C],
  [["stance", [H, C, "reject"]], ["stance", ["self", C, "accept"]]])

emit("ClaimRecorded", ["c1", "assignment copies the reference, not the object"])
emit("StanceRecorded", ["self", "c1", "accept"])
emit("StanceRecorded", ["ama", "c1", "reject"])

print(solve_in(logic_store_named("claims"), "conflict", [logic_var("Who"), logic_var("Which")]))
print(vec_len(log))

make a function called predict_correct_attempt takes exchanges returns r
  ensure exchanges <= 2
  return true
end
predict_correct_attempt(2)
print(list_len(solve("contract_holds", ["predict_correct_attempt", logic_var("X")])) > 0)
```

Output:

```
[[ama, c1]]
3
true
```

The rule finds that Ama rejects Claim `c1`, which the DLA accepts: in the DLA this would be the condition for reflection-service to emit `ContradictionDetected`. The local log holds three events. The contract held and left a queryable fact. In the current toolchain, logic variables in rule bodies and queries are written with `logic_var(...)`, as here.

### 10.8.2 "Cognitive substrate" in a precise sense

PatLang is sometimes described in DLA discussions as a potential cognitive substrate. The phrase should be read precisely: PatLang offers, as language features, the constructs the DLA's theory treats as fundamental (goals, logic, events, contracts, queues, signals, exact numbers), so that the architecture's concepts are expressed directly rather than simulated in framework code. It does not mean the language confers any cognitive property on programs written in it.

## 10.9 What PatLang does not yet provide

The architecture must be built on PatLang as it is, and it states plainly what PatLang does not yet provide. Each limit is a capability gap recorded in Volume 6 and summarised in ADD chapter 14 (`02-architecture/14-risks-gaps-open-questions.md`); none is described anywhere in this suite as if it existed.

**No sandbox.** A PatLang program can run processes, read and write any file the user can, and open TCP connections. The DLA cannot rely on the language to contain a misbehaving component. Consequences: all DLA services are trusted code; nothing the DLA receives (documents, federated messages, language-model output) is ever executed as code; and operating-system isolation is needed for any deployment beyond a single trusted user's machine (ADD chapter 12, `02-architecture/12-deployment.md`).

**Network reach is declared.** PatLang's listeners bind `127.0.0.1` unless a program declares `tcp_allow_incoming()`, and outbound connections to other machines need the declaration `tcp_allow_remote()`. Both declarations sit in the source, where they can be reviewed and checked mechanically, and `tcp_disallow_incoming()` withdraws the first while the program runs. Consequence: the single-node DLA runs on loopback, which suits local-first operation (AP9, ADR-016), and only two named services may declare incoming connections (ADR-019). The language makes the decision to be reachable explicit instead of leaving it to the host's firewall.

**Slow TLS handshakes.** PatLang has a TLS 1.3 client (used, for example, by its package installer) and a TLS 1.3 server, but a handshake costs the server about 3 seconds and there is no resumption. Consequence: the DLA does not terminate TLS itself. Browsers reach it through an external TLS terminator, the transport bridge. Message-level signing with Ed25519, which PatLang does provide, protects the integrity and origin of federated messages and attestations. Their confidentiality comes from TLS at the bridge, or from sealing each message body with PatLang's `aead` package.

**Durable writes.** `file_sync(path)` puts a file or a directory's entries on the disk. The sequencer syncs each commit batch before acknowledging it (ADR-020), so an acknowledged event survives a power cut as well as a crash, which an event-sourced design needs: the log is the system of record, and an event lost after acknowledgement is a fact the rest of the system has already acted on.

**Randomness for secrets only.** PatLang's `random_bytes(n)` draws from the operating system's random source and is fit for secrets . The DLA uses it only for secret material such as keys and nonces. Identifiers are deterministic by design (ADR-015), and anything that would conventionally be randomised (sampling, tie-breaking, exploration in method choice) is either derived from sequence numbers or, if drawn at random, recorded in the event that uses it so that replay reuses it rather than drawing again.

**No embeddings call in the Ollama client.** The Ollama client (`self_hosting/lib/ollama.patlang`) provides `ollama_chat_once(ctx, model, system_prompt, user_content)` and `list_models`, but no call to an embeddings endpoint. Consequences: the DLA cannot compute text embeddings from PatLang today, which reinforces the decision not to make vector similarity central (ANTI-02) and to defer experiential embeddings for trust (ADR-012). Any embedding-based feature waits on this gap.

Two further properties of the current toolchain matter to the design, though they are behaviours rather than missing features. A failed contract stops the program, so contracts cannot be used directly for checks whose failure is expected and informative (Chapter 8, section 8.3). And `queue_consume_multi` takes the oldest pending message from the first topic in its list that has one, without merging topics into a global time order; the sequencer must therefore manage the order in which it visits outboxes so that a busy service cannot starve the others (ADD chapter 6).

## 10.10 Summary

| Decision | Reason | Reference |
|---|---|---|
| The event log is the system of record | Learning, revision, trust and identity are change; history is the substance | ADR-004; ADD chapter 6 |
| Observations, proposals and state changes are distinct | Perceiving, considering and committing are different; language-model output can only propose | ADR-009; ANTI-10 |
| One sequencer, per-service outboxes | Total order; the queue's one-writer-per-topic rule | ADR-005 |
| Replay is deterministic | Deterministic identifiers and exact rationals | ADR-015; ADR-018 |
| Audit and explanation are queries over the log | No drift between record and reality; explanations can be contested | AP9; ADD chapter 11 |
| PatLang | Goals, logic, events, contracts, queues, signals, exact numbers and self-hosting map onto the architecture directly | ADR-011; Volume 6 |
| PatLang's gaps are stated | No sandbox, slow TLS handshakes and authenticated encryption, no embeddings call | Volume 6; ADD chapter 14 |
