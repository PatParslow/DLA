# ADR-008: Communities as inferred, dynamic patterns

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

Learning is social, and much of what the DLA should know about a learner concerns the groups they learn with. The obvious way to represent groups in software is as lists: a module's enrolment, a channel's members, a team roster. Lists are what institutional systems provide and what user interfaces show.

The communities that matter for learning are rarely the lists. On a first-year programming module of 120 students, the enrolment list is a formal declaration. The group of a dozen students who actually help each other through the weekly exercises is something else: it includes two second-year students who are not enrolled, excludes most of the enrolment, formed in the third week, developed its own vocabulary ("the null dance" for a particular debugging routine), has members who explain and members who mostly ask, and will probably dissolve after the exam. Some of its members only read the discussion and never post. By the end of term, a few of them have moved from asking questions to answering them, which is the trajectory Lave and Wenger (1991) described as legitimate peripheral participation and which the DLA should notice and support.

Wenger (1998) characterises a Community of Practice by a shared domain, joint engagement and a shared repertoire of practice. None of these is a list property. The folksonomological reification work describes communities and their vocabularies as emergent: meaning and roles arise from many participants' acts, roles are composites enacted in context, and "transient ad hoc communities are formed, do their jobs, and are dissolved". It also warns that suggestion-driven convergence can narrow a community's view, so a community's consensus is not automatically reliable.

Grouping people also carries risk. A wrong grouping leads to wrong inferences about individuals and can lead to unwanted disclosure within the group, since community-class elements may be shared among members.

## Problem

How does the DLA represent communities, membership and change in communities over time?

## Options considered

**Option A: declared groups with membership lists.** Communities are created by administrators or imported from institutional systems; members are added and removed. This is simple, matches institutional data, needs no inference and makes disclosure boundaries crisp.

**Option B: user-created groups with self-declared membership.** People create and join groups themselves, as on social platforms. This respects people's own sense of belonging, is easy to understand and avoids the DLA making inferences about people.

**Option C: inferred Communities with graded Participation.** Communities are detected from patterns of interaction, shared objects and tools, vocabulary convergence, mutual trust, role differentiation and persistence. Membership is graded Participation with a mode (observer, peripheral, contributor, practitioner, recognised expert), an opinion and evidence. Communities have phases and can merge, split and dissolve. Declared structures are kept separately as Organisations with `member_of` Relationships.

## Decision

The DLA adopts **option C**, specified in [Ontology chapter 6, sections 6.6 and 6.7](../04-ontology/06-models-identity-community.md) and realised by community-service ([ADD chapter 9](../02-architecture/09-identity-learner-community.md); Volume 7).

- A **Community** is an inferred pattern with labels, domain, practices, repertoire, norms, a detection basis (explanation record), a cohesion opinion, a phase (`emerging`, `active`, `declining`, `dissolved`) and an `is_cop` opinion computed from domain coherence, engagement and repertoire.
- **Detection** computes signals over sliding windows from Activity and Relationship events. A candidate becomes `CommunityProposed` when it persists for at least three weekly windows with at least three participants, and is accepted as `CommunityDetected` with an explanation record. Detection is deliberately conservative.
- **Participation** is a specialised Relationship with mode, mode opinion, signals, trajectory and self-reported mode. There is no member/non-member boundary; observers are participants.
- **Declared groups** (enrolments, departments) are Organisations with `member_of`; they inform but do not define Communities.
- Changes are events: `CommunityRevised` (including merges and splits with predecessor and successor links), `CommunityDissolved`, `ParticipationRevised`. Dissolution ends a community's active life without deleting it.

## Consequences

**Positive.** The study group above is representable as it is: its emergence in week three, its non-enrolled members, its vocabulary, its explainers and askers, its lurkers as observers, the movement of some members inward, and its dissolution after the exam. The DLA can notice that a learner recognised by peers as a good explainer does not self-identify as one, and can help newcomers move from the periphery. Community trust can be held separately from trust in members, so a community's consensus is weighed by how well it has checked out against independent evidence.

**Storage and events.** Detection consumes Activity and Relationship history over windows and produces signal values, candidates, explanation records and Participation relations with trajectories. This is a substantial projection and a steady stream of `ParticipationRevised` events.

**Trust.** Mutual trust is a detection signal and Participation mode uses others' modelled trust in the participant. Trust gating applies to community vocabulary and norm detection, so a coordinated group of new accounts cannot manufacture a community's repertoire (ADR-014).

**Privacy.** Inferring that someone belongs to a group is personal data processing. Participation is `personal` unless the community is open and the person has agreed otherwise; community-class disclosure applies only to elements the policy marks as such. Conservative thresholds reduce wrong groupings, and learners can see and contest their Participation in the open learner model (ADR-017).

**Interaction.** The DLA can speak about communities with appropriate hedging ("you seem to be one of the people others in the Tuesday group come to about recursion") and can support a Community of Practice as explorer, ethnographer or technology steward under its norms.

**Federation.** Communities span DLAs: a reading group's own DLA (`dla.reading-cop-01`) may hold a richer model of it than any member's DLA. Exchanging community models requires selective disclosure (Volume 7).

**Reasoning and performance.** Community detection over a weighted interaction graph is the most expensive social-layer computation. It runs per window, not per event, and its cost must be benchmarked at increasing numbers of participants and activities.

**Implementation effort.** High: signal computation, detection, phase rules, mode inference, explanation records, and careful threshold tuning. Detection quality is hard to evaluate without ground truth; reviewer inspection and learners' contests are the main correction mechanisms.

**Negative.** Inferred communities will sometimes be wrong. Detection thresholds trade missed groups against invented ones, and without ground truth the error rate is hard to measure; a wrong grouping is a statement about real people that they may find intrusive or mistaken. Detection lags reality by at least one window, so a group that forms quickly is modelled late and a dissolved group lingers until its signals decay. Explaining a detection to a learner ("you share vocabulary and mutual trust with these people") is harder than showing a list they joined, and institutions used to managing groups by enrolment gain no administrative control over what the DLA treats as a community.

**Neutral.** Declared structures do not disappear. Modules, cohorts and clubs remain Organisations with `member_of` Relationships, and are used for what they are: institutional facts, and one detection signal among several. They are simply not taken to be Communities.

## Rejected alternatives

**Option A** was rejected because lists represent declarations, not communities. They miss non-enrolled participants, include people who never take part, have no phases, no roles, no vocabulary and no trajectory, and cannot represent observers as participants. A DLA built on lists would mistake the module's enrolment for its community (ANTI-05).

**Option B** was rejected as the primary representation because self-declared membership captures intention, not practice: people join groups they never take part in and take part in groups they never join. The DLA keeps people's own view as `self_reported` mode and as testimony evidence, and compares it with what their participation shows.

## Compliance

1. **No membership lists.** Schema review confirms that Community has no member list field, and grep finds no code that stores Community membership outside Participation relations.
2. **Detection basis.** Every `CommunityDetected` has an explanation record listing signals and values above thresholds.
3. **Graded participation.** Every Participation has a mode, a mode opinion and an explanation record; tests confirm an entity that only reads is inferred as an observer, not omitted.
4. **Dissolution is an event.** A test reduces a community's signals below thresholds for the closure period and confirms `CommunityDissolved` with the element and its history still queryable.
5. **Gated vocabulary.** A test injects label usages from many unknown sources and confirms they do not reach Concept or repertoire thresholds.

## Related

- **Principles:** AP1, AP7, AP11.
- **Requirements areas:** COM, IDN, PRV, FED.
- **ADRs:** ADR-003 (community trust), ADR-014 (gated vocabulary), ADR-017 (participation is contestable), ADR-016.
- **Anti-patterns:** ANTI-05 static communities, ANTI-14 ungated learning.

## Notes since acceptance

*2026-12-08.*
- Community detection runs per observation context (Volume 7, chapter 5, section 5.2; DLA-COM-017), so a person can belong to communities in different settings.
- A hybrid this record did not consider, in which declared groups seed or label inferred communities, is open question OQ-14 (ADD chapter 14).
