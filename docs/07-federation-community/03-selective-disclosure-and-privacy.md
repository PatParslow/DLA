# Chapter 3: Selective Disclosure and Privacy

This chapter specifies what a DLA may tell a peer and how it decides. It covers disclosure classes and grants, consent, the policy rules that make each decision, what a peer actually sees of a Claim, the three granularities of disclosure, the privacy-enhancing techniques used and where each is proportionate, the treatment of learner data under UK data protection law, and the rule that trust never implies access, with worked examples.

## 3.1 Principles

Four principles govern every disclosure decision.

**Access is granted, never earned.** Trust in a peer is an opinion about its competence, honesty and goodwill. Access to personal data is a permission given by the person the data is about. A peer can earn the first; it can never earn the second. A highly trusted peer with no grant sees no personal data; a barely known peer may see public Claims (AP7). Section 3.9 works through cases.

**Default deny for anything not public.** Every outbound element is checked against the policy rules. An element with no rule permitting its disclosure to this recipient, for this purpose, at this granularity, is not disclosed. The policy-service never infers permission from silence.

**Minimum sufficient disclosure.** When a disclosure is permitted, the DLA sends the least that serves the purpose: a statistic in preference to a summary, a summary in preference to individual Claims, a reference and content hash in preference to content, a pairwise pseudonym in preference to a name. Data minimisation is a legal requirement for personal data (section 3.7) and a design habit for everything else, because whatever leaves the DLA is outside its control.

**Every decision is explainable.** Each disclosure decision, positive or negative, has an explanation record naming the rules that fired, the grant relied on, and the element's class (Ontology chapter 1, section 1.9). A learner looking at their open learner model can ask "who has seen this, and why?" and get a structured answer (ADR-017).

## 3.2 Disclosure classes in federation

Every element has a default disclosure class, set at creation from rules over its kind, subject and source, which can be raised by later events and lowered only by a `DisclosureGranted` event from someone with authority (Ontology chapter 1, section 1.8). The five classes mean the following for federation.

| Class | May go to a peer DLA when | Example |
|-------|----------------------------|---------|
| `public` | general federation policy and the agreement's scope allow | a Claim about the Java specification; the Concept `trust propagation` |
| `community` | the recipient is a hub or member DLA of a community the element is associated with, and the agreement covers that community | the reading group's working definition of "attested trust"; its norm about citing page numbers |
| `personal` | the data subject has granted that recipient, for that purpose, at that granularity, and the grant is in force | Ama's competence Claim on recursion, shared as a summary with `dla.ben-01` |
| `sensitive` | the data subject has given explicit consent naming the recipient, and a human reviewer has approved the specific disclosure | a disclosure of a disability affecting assessment arrangements; never routine |
| `internal` | never | agenda items, model-call logs, policy state, instrumentation |

### 3.2.1 Class propagation to derived elements

A derived element takes the most restrictive class of its inputs unless a rule says otherwise. A summary Claim computed from twelve learners' competence Claims is `personal` for each of them until it is turned into a statistic that meets the conditions of section 3.5.4, at which point a rule may give it class `community`. A Claim extracted by the DLA from a public document but recorded in a tutorial with Ama is `public` as a proposition, while the Activity and the Evidence linking it to Ama's tutorial remain `personal`. This split matters: it lets the proposition be shared without revealing that it came up in Ama's tutorial.

### 3.2.2 Raising a class

Classes are raised when the DLA learns something that makes an element more sensitive: a learner mentions a health condition in a conversation about deadlines, so the Activity and anything extracted from that part of it become `sensitive`; a community decides its discussions are members-only, so its vocabulary moves from `public` to `community`. Raising is done by the policy-service with an event recording the reason. If an element has already been disclosed under the lower class, the raise triggers notices to recipients asking them to apply the higher class, through the same delivery mechanism as revocations (Chapter 2, section 2.8.1). Recipients may not be able to un-see what they received; the notice is still owed, and their response is integrity evidence.

## 3.3 Consent and disclosure grants

### 3.3.1 Consent records

Before the DLA builds any personal model of a principal, it holds a consent record (`ConsentRecorded`), required by the Person kind's `consent_ref` field (Ontology chapter 2, section 2.1.1). Consent covers being modelled at all; it does not cover disclosure to anyone else. Disclosure is a separate, narrower act: a grant.

### 3.3.2 Grants

A **disclosure grant** is recorded by `DisclosureGranted`, emitted by the policy-service when someone with authority permits a disclosure. For personal data the authority is the data subject; for community material, the community's organisers under the community's norms; for institutional reporting, the institution under the lawful basis recorded in policy. A grant has these fields:

| Field | Meaning |
|-------|---------|
| `grantor` | who granted (the data subject for personal data) |
| `subject` | whose data it is |
| `recipient` | a peer DLA pin, a community, or a person |
| `scope` | which elements: a query over kind, subject, domain and classification (for example "competence Claims about me in domains under `programming`") |
| `granularity` | the finest permitted: `claim`, `summary` or `statistic` (section 3.5) |
| `purpose` | why, from a controlled list (`peer-matching`, `community-statistics`, `credential-verification`, `mentoring-support`, `research` with ethics reference) |
| `onward` | whether the recipient may pass it on (default: no) |
| `retention` | how long the recipient may keep it (default: until grant expiry) |
| `expires_at` | when the grant lapses (default: 6 months, renewable) |
| `conditions` | further conditions, for example "only while I participate in the study group" |

A grant is revoked by `DisclosureRevoked`. Revocation stops future disclosure immediately and sends a notice to the recipient asking it to delete what it holds under that grant; the notice uses the guaranteed delivery path of Chapter 2, section 2.8.1.

### 3.3.3 How a grant is made

Grants are made through the interaction-service, in plain language, at the moment they are useful, not in a block at sign-up. When `dla.ben-01` asks `dla.pat-01` whether any of Pat's learners would be a good study partner for Ben on recursion, `dla.pat-01` does not answer from its learner models. It asks each learner who might fit, through its own interaction channel: "Ben's DLA is looking for a study partner for Ben on recursion. May I tell it that you are working on recursion at about the same level, without sharing your marks or anything else? This would expire at the end of term." Ama agrees; Chen does not answer; Dara declines. The resulting grant for Ama:

```json
{
  "event_type": "DisclosureGranted",
  "grantor": "dla.pat-01/person/0000000214",
  "subject": "dla.pat-01/person/0000000214",
  "recipient": {"kind": "dla", "pin": "b81e4c0a6f93d2e7c5a1f0b4d8e36a92c7f15b0e4a6d93c2f8e1b7a05d4c9e36"},
  "scope": {"kinds": ["claim"], "predicate": "understands", "subject_is_grantor": true, "domains_under": "dla.pat-01/concept/0000000880"},
  "granularity": "summary",
  "purpose": "peer-matching",
  "onward": false,
  "retention": "until-expiry",
  "expires_at": 1803945600000,
  "conditions": ["recipient-uses-pairwise-pseudonym"]
}
```

Concept `0000000880` is `recursion`. Dara's decline is recorded too, as a `ConsentRecorded` event with outcome `declined` for that purpose, so that the DLA does not ask again for the same purpose this term.

### 3.3.4 Consent that can be refused

A request for a grant is a request a person can refuse at no cost. The DLA never makes a service it provides to a learner conditional on that learner granting disclosure to a third party, and never asks repeatedly after a refusal. These are norms (modality `norm`) in the DLA's foundational values, with the DLA's designers as claimant, so a breach would be a detectable contradiction between the DLA's behaviour and its own values.

## 3.4 Policy rules

Disclosure decisions are rules in the policy rule store (one of the PatLang rule stores, rebuilt from the log on start; suite design decision 12). The rules below use a logic notation for readability; the PatLang form, with `rule_add_to` and `solve_in` over named stores, is in Volume 6. They are not runnable as written.

```pseudocode
% Default: nothing is disclosable unless a rule below says so.

may_disclose(E, R, G, P) :-
    class(E, public),
    federated_peer(R), agreement_in_force(R, A),
    agreement_covers(A, kind(E), domain(E)),
    not ephemeral(E), not withheld(E).

may_disclose(E, R, G, P) :-
    class(E, community), associated_community(E, C),
    community_member_dla(R, C), agreement_in_force(R, A),
    agreement_covers_community(A, C),
    not ephemeral(E), not withheld(E).

may_disclose(E, R, G, P) :-
    class(E, personal), data_subject(E, S),
    grant(Gr, S, R, Scope, Gmax, P), in_force(Gr),
    in_scope(E, Scope), granularity_le(G, Gmax),
    not ephemeral(E), not withheld(E),
    peer_trust_ok(R).

may_disclose(E, R, G, P) :-
    class(E, sensitive), data_subject(E, S),
    explicit_consent(S, R, E, P), reviewer_approved(E, R, P),
    granularity_le(G, summary).

never_disclose(E, _) :- class(E, internal).
never_disclose(E, _) :- ephemeral(E).
never_disclose(E, R) :- class(E, personal), peer_trust_blocked(R).

disclose(E, R, G, P) :- may_disclose(E, R, G, P), not never_disclose(E, R).

peer_trust_ok(R) :-
    trust(self, R, general, integrity, B, D, U), B >= 6/10, U =< 3/10,
    trust(self, R, general, benevolence, B2, D2, U2), B2 >= 5/10, U2 =< 4/10.

peer_trust_blocked(R) :-
    trust(self, R, general, integrity, B, D, U), D >= 3/10.
```

Three features of the rules deserve comment.

**Trust appears only as an extra condition on personal data, never as a source of permission.** `peer_trust_ok` is a conjunct in the personal-data rule: a grant is necessary, and trust in the recipient is an additional safeguard on top of it. No rule says "disclose because the recipient is trusted". The thresholds are stated on `b`, `d` and `u` separately, as the Ontology requires for consequential decisions (chapter 1, section 1.5.7), so a barely known peer with a hopeful projected probability does not pass.

**The data subject's grant can still be overridden by safety.** If integrity trust in a peer collapses (`d ≥ 0.3`), `peer_trust_blocked` stops all personal disclosure to it even under valid grants, and the DLA tells each affected grantor why. A person's grant expresses their wishes on the assumption that the recipient behaves as stated; when the DLA has evidence that it does not, the DLA protects the person and asks them again.

**Ephemeral knowledge never leaves.** This follows the Ontology's rule that ephemeral Claims are not shared in federation (chapter 7, section 7.9.3), and it is a strong privacy property: what was said in passing in a conversation stays in the conversation.

### 3.4.1 Evaluating a disclosure

The federation-gateway asks the policy-service to evaluate each element it intends to include in an outbound message. The policy-service runs `disclose(E, R, G, P)` and returns either a permission with the rule and grant used or a refusal with the first rule that failed. The gateway builds the outbound message only from permitted elements, at the permitted granularity. The decision is recorded in an explanation record referenced from the `FederatedMessageSent` event, so the audit trail shows not just what was sent but why it was allowed.

A disclosure request that cannot be satisfied is answered with what can be given and a statement of what was withheld at the level of kinds, not instances: "two Claims withheld: personal, no grant". The answer does not reveal whether any matching personal data exists. When a direct answer ("I hold competence Claims about learners on recursion but cannot share them") would itself be a disclosure, the gateway answers in a form that is the same whether or not such data exists: "personal data is shared only under its subject's grant".

## 3.5 What a peer sees: the federated view and granularity

### 3.5.1 The federated view of a Claim

A Claim is never sent as its full internal record. The gateway builds a **federated view** from it, according to the class of each part.

| Part | In the federated view | Notes |
|------|-----------------------|-------|
| Proposition (text, structured form) | Yes | Structured arguments are sent as the sender's identifiers plus labels and, where defined, content hashes, so the receiver can align them (Chapter 1, section 1.4.2). |
| Content hash | Yes | Lets the receiver detect that it already holds a Claim with the same proposition. |
| Claimant | Yes if the claimant is a public entity (a Resource, an author of a published work, an Organisation, the sender itself, a peer DLA); otherwise a pairwise pseudonym under a grant, or `withheld` | Attribution is never discarded internally; in a federated view an unattributed claimant appears as `withheld` rather than being silently replaced, so the receiver knows attribution exists and is not being shown. |
| Domain, modality, classification | Yes | Classification tells the receiver how the sender treats the Claim; the receiver classifies it again for itself. |
| Evidence references | Each item: kind, direction, source (subject to the same claimant rule), method name, excerpt locator and excerpt content hash for document evidence, external references such as DOIs | Never the content of observations of people, never conversation turns, never Activity details. An observation of Ama's work is evidence the sender has; the receiver learns at most that "one observation-kind item from a withheld source supports this", and only if the Claim itself is public. |
| Confidence | As `sender_confidence`, explicitly informative | The receiver never adopts it (Chapter 4, section 4.4.3). |
| The sender's Belief | As `sender_position` (`accept`, `reject`, `suspend`) | Recorded by the receiver, if at all, as a Stance whose holder is the peer. |
| Explanation record | A summary on request, at the same disclosure level | Lets the receiver understand the basis without receiving personal evidence. |
| Stances of persons, Activities, learner model links | No | Personal; only under grants, and then as separate elements. |

### 3.5.2 Granularity

Personal data may be disclosed at one of three granularities, from finest to coarsest. A grant states the finest permitted, and the DLA always uses the coarsest that serves the purpose.

**Claim.** The individual element: "Ama understands recursion, confidence `(0.71, 0.09, 0.20)`, evidence: four of five recursive exercises solved, one explanation to a peer". Claim granularity is rarely needed in federation. Its main legitimate use is credential verification, where the person wants a specific institution to see a specific result.

**Summary.** A Claim the DLA derives from personal Claims for the purpose, at a coarser level, with the underlying evidence withheld: "Ama is working on recursion at an introductory-to-intermediate level". The summary is built by a rule that maps confidence to coarse bands, so that the summary reveals much less than the source Claim: the band `introductory-to-intermediate` covers projected probabilities from 0.55 to 0.85 (Ama's Claim above has projected probability `0.71 + 0.5 × 0.20 = 0.81`), and no number is sent. Summaries are recorded as Claims with the DLA as claimant and the source Claims as `derived_from`, so the open learner model can show Ama exactly what was said about them.

**Statistic.** An aggregate over a group: "Of the members of the first-year study group who have granted community statistics, about 7 hold the copy-on-assignment misconception". Statistics are shared under community-statistics grants, and only when they meet the conditions of section 3.5.3.

### 3.5.3 Conditions for releasing a statistic

A statistic about people is released only if all of these hold:

1. **Every contributing person has a grant** with purpose `community-statistics` covering the recipient, or the release is made within an institution under a recorded lawful basis.
2. **Minimum cohort size.** The statistic is computed over at least 5 contributing people (policy default), and no cell of a breakdown has fewer than 5. Small groups make aggregates nearly as revealing as individual records.
3. **Differential privacy** for any statistic released outside the DLA, with a recorded privacy budget (section 3.8.1).
4. **No differencing.** The policy-service keeps a record of statistics released to each recipient and refuses a new one that, combined with earlier releases, would isolate an individual (for example, the same count before and after one person joins).

## 3.6 Trust relations about persons

Trust relations whose trustee is a person are `personal` (Ontology chapter 1, section 1.8). They are especially sensitive in federation for two reasons. They are judgements about a person's competence, honesty or goodwill, so their disclosure can harm the person's standing; and in aggregate they amount to a reputation system, which the architecture rejects (ANTI-04).

The rules are therefore stricter than for other personal data:

- A DLA's trust in a person is disclosed only as an attestation (Chapter 2, section 2.7), never as a raw Trust relation, and only under the person's grant naming the recipient and the purpose.
- No DLA ever sends a ranking or list of people ordered by trust, competence or participation. A hub DLA asked "who are the experts on recursion in this community?" answers with people who have themselves agreed to be listed as willing helpers on that topic, not with an inferred ranking.
- Modelled trust between other parties (how far Ama trusts Ben's explanations, Ontology chapter 4, section 4.5.4) is never disclosed to anyone, including the parties themselves except each about their own trust, because it describes a relationship without the consent of both sides.

## 3.7 Learner data and UK data protection law

Learners' data is personal data under the UK GDPR and the Data Protection Act 2018 (suite design decision 20). This section explains how the federation design meets the main obligations. It describes the architecture's mechanisms; it is not legal advice, and each deployment needs its own assessment.

### 3.7.1 Who is responsible

Each DLA's operator is the controller for the personal data that DLA processes: the owner of a personal DLA, or the institution or community organisers operating a hub or institutional DLA. When a hub DLA aggregates participation summaries from members' DLAs for a community purpose the organisers and members' owners have jointly decided, the arrangement may make them joint controllers (UK GDPR Article 26), and the federation agreement then records their respective responsibilities. A relay that only stores and forwards encrypted, signed messages it cannot read processes personal data on behalf of the controllers that use it, and needs a processor agreement (Article 28). The `policy.statement` exchanged during negotiation names each DLA's controller and contact route (Chapter 2, section 2.5.3), which is how each side knows who is responsible for what it receives.

### 3.7.2 Lawful basis and consent

For personal DLAs, consent is the natural lawful basis for modelling and for each disclosure grant: the learner chose to use the DLA, and chooses each disclosure. For institutional DLAs, the lawful basis may be the institution's public task or legitimate interests, recorded in policy; even then, the DLA asks for grants for federated disclosures beyond the institution's own use, because a learner's reasonable expectations do not extend to their data reaching other DLAs. Consent under UK GDPR must be freely given, specific, informed and as easy to withdraw as to give; the grant design (purpose from a controlled list, plain-language request at the moment of use, no conditionality, one-step revocation) is built to those requirements.

Data concerning health and other special categories (Article 9) are `sensitive` and need explicit consent and reviewer approval for any federated disclosure (section 3.4).

### 3.7.3 Data protection principles in the design

Article 5 sets out the principles. Each has a mechanism.

| Principle | Mechanism |
|-----------|-----------|
| Lawfulness, fairness and transparency | Grants with stated purposes; open learner model showing every disclosure and its explanation (section 3.1). |
| Purpose limitation | Grant `purpose` field; recipients' policy statements commit to purpose-bound use; use outside purpose is integrity evidence against the recipient. |
| Data minimisation | Coarsest sufficient granularity; summaries instead of Claims; statistics instead of summaries; pairwise pseudonyms (Chapter 7, section 7.2.3); evidence references instead of content. |
| Accuracy | Learners contest their models (ADR-017); a contested element that has been disclosed under a grant triggers a correction notice to the recipient. |
| Storage limitation | Grant `retention` and `expires_at`; retention by classification (Ontology chapter 7, section 7.10); erasure notices. |
| Integrity and confidentiality | Signed envelopes; end-to-end encryption of personal payloads through relays (Chapter 4, section 4.8.4); keys protected operationally (Chapter 2, section 2.2.3). |
| Accountability | Every disclosure decision has an explanation record; the audit-service shows the reviewer every federated disclosure. |

### 3.7.4 Data subject rights across a federation

**Access (Article 15).** A learner's open learner model includes a disclosure history: every federated disclosure of their data, to whom, under which grant, at which granularity, and the text or summary sent. The history is a projection of `FederatedMessageSent` events and their disclosure explanation records.

**Rectification (Article 16).** When a learner contests an element that was disclosed, and the contest changes it, the DLA sends a correction notice to each recipient that still holds the element under an unexpired grant.

**Erasure (Article 17).** An erasure request (`ErasureRequested`) is carried out in the DLA's own log by the mechanism in ADD chapter 11, section 11.4.4 (an immediate person-scoped restriction, then rewriting affected log segments with erasure markers and regenerating snapshots; crypto-shredding is the intended later replacement). The federation-gateway then sends an **erasure notice** to every peer that received that learner's data under a grant: a signed message naming the grant, the pairwise pseudonym used with that peer, and the request date. Recipients delete what they hold and acknowledge with a signed receipt. The originating DLA records `ErasureCompleted` once its own erasure is done and lists outstanding acknowledgements, which the reviewer console shows until they arrive. A peer that fails to acknowledge within the agreed period (default 30 days) receives negative integrity evidence and loses personal-data disclosure until it does.

**Objection and withdrawal of consent.** Revoking a grant (`DisclosureRevoked`) is the federated form of withdrawing consent: it stops future disclosure and sends a deletion notice for data held under the grant.

**Automated decision-making (Article 22).** The DLA does not make decisions about learners that produce legal or similarly significant effects without human involvement. Federated data is used for peer matching, community statistics and similar supportive purposes, never for assessment decisions.

### 3.7.5 International transfers, children and impact assessment

A peer DLA operated outside the UK receives personal data only where the transfer is permitted under UK GDPR's international transfer rules. The `policy.statement` states each DLA's jurisdiction, and the policy-service's rules refuse personal-data grants to peers whose jurisdiction the deployment has not cleared.

Learners in school or further education may be children. A deployment that serves children applies the Information Commissioner's Office's Age Appropriate Design Code, which in practice means high-privacy defaults: no personal-data federation without a further explicit step by a responsible adult where required, and no profiling-based peer matching by default.

A hub DLA that aggregates learner participation across many members' DLAs is the kind of processing for which a data protection impact assessment (Article 35) is appropriate. The hub's operator carries it out before enabling aggregation.

## 3.8 Privacy techniques applied proportionately

The calculus of trust names three techniques that bound leakage in a shared trust graph (differential privacy, homomorphic encryption and secure multi-party computation) and insists that "none of these techniques is free" and that the architecture "should apply them selectively, proportionate to how sensitive a given trust decision actually is, rather than uniformly". The DLA follows that advice: most federated traffic is public Claims, which need integrity protection (signatures) and no confidentiality machinery at all; personal data goes only under grants and at coarse granularity; and the heavier techniques are reserved for the two situations where they earn their cost.

### 3.8.1 Differential privacy for aggregate community statistics

**Where.** Any statistic about people released outside the DLA that computed it: a hub DLA's community statistics shared with member DLAs or published to the community; a personal DLA's contribution to a cross-DLA aggregate.

**Mechanism.** Counting queries (how many consenting members hold a misconception, how many moved from peripheral to contributor this term) have sensitivity 1: adding or removing one person changes the count by at most 1. The DLA uses the **two-sided geometric mechanism**, the integer-valued counterpart of the Laplace mechanism (Dwork, McSherry, Nissim and Smith, 2006), because it adds integer noise to integer counts and fits exact arithmetic. The released value is the true count plus noise `Z` with

```
P(Z = k) = ((1 − α) / (1 + α)) · α^|k|      for every integer k
```

where `α = e^(−ε)` and `ε` is the privacy loss per release. Rather than choose an irrational `ε`, the DLA's policy sets `α` as a rational directly. With `α = 3/5`, `ε = ln(5/3) ≈ 0.511`, and:

| `|Z|` | Probability |
|-------|-------------|
| 0 | (2/5)/(8/5) = 0.25 |
| 1 | 2 × 0.25 × 0.6 = 0.30 |
| 2 | 2 × 0.25 × 0.36 = 0.18 |
| 3 | 2 × 0.25 × 0.216 = 0.108 |
| 4 or more | 0.162 in total |

The expected absolute noise is `2α / (1 − α²) = 1.2 / 0.64 = 1.875`.

**Worked example.** The reading group's hub DLA wants to tell its members' DLAs how many consenting members currently hold the misconception that propagated trust should be multiplied without discounting for path length. The true count is 7 of 23 consenting members. The hub draws `Z` (here `Z = −1`) and releases 6, labelled with `α = 3/5` and the mechanism. A member DLA that receives "6 (geometric mechanism, α = 3/5)" knows the true count is likely within 2 of 6. Whether any particular member is among them is protected: the release would have been almost as likely with that member's contribution changed.

**Budget.** Privacy loss accumulates over releases about the same people. The hub's policy sets a budget per community per term (default total `ε = 2`, so about four releases at `α = 3/5`), records each release's `ε` with its event, and refuses releases that would exceed the budget. The budget is policy, recorded and reviewable like the trust parameters.

**Determinism.** The noise draw is random (from the seeded generator of Chapter 2, section 2.2.2), which seems at odds with deterministic replay. It is not, because the drawn value is recorded in the hub's own log with the release event. Replay re-applies the recorded value; it never redraws. The released statistic is therefore reproducible from the hub's log, and only the draw itself, at the moment of release, uses randomness.

PatLang has no differential privacy library; sampling from the geometric mechanism with rational `α` and keeping a budget ledger are GAP-09.

### 3.8.2 Secure multi-party computation for joint trust estimates

**Where.** Several DLAs each hold private evidence about the same trustee (a Resource, a Method, a peer DLA) and want a joint trust estimate without revealing their individual evidence to one another. This is the calculus's own example: SMPC "is the natural fit for the weighted-aggregation step of the calculus when the sources being combined do not trust each other with raw data."

**Why the DLA's representation suits it.** In evidence space, cumulative fusion is addition: `r = Σ rᵢ`, `s = Σ sᵢ` (Ontology chapter 1, section 1.5.4). Stored evidence weights are quantised to multiples of 1/1,000,000 (section 1.5.6), so scaled by 1,000,000 they are integers. A sum of private integers is the simplest SMPC function there is: additive secret sharing computes it exactly.

**Protocol.** Each of `n` DLAs splits its scaled `r` and `s` into `n` random shares that sum to the true value modulo a large prime `p`, keeps one share and sends one to each other participant over an encrypted channel. Each DLA adds the shares it holds and publishes only that sum. The sum of the published sums is the total. No participant learns another's input, provided they do not all collude against one.

The following program carries out the computation for three DLAs holding evidence about one trustee. The share masks are fixed so that the output is reproducible; in operation each DLA draws its own from its seeded generator (Chapter 2, section 2.2.2).

```patlang
# Additive secret sharing of quantised evidence weights among three DLAs.
# Weights are multiples of 1/1,000,000 (Ontology 1.5.6), so scaled they are integers.
let p = 2305843009213693951        # 2^61 - 1, a prime larger than any total
let scale = 1000000

# Each DLA's private evidence about the trustee (r, s), already quantised.
let inputs = [[5 * scale, 1 * scale], [3 * scale, 0], [1 * scale, 2 * scale]]
let names = ["dla.pat-01", "dla.reading-cop-01", "dla.ben-01"]

# Masks: fixed here so the output is reproducible; in operation each DLA draws
# its own from its generator and never sends the third share's mask anywhere.
let masks = [[[1234567890123, 987654321], [55555555555, 4444444444]],
             [[777777777777, 31415926535], [2718281828, 16180339887]],
             [[99999999999, 12345], [424242424242, 6060606060]]]

# shares[i][j] = the share of DLA i's input held by DLA j.
let shares = []
let i = 0
while i < 3 do
  let m = masks[i]
  let row = []
  let k = 0
  while k < 2 do
    let a = m[0][k]
    let b = m[1][k]
    let c = (inputs[i][k] - a - b) % p
    if c < 0 then
      let c = c + p
    end
    let row = list_push(row, [a, b, c])
    let k = k + 1
  end
  let shares = list_push(shares, row)
  let i = i + 1
end

# Each DLA j sums the shares it holds and publishes only that sum.
let total_r = 0
let total_s = 0
let j = 0
while j < 3 do
  let sum_r = (shares[0][0][j] + shares[1][0][j] + shares[2][0][j]) % p
  let sum_s = (shares[0][1][j] + shares[1][1][j] + shares[2][1][j]) % p
  print(names[j] + " publishes partial sums " + to_s(sum_r) + ", " + to_s(sum_s))
  let total_r = (total_r + sum_r) % p
  let total_s = (total_s + sum_s) % p
  let j = j + 1
end

let r = total_r / scale
let s = total_s / scale
print("joint evidence r=" + to_s(r) + " s=" + to_s(s))
print("joint opinion b=" + to_s(r / (r + s + 2)) + " d=" + to_s(s / (r + s + 2)) + " u=" + to_s(2 / (r + s + 2)))
```

Run with the v2 interpreter, it prints:

```
dla.pat-01 publishes partial sums 2112345667899, 32403593201
dla.reading-cop-01 publishes partial sums 482516261625, 26685390391
dla.ben-01 publishes partial sums 2305840414360764427, 2305842950127710359
joint evidence r=9 s=3
joint opinion b=9/14 d=3/14 u=1/7
```

None of the published partial sums resembles any input, yet their total is exact: `r = 5 + 3 + 1 = 9`, `s = 1 + 0 + 2 = 3`, and the joint opinion `(9/14, 3/14, 1/7) ≈ (0.643, 0.214, 0.143)` is what cumulative fusion of the three DLAs' evidence gives.

**How a participant uses the result.** The joint estimate is not adopted wholesale. Each participant knows its own input, so it subtracts its own evidence to obtain the others' combined evidence, `(r − rᵢ, s − sᵢ)`, treats that as recommender evidence from the consortium discounted by its trust in the participants as recommenders, and fuses it with its own direct relation. Subtracting its own input avoids counting its own evidence twice, which the Ontology forbids (chapter 4, section 4.6.4). The explanation record notes that the input was an SMPC aggregate and names the participants, since the participants are known even though their inputs are not.

**Limits.** Additive sharing protects against curious participants who follow the protocol; it does not stop a participant from lying about its input. That threat is the poisoning risk of Chapter 7, section 7.5.4, handled by trust in the participants, not by cryptography. The protocol also needs pairwise encrypted channels between participants for the shares (GAP-08) and a coordinator to fix the participant list and round (GAP-10).

### 3.8.3 Homomorphic encryption: where it would be justified, and why not in version 1

Homomorphic encryption lets one party compute on another's encrypted data without decrypting it; "since Gentry's construction of a fully homomorphic scheme" this is possible in principle for arbitrary functions, but "in practice this remains computationally expensive enough that it is worth reserving for high-value evaluations rather than every propagation step" (calculus of trust).

**Where it would be justified.** Three situations would merit it:

1. **Non-interactive aggregation by a hub.** If many member DLAs, not online at the same time, must contribute to an aggregate computed by a hub that should not see individual contributions, additively homomorphic encryption lets each member encrypt its contribution to a key no single party holds and the hub add the ciphertexts. SMPC needs participants online together for a round; homomorphic aggregation does not.
2. **Private similarity of experiential embeddings.** When experiential embeddings are introduced (ADR-012), estimating trust from embedding similarity between parties who will not reveal their embeddings is the calculus's own motivating case for homomorphic evaluation.
3. **Private matching against a sensitive profile.** Matching a learner's needs against a mentor pool without either side revealing its data in the clear.

**Why not in version 1.** None of those situations arises in version 1. Aggregates in version 1 are counts over consenting members, for which differential privacy on a hub that is permitted by grants to see coarse participation modes is enough, and joint trust estimates are sums among a few DLAs online together, for which secret sharing is exact and cheap. Embeddings are deferred. Homomorphic schemes would add substantial cost, complex key management (threshold decryption keys across DLAs), and a large body of cryptographic code that PatLang does not have (GAP-13) and that the DLA could not responsibly write and audit for itself. The architecture keeps the option open: the aggregation interface is defined by its inputs and outputs (evidence sums, counts), so a homomorphic implementation could later replace the secret-sharing one behind it without changing any model.

### 3.8.4 Proportionality at a glance

| Disclosure | Sensitivity | Techniques applied |
|------------|-------------|--------------------|
| Public Claim, Concept, Method description | low | signature only |
| Community vocabulary, norms | low to moderate | signature; community scope check |
| Attestation about a Resource or peer DLA | moderate (affects others' trust) | signature; expiry; revocation guarantees |
| Personal data at summary granularity under grant | moderate to high | signature; end-to-end encryption through relays; pairwise pseudonym; grant check; retention |
| Community statistic about people | moderate | minimum cohort; differential privacy with budget; differencing check |
| Joint trust estimate from private evidence | moderate | additive secret sharing |
| Attestation or summary about a person | high | all of the above that apply, plus purpose restriction |
| Sensitive data | very high | explicit consent; reviewer approval; summary at most; end-to-end encryption |

## 3.9 Trust never implies access: worked examples

### 3.9.1 A highly trusted peer asks for a learner's competence

`dla.ben-01` has federated with `dla.pat-01` since the spring of 2026, a few months after `dla.pat-01`'s genesis on 2026-03-02. `dla.pat-01`'s trust in it: integrity `(0.88, 0.02, 0.10)`, benevolence `(0.80, 0.03, 0.17)`. Ben's DLA asks for "learners of Pat's at Ben's level on recursion" to suggest a study partner. `dla.pat-01` holds competence Claims for six learners.

The policy-service evaluates each Claim. All are `personal`. For five learners there is no grant naming `dla.ben-01`: `may_disclose` fails at `grant(...)`. For Ama there is a grant at summary granularity for peer matching. The result: Ama's summary ("working on recursion at an introductory-to-intermediate level", under the pairwise pseudonym `dla.pat-01` uses with `dla.ben-01`), nothing about the other five, and no indication of how many others exist. `dla.ben-01`'s high trust played exactly one part: it satisfied `peer_trust_ok` for Ama's grant. Without the grant, a trust of `(0.99, 0, 0.01)` would have disclosed nothing.

### 3.9.2 An unknown peer receives public material

A DLA that arrived by first contact, with trust `(0, 0, 1)` in every facet, asks `dla.pat-01` for its Claims about record classes in Java. The Claims are `public`, and `dla.pat-01`'s owner's policy permits answering public `claim.request` messages from discovered peers without an agreement, at a low rate limit. The request is answered. Access to public knowledge does not depend on trust, because nothing is at stake for anyone in sharing it, and a DLA that refused all strangers would cut itself off from the discovery that federation exists for. What the unknown peer cannot do is influence `dla.pat-01`'s learning: its own offers are recorded with attribution and contribute with gating weight zero.

### 3.9.3 A trusted hub asks for participation data

`dla.reading-cop-01`, which `dla.pat-01` trusts well as a source on reading-group practice and as an aggregator (integrity `(0.75, 0.05, 0.20)`), asks for the participation modes of `dla.pat-01`'s principals in the reading group, to compute the group's community model. Rowan and Pat both participate, and both are principals of `dla.pat-01`: Pat as its owner, Rowan as a consenting principal for research support (Volume 8, SCN-02). Pat has granted participation summaries to the hub; Rowan has not. Rowan's consent to `dla.pat-01` covers research support, not sharing with the reading group's hub, even though Rowan operates the hub. The hub receives Pat's mode (`practitioner`) and nothing about Rowan: being a principal makes Rowan's data the DLA's to protect, not the DLA's to share, and only a grant permits disclosure (section 3.3). If Rowan wants the hub to model Rowan's participation, Rowan grants it, as Pat did. A DLA likewise never discloses what it has observed about someone who is not its principal, however trusted the recipient.

### 3.9.4 A learner grants, and the peer's integrity then collapses

Ama has granted summaries to a mentoring-support DLA. Over a month, `dla.pat-01` receives two independent reports that the mentoring DLA has passed learners' summaries to a third party without onward permission. The integrity relation moves (two negative outcomes at `β = 2` each) from `(0.70, 0.05, 0.25)` (evidence `r = 5.6`, `s = 0.4`) to `(0.467, 0.367, 0.167)` (`r = 5.6`, `s = 4.4`, ignoring decay over the month), so `d ≥ 0.3` and `peer_trust_blocked` fires. Disclosure stops immediately, even though Ama's grant is still in force; the interaction-service tells Ama what has happened and asks whether they want to revoke the grant. Here trust worked in the only direction it is allowed to work for personal data: as a brake, never as an accelerator.

### 3.9.5 An auditor and a peer compared

The DLA's human reviewer can see every element, including `internal` ones, through the audit-service (ADD chapter 11). A peer DLA that the reviewer personally trusts sees nothing beyond what policy and grants permit. The reviewer's access comes from a designated role with accountability for the deployment, recorded in policy, not from anyone's trust; the reviewer's trust in the peer gives the peer nothing. Audit access and federation access are different channels with different justifications, and neither feeds the other (ANTI-12).

## 3.10 Summary

Disclosure in federation is default-deny for anything not public, decided per element by logic rules over disclosure classes, grants, purposes and granularities, with every decision explained. A peer sees a federated view of a Claim: its proposition, attribution where the claimant is public, evidence references, and the sender's confidence as information only. Personal data moves only under its subject's grant, at the coarsest sufficient granularity, and statistics about people only above a minimum cohort and with differential privacy. Secret sharing gives exact joint trust estimates among DLAs that will not share raw evidence; homomorphic encryption is kept in reserve for situations version 1 does not have. Data subjects' rights follow their data across the federation through access histories, correction and erasure notices. Trust in a peer can block a disclosure; it can never permit one.
