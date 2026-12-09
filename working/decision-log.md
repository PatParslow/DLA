# Decision log

Decisions taken while resolving the csgitlab issues, with the reasoning, so they can be audited later. Design decisions are also recorded as ADRs in `docs/09-adr`; this log points to them and records the smaller judgement calls made along the way.

## #1 Confidence algorithm omits the integrity discount on testimony (2026-12-08)

Decided with the owner (questions answered in session):
- Integrity is domain-scoped. `general` holds subject-independent conduct and acts as a fallback prior. Recorded in ADR-021.
- Social connections influence integrity only explicitly: recommendation, attestation, vouching. No inference from association.
- Documents are integrity-discounted through their authors and publishers. After the effect on SCN-07 was shown, the owner chose discounting on doubt only for documents. The owner then clarified that this rests on the assumption that peer review confers trust. So doubt-only applies to `peer-reviewed` and `edited` publications only, and unreviewed documents are weighed as their author's testimony. The assumption is recorded as OQ-13.

Judgement calls made without a question:
- **Effective integrity formula.** Evidence-space weighting: D's own evidence and `general` count in full; other domains count 1/2 if within two concept-graph steps of D, otherwise 1/4. Fusing a discounted prior was chosen over a pure fallback, because a pure fallback lets one domain-specific observation replace a long general record entirely.
- **Presumption of good faith** `(1/2, 0, 1/2)` for weighing testimony with no integrity record; `(0, 0, 1)` for gating. Without it, every able source of unknown character would contribute nothing to confidence.
- **The DLA's own observations and instruments** (checkers, quiz engines, JDK builds, the isolated runner, Rowan's simulation run in it) take ability only. Integrity concerns conduct, and these have none. This also keeps SCN-02 resolving, since the simulation's discriminating weight is needed for the 3/2 threshold.
- **Scenario inputs:**
  - SCN-06's tutorial site T is marked `edited`, which keeps Part A an ability failure.
  - SCN-02 integrity records: Rowan and Pat (0.90, 0.02, 0.08); the regulars (1/2, 0, 1/2), matching the existing gating value; the calculus manuscript uses its author's integrity.
  - SCN-01: Ama's self-reports are discounted by their assigned integrity (1/2, 0, 1/2).
- **Vouching weight 1/2.** Weaker than direct fabrication (weight 2), because the voucher was deceived or careless rather than the author.
- **Accepted ADRs are not edited** (ADR-007 kept its old rounded figure); ADR-021 supersedes where they differ.

## #2 Dependence rule "share a cited Resource" (2026-12-08)

- **Decision.** Dependence means resting on the same finding. Items share an independence group when they:
  - share a source or Resource;
  - have one item's `grounds` include the other's source;
  - have overlapping `grounds`;
  - are linked by `influence` or `derived_from`;
  - repeat within one Activity;
  - or echo the DLA itself.

  Shared bibliography alone is not dependence (Ontology §1.5.5).
- **New Evidence fields.** `grounds` (what the item cites as its basis for this Claim) and `primary` (it reports its own data). Both are recorded at extraction. Added to the Ontology (§3.4) and to `EvidenceProposed` in Volume 5, as optional fields.
- **Unknown grounds.** Secondary items whose grounds are unknown are grouped together per Claim. This keeps the conservative default for secondary material of unknown basis without applying it to primary reports. Rejected alternative: treating unknown grounds as independent, which would let a stack of unsourced blog posts add up.
- **Rejected alternative: an overlap threshold** on bibliographies. It is arbitrary, and it still conflates reading the same papers with resting on the same finding.
- **No values changed**: the existing groupings (R2 with R1; SCN-07's five studies independent; SCN-02's benchmark runs sharing a source) all follow from the new rules. DLA-EPI-012's scenario value was stale from #1 and is corrected to (0.143, 0, 0.857). Two scenarios added.

## #3 Goal horizon counted twice in gap salience (2026-12-08)

- **Decision.** The horizon belongs to the goal's effective priority (`goal-policy@1`), which feeds gap `importance`. Gap `urgency` now means only the time pressure of the knowledge itself: 1 for operational and foundational Claims, and for ephemeral Claims the fraction of validity left when the planned investigation would end (0 if it would expire first). Ontology §5.3.2; DLA-DIS-004 restated, with two scenarios added.
- **Why there.** The horizon is goal-level policy and also drives agenda priority. Keeping it in one place means a learner saying "the exam moved" changes one number, and that number propagates.
- **Rejected alternative.** Keeping urgency and using the stated, rather than effective, priority as importance. That would drop the other effective-priority inputs (dependency centrality, stalled progress) from gap salience.
- **Values changed:**
  - SCN-07 salience 0.319 → 0.425;
  - SCN-02 0.383 → 0.510;
  - SCN-01's prerequisite Gap previous salience 9/32 → 3/8 (the new value, 9/20, is unchanged).

  All of them still pass the consideration threshold, so no story changes. Agenda item urgency, from an item's own deadline (ADD §8.1.3), is a different factor and is unchanged.

## #4 Evidence source for self-prediction checks (2026-12-08)

- **Decision.** A self-prediction is checked only against an admissible outcome: an instrument's output, a person's own recorded act or statement, or a measurement in the log. The DLA's own judgement in the tested capability is never admissible.
- **At making time.** A prediction whose check condition names no admissible observable is reformulated against one, or not made.
- **Recording.** `SelfPredictionChecked` gains a required `outcome_source` (`instrument` | `person` | `measurement`). The check's Evidence takes the outcome's source as its source and is weighed by trust in that source, not by self-trust. This removes the circularity.
- **Where it is written.** Ontology §6.2.2, ADD §8.4.4 (the planning prediction is now checked against an external assessment, not the DLA-computed goal state) and §8.4.3. New DLA-REF-018 with two scenarios. The Vol 5 example names Ben's recorded answer as the outcome. SCN-05's readiness predictions are stated to be checked against the learners' marks.
- **Rejected alternative.** Allowing self-judged checks at a reduced weight. Any weight greater than zero still lets the DLA confirm itself, and the reduced weight would be arbitrary.
- **Unchanged.** An unresolvable prediction, one whose admissible observable never arrived, still counts against the predictor (DLA-REF-008).

## #5 Operational Claim decay of 0.99/day (2026-12-08)

- **Finding.** At 0.99 a day, an operational Claim without new evidence drifts by more than 0.05 in projected probability within weeks. So it can never meet the stability criterion (Ontology §7: steady across reviews), and so can never be consolidated. The decay rate and the consolidation route contradicted each other.
- **Decision.** Operational Claims carry a `decay_class`, set by policy per predicate or domain:
  - `standard`, 0.998 a day (half-life about a year, the same as ability trust), the default;
  - `volatile`, 0.99 a day, for timetables, assignments, project status, tool versions, community state and the DLA's own capability Claims.

  Ontology §1.5.2, §3.2 and §7; `ClaimClassified.decay_class`; new DLA-EPI-028.
- **Rejected alternatives.** A single slower rate, which would keep community state and schedules confident long after they had changed. Per-domain volatility estimated from data, which is attractive but needs a track record the DLA does not have at the start; it is a candidate later refinement.
- **Scenario consequences:**
  - SCN-03, SCN-05 and Volume 7's community chapters already used 0.99 for volatile material (community state, self-capabilities). Only the wording changed.
  - SCN-02 was recomputed at 0.998. Its outcomes hold, and its passage on "erosion on a ten-week half-life" is replaced.
  - SCN-07 was recomputed: accept now comes at study 4 again. Its later subplot is rewritten. Hysteresis was previously exercised by fast decay, which is now gone. It is now exercised by an unreviewed preprint of a failed replication during exams: the band keeps `accept` where the policy without hysteresis would revert. A peer-reviewed independent replication in June then reverts the Belief and reopens the Gap. This also exercises the unreviewed-document rule from #1. The new events use seqs 41291, 47711–47715 and 50310–50330, all checked unused. The old row at 41403 was dropped.

## #6 Rowan's principal status (2026-12-08)

- **Decision.** Rowan is a principal of `dla.pat-01` throughout, as SCN-02 requires: a consenting principal for research support. Volume 7 §3.9.3 now explains the hub's lack of data on Rowan as SCN-04 does, by the absence of a participation grant. Rowan's consent covers research support, not sharing with the reading group's hub, even though Rowan operates the hub.
- **Why.** SCN-02 depends on Rowan being a principal (personal data, escalation consent), and SCN-04 already used the grant-based explanation. The §3.9.3 example teaches a more useful point this way: being a principal makes data the DLA's to protect, not its to share. The general rule about non-principals is kept as a separate sentence.

## #7 "interfaces crew" split-off had the same members as its parent (2026-12-08)

- **Finding.** The member sets differed (the study group had four consenting principals, the crew three of them plus two others). The real inconsistency was that modularity assigns each person to one cluster per window, so the crew and the study group could not both persist through weeks 2–4 with the same people, as SCN-03 said they did.
- **Decision.** Detection runs per observation context: each observed channel or activity series with its own community agreement (`channel_consent`). Communities from different contexts are separate Communities, never a split or merge of each other. People hold Participations in several contexts at once. Volume 7 §5.2, new DLA-COM-017. OQ-04 is narrowed to overlap *within* one context.
- **Scenario changes.**
  - The crew is detected in the interfaces lab's channel (new consent seq 12234), without a predecessor. The Vol 5 `CommunityProposed` and `CommunityDetected` examples were updated (predecessor and the 19904 subject removed). The `predecessor` field now reads "for a split within the same observation context".
  - SCN-03's later crew "merge" became a `quiet` dissolution when the lab ends. As a result SCN-03 no longer exercises DLA-COM-005 (merges and splits), which keeps its own planted-split scenario and Vol 7 §5.7's worked split.
- **Rejected alternatives.** An overlapping-community algorithm, which is harder to make deterministic for replay (OQ-04). Weighting windows by day, which the earlier text implied, and which weekly windows cannot express.

## #8 "sealed interfaces" appeared before the group had a repertoire (2026-12-08)

- **Decision.** Keep the example at seq 20741 (week 4), but remove its `originating_community` link to the study group. Its labellers include the lecturer and span the module forum, so it is a course topic entering the DLA's concept graph, not the study group's repertoire. `originating_community` is now defined as the community the label emerged and converged within. Volume 7 chapter 6 states that a forum-wide topic counts towards a community's repertoire only if the community's own use converges beyond the base rate.
- **Why not move the example to week 7.** The seq number would have to change, together with its references, and the example is more useful as it stands: it shows the difference between vocabulary entering the concept graph and a community's repertoire. "Print the boundary" (SCN-03, week 7) remains the repertoire case.

## #9 Eleven ADRs list only three options (2026-12-08)

- **Decision.** Three options (the chosen one plus two serious alternatives) meet the standard. That is the template's reading, and adding token options would break the "options must be real" rule. The ADR README now states the minimum: at least two serious alternatives besides the chosen option, more where they exist, and no token options.
- **Review.** The options of the eleven ADRs (006, 007, 008, 010, 011, 015, 016, 017, 018, 019, 020; ADR-021 has four) were checked. Each spans its decision's range with real alternatives. One serious alternative was found missing: ADR-008 does not consider a hybrid in which declared groups seed or label inferred communities. Accepted ADRs are not edited, so this is recorded as OQ-14 in ADD chapter 14, to be settled by a superseding ADR if pursued.
- **Rule added for later finds.** A serious alternative recognised after acceptance goes into an open question or a superseding ADR, never an edit.

## #10 Exit-gate labels not in the roadmap (2026-12-08)

- **Decision.** ADD chapter 13 now carries the `P<n>-AC<m>` labels on its acceptance-criterion bullets, in the order traceability §T.2 already used. All 37 were checked one by one against T.2's short forms. T.2 is now described as repeating the ADD's labels. `tools/traceability.py --check` fails if the two lists differ; this was tested by mislabelling one criterion.
- **Why the ADD holds the labels.** The roadmap defines the criteria, so it should own their identifiers, and the requirements cite them.

## #12 Adopt PatLang's authenticated-encryption package (2026-12-08): left open (upstream)

- **Decided now: OQ-12, the transition, as ADR-022.** A cut-over by sequence number, recorded as a policy-parameter Claim. Personal fields after the cut-over are sealed under per-person keys drawn with `random_bytes` and held in a key store outside the log, and erasing that data means destroying the key. Pre-cut-over data keeps segment rewriting, and any old segment rewritten anyway (for erasure or compaction) is re-encrypted at the same time, so the chain-repair cost is paid once.
- **Rejected alternatives.** A bulk re-encryption of the whole log (concentrated risk); cut-over only (leaves plaintext for the full retention period); a separate personal store (splits the system of record).
- **Interfaces prepared.** Vol 5 `Sealed` type (§2.15), `ErasureCompleted.mechanism`, DLA-PRV-018 restated with a scenario, ADD §11.4.4 and GAP-08 updated, OQ-12 marked settled.
- **Still open.** Adoption waits for the package. The issue stays open until it ships; sealed federation and encrypted backups follow from the same package.

## #13 Track remaining PatLang gaps upstream (2026-12-08)

- **Decision.** The gap register's summary table (Volume 6 §9.1) gains an "Upstream issue" column. It links PatLang#291 (authenticated encryption as its own package, GAP-08) and PatLang#290 (`file_sync`, GAP-25, closed on the DLA side). Every other gap has no upstream issue ("—").
- **Not done.** No new issues were filed on PatLang's public GitHub repository. Filing is the owner's call, since the issues would be posted publicly under the owner's account. The DLA issue comment lists the candidate upstream issues in priority order, so the owner can file them; the register column is then updated.

## #15 Accepted ADRs describe PatLang as it was (2026-12-08)

- **Decision.** Accepted ADR text stays unchanged. When facts in its Context change, or a later ADR replaces part of it, a dated **Notes since acceptance** section is appended, stating what changed and where. This rule is now in the ADR README's controlled-change paragraph.
- **Notes added:**
  - ADR-011: Linux builds, README on `random_bytes`, incoming listeners, `file_sync`, the encryption package;
  - ADR-015: README on `random_bytes`;
  - ADR-016: listeners, and compliance check 1 replaced by ADR-019;
  - ADR-014: gating integrity term replaced by ADR-021;
  - ADR-003: integrity refined by ADR-021;
  - ADR-007: rounded investigation figure;
  - ADR-008: per-context detection and OQ-14.
- **Rejected alternatives.** Editing the Context in place, which loses the record of what was believed when the decision was taken. Superseding ADRs, which is disproportionate for factual drift that leaves the decision standing.

## #16 Benchmark the sequencer on the compiled build (2026-12-08)

- **Done.** `seq_bench.patlang` was compiled with `v2.exe` and run twice with syncs and twice without, at 500, 1,000, 2,000 and 4,000 events, on the reference SSD. Results are in Volume 6 §3.9 and ADD §6.4.1:
  - sequencing is linear, about 7.7–8.4 ms per event with syncs (about 125 events/s) and 3.3–5.0 ms without;
  - verification is about 1 ms per record, ten times faster than interpreted;
  - syncs are close to half the compiled per-event cost, which bears out ADR-020's batching rationale.
- **Finding.** Even with batching, the ceiling is about 200–300 events/s, below DLA-PER-016's target of 1,000. This is recorded in the requirement's rationale and as a present warning sign of risk R9, and is tracked as a new issue. The target was left unchanged: it is a SHOULD, and the cost is concentrated in serialisation and hashing that can be optimised.
- **Not covered.** Storage classes other than the reference SSD; ADR-020's check 5 makes that a per-deployment task.

## #17 Sequencer throughput below DLA-PER-016 (2026-12-08): step 1 done, left open

- **Profiled** the compiled per-event stages (Volume 6 §3.9; `examples/vol06/seq_profile.patlang`).
- **Implemented commit batching** (`seq_batch` in `examples/vol06/seq.patlang`, documented in Volume 6 §3.5.4). `seq_step` is unchanged, so the published demo output is unchanged.
  - **Equivalence.** A batched run produces byte-identical segments, `head`, key index and fan-out to the one-at-a-time run. The test covers batches crossing segment boundaries, a redelivery and a malformed message, and is checked by `seq_batch_equivalence.patlang`.
  - **Result.** About 280 events/s compiled with batches of 100, against 125 one at a time. This equals the unsynced rate, so syncs and writes are fully amortised.
  - **Estimate corrected.** The profile-based estimate of 500–600 was wrong. Validation itself costs about 1.6 ms per event, and the profile had not measured it separately.
- **Benchmark default.** `seq_bench` stays one-at-a-time by default (batch size argument, default 1), so the published interpreter figures remain reproducible.
- **Open.** Reaching 1,000 events/s needs cheaper validation, queue consume/ack, hashing, and a single serialisation pass. This is implementation work; DLA-PER-016 is kept as a SHOULD target and its rationale records the measured position.
- **Correction (same day).** A micro-profile showed `validate` costs about 0.6 ms in total, not the 1.6 ms the previous entry and commit attributed to it. Queue consume and ack is about 0.6 ms regardless of the number of topics polled. The identified stages sum to about 1.9 ms of the 3.5 ms batched cost; about 1.6 ms is unattributed, probably record assembly. Volume 6 §3.9, DLA-PER-016 and R9 are corrected.
- **Closed (same day).** Record assembly was profiled (`cj_with` 0.07 ms, serialisation to bytes about 0.33 ms, byte conversion 0.07 ms, SHA-256 about 0.5 ms, segment naming 0.03 ms). The large costs are SHA-256 (about 1 MB/s in PatLang code), queue consume and ack, and the double serialisation; the first two are library-level. Reaching 1,000 events/s needs faster primitives in PatLang, and sequencer code alone can save only about 10% by serialising once.
- **Decision.** Keep DLA-PER-016 as a SHOULD target and record the limitation as **GAP-26** (with ADD §14.2, the Vol 6 README and PER-016 sources). The upstream proposals are native SHA-256 over `bytes` and a cheaper queue consume and ack. The single-serialisation splice remains a DLA-side improvement. The issue's own exit condition, identifying the limiting primitive, is met. The profiling programs are kept as benchmark examples.

## #12 Adopt PatLang's authenticated-encryption package (2026-12-08, later): adopted in the specification, closed

- **Trigger.** PatLang#291 landed as `packages/aead` 0.1.0 (commits 0c35ca17 and e2c59682 on PatLang `main`, pushed to GitHub). It holds ChaCha20-Poly1305 and AES-128-GCM. HKDF stays in `tls` (`tls_hkdf_extract`/`expand`), and X25519 is in `curve25519`.
- **TLS server: not found.** The owner said PatLang "at least in theory" now has TLS. I found no TLS server anywhere:
  - not on PatLang `main` (in step with GitHub);
  - not on any local branch or worktree;
  - not in `packages/tls`, which is still a client; its `tls_server_hello` parses the server's message.

  GAP-02 and everything that depends on it (ADR-019, the bridge, ADD C3) are unchanged. To revisit when a server lands.
- **Probe.** Seal and open of a 16-byte field round-trips. Opening returns `false` for a changed ciphertext byte, changed associated data, or a wrong key.
- **Benchmark** (`examples/vol06/seal_bench.patlang`, kind `benchmark`): four field sizes (64 to 512 bytes), compiled with 100 fields per size and two runs, plus the interpreter at 5 fields per size.
  - Sealing a field takes 9 to 47 ms compiled. Opening costs about the same.
  - That is 40 to 80 times SHA-256 on the same bytes.
  - Cost is linear: about 5 ms per call plus 60 to 80 µs per byte.
  - The interpreter is barely slower.
  - ADR-022's statement that sealing is "small beside canonical serialisation and hashing" was wrong.
- **Decisions.**
  - **GAP-08 closed.** Adoption is written into the specification:
    - GAP-08's status and how the DLA uses the package;
    - ADD §11.4.4 and §14.2;
    - the Vol 6 overview and package table, and the Vol 6 README;
    - Vol 7 §4.8.4 and the Vol 7 README;
    - rationale ch10.
  - **New GAP-27** (authenticated encryption slow beside hashing), with the impact quantified:
    - producers are fine;
    - replay of two weeks with one 150-byte field per event costs about 16 minutes per service that reads personal fields, against DLA-PER-005's 30;
    - a cold start's day costs about 70 seconds;
    - a federation body at the 256 KiB limit takes 15 to 20 seconds.
  - **DLA-PRV-018 restated.** The precondition "when PatLang publishes the package" became "once a protected key store exists and replay with the deployment's share of personal events meets DLA-PER-005/006". The second condition is new and comes from the measurement.
  - **ADR-022 and ADR-011** get dated notes since acceptance. The decision is unaffected, because sealing needs only the AEAD.
- **Not adopted (owner's call).**
  - Sealing one object per subject per event instead of per field would save about 5 ms per extra field. It changes the Vol 5 `Sealed` format, so it is recorded as an option in GAP-27.
  - A runtime-level ChaCha20-Poly1305 would be a PatLang upstream issue. It is not filed, because it would be posted publicly under the owner's account.
- **Closed** because the issue's exit condition (update GAP-08 and ADD §14.2 once the package is published) is met. Implementation is a P5 task. It needs a protected key store (GAP-07), which is still open.

## #11 Confirm ADR-019 (2026-12-09): confirmed by the owner, closed

- **Owner's decision.** Option C, because it:
  - keeps personal data off unencrypted connections in every configuration;
  - confines `tcp_allow_incoming()` to two services;
  - gives an in-process incident switch.
- **New fact the same day.** PatLang#293 added a TLS 1.3 server, `tls` 0.2.6 (`server13.patlang`, ECDSA P-256 and RSA-PSS signing, keys from PEM).
- **Verification.** A compiled PatLang server took 2, 4, 8 and 16 consecutive connections from Python's `ssl` on loopback (`examples/vol06/tls_serve_bench.patlang`, `tls_client.py`).
  - Every handshake completed and every exchange was read.
  - Each handshake cost the server 2.8 to 3.2 s, flat across the four counts.
  - First attempt: a contract violation. The cause was mine: `chain_ec.pem` holds only the intermediate, and my program ignored the `["err", ...]` that `tls_server_credentials` returned. The spec passes the leaf followed by the chain, and so does the benchmark now, with the result checked.
- **Decisions.**
  - **GAP-02 closed:** the capability exists.
  - **New GAP-28** (handshakes about 3 s, no resumption): severity low, designed around.
  - **TLS stays at the bridge.** The owner confirmed option C; the cost per connection and the cheap-flood exposure argue against terminating TLS in PatLang now; there is no HTTP server side (GAP-04).
  - **New OQ-15:** when to move TLS termination into the two services, with conditions (resumption, sub-second handshakes, an HTTP server library, review); it would take a new ADR.
  - ADR-019 and ADR-011 got dated notes since acceptance.
  - "No TLS server" statements were reworded across the suite: SRS intro and C3, DLA-DEP-002 and DLA-FED-003 rationales, P7 text, ADD C3, §11.3, §14.2 and OQ-11, Vol 6 overview, gaps, README and ch8, Vol 7 §4.8 and README, and rationale ch9, ch10 and README.
- **Not done.** Upstream proposals for GAP-28 (resumption, faster P-256 signing) are not filed, because they would be posted publicly under the owner's account.
