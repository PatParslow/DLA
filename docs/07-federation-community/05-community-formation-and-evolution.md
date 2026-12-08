# Chapter 5: Community Formation and Evolution

This chapter describes how communities come into existence in a DLA's models, how they change, how they merge, split and dissolve, and how a community that spans several DLAs is modelled when no DLA sees all of it. The Ontology defines the Community and Participation kinds (Ontology chapter 6, sections 6.6 and 6.7) and the ADD defines the runtime that detects them (ADD chapter 9, section 9.5). This chapter takes both as given and works through what they mean in practice: what each detection signal measures, how it is computed from events, what the numbers look like for a real group, and what each step changes in storage, trust, privacy and federation.

## 5.1 Communities are found, not founded

A Community in the DLA is an inferred pattern of participation among people and DLAs around shared practices, language and goals (glossary). It is never created by someone typing a list of members. The reason is the one Ontology chapter 6, section 6.6.1 gives: a module's enrolment list is a declaration about who is entitled to be somewhere; the community of students who actually help each other through the module is a pattern in what they do, partly inside the enrolment and partly outside it. The DLA represents the declaration as an Organisation with `member_of` Relationships and the pattern as a Community with graded Participation. Treating the declaration as the community is anti-pattern ANTI-05 (static communities), and ADR-008 records the decision to infer communities instead.

Three consequences shape everything else in this chapter.

**A community has a history before the DLA names it.** People interact for weeks before the pattern is strong enough to detect. Detection is therefore retrospective: when the community-service records `CommunityDetected`, the explanation record cites the windows of evidence that preceded it, and the Community's participants' trajectories start from the first window in which their signals appeared, not from the detection event.

**A community's boundary is graded.** Participation has a mode and an opinion (Ontology chapter 6, section 6.7), not a yes or no. Someone who reads a group's discussions for a month is an observer participant; someone who answered half the group's questions last term and has gone quiet is a contributor whose recurrence signal is falling. The community-service never has to decide who is "in".

**Detection is conservative.** A spurious community groups people wrongly. That leads to wrong inferences (Ama's study habits attributed to a group they are not part of) and to unwanted disclosure within the group (`community`-class material shown to people who should not see it). The thresholds below are set so that the DLA is slow to declare a community and quick to notice that one is fading.

### 5.1.1 Preconditions: consent and agreement

The community-service observes only what it is allowed to observe. Observing a community channel (a module forum, a reading group's discussion space) requires both the owner's configuration and the community's agreement, for example terms that tell participants the DLA observes the channel (ADD chapter 9, section 9.5.4). Personal participation (a Participation element for an identified person, with a mode and a trajectory) is recorded only for consenting principals. Everyone else appears in aggregate or under a pseudonymous node identifier: the community model can say "five regular contributors, two of whom answer most questions" without building a personal model of anyone who has not agreed to one.

In the examples that follow, the first-year programming learners Ama, Chen and Dara, and three further learners written here as p4, p5 and (later) Eli, are principals of `dla.pat-01` who consented to community modelling at enrolment (ADD chapter 9, section 9.1). Forum participants who are not principals appear as pseudonymous nodes n1, n2 and so on. The pseudonymous identifiers are local to the window computation and are not Person elements.

## 5.2 The detection pipeline

The community-service works in weekly windows (configurable). At the end of each window the agenda-service dispatches a detection item (`AgendaItemDispatched` routed to the community-service), and the community-service runs the pipeline of ADD chapter 9, section 9.5.2 over the events of that window.

**Figure 5.1: The weekly detection pipeline.**

```mermaid
flowchart LR
    E[Window events:<br/>ActivityStarted / ActivityEnded,<br/>ParticipationObserved,<br/>RelationshipChanged responds_to,<br/>label assignments] --> G[Build interaction graph<br/>edge weights]
    E --> V[Vocabulary profiles<br/>trust-gated]
    E --> R[Role enactment<br/>evidence]
    G --> C[Cluster<br/>deterministic modularity]
    C --> M[Match clusters to<br/>existing Communities]
    M -->|matched| U[Update signals,<br/>cohesion, phase]
    M -->|unmatched| K[Candidate,<br/>count recurrences]
    K -->|3 windows, 3+ participants| D[CommunityProposed,<br/>CommunityDetected]
    U --> P[ParticipationRevised<br/>per participant]
    V --> U
    R --> P
    R -->|role evidence| I[identity-service:<br/>RoleInferred]
```

The figure shows the flow for one window. Events from the window feed three computations: the interaction graph (which drives clustering), vocabulary profiles (which feed repertoire and Community-of-Practice assessment) and role enactment evidence (which feeds participation modes and, through the identity-service, identity strands). Clusters are matched against Communities the DLA already holds. A matched cluster updates its Community; an unmatched cluster becomes or advances a candidate, and a candidate that persists becomes a Community. Every step that produces a state change does so through an event owned by the community-service, with an explanation record (Ontology chapter 1, section 1.9). The sections below take each step in turn.

**One graph per observation context.** The pipeline runs separately for each observation context: an observed channel or recurring activity series, each under its own community agreement (section 5.1.1), which is the `channel_consent` every detection records. The module forum is one context, and a lab group's shared channel is another. People belong to several communities at once, and they usually do so in different settings. Running detection per context lets a person be a member of a study group in the forum and of a lab crew in the lab, with no clustering method that allows overlap. Within one context, modularity still assigns each person to one cluster per window, and overlap there is open question OQ-04 (ADD chapter 14). Communities detected in different contexts are separate Communities. Their shared members are visible through their Participations, and they are never treated as a split or a merge of one another.

### 5.2.1 Where the evidence comes from

Every signal is computed from events already in the log; the community-service needs no data of its own.

| Evidence | Events | What it contributes |
|----------|--------|---------------------|
| Who did something together | `ActivityStarted`, `ActivityEnded` (Activity subject, object, tools, community) | co-participation, shared objects, shared tools |
| Who answered whom | `RelationshipChanged` creating `responds_to` between utterances or Activities | interaction counts |
| Observed participation in channels | `ParticipationObserved` (from channel adapters, ADD chapter 13, section 13.8) | contribution and attendance per participant |
| What words people used | label assignments on elements (Volume 5, chapter 2, Label and LabelAssignment) | vocabulary profiles |
| Who credits, asks and defers to whom | `shared_with` Relationships with the `credited` attribute, `responds_to` patterns, modelled trust (Ontology chapter 4, section 4.5.4) | recognition, mutual trust |
| Inferred roles | role enactment evidence, `RoleInferred` | role differentiation |

Because the inputs are events, replaying the log reproduces every window's computation exactly. Clustering is deterministic given ordered input (ADD chapter 9, section 9.5.2), and the order is fixed: nodes are sorted by element identifier (or, for pseudonymous nodes, by the order of first appearance in the window's events), and ties are broken by the lower identifier.

## 5.3 The detection signals in depth

The Ontology names seven signals (Ontology chapter 6, section 6.6.2). Three of them build the interaction graph's edge weights (ADD chapter 9, section 9.5.1); three are properties of a cluster that the community-service evaluates once clusters exist; persistence is a property across windows. All values are exact rationals, normalised to the range 0 to 1, and every threshold below is a default held in the community rule store (ADD chapter 5, section 5.9), revisable by a policy event and recorded in every explanation record that uses it.

### 5.3.1 Interaction density

**What it measures.** How much two participants actually engage with each other in the window: replies, joint Activities, reviews of each other's work.

**How it is computed.** For each pair `(i, j)`, count the window's `responds_to` Relationships between their contributions in either direction, plus the Activities in which both were subjects. The count is normalised against a reference of 6 interactions a week, above which a pair counts as fully dense:

```
density(i, j) = min(1, count(i, j) / 6)
```

The reference matters. Without a cap, one prolific pair could dominate the graph and make every other tie look negligible; with it, a pair that interacts daily counts the same as one that interacts six times, which is what "they are clearly working together" means.

### 5.3.2 Shared objects

**What it measures.** Whether two participants are directed at the same things: the same Goals, Concepts, assignments or Resources. In activity-theory terms (Ontology chapter 2, section 2.3), it compares the objects of their Activities.

**How it is computed.** The Jaccard similarity of the two participants' object sets in the window: the number of objects they share divided by the number either has.

```
objects(i, j) = |O_i ∩ O_j| / |O_i ∪ O_j|
```

Two students working on the same assignment and the same two Concepts score 1; one revising recursion and one revising sorting score 0, however often they talk.

### 5.3.3 Shared tools

**What it measures.** Whether two participants use the same channels and instruments: the forum, the lab sessions, the same visualiser, the same revision sheet. Shared tools are weak evidence alone (everyone uses the module forum) and useful in combination, because the activity-theory revision in the folksonomological reification work places tools at the centre of community activity: there would be no community "without the tools".

**How it is computed.** Jaccard similarity of tool sets, like shared objects.

### 5.3.4 The edge weight

The three pairwise signals are combined into one edge weight, with interaction counting for half because it is direct evidence of engagement, and objects and tools sharing the other half:

```
w(i, j) = 1/2 · density(i, j) + 1/4 · objects(i, j) + 1/4 · tools(i, j)
```

Edges exist only between pairs with at least one interaction in the window. Shared objects and tools alone never create an edge: two students who never speak but are both enrolled on the module are not a community, however similar their activity. Edges with `w < 1/8` are dropped as noise.

### 5.3.5 Vocabulary convergence

**What it measures.** Whether the participants are coming to use the same words for the same things beyond what the domain alone would predict. Converging vocabulary is the visible trace of a community's shared repertoire (Wenger, 1998) and of its consensual reality, "the (often implicit) ontology produced through multi-agent collaboration" (folksonomological reification work).

**How it is computed.** For a cluster, the community-service takes every label used by its participants in the window and computes the share of label mass that falls on labels used by at least half of the participants, minus the same share computed over the whole domain's label usage in the DLA (the base rate). Each use counts with the gating weight `g` of the participant who used it (Ontology chapter 4, section 4.9), not as 1:

```
convergence = shared_label_mass / total_label_mass − base_rate(domain)
```

Gating is required here because vocabulary is something the DLA learns from: a community's converged labels become candidate Concepts and community vocabulary (Ontology chapter 2, section 2.1.4.2), so a flood of new accounts using one phrase must not be able to manufacture a "community vocabulary".

This has a visible consequence early in a cohort's life. In the first weeks of a module, the DLA has little trust history with new students, so many of them have `g` near 0 and the vocabulary signal is weak however consistently they use a phrase. Interaction density, shared objects and shared tools are not gated, because they are observations of behaviour, not contributions to learned knowledge. A community can therefore be detected from its interaction pattern before its vocabulary registers, and its repertoire is recognised later as trust in its members accumulates. That ordering is deliberate: it is better to recognise that a group exists and wait to learn its words than to learn words from a group that may not be what it seems.

**Worked numbers.** In week 7, the study group's members used the phrase "print the boundary" (adding output at loop edges to find off-by-one errors) 14 times. Weighted by gating weights Ama 0.35, Chen 0.48, Dara 0.30, p4 0.12 and p5 0.0, and given who used it how often (Ama 4, Chen 5, Dara 3, p4 1, p5 1), its gated mass is `4·0.35 + 5·0.48 + 3·0.30 + 1·0.12 + 1·0 = 4.82`. The cluster's total gated label mass that week was 17.4, of which 9.1 fell on labels used by at least half of the participants: a shared share of 0.523. The base rate for the `programming` domain across the DLA's other learners is 0.31, so convergence is 0.213. The community rule store treats convergence above 0.15 as evidence of a forming repertoire, so week 7 counts.

### 5.3.6 Mutual trust

**What it measures.** Whether participants rely on each other in the cluster's domain, as shown by modelled trust between them (Ontology chapter 4, section 4.5.4): whose explanations a person follows, whose finds they re-share with credit.

**How it is computed.** The share of ordered participant pairs `(i, j)` for which the DLA's modelled trust of `i` in `j`, in the cluster's domain, has `b ≥ 0.5`. Modelled trust is `personal` and is used only inside the community model; it is never disclosed and never feeds the DLA's own evidence weighting.

### 5.3.7 Role differentiation

**What it measures.** Whether participants enact complementary roles: askers and explainers, explorers and reviewers, writers and editors. A group in which everyone does the same thing is a crowd; a group whose members take different parts in a shared practice is starting to be a community.

**How it is computed.** From the role enactment evidence of the window (section 5.4.3), the share of participants who enact a role whose complement is also enacted in the cluster. The complement pairs are rules in the community store (`asker` with `peer explainer`, `explorer` with `reviewer`, `writer` with `editor`, `novice` with `mentor`).

### 5.3.8 Persistence

**What it measures.** Whether the pattern recurs. One busy week before a deadline does not make a community.

**How it is computed.** A candidate's recurrence count is the number of consecutive windows in which a cluster matched it (section 5.3.10). A candidate not matched for two consecutive windows is dropped; its history remains in the log, but it no longer accumulates.

### 5.3.9 Clustering one window: worked numbers

Week 3 of the autumn term. The window contains interactions among the five study-group learners and two non-principal forum participants, n1 and n2, who are revising for an exam. The pair counts, objects and tools are:

| Pair | Interactions | Objects in common / either | Tools in common / either |
|------|-------------|------------------------------|---------------------------|
| Ama–Chen | 7 | 3/3 | 3/3 |
| Ama–Dara | 4 | 2/3 | 2/3 |
| Chen–Dara | 5 | 2/3 | 2/3 |
| Chen–p4 | 3 | 2/3 | 2/3 |
| Dara–p5 | 2 | 2/2 | 2/2 |
| p4–p5 | 2 | 1/3 | 1/3 |
| Ama–p4 | 1 | 2/3 | 2/3 |
| p5–n1 | 1 | 1/3 | 1/2 |
| n1–n2 | 5 | 1/3 | 1/2 |
| Chen–n2 | 1 | 0/5 | 1/4 |

The following program computes the edge weights of section 5.3.4 exactly, then clusters the graph by greedy modularity agglomeration: starting from singletons, it repeatedly applies the merge of two clusters that most increases weighted modularity, breaking ties by the lower cluster label, and stops when no merge increases it. Weighted modularity is `Q = (1/2m) Σ_ij [w_ij − k_i·k_j/(2m)] δ(c_i, c_j)`, where `k_i` is the sum of node `i`'s edge weights and `2m` the sum of all degrees.

```patlang
# One weekly window of community detection: edge weights, then deterministic
# greedy modularity agglomeration (exact rationals throughout).
let names = ["ama", "chen", "dara", "p4", "p5", "n1", "n2"]
let objects = [["asg2", "recursion", "linked-lists"], ["asg2", "linked-lists", "recursion"],
               ["asg2", "recursion"], ["asg2", "linked-lists"], ["asg2", "recursion"],
               ["asg2", "exam-revision"], ["exam-revision", "sorting"]]
let tools = [["forum", "labs", "repl"], ["forum", "labs", "repl"], ["forum", "labs"],
             ["forum", "repl"], ["forum", "labs"], ["forum"], ["forum", "revision-sheet"]]
# Interactions in the window: [i, j, count]
let pairs = [[0, 1, 7], [0, 2, 4], [1, 2, 5], [1, 3, 3], [2, 4, 2], [3, 4, 2],
             [0, 3, 1], [4, 5, 1], [5, 6, 5], [1, 6, 1]]

make a function called has takes xs, v returns found
  let i = 0
  while i < list_len(xs) do
    if xs[i] == v then
      return true
    end
    let i = i + 1
  end
  return false
end

make a function called jaccard takes a, b returns j
  let inter = 0
  let i = 0
  while i < list_len(a) do
    if has(b, a[i]) then
      let inter = inter + 1
    end
    let i = i + 1
  end
  return inter / (list_len(a) + list_len(b) - inter)
end

make a function called density takes c returns d
  if c >= 6 then
    return 1
  end
  return c / 6
end

# Edge weights: 1/2 density + 1/4 shared objects + 1/4 shared tools.
let n = list_len(names)
let w = []
let i = 0
while i < n do
  let row = []
  let j = 0
  while j < n do
    let row = list_push(row, 0)
    let j = j + 1
  end
  let w = list_push(w, row)
  let i = i + 1
end
let k = 0
while k < list_len(pairs) do
  let a = pairs[k][0]
  let b = pairs[k][1]
  let x = density(pairs[k][2]) / 2 + jaccard(objects[a], objects[b]) / 4 + jaccard(tools[a], tools[b]) / 4
  print("w(" + names[a] + "," + names[b] + ") = " + to_s(x))
  let w = list_set(w, a, list_set(w[a], b, x))
  let w = list_set(w, b, list_set(w[b], a, x))
  let k = k + 1
end

# Weighted modularity of a partition given as a cluster label per node.
make a function called modularity takes w, lab, n returns q
  let deg = []
  let two_m = 0
  let i = 0
  while i < n do
    let d = 0
    let j = 0
    while j < n do
      let d = d + w[i][j]
      let j = j + 1
    end
    let deg = list_push(deg, d)
    let two_m = two_m + d
    let i = i + 1
  end
  let q = 0
  let i = 0
  while i < n do
    let j = 0
    while j < n do
      if lab[i] == lab[j] then
        let q = q + w[i][j] - deg[i] * deg[j] / two_m
      end
      let j = j + 1
    end
    let i = i + 1
  end
  return q / two_m
end

# Greedy agglomeration: start with singletons; repeatedly apply the merge of two
# clusters with the largest gain, ties broken by lowest cluster labels; stop when
# no merge increases modularity.
let lab = [0, 1, 2, 3, 4, 5, 6]
let going = true
while going do
  let base = modularity(w, lab, n)
  let best_gain = 0
  let best_a = -1
  let best_b = -1
  let a = 0
  while a < n do
    let b = a + 1
    while b < n do
      if has(lab, a) and has(lab, b) then
        let trial = []
        let t = 0
        while t < n do
          if lab[t] == b then
            let trial = list_push(trial, a)
          else
            let trial = list_push(trial, lab[t])
          end
          let t = t + 1
        end
        let gain = modularity(w, trial, n) - base
        if gain > best_gain then
          let best_gain = gain
          let best_a = a
          let best_b = b
        end
      end
      let b = b + 1
    end
    let a = a + 1
  end
  if best_a < 0 then
    let going = false
  else
    let t = 0
    while t < n do
      if lab[t] == best_b then
        let lab = list_set(lab, t, best_a)
      end
      let t = t + 1
    end
  end
end

let out = ""
let i = 0
while i < n do
  let out = out + names[i] + ":" + to_s(lab[i]) + " "
  let i = i + 1
end
print("clusters " + out)
print("Q(found) = " + to_s(modularity(w, lab, n)))
print("Q(all one cluster) = " + to_s(modularity(w, [0, 0, 0, 0, 0, 0, 0], n)))
print("Q(study group split in two) = " + to_s(modularity(w, [0, 0, 0, 3, 3, 5, 5], n)))
print("Q(group of five + pair) = " + to_s(modularity(w, [0, 0, 0, 0, 0, 5, 5], n)))
```

Run with `D:\PatLang\self_hosting\build\v2_interp.exe detect.patlang < /dev/null` from Git Bash, it prints:

```
w(ama,chen) = 1
w(ama,dara) = 2/3
w(chen,dara) = 3/4
w(chen,p4) = 7/12
w(dara,p5) = 2/3
w(p4,p5) = 1/3
w(ama,p4) = 5/12
w(p5,n1) = 7/24
w(n1,n2) = 5/8
w(chen,n2) = 7/48
clusters ama:0 chen:0 dara:0 p4:0 p5:4 n1:4 n2:4 
Q(found) = 25839/138338
Q(all one cluster) = 0
Q(study group split in two) = 23113/138338
Q(group of five + pair) = 24999/138338
```

In decimals, the found partition has modularity 0.187: two clusters, {Ama, Chen, Dara, p4} and {p5, n1, n2}. Three things in the output deserve comment.

First, the strongest ties are the obvious ones: Ama and Chen (weight 1, seven interactions and identical objects and tools), Chen and Dara (0.75), Ama and Dara (0.667). The weakest edge, Chen–n2 at 0.146, survives the noise floor of 1/8 but contributes almost nothing.

Second, p5 lands with the exam-revision pair rather than with the study group. The partition that a reader might expect, all five learners together with n1 and n2 apart, scores 0.181, slightly lower. In this window p5's ties are split: two interactions with Dara, two with p4, one with n1, and the n1–n2 pair is tight. A single window's partition is a hard assignment, and p5 sits on a boundary. This is exactly why one window decides nothing about anyone: Participation is inferred from each person's own signals across windows (section 5.4), and a candidate becomes a Community only after persistence (section 5.3.8). Whether p5 is part of the study group is a question the next windows answer. (Methods that allow overlapping communities would represent p5's position directly; ADD chapter 14, OQ-04 leaves that choice open.)

Third, the computation is deterministic. The same window, replayed, produces the same weights, the same merge order and the same clusters, because the arithmetic is exact and every tie is broken by a fixed order. Floating-point modularity, by contrast, can tie-break differently on two machines and give different communities on replay.

The program is an illustration, not the production algorithm: the greedy search recomputes modularity from scratch for every trial merge, which costs roughly the cube of the node count per merge step and is fine for seven nodes and nothing like fine for three hundred. The community-service needs an incremental implementation (gains updated per merge from per-cluster degree sums), benchmarked on synthetic windows at four or more sizes before deployment at the reference scale of up to 300 observed people (ADD chapter 4, section 4.3; ADD chapter 9, section 9.5.1). PatLang has no graph-analysis library providing deterministic weighted modularity clustering, so the community-service implements it itself (GAP-15).

### 5.3.10 Candidates, matching and detection

After clustering, each cluster with at least three participants and an internal weight share of at least 1/2 (the share of its members' total edge weight that falls inside the cluster) is a candidate pattern. For the week-3 clusters, the study-group cluster's internal share is `328/383 ≈ 0.856` and the revision cluster's is `88/143 ≈ 0.615`; both qualify.

Each candidate pattern is then matched against existing Communities and earlier candidates. A match requires participant overlap (Jaccard similarity of participant sets) of at least 1/2 and domain similarity (Jaccard similarity of the clusters' object Concepts, with descendants in the concept graph counted as matching their ancestors) of at least 1/2. When several match, the one with the highest overlap wins, ties broken by identifier.

**Table 5.1: The study group's first five windows.**

| Window | Cluster | Matched to | Recurrence | Event |
|--------|---------|------------|------------|-------|
| Week 1 | {Ama, Chen, Dara} | none | candidate c1, 1 | none |
| Week 2 | {Ama, Chen, Dara, p4} | c1 (overlap 3/4) | c1, 2 | none |
| Week 3 | {Ama, Chen, Dara, p4}; {p5, n1, n2} | c1 (overlap 1); new candidate c2 | c1, 3; c2, 1 | `CommunityProposed`, `CommunityDetected` for c1 |
| Week 4 | {Ama, Chen, Dara, p4, p5} | the new Community (overlap 4/5) | persistent | `CommunityRevised` (signals), `ParticipationRevised` for p5 |
| Week 5 | {Ama, Chen, Dara, p4, p5} | the Community | persistent | c2 unmatched for two windows, dropped |

In week 3, candidate c1 has persisted for three consecutive windows with at least three participants, the thresholds of Ontology chapter 6, section 6.6.2. The community-service emits `CommunityProposed` and then accepts it as `CommunityDetected`, creating Community `dla.pat-01/community/0000019904` in `phase: emerging`, with an explanation record listing the three windows, their clusters, edge weights and internal shares, and the thresholds applied.

The Community's initial **cohesion** opinion is computed from the windows as evidence: each window in which the pattern was matched is one unit of positive evidence, each window in which an established pattern was expected but not matched is one unit of negative evidence. Three matched windows give `r = 3`, `s = 0`, and with `W = 2`, cohesion `(3/5, 0, 2/5) = (0.600, 0, 0.400)`, ignoring decay for clarity. After eight windows with seven matches, it would be `(7/10, 1/10, 2/10)`, again before decay. Cohesion decays like any evidence-based opinion, at the `volatile` rate for community state (`k = 0.99` a day, so `0.99⁷ ≈ 0.932` per weekly window; Ontology chapter 1, section 1.5.2); with decay, the week-3 cohesion is `(0.583, 0, 0.417)`. Decay means that a community that stops recurring loses certainty before it loses belief.

In week 4, p5 interacts mostly with the group, the cluster includes them, and the community-service records their first Participation. The revision pair n1 and n2 do not recur as a cluster with p5, candidate c2 lapses after week 5, and nothing about n1 or n2 was ever recorded except within the window computations and the aggregate community statistics.

## 5.4 What detection records

### 5.4.1 The Community element

The Community created by `CommunityDetected` carries the fields of Ontology chapter 6, section 6.6. At detection:

| Field | Value at week 3 |
|-------|-----------------|
| `labels` | none yet (the group has not named itself); later "the Tuesday group", attributed to Dara, who first used it |
| `domain` | Concepts `programming` > `recursion`, `linked-lists` |
| `practices` | none yet |
| `repertoire` | none yet (vocabulary convergence below threshold) |
| `norms` | none yet |
| `detection_basis` | explanation record: windows 1–3, clusters, weights, thresholds |
| `cohesion` | `(0.600, 0, 0.400)` before decay; `(0.583, 0, 0.417)` with it |
| `phase` | `emerging` |
| `related_organisations` | the module's Organisation (participants overlap its enrolment) |
| `is_cop` | `(0, 0, 1)`: no evidence yet (Chapter 6, section 6.1.3) |
| disclosure | `community` |

**Consequences.** *Storage:* one Community element and its projection in the community-service; the window computations themselves are not stored as elements, only their results and explanation records. *Events:* `CommunityProposed`, `CommunityDetected`, then one `ParticipationRevised` per consenting participant (the first `ParticipationRevised` for a participant creates their Participation element, using the `@self:participation` placeholder of Volume 5, chapter 1). *Trust:* nothing changes in trust; detection does not imply that the members trust each other. *Privacy:* the Community is `community`-class, so community-level descriptions may be shown to its participants and shared with a community hub under an agreement (Chapter 3, section 3.2), while each Participation is `personal` to its participant. *Interaction:* each participant can see, in their open learner model, that the DLA thinks they participate in "a group working on recursion and linked lists with Chen and Dara", with the evidence, and can contest it (ADR-017). *Reasoning:* Community-level Gaps (for example a misconception several members share) become possible, with the Community as the Gap's `owner_model` (Ontology chapter 5).

### 5.4.2 Participation at detection

For each consenting participant, the community-service computes the five participation signals of Ontology chapter 6, section 6.7.1 over the windows so far and assigns a mode by the rules in the community store. At week 3, Chen answers most of the group's questions and is assigned `contributor` with mode opinion `(2/5, 1/5, 2/5) = (0.400, 0.200, 0.400)` (three windows, two consistent with `contributor` and one not, so `r = 2`, `s = 1`: thin evidence); Ama and Dara are `peripheral`; p4 is `peripheral`; p5 has no Participation until week 4. Chapter 6, section 6.3 works through mode inference in detail.

### 5.4.3 Role enactment and identity strands

The window's role enactment evidence (Chen explaining linked-list insertion three times, each explanation taken up; Ama asking and then re-sharing Chen's explanation with credit) is passed to the identity-service, which records `RoleInferred` and maintains identity strands: an `enacts_role` Relationship between Chen and the Role `peer explainer`, scoped to the new Community, with its own opinion and `recognised_by` Ama and Dara (Ontology chapter 6, section 6.4.1). The community-service owns the Community and Participation; the identity-service owns Roles and strands (ADD chapter 5, Table 5.2). The division matters for federation: a learner's strands are part of their learner model and travel only under their grant, while the community's description travels under the community's agreement.

## 5.5 Evolution

A detected Community changes every window. The changes are of five kinds, each recorded by events the community-service or another owner emits.

### 5.5.1 Phase

Phase is recomputed each window from the signal trend (Ontology chapter 6, section 6.6.3). The rules in the community store, with their defaults:

| Transition | Rule |
|------------|------|
| `emerging` → `active` | persistence of at least 6 windows; role differentiation at least 1/3; at least one repertoire element (a converged label or a norm) recorded |
| `active` → `declining` | the community's mean internal edge weight has fallen in each of 3 consecutive windows, and by at least a quarter in total |
| `declining` → `active` (revival) | mean internal edge weight back above its level at the start of the decline for 2 consecutive windows |
| `declining` → `dissolved` | the pattern below detection thresholds (no matching cluster meeting the candidate rules) for 6 consecutive windows, not counting declared breaks (section 5.7.2) |

Each phase change is a `CommunityRevised` event whose explanation record shows the signal series that triggered it. The study group became `active` in week 8, when it had persisted for 8 windows, Chen and Ama were enacting the complementary `peer explainer` and `asker` roles, and "print the boundary" had been recorded as a converged label.

### 5.5.2 Repertoire and norms

Repertoire grows as vocabulary converges and as shared artefacts appear. A converged label becomes community vocabulary when its gated convergence has exceeded the threshold in 3 windows; the community-service then proposes a Concept if the label does not already map to one (`ConceptProposed` to the model-service, Ontology chapter 2, section 2.1.4.2) and records the label in the Community's `repertoire`. Shared artefacts (the group's pull-request checklist) are Resources the model-service records when ingested; the community-service links them to the repertoire.

Norms are Claims of modality `norm` with the community as claimant, detected from repeated corrective behaviour ("please post the error message, not a screenshot", said by three members to newcomers) and, like vocabulary, trust-gated. Norms enter the Community's `norms` field and become the `rules` of its Activities.

Attribution is kept throughout. When one member objects that the checklist is "Dara's checklist, not ours", the attribution on the checklist Resource is corrected to Dara as author, and the community's repertoire records that the group uses Dara's checklist, which is a different and more accurate statement.

### 5.5.3 Consensual reality: the community's Stances

As members take positions on Claims, the community acquires Stances of its own. A Community Stance is computed from members' Stances on the Claim, each weighted by the member's participation in the community and by the DLA's trust in them in the Claim's domain, and fused (Rationale chapter 5, section 5.13). Its uncertainty is low for Claims at the core of the community's interest, where many members have taken well-supported positions, and high at the periphery, which is the paper's observation that peripheral symbols are vague and core ones well defined, expressed in the opinion itself.

A Community Stance is never presented as truth. The study group may converge on the misconception that assigning one object variable to another copies the object. The community's Stance is then `accept` on that Claim; the DLA's own Belief is `reject`; the divergence is a community-level Gap, and the obvious Method is `peer-discussion` (ADD chapter 8, section 8.3.5), raised carefully through the interaction-service under the community's norms.

The catalogue assigns Stances held by the DLA to the reflection-service and Stances held by persons to the identity-service, but assigns no owner to Stances held by a Community. Because a Community Stance is a derived part of the community model, this volume treats the community-service as its owner, receiving `StanceProposed` events whose holder is a Community; the README's Additions record the proposal.

### 5.5.4 Goals

A community may adopt Goals of its own ("work through the extra exercises before the exam"), owned by the Community (Ontology chapter 5). Community Goals are proposed from the community's own statements and adopted by the goal-service (`GoalAdopted`). They give the DLA's agenda a way to support the community's enterprise rather than only its individual members' goals, and they end with the community: a Goal whose owner Community dissolves is reviewed and normally abandoned (`GoalAbandoned`) or, if it was achieved, satisfied.

### 5.5.5 Membership drift

Participants arrive and leave without any event that says so. A new participant appears when their signals first place them in the community's matched cluster, and their Participation starts at whatever mode their signals support, usually `observer` or `peripheral`. A departing participant's signals fade; their mode moves outwards and eventually their Participation is closed (`valid_to` set) when signals have been absent for the closure period, by default 8 windows (Ontology chapter 7, section 7.8). The participant's trajectory remains in their learner model's history, and the strands scoped to the community gain an `until`.

## 5.6 Cross-DLA communities

A community is a pattern of participation, and nothing restricts it to people who use the same DLA (Rationale chapter 9, section 9.11.1). When Ben, whose DLA is `dla.ben-01`, starts attending the study group's Tuesday sessions, the study group spans two DLAs. When the trust-research reading group has members using several personal DLAs and an organiser-operated hub, `dla.reading-cop-01`, it spans many. This section describes how each DLA models such a community from what it can see, and how a community hub produces an aggregate view only with consent. It realises the P7 acceptance criterion that "a community spanning two DLAs is modelled by each from its own partial view, and an aggregate view is produced only with participants' consent" (ADD chapter 13, section 13.9).

### 5.6.1 Partial views

Each DLA runs its own community-service over its own log. It sees what its principals do, what it observes in channels it has agreement to observe, and what peers have disclosed to it. Its Community element for a shared community is its own, with its own identifier, its own detection basis and its own opinions. There is no shared Community element and no community log; the community exists in each DLA's model as that DLA's partial view.

**Table 5.2: Partial views of the study group after Ben joins.**

| What is known | `dla.pat-01` | `dla.ben-01` |
|---------------|--------------|--------------|
| Community element | `dla.pat-01/community/0000019904`, `active` | `dla.ben-01/community/0000063015`, `emerging` (detected in Ben's third week) |
| Principals in the community | Ama, Chen, Dara, p4, p5 (personal Participation each) | Ben (personal Participation) |
| Other participants | Ben, as a non-principal: counted in aggregate ("one further regular participant") | five further participants in aggregate |
| Interaction graph | full for its principals' interactions; Ben's interactions only as seen from its principals' side | Ben's interactions in full; others only as seen from Ben's side |
| Vocabulary | the group's converged labels, gated by trust in its principals | Ben's usage; group labels as Ben encounters them, gated by trust in their users as `dla.ben-01` knows them (mostly unknown, so low) |
| Community Stances | from its five principals' Stances | from Ben's Stance alone; high uncertainty |

The two views differ, and the difference is information, not error. `dla.pat-01` has a richer view of the community because most of its participants are its principals. `dla.ben-01` has a thinner view but knows Ben's side in detail, including, perhaps, that Ben finds the group's pace too fast, which `dla.pat-01` has no way to know.

**Consequences of partial views.** Each DLA's community model is correct about what it represents and explicit about what it does not: every aggregate count of non-principals carries the qualification of how it was observed. Neither DLA tries to complete its view by inference about people who are not its principals, because that would build personal models of non-consenting people (ADD chapter 11, Table 11.1, "Inference about people beyond consent"). If one DLA goes offline, the other's model is unaffected. When a community hub exists, members continue with their partial views while it is unavailable (Chapter 1, section 1.6.2).

### 5.6.2 Aligning views without sharing people

Two DLAs that federate can learn that their Community elements describe the same community without disclosing anyone's participation. Community-level descriptions are `community`-class: a DLA may share them with a peer under an agreement that covers the community (Chapter 3, section 3.2). `dla.pat-01` and `dla.ben-01` exchange, under their agreement, the community's domain Concepts, its labels and the content hashes of its repertoire Claims. Each records a `same_as` Relationship between its own Community and the other's Community identifier (a foreign reference, used as in Chapter 1, section 1.4.2 for Concepts), with an opinion based on how well domain and repertoire match and on the fact, known to each from its own principal, that its principal attends the same sessions. Neither learns who else the other's principals are.

Once aligned, Claims about the community from the peer (its norms, its repertoire) can be offered and weighed like any federated Claims: attributed to the community or to the peer, discounted by trust in the peer, and never adopted wholesale.

### 5.6.3 The community hub DLA

A community hub DLA serves a community rather than an individual (Chapter 1, section 1.5). Its principals are the community's organisers; its models are mainly the community model, the community's Goals and a knowledge model of the community's domain. It aggregates, with consent, what members' DLAs can tell it.

The trust-research reading group has fourteen regular attendees. Rowan operates `dla.reading-cop-01` for the group, which has agreed that the hub observes its discussion channel. Nine of the fourteen use personal DLAs that federate with the hub, among them `dla.pat-01` (for Pat) and `dla.ben-01` (for Ben); six of those nine people have granted participation summaries to the hub, with purpose `community-statistics` and granularity `summary` (Chapter 3, section 3.3).

The hub builds its community model from two sources, kept separate:

- **Its own channel observations**, with the group's agreement: the interaction graph of the discussion channel, in which every participant who is not one of the hub's principals is a pseudonymous node. From these it computes community-level signals (cohesion, phase, vocabulary convergence, role differentiation in aggregate) and aggregate participation ("four regular contributors, two of whom answer most questions").
- **Participation summaries from members' DLAs**, under grants. Each `participation.summary` message (Chapter 4, section 4.3.7) carries one consenting principal's mode, roles and activity-count band for a window, under the pairwise pseudonym the member DLA uses with the hub (Chapter 7, section 7.2.3). The hub's federation-gateway turns each into a `ParticipationObserved` observation with `origin = federated`, which its community-service uses to maintain a Participation for that pseudonymous Person.

The two sources describe overlapping people, and the hub cannot link them: the pairwise pseudonym in a summary is unrelated to the channel handle, by design. If the hub added a channel-observed participant and a summary-reported participant into the same count, it could count one person twice. The hub therefore never adds across sources. Each statistic it computes says which source it uses: "contributors observed in the channel: 4" or "consenting members reporting practitioner mode: 3". A person who wants their channel identity and their DLA-reported participation joined can do so by consent (Chapter 7, section 7.2.4); until then the hub treats them as two descriptions.

**Why summaries rather than raw evidence.** A member DLA could in principle send the hub every Activity its principal took part in. It sends a mode, a list of roles and a band ("6–10 activities") instead, because the hub's purpose (a community model and community statistics) needs no more, and minimum sufficient disclosure is a principle of every disclosure decision (Chapter 3, section 3.1). The member DLA's policy-service chooses the coarsest granularity that serves the stated purpose.

**What the hub gives back.** The hub returns to members community-level descriptions (the group's vocabulary, norms, reading list, the Concepts it works on) as `community`-class Claims attributed to the community or to the hub, and statistics about people released with a minimum cohort of 5 and differential privacy under a per-term budget (Chapter 3, sections 3.5.3 and 3.8.1; `statistic.release`, Chapter 4, section 4.3.7). A member DLA records these as Claims whose claimant is the hub, weighs them by its trust in the hub as a source on the community's practice, and uses them to enrich its own community model. It never receives, and never infers, the participation of other identifiable members.

**Worked example.** At the end of the autumn term, the hub's community model of the reading group shows:

| Element | Value | Basis |
|---------|-------|-------|
| `phase` | `active` | channel signals, 11 windows |
| `cohesion` | `(0.786, 0.071, 0.143)` | `r = 11`, `s = 1` from channel windows, before decay |
| `is_cop` | `(0.571, 0.143, 0.286)` | `r = 4`, `s = 1` by the rule of Chapter 6, section 6.1.3, before decay |
| Repertoire | "attested trust", "path discount", "the Jøsang table" (a shared crib sheet of subjective-logic operators) | gated channel vocabulary |
| Consenting members by mode | 1 recognised expert, 2 practitioners, 2 contributors, 1 peripheral | 6 summaries |
| Channel participants by observed contribution band | 4 regular, 6 occasional, 4 read-only | channel observations |

When the hub releases "consenting members holding the Stance that propagated trust needs no path-length discount: 6 (two-sided geometric, `α = 3/5`)", it releases a noisy count over its consenting cohort only, spends `ε = ln(5/3)` of the term's budget, and records the noise draw in its own log (Chapter 3, section 3.8.1). Pat's DLA receives the statistic, records it as a Claim with the hub as claimant, and can use it to decide whether a reading on path discounting would help Pat's next session, without learning whether Pat's fellow members are among the six.

### 5.6.4 When members leave or withdraw

A member who revokes their participation grant (`DisclosureRevoked`) stops future summaries; the revocation notice (Chapter 3, section 3.3.2) asks the hub to delete the summaries it holds under that grant. The hub's community-service removes that pseudonymous Participation's contribution from every statistic computed after the revocation, and the hub's privacy budget accounting continues to include the releases already made, since released noise cannot be withdrawn. A member who leaves the community altogether simply stops appearing; the hub's view of the community changes through the ordinary evolution of section 5.5. If a member's DLA ends its federation agreement with the hub (`peer.goodbye`), the same grant-terms deletion applies (Chapter 2, section 2.9).

## 5.7 Merges, splits and dissolution

### 5.7.1 Merges and splits

Communities divide and combine. The folksonomological reification work anticipated "a culture where transient ad hoc communities are formed, do their jobs, and are dissolved", and Ontology chapter 6, section 6.6.3 represents merges and splits explicitly so that such histories can be told.

**Split.** A Community splits when its matched clusters divide into two persistent clusters: for 3 consecutive windows, the community's participants fall into two clusters each of which would qualify as a candidate (at least three participants, internal share at least 1/2), and neither matches the community on its own with overlap above 3/4. The larger part (by participant count, ties by total internal weight) continues the existing Community element. The smaller part becomes a new Community, created by a `CommunityDetected` event with a `predecessor` link to the original, caused by the `CommunityRevised` event that records the split on the original, which gains a `successor` link to the new one. Participations in the smaller part are closed in the original community and opened in the successor, each new Participation referring to its predecessor so that the participant's trajectory continues across the split. A split into more than two parts takes one `CommunityDetected` per new part (Volume 5, chapters 1 and 6).

**Worked example of a split.** In spring, the reading group's channel shows two persistent clusters for three windows: one around the calculus of trust and subjective logic (nine participants), one around learning-science readings on spaced and retrieval practice (five participants), with an overlap of two people who attend both. The hub records a split: the larger group continues as the reading group; the learning-science group becomes a new Community with a `predecessor` link. Its repertoire starts as the subset of the reading group's repertoire its members use, and its vocabulary diverges thereafter. The two people in both keep Participations in both communities, which is a boundary trajectory in Wenger's sense (Chapter 6, section 6.3.3).

**Merge.** Two Communities merge when their matched clusters coincide: for 3 consecutive windows, a single cluster contains more than 2/3 of each Community's current participants. (Coverage of each Community, rather than the Jaccard overlap used for ordinary matching, is the right measure here, because the merged cluster is necessarily larger than either Community.) The Community with more participants (ties: the older) continues; the other moves to phase `dissolved` by a `CommunityRevised` event that gives it a `successor` link to the continuing Community, which records a `predecessor` link in turn. The successor link is what distinguishes absorption from an ending: a dissolved Community with a successor has not stopped practising, it has continued under another element, and trajectories and reports follow the link. Its Participations are closed and re-opened in the continuing Community with predecessor references, so trajectories are not lost.

**Worked example of a merge.** In the second year, the original Tuesday study group and the department's coding club begin meeting together for a project; over three windows a single cluster of eleven participants contains 5 of the study group's 7 current participants (5/7) and 9 of the coding club's 11 (9/11), three people being in both. The coding club, larger and older, continues; the study group's element closes with a successor link. Ama's trajectory shows: observer (study group, week 1) → peripheral → contributor → practitioner (study group, spring) → practitioner (coding club, from the merge). Ama's identity strand "peer explainer in the Tuesday group" is closed with `until` and a new strand "peer explainer in the coding club" begins, and the identity review records the narrative of the change (Ontology chapter 6, section 6.4.2).

**Consequences of merges and splits.** *Storage:* elements are never deleted or renamed; history is a chain of predecessor and successor links. *Events:* `CommunityRevised` with the links and an explanation record of the overlap evidence; `ParticipationRevised` for closed and reopened Participations. *Privacy:* a split can change who may see `community`-class material. Material associated with the original community remains associated with it; the successor's members who were in the original keep their access to what they had, and the new community's material is visible to its own participants only. A merge widens the audience of the absorbed community's `community` material to the continuing community's participants, so the community-service flags a merge to the community's organisers (where the community has a hub or organisers known to the DLA) before re-associating `community`-class elements, and re-associates them only with the organisers' agreement. *Federation:* a hub announces merges and splits to member DLAs in its community descriptions, and member DLAs update their `same_as` alignments; until they do, their partial views may describe a community the hub regards as merged, which is harmless.

### 5.7.2 Dissolution

A Community dissolves when its pattern stops recurring for a sustained period: by default, 6 consecutive windows in which no cluster meets the candidate rules and matches it (section 5.5.1). Dissolution is recorded by `CommunityDissolved`. It is an event in the community's life, not a deletion: the Community element remains, with its history, repertoire, norms and Stances as they were at the end.

**Declared breaks.** A reading group that pauses for the summer vacation, or a study group between terms, would otherwise dissolve after six quiet weeks and be "detected" again as a new community in October. Where a Community is related to an Organisation with a calendar (a module, a term structure), windows that fall in declared breaks are not counted towards dissolution or decline. The break calendar is policy held by the policy-service; a community with no related Organisation can have breaks declared by its organisers through a hub, or by the owner.

**What dissolution changes.**

- *Participation:* open Participations in the dissolved community are closed with `valid_to` at the dissolution window. Trajectories end with an outbound or closing entry.
- *Identity:* identity strands scoped to the community gain an `until`. They remain part of each person's identity history: having been the peer explainer of a group that has finished its work is part of who Chen is.
- *Goals:* Goals owned by the community are reviewed; achieved ones are satisfied, others abandoned with the dissolution as reason.
- *Knowledge:* Claims with the community as claimant remain. A dissolved community's norms are no longer applied to new Activities, but its converged Claims and its Stances remain evidence of what the group thought, attributed and dated.
- *Retention:* the Community element and its descriptions follow the retention rules for their classification (Ontology chapter 7, section 7.10). Personal Participation follows each participant's learner model retention and is erased with the learner's data on request.
- *Federation:* a hub that dissolves its community, or whose community dissolves, sends a final community description and stops accepting participation summaries for it; grants whose `conditions` tie them to the community ("only while I participate in the study group") lapse.

**Worked example of dissolution.** For the second-term group project, Ama, Chen and Dara form a project team, detected in week 14 (`emerging`), `active` from week 17. The project deadline is in week 22. The team's mean internal edge weight falls from 0.71 in week 22 to 0.48, 0.22 and 0.09 in weeks 23, 24 and 25; by week 25 it has fallen in three consecutive windows and by more than a quarter, so the team moves to `declining`. From week 25 to week 30 no cluster matching the team qualifies as a candidate; at the end of week 30, after six such windows, the community-service records `CommunityDissolved`. The team's Goal "submit the project by week 22" was satisfied in week 22 (`GoalSatisfied`); the strands "reviewer in the project team" (Dara) and "integrator in the project team" (Chen) close with `until` week 30. The team's checklist, which it adapted from Dara's study-group checklist, remains in the knowledge model with its attribution chain. When, a year later, Chen joins a new project team, the DLA can point out that Chen has done the integrator role before, from the dissolved team's history.

### 5.7.3 Revival and recurrence

A declining community whose signals recover returns to `active` (revival). A dissolved community never revives as the same element: if the same people start working together again after dissolution, a new candidate forms and, if it persists, becomes a new Community. The community-service then proposes a `same_as`-style continuity link: the new Community's explanation record notes the dissolved predecessor with which it shares at least half its participants and domain, and records a `predecessor` link so that history connects. This keeps the rule simple (dissolution is final for an element) while letting the model say "this is the same group, back for another term".

## 5.8 Consequences across the architecture

| Concern | Consequence of inferred, evolving communities |
|---------|-----------------------------------------------|
| Storage | Community and Participation elements, never deleted; predecessor and successor chains; window computations recomputed on replay, never stored as elements |
| Events | `CommunityProposed`, `CommunityDetected`, `CommunityRevised`, `CommunityDissolved`, `ParticipationRevised` from the community-service; `RoleInferred` and strand revisions from the identity-service; `ConceptProposed` for converged vocabulary |
| Trust | Vocabulary, norms and Community Stances are trust-gated; interaction signals are not; mutual trust between members is modelled trust, never the DLA's own |
| Privacy | Personal Participation only for consenting principals; non-principals in aggregate or pseudonymous form; `community`-class descriptions; merges flagged before widening audiences |
| Interaction | Participants see and contest their participation and the community model; the interaction-service supports communities only within their norms (Chapter 6) |
| Federation | Each DLA keeps its own partial view; views align by `same_as` on community-level descriptions; hubs aggregate only under grants, keep sources separate, and release statistics with a minimum cohort and differential privacy |
| Reasoning | Community-level Gaps, Goals and Stances; divergence between a community's Stance and the DLA's Belief is a Gap, never a correction imposed on the community |

## 5.9 Summary

A Community is detected from the pattern of what people do, not declared from a list. Each week, for each observation context, the community-service builds an interaction graph whose edge weights combine interaction density with shared objects and tools, clusters it deterministically by modularity, matches clusters to existing Communities, and turns a pattern that persists for three windows with at least three participants into a Community with an explanation record. Vocabulary, norms and Community Stances are learned only through trust gating, so a community's interaction pattern can be recognised before its repertoire is. Communities change phase by rule, grow a repertoire and norms, merge and split with predecessor and successor links that keep every trajectory intact, and dissolve after sustained quiet, leaving their history in place. A community that spans DLAs is modelled by each DLA from its own partial view; views align through community-level descriptions; and a community hub aggregates only what members' grants allow, keeps channel observations and member summaries apart so that no one is counted twice, and gives back community descriptions and privacy-protected statistics, never anyone's individual participation.
