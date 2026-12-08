# Chapter 7: Epistemic and Trust Runtime

The Ontology (chapters 1, 3 and 4) defines what confidence and trust are and the operators that compute them. This chapter defines the runtime: which service computes what, when, from which inputs, how the computations are kept incremental and consistent, how explanations are stored, and what happens when things go wrong.

## 7.1 Objectives

1. Every Claim's confidence and every Trust relation's opinion is correct with respect to the log: equal to what a full replay would compute.
2. Changes propagate promptly and only as far as they matter: a new piece of evidence updates one Claim; a large trust drop updates the Claims that depended on that source; nothing else is recomputed.
3. Every computed value has an explanation record available on demand.
4. Computation cost scales with the size of the change, not with the size of the model.
5. Learning from open input is trust-gated, and coordinated manipulation is detected.

## 7.2 Responsibilities

| Computation | Service | Trigger events | Output events |
|-------------|---------|----------------|---------------|
| Claim validation and recording | model-service | `ClaimProposed` | `ClaimRecorded` / `ProposalRejected` |
| Evidence validation | model-service | `EvidenceProposed` | `EvidenceAttached` / `ProposalRejected` |
| Confidence | model-service | `EvidenceAttached`, `EvidenceRejected`, relevant `TrustRevised`/`TrustPropagated`, review dispatch | `ConfidenceUpdated` |
| Classification and expiry | model-service | review dispatch, promotion conditions, expiry times | `ClaimClassified`, `ClaimRetired` |
| Direct trust | trust-service | `TrustObserved`, `TrustAssigned` | `TrustRevised` |
| Propagated trust | trust-service | trust queries for keys without direct relations; changes on cached paths | `TrustPropagated` |
| Trust decay and review | trust-service | review dispatch | `TrustReviewed`, `TrustRevised` |
| Trust evidence from epistemic outcomes | reflection-service, discovery-service, model-service | `ContradictionResolved`, `EvidenceRejected`, investigation outcomes, self-prediction checks | `TrustObserved` |
| Beliefs | reflection-service | `ConfidenceUpdated` crossing thresholds, contradiction events | `BeliefCreated`, `BeliefRevised` |
| Gating weights | trust-service (query) | validation of open-input proposals | (recorded in the validating event's explanation) |
| Coordination detection | reflection-service | proposal and rejection streams | alerts; freeze requests |

## 7.3 Confidence at run time

### 7.3.1 Dependency index

The model-service keeps a dependency index as part of its projection:

- **claim → evidence**: the accepted evidence items of each Claim;
- **evidence → (source, method, domain)**: what each item's discount depends on;
- **(source, domain, facet) → evidence items**: the reverse index used when ability trust changes;
- **source → evidence items**: the reverse index used when any of a source's integrity relations changes, since effective integrity in one domain draws on the source's integrity evidence in every domain (Ontology chapter 4, section 4.4.3);
- **(method, domain) → evidence items**: likewise for method trust;
- **claim → dependent claims**: for inferred Claims, their premises.

The index is rebuilt by replay like any projection.

### 7.3.2 Incremental recomputation

When evidence is attached to or rejected from a Claim, the model-service recomputes that Claim's confidence from scratch over its evidence (the algorithm in Ontology chapter 3, section 3.5.1). Claims typically have a handful to a few dozen evidence items, so recomputing from scratch is cheap and avoids the subtle errors of incremental opinion arithmetic.

When a Trust relation changes (`TrustRevised` or `TrustPropagated`), the model-service looks up the affected evidence items through the reverse index. If the trust change is small (projected probability moved by less than the recomputation threshold, default 0.02, and uncertainty by less than 0.02), it marks the affected Claims as stale for the next review instead of recomputing at once. Otherwise it recomputes them immediately. Each recomputation that changes a Claim's opinion beyond the emission threshold (any component by at least 0.005) emits `ConfidenceUpdated`; smaller changes are folded into the next emission. Thresholds trade freshness against event volume and are policy.

When an inferred Claim's premise changes confidence, the inferred Claim's `inference` evidence is recomputed (its raw weight is the minimum of its premises', Ontology chapter 3, Table 3.1), and the change cascades through the dependent-claims index. Cascades are bounded by a depth limit (default 5) and by the emission threshold, which stops negligible changes from rippling.

### 7.3.3 Consistency of trust inputs

Confidence depends on trust, which another service owns. The model-service reads trust in one of two ways:

- **From events**: it subscribes to `TrustRevised` and `TrustPropagated` and keeps a local read-model of the opinions it needs (keyed by source, domain, facet), including every integrity relation of each source it has evidence from. It computes effective integrity (Ontology chapter 4, section 4.4.3) from that read-model with the same library function the trust-service uses. This is the normal path and keeps confidence computation free of synchronous calls.
- **By query**, when it needs trust for a key it has never seen (a new source in a new domain), it queries the trust-service (`trust(...)`), which may compute a propagated value and emit `TrustPropagated`. The model-service records the query's result and its sequence number in the explanation record.

Because the model-service applies events in sequence order, a confidence computed at sequence `n` uses the trust values as of `n`. Replay therefore reproduces it exactly.

### 7.3.4 Explanation records at run time

Each explanation record travels in the payload of the state-change event that records the computed value, in its `explanation` field, and the element's `provenance.explanation` refers to it (Volume 5, EVT-TYP-15). It is not a separate event. Carrying it in the log costs space, typically a few hundred bytes per value, but it makes every explanation available exactly as it was computed: an auditor reading the log needs no replay to see why a value was what it was, and an explanation cannot drift if an apply function is later changed. The computing service also keeps the latest explanation per value in its projection for fast queries, keyed by element and field with the event's sequence number; earlier ones are read from the log. Compaction (chapter 6, section 6.10.2) may shorten the explanations of superseded values after their retention period, keeping the input references and dropping the detailed path lists.

An explanation query (from the interaction-service, the audit-service or a federation peer with permission) returns the record and, on request, recursively the records of its inputs, down to observation events. The audit-service's explanation walker bounds the recursion depth and renders the tree.

### 7.3.5 Worked trace

Ama completes a probe exercise on recursion. The sequence of events, with what each service computes:

1. `InvestigationStepCompleted` (discovery-service): step "probe-learner(ama, recursion)" produced evidence.
2. `EvidenceProposed` (discovery-service): observation-kind, supports `understands(ama, recursion)`, source = the DLA (it observed), method = `probe-learner`, raw weight 1 × 1.5 (supervised individual live explanation, Ontology chapter 3, section 3.4.3).
3. `EvidenceAttached` (model-service): validated.
4. Confidence recomputation (model-service): the item is discounted by self-trust in `judging-understanding:recursion` (because the DLA is the observing source), then by trust in `probe-learner` in `recursion`; fused with Ama's five previous items; result `(0.71, 0.07, 0.22)`, previously `(0.62, 0.08, 0.30)`. `ConfidenceUpdated` with explanation.
5. `BeliefRevised` (reflection-service): the DLA's Belief in the Claim moves from suspend to accept (thresholds `b ≥ 0.7`, `u ≤ 0.25`).
6. Goal progress (goal-service): the sub-goal "recursion" has condition `b ≥ 0.7, u ≤ 0.25`; it is met; `GoalSatisfied`.

At no point did any service call another. Each acted on events it subscribes to, in sequence order.

## 7.4 Trust at run time

### 7.4.1 Direct trust updates

The trust-service processes each `TrustObserved` event:

1. Find or create the relation for the key `(trustor, trustee, domain, facet)`, derivation `direct`.
2. Apply pending decay: compute whole periods elapsed since `last_decayed_at` using the event's `occurred_at`, multiply `r` and `s` by `k^n`, quantise (Ontology chapter 1, sections 1.5.2 and 1.5.6). Using the event's own timestamp, rather than the wall clock at processing time, keeps replay deterministic.
3. Accumulate: `r += α·weight` or `s += β·weight`, quantise.
4. Recompute the opinion; build the explanation record (previous value, decay applied, outcome, parameters, cause event).
5. Emit `TrustRevised`.
6. Invalidate propagation-cache entries whose paths include this relation; if the relation is a recommender relation used in active propagated relations, schedule their recomputation.
7. If the projected probability dropped by more than the alert threshold (default 0.15), emit a trust-drop notification event for the reflection-service (`TrustRevised` carries a `significant_drop` flag).

### 7.4.2 Where trust evidence comes from

Trust evidence is generated, not entered. The rules that emit `TrustObserved`:

| Situation | Trustee | Facet | Domain | Outcome |
|-----------|---------|-------|--------|---------|
| A Claim from a source is corroborated by independent high-confidence evidence | claimant | ability | Claim's domain | positive |
| A contradiction is resolved `one_rejected` | claimant of the rejected Claim | ability | Claim's domain | negative |
| Evidence rejected for fabrication or misattribution | evidence source | integrity | Claim's domain | negative (weight 2) |
| A Claim a person endorsed as their own judgement, or a source they recommended, is shown fabricated (vouching) | the endorser | integrity | Claim's domain | negative (weight 1/2) |
| A person re-shares with attribution | re-sharer | integrity | general | positive |
| A person re-shares with attribution | original contributor | ability | role domain (e.g. `explorer`) | positive |
| A commitment is honoured / broken | committing party | integrity | general | positive / negative |
| An investigation's evidence from a Method pointed the right / wrong way | Method | ability | Gap's domain | positive / negative |
| A self-prediction is checked | the DLA itself | ability | prediction's domain | positive / negative |
| A peer DLA's shared Claims are corroborated / refuted | peer DLA | ability | Claim's domain | positive / negative |
| A peer DLA honours / breaches a disclosure agreement | peer DLA | integrity, benevolence | general | positive / negative |

Each `TrustObserved` names its cause event, so every unit of trust evidence is traceable to the epistemic or social outcome that produced it. Integrity evidence is recorded in the domain where the conduct occurred, or in `general` when it is not tied to a subject (ADR-021). No rule derives evidence about a person from the conduct of people they are connected to: vouching penalises what a person chose to stand behind, never whom they know.

### 7.4.3 Propagation on demand

Propagated trust is computed when needed, not for all pairs: computing it for every key would be quadratic in the number of entities and almost entirely wasted. A propagation is triggered when a decision needs trust for a key with no direct relation, or with a direct relation so weak (`u > 0.8`) that propagated evidence would materially help.

The trust-service runs a bounded search over the recommender graph for the domain and facet (maximum depth 3, Ontology chapter 4, section 4.6.2), keeps the best path per first-hop intermediary, combines independent paths and emits `TrustPropagated` with the full path list in the explanation. Results are cached by key. A cache entry is invalidated when any relation on any of its paths changes; it is recomputed lazily on next use.

The search cost is bounded by the out-degree of recommender relations in the domain raised to the depth limit. At the reference scale, recommender relations are sparse (the DLA holds recommender trust in tens of people per domain, not thousands), so searches complete in milliseconds. The performance assumption must be benchmarked on graphs of increasing size; if recommender out-degree grows large, the search keeps only the top-k recommenders per node by projected probability (k = 10 by default), which bounds cost at k³ paths per query.

### 7.4.4 Review

The agenda-service dispatches trust reviews (Ontology chapter 4, section 4.7). A review applies pending decay (emitting `TrustReviewed` when only decay occurred, so the decay is replayable), refreshes cached propagations whose inputs changed, and reports relations whose uncertainty has grown large on keys that matter to active decisions, so the discovery-service can consider them as self-knowledge or coverage gaps ("I no longer have current evidence about this source").

### 7.4.5 The trust query interface

`trust(trustor, trustee, domain, facet, purpose)` returns:

```
{ "opinion": "(b, d, u; a)",
  "derivation": "direct | propagated | transferred | fused | default",
  "as_of_seq": n,
  "explanation": <explanation record> }
```

The `derivation` values returned by the query are a superset of those stored on Trust relations (Ontology chapter 4, section 4.2: direct, propagated, attested, assigned): `transferred`, `fused` and `default` describe how the query combined stored relations and are never stored themselves. Resolution order: (1) fuse direct and cached propagated relations for the exact key; (2) if neither exists, propagate; (3) if propagation finds nothing, apply domain transfer from related domains (not stored); (4) otherwise return the default opinion for unknowns `(0, 0, 1; 0.5)`. The `purpose` parameter is logged, letting the audit-service see which decisions consulted which trust.

For facet `integrity` the query returns the effective integrity of Ontology chapter 4, section 4.4.3, with `derivation: effective`. It combines the source's integrity relations in every domain, weighted by their distance from the requested domain, with propagated and attested integrity in that domain. When there is no integrity evidence at all, the answer depends on `purpose`. For `weigh-evidence` it returns the presumption of good faith `(1/2, 0, 1/2)` with `derivation: default`. For `gate` it returns the unknown opinion, so a source with no record gets `g = 0`.

## 7.5 Beliefs at run time

The reflection-service owns the DLA's Beliefs. It subscribes to `ConfidenceUpdated` and contradiction events and applies the belief policy (Ontology chapter 3, section 3.3.2). To avoid flapping when a Claim's confidence hovers near a threshold, belief transitions use hysteresis: accepting requires crossing the acceptance thresholds; reverting from accept to suspend requires falling below `b < 0.65` or rising above `u > 0.3`. Each `BeliefCreated` or `BeliefRevised` cites the confidence event, the thresholds and any contradiction involved.

Beliefs, not raw confidence, govern what the interaction-service presents as the DLA's own view. Claims in suspension are presented as open ("the evidence I have leans towards X, but I'm not confident"), and the response planner draws on the Claim's explanation to say why.

## 7.6 Trust-gated learning at run time

When the model-service validates a proposal from open input (`provenance.origin = observed` via perception from a channel, or federated) that would record a Claim as operational or foundational, or promote one, it requests the gating weight `g` for the claimant in the Claim's domain from the trust-service (Ontology chapter 4, section 4.9). `g` is the belief mass of the claimant's ability in the domain discounted by their effective integrity in the same domain (ADR-021).

- If `g` meets the promotion threshold for the target classification (default 0.3 for operational), the Claim is recorded at that classification.
- Otherwise the Claim is recorded as **ephemeral**, attributed and evidenced, and expires unless independently corroborated.

The same weight scales label counts towards Concept and Role proposals, and contributions towards community vocabulary and norms. Every gated decision records `g` and its explanation.

Gating never suppresses recording. Everything said by anyone is attributed and kept for its retention period; gating decides only what the DLA learns from it. This keeps the DLA able to report "a number of new accounts in the forum have been asserting X", which is useful information, without coming to believe X.

### 7.6.1 Discounting the DLA's own influence

When the DLA suggests something (an explanation, a Resource, a label, a reading of a Claim), people may repeat it back. Counting that repetition as independent corroboration would let the DLA's suggestions inflate its own confidence and inflate trust in whoever echoed them. The model-service therefore follows each evidence item's causation chain back through the log. If the chain reaches a `ResponseDelivered` event whose plan contained the same Claim, the item is placed in the same independence group as the DLA's own evidence for that Claim and counts as an echo, not as independent support. The same item yields no `TrustObserved` corroboration evidence for the person who repeated it. This rule needs no extra fields: causation and the response plan are already recorded. It is limited by the causation the log can see. A person who read the DLA's suggestion and later restated it in another channel, with no recorded causal link, is counted as independent. The concentration monitoring in chapter 8, section 8.4.2 is the backstop for that case.

## 7.7 Coordination detection

The reflection-service maintains rolling statistics over proposals, by domain and by Claim content hash:

- count of distinct claimants per content hash per window, and the fraction with `g = 0` (no trust history);
- arrival-time clustering of proposals from low-trust sources;
- topic and sentiment shift in a domain's contributions relative to its baseline;
- new sources appearing in a cluster around one Claim or one target person.

Thresholds (for example: more than ten distinct zero-trust claimants on one content hash within an hour, or a domain's contribution volume from zero-trust sources rising above five times its weekly baseline) produce an alert to the audit-service and, by policy, a domain-scoped `FreezeRequested` event, which the audit-service applies immediately when automatic freezes are permitted. The reviewer then inspects, releases or discards held proposals, and may roll back (chapter 11). Detection rules are policy, and each alert carries the statistics that triggered it.

## 7.8 Failure modes and handling

| Failure | Detection | Handling |
|---------|-----------|----------|
| Trust-service unavailable | query timeout; no `TrustRevised` consumption | model-service uses its local read-model of trust (from events) and marks computations needing unseen keys as pending; recomputes when the service returns |
| Confidence oscillation (a Claim's confidence changing back and forth from repeated similar evidence) | review detects many `ConfidenceUpdated` for one Claim with small net change | independence groups merged; evidence of the same kind from the same activity fused by averaging |
| Evidence storm (bulk ingestion attaches thousands of items) | rate of `EvidenceAttached` | model-service batches recomputation per Claim within a window; emits one `ConfidenceUpdated` per Claim per batch |
| Propagation explosion | search exceeds node budget | top-k pruning (section 7.4.3); explanation notes pruning |
| Discredited source with wide influence | significant trust drop flag | reflection-service schedules recomputation of dependent Claims in priority order of their centrality; interaction-service warned for Claims in active conversations |
| Numeric growth | rational sizes in stored weights | quantisation (Ontology chapter 1, section 1.5.6); contract on stored-weight denominators |
| Divergence between live projection and replay | nightly verification replay in a workspace | alert; investigation of the apply function; correction by service replay |

The nightly verification replay is the backstop for all of these: it replays the previous day's events from the prior snapshot into a separate workspace and compares the resulting projections with the live ones. Any difference is a defect, reported with the first diverging event.
