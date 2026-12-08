# Chapter 6: Trust and Confidence

## 6.1 Two questions, not one

Most information systems, when they consider a statement at all, ask one question about it: is this true? The DLA asks two:

1. **Is this supported?** How strong is the evidence for and against the Claim, taken on its own terms?
2. **Why should I trust it?** How far should the people, documents, methods and communities that supplied the Claim and its evidence be relied on, in this domain, for this kind of contribution?

The first question is answered by **confidence**: an opinion about a Claim, computed from its Evidence. The second is answered by **trust**: an opinion one entity holds about another, scoped to a domain and a facet, computed from the history of their interactions. The DLA computes them separately, stores them separately and shows them separately (ADR-003; ADD chapter 7, `02-architecture/07-epistemic-and-trust-runtime.md`). This chapter explains why, describes the properties trust must have, sets out the calculus of trust on which the design is based and the subjective-logic form the DLA uses in version 1, and works through the numbers.

## 6.2 Why trust and confidence are kept separate

Two situations show why a single "truth score" is inadequate.

**A well-supported claim from an untrusted source.** An anonymous forum post claims that a particular sorting routine in a standard library is not stable, and attaches a short program that demonstrates it. The source is untrusted: anonymous, with no history. But the evidence is strong and checkable: anyone can run the program. The Claim deserves high confidence, and the source deserves little trust. If the two were merged, either the strong evidence would be discounted because of the weak source, or the source would gain undeserved trust because the claim was right.

**A poorly supported claim from a trusted source.** Sam, a lecturer the DLA trusts highly on software design, remarks in passing that "inheritance is always worse than composition". Sam is trusted, but the remark is a generalisation offered without evidence, and the literature contains well-argued positions on both sides. The Claim deserves modest confidence, and Sam remains trusted. If the two were merged, either Sam's trust would carry an unsupported generalisation to high confidence, or the weakness of the claim would damage Sam's trust when Sam had merely spoken loosely.

These situations must remain distinguishable, because the right responses differ. In the first, the DLA should accept the Claim and treat the source as a candidate for trust-building if it contributes further. In the second, the DLA should record Sam's Claim, hold modest confidence, and perhaps raise a Question with Sam about what Sam meant, without revising its trust in Sam on the strength of one remark.

Separation also matters for learners. A learner who is shown only "true" or "false" learns facts. A learner who is shown "the evidence here is strong but comes from a source with no track record" or "this comes from a trusted source but the evidence is thin" learns how to weigh claims, which is a model they can reuse (Chapter 1, section 1.4.4).

The two are related, but in a defined way: trust in an evidence source discounts that evidence's contribution to confidence (section 6.8). Trust flows into confidence through an operator with an explanation record. It is never folded into it invisibly.

## 6.3 Why global trust scores are rejected

Many systems summarise trust as a single number per entity: a seller rating, a reputation score, a karma count. The calculus of trust (Parslow) opens by observing that most engineered trust systems flatten trust into a single scalar reputation score, discarding exactly the information that makes trust useful: **whose** trust, in **what context**, based on **what history**. The DLA rejects global scores outright (ADR-003). A single score is ANTI-04, trust collapse.

Each lost piece of information has a cost.

**Whose trust.** Trust is held by someone. Ama's trust in Ben and Chen's trust in Ben are different, based on different histories. A global score for Ben averages them into something neither Ama nor Chen holds. When the DLA reasons on Ama's behalf, it needs Ama's perspective (or its own, explicitly), not an average over strangers.

**What context.** Ben may be an excellent explainer of data structures and an unreliable source on assessment deadlines. A single score for Ben must either underrate the first or overrate the second. The DLA's trust key includes a domain for this reason.

**What history.** A score of 0.5 might mean no evidence at all or a long, evenly balanced history. These call for different actions (section 6.7.2). A score with no history attached cannot tell them apart and cannot be explained to anyone.

**Consequences of rejecting global scores.** Storage: trust is a set of relations keyed by (trustor, trustee, domain, facet), so the number of trust records grows with the number of relationships and domains actually observed, not with the number of entities. Events: every trust change is a `TrustRevised` event on one specific relation. Interaction: the interface shows trust in a context ("the DLA trusts this source on Java syntax; it has no record of it on Java performance"), never a badge. Federation: a peer DLA's trust in someone is that peer's trust, received as an attestation and discounted by the DLA's trust in the peer (Volume 7); it is never adopted as a global fact. Reasoning: every rule that consumes trust names the domain and facet it needs.

## 6.4 Properties trust must have

### 6.4.1 Domain specificity

Trust is always scoped to a **domain**: a Concept (recursion, software architecture, legal matters) or a Role (explorer, reviewer). High trust in software architecture says nothing about legal matters. The calculus states this as context-dependence: trust in one domain (code review) does not transfer automatically to another (financial co-signing) between the same two parties.

Domains are not isolated. They form a graph (Ontology chapter 4, `04-ontology/04-trust.md`), and trust may transfer between related domains with a discount. If the DLA trusts Ben's explanations of linked lists and has no record on trees, Ben's linked-list trust is some evidence about trees, because the domains are related, but it is weaker evidence than a direct record would be. The transfer is recorded as a propagated derivation with its own explanation, and a direct record, once it exists, takes precedence.

### 6.4.2 Facets

Trust has **facets**. Following Mayer, Davis and Schoorman (1995), the DLA distinguishes **ability** (competence in the domain), **integrity** (honesty, keeping commitments, giving attribution) and **benevolence** (acting in the trustor's interest). The facets can come apart. A brilliant but careless colleague has high ability and low integrity on citation. A kind but inexperienced peer has high benevolence and low ability. The folksonomological reification work drew the same distinctions in ordinary terms: whether someone's opinions match one's experience, whether they reliably do what they commit to, and whether a challenge is reasonable to place on them (Chapter 5).

Facets matter because different decisions depend on different facets. Whether to accept a technical claim depends on ability. Whether to accept that a cited source says what it is claimed to say depends on integrity. Whether to follow someone's advice about what to study next depends partly on benevolence.

### 6.4.3 Asymmetry

Trust is asymmetric in two senses. First, it is **directed**: A's trust in B need not equal B's trust in A, and the calculus stores directed values per ordered pair. The DLA does the same: the trustor is part of the key. Second, its dynamics are asymmetric: trust should be **slow to build and quick to damage**. The calculus makes this explicit by giving negative evidence a larger rate constant than positive evidence (β > α), so that a policy usually buried in ad hoc scoring code becomes explicit and tunable.

### 6.4.4 Dynamics

Trust changes. It rises and falls with evidence, and without fresh evidence it should drift back towards uncertainty, because old evidence says less about the present than recent evidence. The calculus models this as a continuous update in which uncertainty also moves the estimate. The DLA uses a discrete form: evidence counts updated with asymmetric weights, and time decay of counts towards uncertainty with a half-life set per classification and domain (section 6.6.2).

### 6.4.5 Explainability

Every trust value must be explainable: the DLA must be able to say what evidence it rests on, which operator produced it, and which events supplied the evidence. Every trust decision has an **explanation record** (AP3). This is not an add-on. A trust value that cannot be explained cannot be contested, and the DLA's commitments to open learner models (ADR-017) and human audit (ADR-014) require that it can be.

## 6.5 The calculus of trust

The DLA's trust design is based on Parslow's *A Distributed Embedding Calculus of Trust*. Its main ideas are summarised here because each has a counterpart in the DLA.

**Trust as a vector.** Each trust evaluation is a three-component vector separating positive evidence, negative evidence and uncertainty: T = [T_positive, T_negative, T_uncertainty]. Keeping uncertainty separate is the key move. A relationship with no history and a relationship with a long history of exactly balanced positive and negative outcomes both have low net trust, but they call for very different handling: the first needs cautious probing, the second needs closer scrutiny.

**Transitive propagation.** When A must estimate trust in C through an intermediary B, the estimate composes the two hops: T(A, C) = T(A, B) × T(B, C). The calculus notes that this is a simplification (real transitive trust should also discount with path length and combine multiple independent paths), but it fixes the right intuition: trust degrades across hops, and an untrustworthy intermediary should suppress, not merely relay, what they vouch for.

**Weighted aggregation.** Where several trust signals about one relationship are available (direct interaction, propagated estimates, external attestations), they combine as a weighted sum with weights reflecting each source's reliability.

**Continuous update.** A relationship's trust vector changes as evidence arrives: dT/dt = α·E_positive − β·E_negative − γ·T_uncertainty, with separate rate constants. Setting β > α encodes "slow to build, quick to damage".

**Experiential embeddings.** Each directed relationship is represented by an experiential embedding: a dense vector encoding the history of interactions, contextual factors and outcomes between two specific entities. The embedding represents the relationship, not either party, and has four properties: subjectivity (it depends on the trustor's own risk tolerance and experience), dynamicity, context-dependence and asymmetry. Trust between entities with no direct history can be estimated from embedding similarity through a learned function. Learning such embeddings is a graph representation-learning problem, for which random-walk methods such as node2vec (Grover and Leskovec, 2016) are a natural starting point for the structural component.

**Distributed architecture.** Centralising everyone's trust history creates a single point of failure and a single party trusted with everything, an awkward position for a trust system. The calculus distributes storage and computation: each entity keeps local trust nodes for its own relationships; nodes exchange trust scores (and, where privacy allows, embeddings) with direct peers; consensus protocols tolerant of Byzantine faults (Castro and Liskov, 1999) are used only for rare shared facts such as revocations; and an append-only ledger is used narrowly for high-stakes events such as revocations and formal attestations.

**Privacy, applied selectively.** Because embeddings encode interaction history, propagating them leaks behavioural detail. Differential privacy (Dwork et al., 2006), homomorphic encryption and secure multi-party computation can bound the leakage, at a cost in computation or communication. The calculus's position is that these techniques should be applied selectively, in proportion to how sensitive a given trust decision is, not uniformly.

**Open problems.** The calculus names three limitations inherent to the approach. **Cold start**: a new entity has no embedding and the framework can offer only a wide uncertainty band. **Interpretability**: a learned similarity function over high-dimensional embeddings is harder to explain to an affected party than a rule-based score. **Adversarial manipulation**: an adversary who can generate cheap favourable interactions can try to shape their own embedding directly. None rules the approach out; together they set the conditions under which it is worth its complexity: enough interaction volume, a use case where context-sensitivity is worth more than simplicity, and tolerance for probabilistic rather than fully explainable decisions.

The DLA adopts the calculus's structure fully: the three-part vector, directed and contextual relations, degradation across hops, aggregation from multiple sources, asymmetric update, local-first storage, and selective privacy. For federation, each DLA is a local trust node, peers exchange signed attestations, and revocations use signed `AttestationRevoked` events (Volume 7). The one part the DLA defers is the learned embedding.

## 6.6 The subjective-logic realisation in version 1 (ADR-012)

### 6.6.1 The mapping

Version 1 of the DLA represents trust and confidence as subjective-logic opinions (Jøsang, 2001; Jøsang, 2016), written (b, d, u; a): belief, disbelief and uncertainty summing to one, plus a base rate a. The calculus's trust vector [positive, negative, uncertainty] is the triple (b, d, u). Opinions are computed from evidence counts by the mapping used in the Beta reputation system (Jøsang and Ismail, 2002), with r positive and s negative observations and a prior weight W = 2:

- b = r / (r + s + W)
- d = s / (r + s + W)
- u = W / (r + s + W)

The projected probability of an opinion is b + a·u. With no evidence, b = d = 0 and u = 1, and the projected probability is the base rate.

Propagation uses subjective-logic **discounting**. If A's opinion of B is (b_AB, d_AB, u_AB) and B's opinion of C is (b_BC, d_BC, u_BC), A's derived opinion of C is:

- b_AC = b_AB · b_BC
- d_AC = b_AB · d_BC
- u_AC = d_AB + u_AB + b_AB · u_BC

This is the calculus's T(A, B) × T(B, C) made precise: what B says is passed on only in proportion to A's belief in B, and A's disbelief and uncertainty about B both become uncertainty about C. Aggregation of independent sources uses **cumulative fusion**, which for opinions derived from evidence counts is equivalent to pooling the counts. The full set of operators, path-length discounts, maximum path length and rules against double counting is in ADD chapter 7.

### 6.6.2 Update and decay

The calculus's continuous update becomes a discrete rule on evidence counts:

- A positive outcome adds α to r; a negative outcome adds β to s, with α < β.
- Counts decay towards zero with a half-life set per classification and domain, which moves mass back into uncertainty over time.

This preserves each term of dT/dt: α·E_positive, −β·E_negative, and a γ-like drift of the estimate towards uncertainty in the absence of evidence.

### 6.6.3 Why opinions first

ADR-012 chooses opinions with evidence counts for version 1, and experiential embeddings later, for reasons that map onto the calculus's own open problems.

- **Cold start.** The DLA starts with almost no interaction history. Embeddings need volume to train; evidence counts work from the first observation, and the uncertainty term represents the cold start explicitly as u = 1 rather than as a wide band around a learned estimate. Bootstrap trust (`TrustAssigned`) is recorded as an assumption that evidence displaces.
- **Interpretability.** Every opinion can be explained in one sentence: "eight confirmations, one contradiction, prior weight two". This is what the DLA's explanation records, open learner models and human reviewers need.
- **Adversarial manipulation.** Counts with asymmetric weights, trust-gated learning and discounting along propagation paths give simple, analysable defences against floods of cheap favourable interactions (section 6.10). A learned embedding is a larger target.
- **Exact replay.** Opinions computed from integer counts are exact rationals. PatLang divides integers to rationals natively, so replaying the log on two machines gives identical opinions (ADR-018). Learned embeddings involve floating-point training, which does not.
- **A path forward.** Nothing in the opinion representation precludes embeddings later. An embedding-based estimate can enter as another derivation (alongside direct, propagated, attested and assigned), with its own explanation and its own weight in aggregation, once interaction volume justifies it. PatLang does not yet expose an embeddings call in its Ollama client (a capability gap recorded in Volume 6), which is a further practical reason to defer.

## 6.7 Worked numeric examples

The examples below were run with the PatLang v2 interpreter. Values are exact rationals; decimals in the text are rounded to three places.

```patlang
# Opinions from evidence counts (W = 2) and two-hop trust discounting.
make a function called opinion takes r, s returns o
  let w = 2
  let n = r + s + w
  return [r / n, s / n, w / n]
end

make a function called projected takes o, a returns p
  return o[0] + a * o[2]
end

make a function called discount takes ab, bc returns ac
  let b = ab[0] * bc[0]
  let d = ab[0] * bc[1]
  let u = ab[1] + ab[2] + ab[0] * bc[2]
  ensure (b + d + u) == 1
  return [b, d, u]
end

make a function called fuse takes x, y returns z
  let k = x[2] + y[2] - x[2] * y[2]
  return [(x[0] * y[2] + y[0] * x[2]) / k, (x[1] * y[2] + y[1] * x[2]) / k, (x[2] * y[2]) / k]
end

let none = opinion(0, 0)
let balanced = opinion(20, 20)
print("no history:       " + none + "  P=" + projected(none, 1/2))
print("balanced history: " + balanced + "  P=" + projected(balanced, 1/2))

let dla_ben = opinion(8, 1)
let ben_chen = opinion(4, 0)
print("DLA->Ben:  " + dla_ben)
print("Ben->Chen: " + ben_chen)
let dla_chen = discount(dla_ben, ben_chen)
print("DLA->Chen via Ben: " + dla_chen)

# Fusion of two independent evidence opinions equals pooling the counts.
let e1 = opinion(3, 0)
let e2 = opinion(1, 1)
print("fuse(3/0, 1/1): " + fuse(e1, e2) + "  pooled: " + opinion(4, 1))

# Asymmetric update: alpha = 1 per positive, beta = 3 per negative outcome.
let r = 8
let s = 1
print("before: " + opinion(r, s))
let s = s + 3
print("after one failure (beta=3): " + opinion(r, s))
let r = r + 3
print("after three successes (alpha=1): " + opinion(r, s))

# Time decay: one half-life halves both counts, moving mass back to uncertainty.
print("after one half-life: " + opinion(8 / 2, 1 / 2))
```

Output:

```
no history:       [0, 0, 1]  P=1/2
balanced history: [10/21, 10/21, 1/21]  P=1/2
DLA->Ben:  [8/11, 1/11, 2/11]
Ben->Chen: [2/3, 0, 1/3]
DLA->Chen via Ben: [16/33, 0, 17/33]
fuse(3/0, 1/1): [4/7, 1/7, 2/7]  pooled: [4/7, 1/7, 2/7]
before: [8/11, 1/11, 2/11]
after one failure (beta=3): [4/7, 2/7, 1/7]
after three successes (alpha=1): [11/17, 4/17, 2/17]
after one half-life: [8/13, 1/13, 4/13]
```

### 6.7.1 From evidence counts to opinions

The DLA's trust in Ben (trustor `dla.pat-01`, trustee Ben) in the domain recursion, facet ability, rests on nine observed explanations by Ben: eight that Ama and others then used successfully, one that turned out to contain an error. With r = 8, s = 1 and W = 2, the opinion is (8/11, 1/11, 2/11), about (0.727, 0.091, 0.182; 0.5). The projected probability is 8/11 + 0.5 × 2/11 = 9/11, about 0.818. The explanation record says, in effect: "eight positive and one negative observation, prior weight two; events …", listing the events.

### 6.7.2 No history versus balanced history

Two sources have the same projected probability, 0.5, and need opposite treatment.

The first, a new website the DLA has never encountered, has r = s = 0: the opinion is (0, 0, 1). All of its probability comes from the base rate. The DLA knows nothing.

The second, a forum the DLA has drawn on forty times, has r = s = 20: the opinion is (10/21, 10/21, 1/21), about (0.476, 0.476, 0.048). The DLA knows a great deal: the forum is right about half the time.

A system that kept only the projected probability would treat these identically. The calculus says they call for different handling, and the DLA's policy rules (ADD chapter 7) make the difference concrete:

- **High uncertainty (no history)** calls for **cautious probing**. The DLA can accept the new site's Claims at low weight, look for corroboration, and actively seek evidence about the source (a discovery Gap of the form "how reliable is this source in this domain?"). Each corroborated or refuted claim moves the opinion quickly, because with small counts each observation matters.
- **Low uncertainty, balanced evidence** calls for **closer scrutiny** of each contribution, and no further investigation of the source as such. More observations will barely move the opinion (one more positive gives 21/43 ≈ 0.488). The source is known to be unreliable in this domain. The useful action is to look inside the domain: perhaps the forum is reliable on some sub-topics and not others, in which case the domain should be split, and the balanced history becomes two unbalanced ones.

The uncertainty term, which a scalar score would have discarded, is what tells the DLA which action to take.

### 6.7.3 Discounting along a two-hop path

Ama has asked whether Chen's explanation of recursion is worth reading. The DLA has no direct evidence about Chen in this domain, but Ben, whom the DLA trusts in the domain (opinion above), has recommended Chen's explanations four times, each time to good effect, giving the DLA's record of Ben's opinion of Chen as r = 4, s = 0: (2/3, 0, 1/3).

Discounting gives:

- b = 8/11 × 2/3 = 16/33 ≈ 0.485
- d = 8/11 × 0 = 0
- u = 1/11 + 2/11 + 8/11 × 1/3 = 17/33 ≈ 0.515

The derived opinion (16/33, 0, 17/33) is weaker than either hop: belief has fallen from 0.727 and 0.667 to 0.485, and more than half the mass is now uncertainty. The program's `ensure` checks that the components still sum to one, and the check passed. This is the calculus's intuition made precise: trust degrades across hops. The DLA applies an additional path-length discount and stops at three hops by default (ADD chapter 7), and the explanation record lists the path: DLA → Ben (recursion, ability) → Chen (recursion, ability).

The derived opinion is enough to mention Chen's explanation to Ama with a clear statement of why ("Ben has recommended Chen's explanations several times, and they worked"), but not enough to treat Chen's claims as well-supported evidence in their own right. If Ama reads the explanation and finds it useful, that is direct evidence about Chen, recorded as `TrustObserved`, and the DLA no longer needs the path.

### 6.7.4 Fusion

Two independent bodies of evidence about the same relation, one with three positive observations and one with one positive and one negative, fuse to (4/7, 1/7, 2/7), which is exactly the opinion obtained by pooling the counts (r = 4, s = 1). This equivalence is why cumulative fusion is the right operator for independent evidence: it behaves as if all the evidence had been seen by one observer. It is also why independence matters. Fusing two reports of the same observation would count it twice, which is why the DLA does not double count paths that share intermediaries (ADD chapter 7).

### 6.7.5 Slow to build, quick to damage

With α = 1 and β = 3, the DLA's trust in Ben moves as follows. Before: (8/11, 1/11, 2/11), projected 9/11 ≈ 0.818. One serious error adds three to s: (4/7, 2/7, 1/7), projected 9/14 ≈ 0.643. Three subsequent successes add three to r: (11/17, 4/17, 2/17), projected 12/17 ≈ 0.706. Three successes have not repaired one failure. That is the intended policy, and because it is a pair of numbers in a policy rule rather than a habit of scoring code, it can be inspected, argued about and changed per domain.

### 6.7.6 Decay

If nothing is heard from or about Ben for one half-life, both counts halve: r = 4, s = 1/2, giving (8/13, 1/13, 4/13), about (0.615, 0.077, 0.308). The balance of evidence is unchanged, but uncertainty has risen from 0.182 to 0.308: the DLA is less sure, because its evidence is older. The fractional count is not a problem; opinions remain exact rationals.

## 6.8 Confidence from evidence and trust

Confidence in a Claim is computed from its Evidence. Each Evidence item yields an opinion on the Claim (supporting evidence puts mass on belief, refuting evidence on disbelief). That opinion is discounted by the DLA's trust in the evidence's source, in the Claim's domain, and by trust in the method that produced it. The discounted opinions of independent items are then fused.

A worked example, run with the same operators:

```patlang
let trust_textbook = [9/10, 0, 1/10]
let trust_forum = [1/2, 1/10, 2/5]
let e1 = [4/5, 0, 1/5]
let e2 = [0, 4/5, 1/5]
let d1 = discount(trust_textbook, e1)
let d2 = discount(trust_forum, e2)
print("textbook evidence after discounting: " + d1)
print("forum evidence after discounting:    " + d2)
let c = fuse(d1, d2)
print("fused confidence: " + c)
print("projected probability (a = 1/2): " + (c[0] + c[2] / 2))
```

(The `discount` and `fuse` functions are those defined in section 6.7.) Output:

```
textbook evidence after discounting: [18/25, 0, 7/25]
forum evidence after discounting:    [0, 2/5, 3/5]
fused confidence: [54/89, 14/89, 21/89]
projected probability (a = 1/2): 129/178
```

The Claim is "Java's `ArrayList.remove(int)` shifts subsequent elements to the left". A textbook the DLA trusts highly on Java (0.9, 0, 0.1) supports it with a strong passage (0.8, 0, 0.2). A forum post from a source of middling, uncertain reliability (0.5, 0.1, 0.4) disputes it (0, 0.8, 0.2). After discounting, the textbook's contribution is (0.72, 0, 0.28) and the forum's is (0, 0.4, 0.6): the forum's strong refutation has been heavily weakened by low trust in its source. Fused, confidence is about (0.607, 0.157, 0.236), projected 0.725. The Claim is fairly well supported, the dissent is recorded and visible, and an explanation record lists both items, their sources, the trust opinions applied and the events behind them.

If the forum post had included a runnable demonstration, its Method (direct experiment) would carry higher method trust than an unsupported assertion, its evidence opinion would be stronger, and the outcome could reverse. In fact, running a short test would be a sensible discovery step: the opinion's 0.236 of uncertainty and the presence of dissent together make a cheap investigation worthwhile (Chapter 7).

## 6.9 Trust failure and recovery

Trust can be wrong. A trusted source can make a serious error, be compromised, or turn out to have been unreliable all along. SCN-06 follows two such cases in detail; this section explains why the architecture can handle them.

**A trusted source turns out wrong.** Suppose a widely used tutorial site, trusted highly by `dla.pat-01` on Python, is found to have taught a subtly wrong account of default argument evaluation for years. The DLA records negative evidence on the site (with β weighting, trust falls quickly). More importantly, provenance lets it find everything the site contributed: every Evidence item whose source is the site, every Claim that evidence supports, every Belief resting on those Claims, and every learner-model Claim whose evidence included explanations derived from them. Each is queued for review on the agenda. This is reason maintenance in Doyle's sense (Chapter 2, section 2.4.2), and it is only possible because attribution was never discarded (ANTI-08).

Recovery is gradual. The site's trust does not return to its former level after a correction, because evidence counts remember the failure and α < β. It can be rebuilt by sustained good performance, and trust in the site's other domains is affected only through the domain graph's transfer discount.

**A coordinated low-trust flood.** Suppose fifty new accounts, with no history, begin asserting in a community the DLA supports that a particular deprecated library is the recommended approach. Each account's trust is (0, 0, 1). Their assertions are evidence, but discounted by trust in their sources, each contributes almost nothing to confidence. Their sheer number does not help them: discounting by full uncertainty leaves each item's contribution as uncertainty, and fusing uncertainty with uncertainty produces uncertainty. Meanwhile reflection-service, monitoring the pattern of incoming proposals, notices a sudden concentration of similar Claims from new sources and flags it for the human reviewer, who can freeze learning (`LearningFrozen`) while it is examined.

## 6.10 Trust-gated learning and Tay

The second case leads to one of the DLA's binding safety decisions. In 2016 Microsoft launched Tay, a chatbot with a mechanism that learned from repeated user input. Coordinated users flooded it with inflammatory content within hours, and it was withdrawn roughly sixteen hours after launch. The modelling-the-self work identifies the failure precisely: it was not a technical malfunction but a compilation mechanism (repeated exposure updating a rule base) with no distinction between legitimate and adversarial repetition.

The DLA's answer, adopted as ADR-014, is not to remove learning from interaction but to **gate** it. Any update learned from repeated exposure (new Claims accepted from interaction, community vocabulary adopted, behavioural patterns compiled) is weighted by current trust in its sources. Updates from low-trust or zero-history sources are weighted down relative to updates from established, trusted sources. Combined with a **bootstrapping phase** of curated, vetted interaction that establishes a baseline of knowledge, trust and self-model content before any open exposure, this gives the DLA something to weigh a coordinated flood against, rather than nothing.

The modelling-the-self work is clear about the limits, and so is the DLA. Trust gating makes a good-faith instance robust against accidental and coordinated corruption. It does not make the design immune to a bad-faith implementation that omits the gate. It mitigates and does not eliminate the risk. That is why it is accompanied by monitoring of learning rate and content with thresholds for automatic throttling or human review, and by the reviewer's ability to freeze learning without stopping responses and to roll back to a checkpoint (ADD chapter 11, `02-architecture/11-security-privacy-safety-audit.md`).

Trust-gated learning is also where the separation of trust from confidence pays off most directly. If trust and confidence were merged, a flood of assertions would raise confidence simply through volume. Because confidence is computed from evidence discounted by trust, volume from untrusted sources yields uncertainty, not belief.

## 6.11 Summary of consequences

| Decision | Consequence | Reference |
|---|---|---|
| Trust and confidence are separate | Separate computations, records and displays; trust enters confidence only through discounting | ADR-003; ADD chapter 7 |
| No global scores | Trust keyed by (trustor, trustee, domain, facet); no per-entity score anywhere | ANTI-04; Ontology chapter 4 |
| Uncertainty kept separate | "No history" and "balanced history" trigger different actions | Section 6.7.2 |
| Domain graph | Transfer between related domains with discount; direct evidence preferred | Ontology chapter 4 |
| Facets | Decisions name the facet they depend on | ADD chapter 7 |
| Asymmetric update and decay | α < β; half-life per classification and domain | ADD chapter 7 |
| Opinions with evidence counts in version 1 | Cold start explicit, interpretable, exact replay; embeddings deferred | ADR-012; ADR-018 |
| Discounting and fusion | Trust degrades across hops; independent evidence pooled; no double counting | ADD chapter 7 |
| Explanation records | Every trust and confidence value traceable to events | AP3 |
| Trust-gated learning with bootstrapping | Floods from untrusted sources yield uncertainty; reviewer can freeze and roll back | ADR-014; ANTI-14 |
