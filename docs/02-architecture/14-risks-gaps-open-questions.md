# Chapter 14: Risks, Gaps and Open Questions

This chapter records what could go wrong with the architecture, what the implementation substrate cannot yet do, and which questions remain open. Each risk has a likelihood, an impact, early warning signs, mitigations already in the design, and the response if it occurs. Capability gaps are summarised here and specified in Volume 6, which keeps the authoritative gap register with identifiers. Open questions are numbered OQ-01 onwards and are expected to be closed by ADRs (Volume 9).

## 14.1 Risks

Likelihood and impact are rated low, medium or high, over the life of the system as specified.

### R1. Prompt-centric drift

**Description.** The system gradually turns into a language-model wrapper. Knowledge moves into prompts and context windows, decisions are made by asking a model, and the symbolic core is bypassed because "the model can just do it". This is the failure the source conversation kept returning to, and the one most likely when the system is built with coding agents that reach for a language-model call by default.

**Likelihood.** High without countermeasures. **Impact.** High: the DLA loses persistence, attribution, explainability and trust-gated learning, which are its reasons for existing.

**Warning signs.** New code calling language models outside the broker. Prompt templates growing to carry domain knowledge. Decisions in services whose explanation records cite a model call rather than Claims and rules. The P4 acceptance test (everything works with Ollama stopped) starting to fail or being skipped.

**Mitigations in the design.** AP8 and ADR-009. The broker as the only caller. Static checks for model endpoints. Every model output enters as a proposal. The roadmap delivers the symbolic core (P1–P3) before language models (P4). Response planning is symbolic, and phrasing is checked against the plan. ANTI-01, ANTI-03 and ANTI-10 name the failure patterns.

**Response.** Treat any failure of the language-models-off test as release-blocking. Remove direct calls. Move knowledge from prompts into Claims.

### R2. Unbounded growth of models and logs

**Description.** Claims, evidence, trust relations and events accumulate faster than retention and compaction remove them. Projections exceed memory, replay takes hours, and snapshots become unwieldy.

**Likelihood.** Medium. **Impact.** High: start-up, rollback and verification replay become impractical, and those are the safety mechanisms.

**Warning signs.** Projection memory growing faster than the reference estimate (chapter 12, section 12.6). Replay time per thousand events rising (non-linear scaling). Ephemeral Claims not expiring at the rate they are created.

**Mitigations.** Knowledge classifications with expiry. Retention policy. Compaction with chain repair records. Snapshots. Benchmarks at four or more sizes for every scan and replay path (chapter 13, section 13.10). Quantised evidence weights, which keep rational numbers from growing.

**Response.** Profile projections. Move stable, unused Claims to cold storage (loaded on demand). Tighten retention. Shard projections by domain if needed.

### R3. Miscalibrated confidence and trust

**Description.** The parameters (evidence weights, asymmetry, decay, path-length discount, thresholds) produce opinions that do not track reality. The DLA is overconfident about weak learners' understanding, too sceptical of good sources, or slow to notice that a trusted source has gone wrong.

**Likelihood.** Medium to high, at least initially. **Impact.** Medium: poor tutoring decisions and poor learning from sources, though always explainable and correctable.

**Warning signs.** Self-prediction accuracy diverging from stated confidence. Learners contesting a large share of competence Claims. Reviewers frequently overriding gated decisions.

**Mitigations.** All parameters are policy, recorded and versioned. Explanation records show the parameters behind every value. Self-predictions measure calibration directly. A termly policy review is scheduled (chapter 8, section 8.4.3).

**Response.** Calibrate parameters against recorded outcomes (the log makes counterfactual recomputation possible: replay with alternative parameters in a workspace and compare against what happened). Record changes as revised policy Claims, with an ADR for structural changes.

### R4. Privacy failure

**Description.** Personal data is disclosed to the wrong party, retained beyond its basis, inferred without consent, or not fully erased.

**Likelihood.** Medium. **Impact.** High: harm to learners, loss of trust, and legal consequences for the controller.

**Warning signs.** Disclosure decisions with no matching rule (default-deny catching gaps). Erasure verification finding residual data. Model call logs holding personal text beyond their retention.

**Mitigations.** Chapter 11 in full: consent, disclosure classes, default-deny policy decisions on every read path, minimisation and pseudonymisation, erasure by segment rewrite with an erasure register for backups, separation of the owner and reviewer roles in institutional deployments, and a DPIA before deployment.

**Response.** Freeze the affected processing. Notify the controller. Erase or correct. Add a scenario test reproducing the failure.

### R5. Premature federation

**Description.** Federation is built before the single-node DLA is stable, and inherits and multiplies its defects. Effort goes into distributed protocols instead of the core.

**Likelihood.** Medium. **Impact.** High: complexity grows faster than understanding.

**Mitigations.** ADR-016 (single node first). Federation is P7, behind every other phase's exit gate. Volume 7 is a specification to build against later, not a parallel workstream.

**Response.** Hold federation work until P6's gate passes.

### R6. Coordinated manipulation succeeds

**Description.** Despite trust gating, a campaign shifts what the DLA believes or how it treats someone. Possible routes: a slow campaign that stays under detection thresholds, accounts that build trust patiently before using it, or exploitation of propagation through a compromised recommender.

**Likelihood.** Low to medium, depending on exposure. **Impact.** Medium to high.

**Warning signs.** Gradual drift in a domain's Claims attributable to a cluster of sources. Recommender relations concentrated in a few people. Trust rising quickly for accounts with no relationships to known people.

**Mitigations.** Gating, bootstrapping before exposure, coordination detection, freeze and rollback with exclusion, asymmetric trust updates, path-length discount and maximum depth, best path per intermediary. Concentration monitoring (chapter 8, section 8.4.2).

**Response.** Freeze. Roll back with exclusion rules naming the campaign's sources. Add detection rules for the pattern seen, as policy.

### R7. Anthropomorphic misreading

**Description.** Learners, owners or readers of evaluations come to believe the DLA has experiences, understanding or care in the human sense, because it maintains a self model, speaks of its own capabilities and models people warmly.

**Likelihood.** Medium. **Impact.** Medium: misplaced reliance, and erosion of the weak-AI framing that the project's research claims depend on.

**Mitigations.** Claims discipline in generated text, documentation and reporting (chapter 11, section 11.6; ADR-013). Plain answers when asked about feelings or consciousness.

**Response.** Strengthen the phrasing contract and test battery. Restate the framing in any communication where misreading occurred.

### R8. Over-reliance on the DLA by learners

**Description.** Learners defer to the DLA's judgement of their understanding or readiness, or use it to avoid the work of learning.

**Likelihood.** Medium. **Impact.** Medium.

**Mitigations.** Values against substitution. The open learner model, which shows uncertainty. Self-trust qualifications in responses. Suggesting peers and tutors. Probe exercises rather than answers.

**Response.** Adjust response planning policy. Evaluate in the pilot (chapter 13, section 13.7).

### R9. PatLang substrate risk

**Description.** PatLang is a young, self-hosting language with a small user base. Defects, performance limits or missing capabilities in the toolchain block or slow the DLA. Language changes can break services.

**Likelihood.** Medium. **Impact.** Medium to high.

**Warning signs.** Workarounds accumulating in services. Benchmarks showing non-linear behaviour traceable to runtime primitives (for example, character-level string indexing over large text). Toolchain upgrades breaking builds. Throughput below target: the compiled reference sequencer reaches about 280 events per second with batching, short of DLA-PER-016's 1,000, with its cost spread across validation, queue handling, serialisation, SHA-256 and record assembly, all written in PatLang (Volume 6, chapter 3, section 3.9). This sign is present now.

**Mitigations.** The DLA's architecture depends on a small set of capabilities: files, queues, signals, JSON, exact rationals, rules and the planner, TLS client, Ed25519. These are listed in Volume 6 with their tests. Byte lists rather than strings for scanning large text. Pinned toolchain versions per release. Gaps reported upstream with reproductions.

**Response.** Fix in PatLang where the owner of both projects judges it right (the same person maintains both, which is an advantage). Otherwise implement in a service library. Specify any external helper process as a bridge, outside the trust boundary, with an ADR.

### R10. Operational burden on the reviewer

**Description.** The human reviewer role, essential to safety, becomes too demanding: too many alerts, held proposals and approvals. Reviews become cursory or stop.

**Likelihood.** Medium. **Impact.** High: the safety architecture depends on human attention.

**Warning signs.** Growing queues of held proposals. Alerts acknowledged without inspection. Approval latency rising.

**Mitigations.** Alerts carry the statistics that triggered them. Thresholds are policy and tunable. Escalation approvals are only for owner-marked classes. Freezes are scoped.

**Response.** Review alert precision. Raise thresholds where alerts are mostly benign. Add reviewers or reduce exposure.

### R11. Replay divergence

**Description.** A projection rebuilt by replay differs from the live one, because an apply function depends on something outside the log (the wall clock, map iteration order, a model call made during replay).

**Likelihood.** Medium during development. **Impact.** High: correctness, rollback and audit all assume replay determinism.

**Mitigations.** Replay mode forbids side effects. Model outputs are reused from the log. Decay uses event timestamps, not the wall clock. Deterministic ordering is required in apply functions. A nightly verification replay (chapter 7, section 7.8) catches divergence, and replay-equality checks run in the P1 test harness.

**Response.** Treat divergence as a defect. Fix the apply function. Rebuild the affected projections by service replay.

## 14.2 PatLang capability gaps

The DLA's design assumes only capabilities PatLang has today, except where a gap is named. Volume 6, chapter 9 keeps the authoritative register (GAP-01 to GAP-28), with identifiers, evidence from the PatLang repository, workarounds and proposed upstream work. In summary:

| Gap | Effect on the DLA | Interim approach |
|-----|-------------------|------------------|
| Authenticated encryption slow beside hashing (GAP-27; the `aead` package closed GAP-08) | Sealing or opening a personal field takes 10 to 50 ms, so replay time depends on the share of events with personal fields | Snapshots hold opened values; replay benchmarks against DLA-PER-005 and DLA-PER-006 before the crypto-shredding cut-over (ADR-022); a runtime-level cipher proposed upstream |
| TLS server handshakes slow (GAP-28; the server closed GAP-02, and incoming listeners are declared with `tcp_allow_incoming()`) | A service could terminate TLS itself, but each handshake costs it about 3 seconds, with no resumption | ADR-019 keeps TLS at the bridge (OQ-15). Transport bridge for remote access and, until messages are sealed, inbound federation; outbound connections via `tcp_allow_remote()` and the TLS client |
| No networked queue driver | Services sharing the fabric must share a file system | Single-host deployment of all services; off-host Ollama, runner and bridge only |
| No sandbox | Untrusted code cannot run inside services | Isolated runner under a separate operating-system account (chapter 11, section 11.5.4) |
| No embeddings call in the Ollama client | No vector retrieval | Structured indexes, the concept graph and lexical search (chapter 10, section 10.7) |
| No relational database with the features an event store would want | The log is built on files | Segments, indexes and snapshots on the file system (chapter 6) |
| Fixed-order multi-topic consume | Earlier topics can starve later ones | Sequencer rotates the topic list each consume (chapter 6) |
| Contract failures halt the program | Contracts cannot express expected-but-checked outcomes | Self-predictions and similar checks record results as data; contracts guard only invariants |
| Tutorial-level logic syntax differs from current behaviour | Rule and query code must follow the current interpreter, not older documentation | Use `logic_var` for query variables; Volume 6 gives tested patterns |
| Ollama and HTTP client libraries define clashing function names; the Ollama library omits token counts | The broker cannot use both libraries; token counts must be read from raw responses | Broker calls Ollama over HTTP through `http_client.patlang` (chapter 10) |
| `json.patlang` can hang on truncated input and does not emit canonical JSON | Unsafe for validating model output and for hashing | The DLA's own total parser and canonical serialiser (Volume 6, chapter 3) |
| Hashing, serialisation and queue primitives slow for the sequencer (GAP-26) | The compiled sequencer reaches about 280 events a second with batching, below DLA-PER-016's 1,000 | Commit batching; target kept as SHOULD; faster primitives proposed upstream |
| No differential privacy primitives | Any statistic about people released outside the DLA must be protected by differential privacy (Volume 7, chapter 3), which needs custom code | The DLA implements the geometric mechanism over exact rationals and a privacy-budget ledger itself, recording each noise draw and the budget spent (Volume 7) |

GAP-01, GAP-02, GAP-08 and GAP-25 are closed: PatLang provides listeners reachable from other machines, declared with `tcp_allow_incoming()`, a TLS 1.3 server, `file_sync` for putting files on stable storage, and authenticated encryption in its `aead` package. Volume 6, chapter 9 records how the DLA restricts the listeners, why it does not yet use the server, where it calls `file_sync` and what it seals.

## 14.3 Open questions

**OQ-01. Concept identity across DLAs.** When two DLAs each have a Concept labelled "recursion", when are they the same Concept? Version 1 of federation maps Concepts through explicit equivalence Claims, made by people or by the DLA as hypotheses. Whether a shared vocabulary service, a learned alignment, or only local equivalence Claims is the right long-term answer is open. (Volume 7.)

**OQ-02. Calibration of evidence weights for kinds of evidence.** The raw weights in the Ontology (chapter 3, Table 3.1) are reasoned starting points, not measured values. How should they be fitted to outcomes, and how often? (R3.)

**OQ-03. Hysteresis and threshold values for Beliefs.** Are the acceptance and reversion thresholds right for tutoring decisions? Should they differ by domain or by the cost of being wrong?

**OQ-04. Community detection method.** Modularity-based clustering is specified for its determinism and simplicity. Detection runs separately per observation context, so a person can belong to communities in different contexts (Volume 7, chapter 5, section 5.2). Within one context each person falls in one cluster per window. Would methods that allow overlapping communities within a context serve better, and can they be made deterministic for replay?

**OQ-05. Granularity of learner consent.** How fine-grained can consent options be before they burden learners or confuse them? The pilot should evaluate the onboarding flow.

**OQ-06. Self-prediction coverage.** Which self-predictions are most informative for the least burden? The defined set (chapter 8, section 8.4.4) is a starting point.

**OQ-07. Cold storage for stable Claims.** If projections must be split into hot and cold parts (R2), what is the boundary, and how do on-demand loads interact with replay determinism?

**OQ-08. Reviewer model for personal DLAs.** In institutional deployments the reviewer is separate from the owner. For a DLA run by one person for themselves, who reviews? Options: the owner reviews their own DLA (with the risks that brings), a peer reviewer, or a reduced-exposure profile in which open channels are disabled.

**OQ-09. Long-horizon identity.** How should a learner model persist when a learner leaves the module or the institution? Options: archive with consent, export to the learner, or erase. The default is export and erase at the end of the retention period, but a learner-owned portable model, possibly held in a learner's own DLA, is an attractive direction tied to federation.

**OQ-10. Evaluation methodology.** How should the claims of the architecture (persistence, explainability, manipulation resistance, usefulness for learning) be evaluated empirically, and what counts as success? The roadmap's acceptance criteria test function. Evaluation of value to learners needs a research design, to be written before the pilot.

**OQ-11. Upstream PatLang work.** Which gaps should be closed in PatLang itself (a networked queue driver, faster hashing, encryption and handshakes) and which by bridges? A public authenticated-encryption package, a TLS server, incoming listeners and `file_sync` now exist. The answer depends on PatLang's own direction, which is outside this suite's scope.

**OQ-12. Crypto-shredding transition.** *Settled by ADR-022: cut-over by sequence number, with opportunistic re-encryption of old segments when they are rewritten anyway.* The original question: once PatLang's separate authenticated-encryption package is published, how should the DLA migrate from segment rewriting to crypto-shredding? Should existing events be re-encrypted, or should both mechanisms coexist with a cut-over sequence number?

**OQ-13. Does peer review warrant a baseline of integrity?** A reviewed publication's evidence is discounted only by doubt about its integrity, not by the DLA's lack of knowledge of its authors (ADR-021; Ontology chapter 4, section 4.5.1). This assumes that peer review and editorial control give a document a baseline of integrity. The replication crisis in several fields, and review that misses fabrication, give reason to question the assumption, in general or for particular venues. The design records retractions, failed replications and fabrications as integrity evidence against the Resource, its authors and its publisher, so a venue that keeps failing accumulates doubt. Open questions remain: how quickly that correction comes, whether some venues or fields should start with recorded doubt, and what replication evidence the DLA can observe for itself.

**OQ-14. Declared groups as seeds for inferred communities.** ADR-008 compares declared groups, self-declared groups and inferred Communities, but not a hybrid in which declared structures, such as a module cohort, a timetabled lab group or a registered society, seed or label the inference without fixing membership. A seed could set the observation context (Volume 7, chapter 5, section 5.2), supply a prior on cohesion, or name a Community once inference finds it. Would that speed detection and improve labels without reintroducing the static-membership failure (ANTI-05)? A decision would be a new ADR superseding the relevant part of ADR-008.

**OQ-15. Terminating TLS in DLA services.** PatLang's TLS server (Volume 6, GAP-02, closed) would let the interaction-service and the federation-gateway terminate TLS themselves. That would remove the bridge from every deployment, and would let a direct federation inbox use HTTPS, which hides envelope headers from network observers as well as bodies. ADR-019 keeps TLS at the bridge, because a PatLang handshake costs about 3 seconds with no resumption, which makes floods of connections cheap to send and expensive to serve (GAP-28), and because there is no HTTP server side (GAP-04). When should this be revisited? The conditions: resumption, handshakes well under a second, an HTTP server library, and review of the server comparable to the bridge's. A change would be a new ADR superseding ADR-019's placement of TLS.
