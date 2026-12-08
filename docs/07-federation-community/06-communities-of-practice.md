# Chapter 6: Communities of Practice

Chapter 5 described how any community is detected and how it evolves. This chapter is about one kind of community, the Community of Practice, and about what a DLA does once it has evidence that a community is one. It covers how Community-of-Practice character is assessed, legitimate peripheral participation and the participation modes and trajectories through which the DLA models it, how expertise is recognised, the roles the DLA itself takes in a Community of Practice and the limits on each, mentorship, newcomer support, and the measures that stop the DLA's own suggestions from narrowing the practice it is supporting. The chapter ends with a worked example that follows the first-year programming group of Chapter 5 from week 4 to week 18.

## 6.1 Domain, community and practice

Wenger's study of insurance claims processors (Wenger, 1998) characterised a community of practice by three dimensions: **mutual engagement** (members interact in the course of their practice), **joint enterprise** (members negotiate what they are doing and what counts as doing it well) and **shared repertoire** (routines, words, tools, stories and concepts that carry the practice and that newcomers must learn). Later work on stewarding technology for communities restates the same idea as three elements that every community of practice combines: a **domain** of shared interest, a **community** of people who engage with each other in it, and a **practice** they develop together (Wenger, White and Smith, 2009). The glossary and the Ontology use the second formulation (Ontology chapter 6, section 6.6.4): a Community is a Community of Practice to the degree that it shows a shared domain, joint engagement and a shared practice.

The words "to the degree" matter. A Community of Practice is not a different kind of element. It is a Community whose `is_cop` opinion is well supported. A study group that meets to finish an assignment and then disperses may show engagement and a domain but never develop a practice of its own; a reading group that has met for three years, has its own crib sheets and in-jokes and teaches each new member how to read a paper the group's way, is a Community of Practice by any measure. Most real groups lie between, and move.

### 6.1.1 What the DLA observes for each element

**Domain.** A shared domain shows as concentration of a community's Activities on a region of the concept graph. The community-service measures **domain coherence** as the share of the community's Activities in a window whose objects (Goals, Concepts, Resources) fall within the community's `domain` Concepts or their descendants. A study group whose sessions are 90% about recursion, linked lists and the assignments that use them has a coherent domain; a friendship group that talks about programming a quarter of the time does not.

**Community.** Engagement shows in the interaction graph and in role structure. The community-service measures **engagement** as the average of two normalised quantities: the community's mean internal edge weight (Chapter 5, section 5.3.4), divided by 1/2 and capped at 1, and its role differentiation (Chapter 5, section 5.3.7). Both halves are needed. Dense interaction among people who all do the same thing is a crowd; differentiated roles among people who rarely interact are an organisation chart.

**Practice.** A shared practice shows as repertoire: vocabulary convergence beyond the domain's base rate (Chapter 5, section 5.3.5), shared artefacts (checklists, crib sheets, worked examples the group returns to) and norms. The community-service measures **repertoire** as the average of gated vocabulary convergence divided by 0.3 and capped at 1, and a shared-artefact score (the share of the community's recent Activities that use at least one Resource in its `repertoire`). Because convergence is trust-gated, repertoire cannot be manufactured by a flood of low-trust participants repeating a phrase (Ontology chapter 4, section 4.9). Repertoire is convergence *within* the community, beyond the domain's base rate. A course topic labelled across a whole forum by students and staff, such as "sealed interfaces" (Volume 5, chapter 4, `ConceptProposed` at seq 20741), may enter the DLA's concept graph without being any community's repertoire. It counts towards a community's repertoire only if the community's own use of it converges beyond that base rate.

Joint enterprise, Wenger's negotiation of what the community is for, is not measured separately. It shows indirectly: in community Goals adopted from members' statements (Chapter 5, section 5.5.4), in norms that express what good work is, and in Community Stances on norm and definition Claims. The DLA does not try to score negotiation itself, because what it could observe (agreement statistics) would reward conformity rather than negotiation.

### 6.1.2 Why the three are combined by their weakest

A community has Community-of-Practice character only if all three elements are present. High engagement cannot compensate for the absence of a domain, and a rich vocabulary cannot compensate for members who never engage with each other. The window assessment therefore uses the minimum of the three scores, not their average.

### 6.1.3 Computing `is_cop`: worked numbers

Each window, after detection and matching (Chapter 5, section 5.3.10), the community-service computes domain coherence `D`, engagement `E` and repertoire `P` for each Community, and records one unit of evidence about its Community-of-Practice character:

- positive (`r + 1`) if `min(D, E, P) ≥ 1/2`;
- negative (`s + 1`) if `min(D, E, P) < 1/4`;
- nothing if the minimum lies between, because the window is not decisive either way.

`is_cop` is the opinion from these counts with `W = 2` (Ontology chapter 1, section 1.4.2), decayed at the `volatile` rate for community state (Ontology chapter 1, section 1.5.2: `k = 0.99` a day, about 0.932 per weekly window). Table 6.1 shows the undecayed values, for clarity; the last column gives the decayed values, and decay does not change any threshold decision below. The rule produces an opinion that says how much evidence there is, not only what it suggests: a group observed for two decisive windows has high uncertainty whatever those windows showed.

**Table 6.1: The study group's Community-of-Practice evidence, weeks 4 to 12.**

| Week | `D` | `E` | `P` | min | Evidence | `is_cop` after the window | with decay |
|------|-----|-----|-----|-----|----------|---------------------------|------------|
| 4 | 0.90 | 0.55 | 0.05 | 0.05 | negative | (0, 1/3, 2/3) | (0, 0.333, 0.667) |
| 5 | 0.88 | 0.58 | 0.12 | 0.12 | negative | (0, 1/2, 1/2) | (0, 0.491, 0.509) |
| 6 | 0.85 | 0.60 | 0.35 | 0.35 | none | (0, 1/2, 1/2) | (0, 0.474, 0.526) |
| 7 | 0.86 | 0.62 | 0.71 | 0.62 | positive | (1/5, 2/5, 2/5) | (0.214, 0.359, 0.427) |
| 8 | 0.87 | 0.66 | 0.74 | 0.66 | positive | (1/3, 1/3, 1/3) | (0.352, 0.285, 0.364) |
| 9 | 0.84 | 0.48 | 0.60 | 0.48 | none | (1/3, 1/3, 1/3) | (0.342, 0.277, 0.380) |
| 10 | 0.88 | 0.63 | 0.66 | 0.63 | positive | (3/7, 2/7, 2/7) | (0.444, 0.225, 0.331) |
| 11 | 0.89 | 0.67 | 0.70 | 0.67 | positive | (1/2, 1/4, 1/4) | (0.517, 0.187, 0.296) |
| 12 | 0.90 | 0.69 | 0.73 | 0.69 | positive | (5/9, 2/9, 2/9) | (0.572, 0.159, 0.269) |

The pattern is typical. Domain coherence is high from the start, because the group formed around one assignment. Engagement is moderate and rising. Repertoire is the late element: in weeks 4 and 5 the group has no vocabulary of its own that passes trust gating, partly because the DLA has little trust history with new students (Chapter 5, section 5.3.5), and those windows count against Community-of-Practice character. In week 7 "print the boundary" converges and the group starts using Dara's checklist, and from then on the windows are positive except week 9, when Eli joins and engagement dips while the group absorbs a newcomer.

By week 12 `is_cop` is `(5/9, 2/9, 2/9) ≈ (0.556, 0.222, 0.222)` before decay and `(0.572, 0.159, 0.269)` with it. The community rule store's default threshold for Community-of-Practice support behaviours (ADD chapter 9, section 9.6) is `b ≥ 1/2` and `u ≤ 1/3`, stated on belief and uncertainty separately as the Ontology requires for consequential decisions (Ontology chapter 1, section 1.5.7). Week 12 passes; week 11, at `(1/2, 1/4, 1/4)` (decayed `(0.517, 0.187, 0.296)`), also passes, and week 10, at `b = 3/7` (decayed `b = 0.444`), does not. The support behaviours of sections 6.5 to 6.8 are therefore enabled from week 11, and each enablement is recorded in the explanation record of the `CommunityRevised` event that changed `is_cop`.

**Consequences.** *Storage:* `is_cop` is a field of the Community with evidence counts and an explanation record per window. *Events:* `CommunityRevised` when `is_cop` changes materially. *Trust:* repertoire evidence is gated, so `is_cop` cannot be inflated by untrusted input. *Interaction:* the community's members can see, in the community model view, that the DLA thinks their group has developed a shared practice, with the evidence (their converged vocabulary, their checklist), and can contest it like any community-model element. *Federation:* `is_cop` is a community-level description and may be shared with a hub under an agreement covering the community (Chapter 3, section 3.2); a hub computes its own from its own observations and never adopts a member DLA's figure (Chapter 5, section 5.6.3).

## 6.2 Legitimate peripheral participation

Lave and Wenger (1991) described how newcomers become members of communities of practice through **legitimate peripheral participation**: participation that is recognised as a valid form of membership (legitimate), that begins at the edge of the practice with tasks that are real but lower in risk and complexity (peripheral), and through which learning happens by taking part rather than by instruction separated from practice (participation). Their cases were apprenticeships (midwives, tailors, quartermasters, butchers) and Alcoholics Anonymous; the folksonomological reification work noted the online analogue in the old advice to "lurk", to read a forum's posts and not contribute "until you were familiar with the way the group operated".

Each of the three words has a consequence for the DLA's design.

**Legitimate.** Peripheral participation is participation. An observer who reads every thread and never posts is in a real and important relationship with the community, and the DLA records it as a Participation with mode `observer`, not as absence (Ontology chapter 6, section 6.7.2). Treating observers as non-members would make the DLA blind to exactly the people its newcomer support exists for. It also matters for how people are described: the open learner model presents Eli's first weeks as "you have been following the Tuesday group's discussions", not as "you have not contributed".

**Peripheral.** Newcomers need ways in that are real but low in risk. The DLA can recognise such tasks in a community's activity (a short function that needs reviewing, a question in the newcomer's area of competence that has gone unanswered, a reading the group has not yet summarised) because it models both the community's work and, for its principals, their competence. Section 6.7 describes how it offers them.

**Participation.** Learning in a community of practice is the formation of an identity in relation to the community (Wenger, 1998), which is the same idea, from another tradition, as the folksonomological reification work's identity strands. The DLA records the movement from periphery towards the centre as a trajectory of Participation modes and as identity strands, and it treats that movement, not any position, as the thing that matters.

## 6.3 Participation modes and trajectories

### 6.3.1 The five signals

The community-service infers each consenting participant's mode from five signals (Ontology chapter 6, section 6.7.1). Each is normalised to the range 0 to 1 per window, with these defaults from the community rule store:

| Signal | Computed as | What it captures |
|--------|-------------|------------------|
| Trust `T` | mean belief mass of others' modelled trust in the participant in the community's domain (Ontology chapter 4, section 4.5.4), over members who hold any | how far other members rely on the participant |
| Participation `Pa` | share of the last 4 windows in which the participant was active in the community | recurrence and continuity |
| Interaction `I` | distinct interaction partners in the window divided by the number of other participants, capped at 1 | breadth of engagement |
| Contribution `C` | contributions in the window (posts that are not questions, answers, reviews, artefacts added) divided by the community's median per participant, capped at 1 | substantive production |
| Recognition `R` | recognition acts in the last 4 windows (credited by others, sought out by name, deferred to on a question) divided by 4, capped at 1 | whether the community treats the participant as a source |

Recognition acts are counted from the log: a `shared_with` Relationship with `credited` naming the participant, a question addressed to them by name, a thread in which another member defers ("Chen would know"). One correction applies, following the rule in ADD chapter 7, section 7.6.1: a recognition act whose causation chain reaches a `ResponseDelivered` event in which the DLA suggested that member as a person to ask counts as an echo of the DLA's suggestion, not as independent recognition, and contributes nothing to `R`. Without that rule, every time the DLA pointed a newcomer to Chen, Chen's recognition would rise, and the DLA would in effect be appointing experts. A contribution the participant makes after a DLA suggestion (Eli reviewing a function the DLA pointed them to) does count towards `C`: the work is the participant's own, and only the claim that the community independently recognised someone is undermined by the DLA's prompting.

### 6.3.2 The mode rules

Mode is assigned by the first rule, from the top, whose conditions hold:

| Mode | Conditions (defaults) |
|------|-----------------------|
| `recognised-expert` | all `practitioner` conditions, and `R ≥ 3/4` and `T ≥ 7/10` |
| `practitioner` | all `contributor` conditions, and `T ≥ 1/2`, `R ≥ 1/4`, and the participant enacts a role whose complement is present in the community |
| `contributor` | `C ≥ 1/2`, `Pa ≥ 3/4` and `I ≥ 3/10` |
| `peripheral` | `C ≥ 1/10` |
| `observer` | active in the window (reading, attending) with `C < 1/10` |

The mode opinion is computed from the windows since the mode last changed: each window whose signals satisfy the assigned mode's conditions is one unit of positive evidence, each that does not is one negative unit, with `W = 2`. A `ParticipationRevised` event is emitted when the mode changes, or when the mode opinion's projected probability changes by more than 0.1 (ADD chapter 9, section 9.5.3). The participant's own testimony enters as `self_reported` and, where it differs from the inferred mode, is shown beside it rather than overridden; a contest is evidence like any other (ADR-017).

**Worked example: Eli.** Eli, a learner of `dla.pat-01` in the same module, starts reading the study group's thread in week 9.

| Week | `T` | `Pa` | `I` | `C` | `R` | Mode | Mode opinion | Note |
|------|-----|------|-----|-----|-----|------|--------------|------|
| 9 | 0 | 1/4 | 0 | 0 | 0 | observer | (1/3, 0, 2/3) | first Participation |
| 10 | 0 | 1/2 | 0 | 0.05 | 0 | observer | (1/2, 0, 1/2) | the DLA offers a peripheral task (section 6.7) |
| 11 | 0.10 | 3/4 | 1/5 | 0.20 | 0 | peripheral | (1/3, 0, 2/3) | Eli reviews a short function; Dara replies |
| 13 | 0.25 | 1 | 1/5 | 0.40 | 1/4 | peripheral | (3/5, 0, 2/5) | Ama credits Eli's catch of an off-by-one error |
| 15 | 0.35 | 1 | 2/5 | 0.60 | 1/4 | contributor | (1/3, 0, 2/3) | regular answers on arrays |
| 18 | 0.45 | 1 | 3/5 | 0.90 | 1/2 | contributor | (2/3, 0, 1/3) | not yet practitioner: `T < 1/2` |

The trajectory `observer (week 9) → peripheral (week 11) → contributor (week 15)` is recorded in the Participation's `trajectory` field and in the sequence of `ParticipationRevised` events. In week 18, Eli contributes as much as anyone and is recognised by two members, but the group's members do not yet rely on Eli's judgement in the domain (`T = 0.45`); the rules keep Eli at `contributor`. Whether that is right is for the evidence to settle over the following weeks. The DLA does not promote anyone for effort.

**Consequences.** *Storage:* Participation elements with signals, mode, trajectory and mode opinion; personal to the participant. *Events:* `ParticipationRevised`; role evidence to the identity-service. *Trust:* `T` uses modelled trust between members, never the DLA's own trust in the participant, which keeps the community's view of a person separate from the DLA's own (Ontology chapter 4, section 4.5.4). *Privacy:* participation is `personal`; it is shared with a hub only under the participant's grant, at summary granularity (Chapter 5, section 5.6.3), and never shown to other members as a ranking (Chapter 3, section 3.6). *Interaction:* Eli sees their trajectory and the evidence for each step, phrased as description, and can contest any of it.

### 6.3.3 Trajectories

Wenger (1998) distinguishes kinds of trajectory, and the participation history makes each visible (Rationale chapter 9, section 9.5.3):

- **Peripheral**: participation that stays at the edge and never leads to full membership, yet matters to the person's identity. A learner who reads the reading group's discussions for a year to follow the field has a peripheral trajectory; it is legitimate and may be exactly what they want.
- **Inbound**: a newcomer moving towards full participation, as Eli is.
- **Insider**: a full participant whose identity continues to develop as the practice changes. Chen, after the group adopts new tooling, moves from peer explainer in linked lists to the person who knows the debugger.
- **Boundary**: sustained participation in two or more communities with brokering between them. The two people in both the reading group and its learning-science offshoot (Chapter 5, section 5.7.1) have boundary trajectories, and the folksonomological reification work's Ambassador role, carrying content between communities, is their characteristic role.
- **Outbound**: participation leading out of a community, as when a learner finishes the module. An outbound trajectory is not a failure.

The community-service labels a trajectory by rules over the mode sequence and concurrent Participations (inbound: mode rising over at least 3 windows from `observer` or `peripheral`; boundary: `contributor` or higher in two Communities for at least 6 windows with brokering evidence; and so on). The labels are descriptions for the open learner model and for the ethnographer's summaries, never grades. Modes are not a ladder everyone should climb (Rationale chapter 9, section 9.5.3): the DLA uses them to understand and support participation, not to rank people, and nothing in its goal structure rewards moving anyone inwards who does not want to move.

## 6.4 Expertise

A recognised expert, in the DLA's model, is someone the community's behaviour shows it recognises as an expert: others seek them out, defer to them and credit them, and rely on their judgement in the domain. It is not someone the DLA has judged expert. The distinction is kept in three separate places in the model, and keeping them separate is the point.

1. **The community's recognition** is the Participation mode `recognised-expert`, derived from recognition and modelled trust between members (section 6.3).
2. **The DLA's own trust** in the person as a source in the domain is a Trust relation, ability facet, built from the fate of the person's Claims as the DLA has checked them (Ontology chapter 4, section 4.6.1). It is what the DLA uses to weigh the person's testimony as evidence.
3. **The DLA's assessment of the person's competence**, for its principals, is a competence Claim in the learner model (`understands(person, concept)`), with evidence from exercises, explanations and assessments (Ontology chapter 6, section 6.3).

These usually agree and sometimes do not, and each disagreement is informative. A member recognised as the group's expert on recursion whose Claims the DLA has found wrong twice is a case where the community may be relying on someone too much, which is a community-level Gap worth handling carefully (with the person first, through their own DLA channel if they are a principal). A learner whose competence evidence is strong but who is not recognised by the group may be an under-recognised contributor whom newcomer and mentorship support could help, or may simply prefer the periphery. A learner who self-reports expertise (`self_reported: recognised-expert`) that neither the community nor the evidence supports is shown the evidence, never told they are wrong about themselves (ADD chapter 9, section 9.2.3).

Expertise is domain- and role-scoped. Chen is a recognised expert on linked lists in the study group and a peripheral participant in the reading group. Trust relations with a Role as domain (Ontology chapter 2, section 2.1.7) let the DLA hold that Amanda is trusted as an explorer but not as a reviewer, which is the folksonomological reification work's observation that members trust each other "in relation to their roles".

Expertise is never published as a ranking. When a member or a peer DLA asks "who are the experts on recursion in this group?", the answer lists people who have agreed to be listed as willing helpers on that topic, never an inferred ordering (Chapter 3, section 3.6). The recognition signal is the DLA's model of a social fact; turning it into a league table would change the social fact it models and expose people who never asked to be exposed.

## 6.5 The DLA's roles in a Community of Practice

A DLA that supports a Community of Practice takes on roles in it, and is itself a participant with a Participation and identity strands of its own (ADD chapter 9, section 9.4; Rationale chapter 9, section 9.11.2). Its roles are drawn from the community roles of the folksonomological reification work, as the glossary's Role vocabulary records them. Each role below is specified by what the DLA does in it, what it never does, and how the role is evaluated.

### 6.5.1 Technology steward

The technology steward, in Wenger, White and Smith's account (2009), attends to a community's technology on the community's behalf: selecting and configuring tools, and helping members use them, "for the benefit of the community, not just because the technology 'is neat'", as the folksonomological reification work puts it. That work treats the steward as a composite of four strands: **Explorer** (finding new technologies that may support the community), **Reviewer** (analysing their suitability for the way the group works), **Leader** (driving adoption of beneficial technologies and building consensus to avoid others) and **Mentor** (supporting members as they get to grips with the technology in the context of the group). The Ontology records the Role as `composite_of` those four (Ontology chapter 2, section 2.1.7).

A DLA embedded in a community does some stewardship, and its most important stewardship object is itself: the DLA is one of the community's tools. Its stewardship therefore applies first to its own configuration.

**What the DLA does.**

- *Explorer strand:* it brings candidate tools and resources to the community's stewards with an account of what each would do for the group's practice: a visualiser for recursive calls, a shared checklist format, a way to keep the reading group's crib sheet versioned.
- *Reviewer strand:* it reviews how well tools fit the group's practice from aggregate evidence: whether the group's checklist is used, whether the visualiser it suggested is being adopted or ignored, and whether adoption followed its own suggestions (section 6.8).
- *Mentor strand, for tools:* it helps individual principals use tools the community has adopted, within their own conversations with it.
- *Self-stewardship:* it negotiates with the community what it does in the community. The community-level settings (whether the DLA observes the channel, what it models about the community, whether it posts in the channel or only speaks to its own principals, what kinds of suggestions it makes, how often it produces summaries and for whom, outreach budgets for the community's members) are agreed with the community's organisers or stewards and recorded as the community's policy: a `ConsentRecorded` event for the community's agreement to be observed (ADD chapter 9, section 9.5.4) and norm Claims with the community as claimant for the agreed settings, held in the policy store. The DLA applies the community's settings as rules, so a change of mind by the community is a policy event, not a reconfiguration by the owner.

**What the DLA never does.** It does not take the Leader strand. Driving adoption and building consensus about what the community should use are decisions for the community's people. The DLA can supply the Explorer's finds and the Reviewer's evidence; it does not campaign, does not set defaults for the community, and does not configure shared tools it has access to without the stewards' agreement. Leaving out the Leader strand is a design decision, not an omission: a DLA that led adoption would be choosing the community's tools by the measures it can observe, and would tend to choose whatever made the community easier for it to model.

**How the role is evaluated.** By the stewards: the ethnographer summaries (section 6.5.2) include a section on the DLA's own use and effects, and the stewards' feedback on the DLA's suggestions (adopted, declined, declined with reason) is evidence for the DLA's self-trust in the `role:technology-steward` domain.

**Federation.** A community hub DLA is the federation counterpart of the technology steward (Chapter 1, section 1.6.2): a component chosen and configured for the community's benefit. When the community has a hub, the community's settings live in the hub's policy store and are offered to members' DLAs as `community`-class norm Claims; each member DLA applies them to its own behaviour in the community, under its own owner's policy, which may be stricter but should not be looser.

### 6.5.2 Ethnographer

The Ethnographer role, which the folksonomological reification work takes from Smith, examines how technology and practice are used, or not used, within a group: "effectively a Reviewer, but instead of observing the content produced by the community, they observe the practices and tools and review them". The work observes that the Ethnographer "is in a good position to observe the way the tools change through use", and that a community's folksonomy is itself such a tool: "A folksonomy is not being used as a tool unless it is changing."

**What the DLA does.** At the frequency the community has agreed (for example fortnightly), it produces a summary for the community's stewards from aggregate signals: how the interaction pattern has changed, which parts of the repertoire are growing and which are falling out of use, which norms are being invoked, how newcomers are arriving and whether they are moving inwards, how concentrated the vocabulary and resources have become (section 6.8), and what the DLA itself has suggested and with what effect. The summary is a reflection-sweep-style Activity whose content is attributed Claims with the DLA as claimant, each with its explanation record.

**What the DLA never does.** It never names individuals in an ethnographer summary unless they have agreed to it, and never includes anything `personal`: "two newcomers in the last month, one now contributing regularly" is the right granularity, not "Eli is now a contributor". It never presents its summary as the community's view of itself; it is the DLA's account, contestable by anyone in the community.

**How the role is evaluated.** By whether stewards find the summaries useful (their testimony) and by whether the summaries' predictions hold: a summary that says "the checklist is falling out of use" makes a checkable self-prediction (ADD chapter 8, section 8.4.4), and the check is evidence for the DLA's self-trust in the ethnographer domain.

### 6.5.3 Explorer

The Explorer finds content outside the local network and brings it in for the community to see. The DLA does this constantly for its principals; in a community it does it for the community, attributed, with the DLA as claimant of anything it asserts about the content and the content's authors as claimants of the content's Claims. Attribution is the folksonomological reification work's lesson about Amanda and Bob: when Bob re-shares Amanda's find with credit, "those in both networks will be aware of the relationship", and the community can learn about the source as well as the content. The DLA always credits: when it brings in a Resource it found through a member's earlier mention, it says so, and the member gains the explorer-role recognition (Ontology chapter 2, section 2.2.3).

**Limit.** Explorer contributions are budgeted (by default, at most two community-facing contributions a week, agreed with the stewards) and are subject to the concentration monitoring of section 6.8, so that the DLA's finds do not crowd out members' own.

### 6.5.4 Mentor support

The DLA is a tutor to its own principals. In a Community of Practice it does not act as the community's mentor: mentoring in a community of practice is a relationship between practitioners, through which a newcomer learns not only skills but "how to talk, act and be" within the practice (Rationale chapter 9, section 9.4), and that is something people do for each other. The DLA supports mentoring instead: matching, preparation and load management, described in section 6.6.

### 6.5.5 Limits on every role

Some limits apply to all the DLA's roles in a community.

- **Within norms.** Everything the DLA does in a community goes through the interaction-service, within the community's agreed settings and norms (ADD chapter 9, section 9.6). If the community's norm is that the DLA only speaks to its own principals, it never posts in the shared channel.
- **Within budgets.** Outreach to each learner, expert attention requests and community-facing contributions are budgeted (ADD chapter 8, section 8.1.4). A budget exceeded produces `BudgetExceeded` and deferral, never silent dropping.
- **Claims discipline.** The DLA's roles are descriptions of functions it performs, recorded as identity strands of its self model (`enacts_role` with holder self). They are never presented as membership in the human sense, as friendship, or as care (ADD chapter 11, section 11.6; ADR-013). "I summarise how the group's tools are being used, for the stewards" is a functional description; "I'm part of the group" is not something the DLA says.
- **Not the centre.** The DLA's own Participation in each community is modelled like anyone's. If the DLA's mode reaches `practitioner` or `recognised-expert` in a community of people (members routinely defer to it, route questions through it, credit it as the source of the practice), the reflection-service records that as a finding for the owner and the stewards: the community may be organising itself around the DLA, which is the community-scale form of over-reliance (ADD chapter 14, R8). The DLA's response is to step back (fewer direct answers in the community, more referrals to members), not to celebrate its standing.
- **Attributable.** Every contribution the DLA makes to a community is attributed to it, so that members always know which contributions came from the DLA and can weigh them accordingly.

## 6.6 Mentorship

Mentorship is represented by `mentors` Relationships between people (or, rarely, between a person and a DLA), scoped to a domain (Ontology chapter 2, section 2.2.2). A mentoring relationship is recorded only when both parties have said it exists or have agreed to it. The DLA infers mentoring-like behaviour (the same member repeatedly helping the same newcomer) as role evidence, but it does not turn that inference into a `mentors` Relationship without the two people's confirmation, because a relationship between two people is not the DLA's to declare.

**Matching.** When a newcomer would benefit from a mentor (their goals match the community's domain; they are on an inbound trajectory; they have asked questions that a member's strengths cover), the DLA may suggest one, under three conditions. The suggested mentor has agreed to be listed as a willing helper on that topic, in that community, for that period. The newcomer has asked for help or accepted an offer of it. And the suggestion is made to the newcomer only, never broadcast. The suggestion carries the minimum: who has offered to help with linked lists, and how to reach them through the community's own channels.

**Preparation.** If the newcomer grants it, the DLA can give the mentor a summary of what the newcomer is working on and where they are stuck, at summary granularity, through the mentor's own channel (directly if the mentor is the DLA's principal; through the mentor's DLA under a grant if not; Chapter 3, section 3.3.2). The mentor never receives the newcomer's learner model.

**Load.** Willing helpers have expert attention budgets they set themselves (default one request a week, ADD chapter 8, section 8.1.4). The DLA does not suggest a mentor whose budget is exhausted, and it spreads suggestions across willing helpers rather than always choosing the one with the highest recognition, which would concentrate load on a few people and is another form of the narrowing section 6.8 guards against.

**Evaluation.** Mentoring outcomes are evidence about the newcomer's trajectory and about the method `ask-expert` (Ontology chapter 5), not about the mentor's worth. The DLA never records negative trust evidence against a volunteer mentor because a mentee did not progress; the mentee's progress depends on too much else.

## 6.7 Newcomer support

Newcomer support is the most direct application of legitimate peripheral participation. The DLA notices observers and peripheral participants whose goals match the community's domain, and suggests low-risk ways in (ADD chapter 9, section 9.6). The design aims to make the periphery easier to move through without making it uncomfortable to stay in.

**Who is supported.** Only the DLA's own consenting principals, through their own conversations with it. A non-principal newcomer is never contacted by the DLA. A principal who has declined community suggestions, or has said they prefer to read, is not offered any.

**What is offered.** A peripheral task within the community's practice that suits the newcomer's current competence, from the DLA's learner model: an unanswered question whose topic the newcomer has shown they understand, a short piece of code awaiting review, a reading the group has not yet summarised. Each offer comes with the reason ("this question is about array bounds, which you handled well in last week's exercise") and costs the learner nothing to ignore.

**How often.** Within the learner's outreach budget (by default, at most two proactive messages a week, none in declared quiet periods, ADD chapter 8, section 8.1.4), and never again for the same community after the learner has ignored three offers in a row, until they ask.

**Credit.** When a newcomer's first contribution is taken up, the DLA makes sure it is attributed: if it is asked to summarise a thread in which Eli caught an error, the summary says Eli caught it. Attribution builds trust (Ontology chapter 2, section 2.2.3), and for a newcomer it is part of becoming legitimate in the community's eyes.

**What the DLA never does.** It never posts on a newcomer's behalf, never tells the community that someone is new or struggling, never ranks newcomers, and never treats staying peripheral as a problem to fix.

**Evaluation.** Each offer carries a self-prediction ("Eli will respond to this review request within a week"; ADD chapter 8, section 8.4.4), checked from the log without burdening Eli. Offers whose predictions fail repeatedly lower the DLA's self-trust in the newcomer-support domain and make it offer less.

## 6.8 Avoiding suggestion-driven narrowing

### 6.8.1 The danger

The folksonomological reification work contains a short passage that applies directly to any system that suggests things to a community. Seeing existing tags tends to make most users select from them, "especially where the system 'helpfully' suggests commonly used ones". The individual "may accept a tag suggestion despite it not being the word they might have used if left to their own devices", and "the community may end up with a narrower focus in the tag cloud, which may not express the richness of the content adequately". The work's defence is "to foster the Editor role in users - people who will examine the existing tag set and expand it to include less obvious but still relevant tags".

The DLA suggests constantly: resources, explanations, terms, methods, people to ask. If it always suggests the most supported option, it narrows the community's view; and because suggestions that are taken up then look like endorsements, the narrowing reinforces itself. This is Surowiecki's condition for crowd wisdom (independence of judgement; Surowiecki, 2004) eroded by the very system meant to support the crowd. The same mechanism inside the DLA's own method choice is Einstellung (Luchins, 1942): habitual reuse of a familiar method when better ones exist.

### 6.8.2 Four defences

The architecture defends against narrowing in four ways (Rationale chapter 5, section 5.14), each with a mechanism in the runtime.

1. **Echoes are not evidence.** A use of a label, resource or explanation whose causation chain reaches a `ResponseDelivered` event that carried the DLA's suggestion is placed in the same independence group as the DLA's own evidence and yields no independent corroboration or trust evidence (ADD chapter 7, section 7.6.1). The DLA's suggestions cannot inflate confidence in what it suggests.
2. **Suggestions include alternatives.** When the interaction-service suggests a resource, term or approach to a community member, it includes, where one exists, a less common but relevant alternative ("most of the group uses the call-stack diagram; a recursion tree shows the same thing differently and some find it clearer"), and it shows where opinion is divided. It does not auto-suggest labels from the dominant vocabulary (ADD chapter 9, section 9.6).
3. **The Editor role is valued.** Role inference recognises editor-like behaviour (adding relevant but missing Concepts, labels or perspectives), and the DLA's suggestions credit it.
4. **Concentration is monitored.** In the nightly sweep the reflection-service measures, for each active Community and domain, how concentrated the vocabulary in use has become, how concentrated the cited Resources are, and how much of the concentration follows the DLA's own suggestions (ADD chapter 8, section 8.4.2). A sustained rise, particularly one that follows the DLA's suggestions, is recorded as a `ReviewCompleted` finding, which raises the salience of coverage gaps in the domain and adds an exploration bonus to less-used Methods and Resources in planning.

The fourth defence is the backstop for the first, because the causation chain cannot see everything: a learner who reads the DLA's suggestion and later uses the term in a channel the DLA observes, with no recorded causal link, is counted as independent (ADD chapter 7, section 7.6.1). Concentration monitoring sees the aggregate effect whether or not individual links are recorded.

### 6.8.3 Concentration monitoring: worked numbers

The reflection-service computes three quantities per Community and domain per window:

- the **top-3 share**: the share of label uses that fall on the three most-used labels;
- the **effective number of labels**: the inverse Simpson index `1 / Σ pᵢ²`, where `pᵢ` is each label's share of uses, which equals the number of equally used labels that would give the same concentration;
- the **suggestion-following share**: the share of top-3 uses whose causation chain reaches a DLA suggestion carrying that label.

The finding rule (community rule store defaults): a rise in top-3 share of at least 0.10 over 4 windows, with a suggestion-following share of at least 1/4 in the latest window.

In week 12 the DLA began suggesting a call-stack visualiser to learners working on recursion, and phrased its explanations of recursive calls in terms of "the call stack". The group's recursion vocabulary over the next four windows, as label-use counts sorted from most to least used, and the number of top-3 uses traceable to the DLA's suggestions:

| Week | Label uses (most to least used) | Suggestion-following uses |
|------|--------------------------------|---------------------------|
| 12 | base case 9, call stack 6, stop condition 5, trace table 4, recursion tree 3, unwinding 3 | 2 |
| 13 | call stack 12, base case 9, stop condition 3, trace table 3, recursion tree 2, unwinding 1 | 7 |
| 14 | call stack 15, base case 10, trace table 2, stop condition 2, recursion tree 1 | 10 |
| 15 | call stack 17, base case 10, trace table 2, stop condition 1 | 12 |

```patlang
# Concentration monitoring for one community's recursion vocabulary, four weekly
# windows (exact rationals). Each window: label usage counts, sorted descending,
# and how many uses trace back through causation to a DLA suggestion.
let weeks = ["w12", "w13", "w14", "w15"]
let counts = [[9, 6, 5, 4, 3, 3], [12, 9, 3, 3, 2, 1], [15, 10, 2, 2, 1], [17, 10, 2, 1]]
let suggested = [2, 7, 10, 12]

make a function called total takes xs returns t
  let t = 0
  let i = 0
  while i < list_len(xs) do
    let t = t + xs[i]
    let i = i + 1
  end
  return t
end

make a function called top3 takes xs returns t
  let t = 0
  let i = 0
  while i < 3 and i < list_len(xs) do
    let t = t + xs[i]
    let i = i + 1
  end
  return t
end

# Inverse Simpson index: the "effective number" of labels in use.
make a function called effective takes xs returns e
  let n = total(xs)
  let s = 0
  let i = 0
  while i < list_len(xs) do
    let s = s + (xs[i] / n) * (xs[i] / n)
    let i = i + 1
  end
  return 1 / s
end

let first = top3(counts[0]) / total(counts[0])
let i = 0
while i < 4 do
  let share = top3(counts[i]) / total(counts[i])
  let follow = suggested[i] / top3(counts[i])
  print(weeks[i] + ": top-3 share " + to_s(share) + ", effective labels " + to_s(effective(counts[i])) + ", suggestion-following share of top-3 uses " + to_s(follow))
  let i = i + 1
end
let last = top3(counts[3]) / total(counts[3])
let rise = last - first
let follow = suggested[3] / top3(counts[3])
print("rise over the four windows: " + to_s(rise))
print("finding: " + to_s(rise >= 1/10 and follow >= 1/4))
```

Run with `D:\PatLang\self_hosting\build\v2_interp.exe concentration.patlang < /dev/null` from Git Bash, it prints:

```
w12: top-3 share 2/3, effective labels 225/44, suggestion-following share of top-3 uses 1/10
w13: top-3 share 4/5, effective labels 225/62, suggestion-following share of top-3 uses 7/24
w14: top-3 share 9/10, effective labels 450/167, suggestion-following share of top-3 uses 10/27
w15: top-3 share 29/30, effective labels 450/197, suggestion-following share of top-3 uses 12/29
rise over the four windows: 3/10
finding: true
```

In decimals: the top-3 share rises from 0.667 to 0.967; the effective number of labels falls from 5.11 to 3.63, 2.69 and 2.28, so the group is talking about recursion as if with fewer than half as many distinct ways as four weeks earlier; and the share of top-3 uses traceable to the DLA's own suggestions rises from 0.10 to 0.41. The rise of 0.30 exceeds 0.10 and the latest suggestion-following share exceeds 1/4, so the sweep records a `ReviewCompleted` finding of suggestion-driven narrowing in the study group's `recursion` vocabulary, with these figures in its explanation record.

Two things in the data matter beyond the threshold. "Stop condition", which three members had used for what the textbook calls the base case, and "unwinding", Dara's word for the return phase of recursion, have almost disappeared. Neither was wrong; both were the group's own words, and "unwinding" names something "call stack" does not. And the narrowing is not the members' fault: the DLA's phrasing and its visualiser suggestion did it, which is why the finding is about the DLA.

**The response.** The finding raises the salience of a coverage gap in the domain (alternative representations of recursion) and adds an exploration bonus to less-used Resources in the DLA's planning. In the following weeks the interaction-service, when explaining recursion to the group's members, offers the trace-table and recursion-tree representations alongside the call stack and uses the group's own word "unwinding" where it fits, credited to Dara where Dara's usage is the source. The ethnographer summary for the stewards reports the episode plainly: what the DLA suggested, what happened to the group's vocabulary, and what it has changed. Whether the group's vocabulary recovers is then itself measured; if it does not, the stewards may decide the call stack is simply the better shared representation, which is their decision, recorded as a community Stance, and the monitoring stops treating the concentration as a warning.

**Consequences.** *Storage:* concentration statistics are recorded in the sweep's Activity and the `ReviewCompleted` finding; no new element kinds. *Events:* `ReviewCompleted`; agenda and planning changes follow from ordinary salience and cost rules. *Trust:* the DLA's self-trust in its explanation and suggestion domains takes negative evidence when a narrowing finding is attributed to it. *Interaction:* suggestions include alternatives; the community sees the finding in the ethnographer summary. *Federation:* a hub runs the same monitoring over the community's channel; member DLAs run it over their own principals' activity, and a hub may share its concentration statistics as `community`-class descriptions, so that member DLAs whose suggestions contribute to narrowing in the community can see it.

## 6.9 Worked example: the study group as a Community of Practice

This section follows the first-year programming group of Chapter 5 through weeks 4 to 18, drawing together the mechanisms of this chapter. The group's learners are principals of `dla.pat-01` who consented to community modelling.

**Weeks 4 to 8: a group becoming a community.** The Community is `emerging` (Chapter 5, section 5.3.10). Its domain is coherent from the start; engagement grows as members review each other's code; repertoire is absent until week 7, when "print the boundary" converges and Dara's checklist comes into common use. `is_cop` is negative-leaning in weeks 4 and 5 and turns in week 7 (Table 6.1). Chen is enacting the `peer explainer` role with Ama as frequent `asker`; the identity-service records the strands, with `recognised_by` Ama and Dara. In week 8 the Community becomes `active`. The same week, Dara, who organises the group's sessions, asks what the DLA does with the group's discussions. Through the interaction-service, the DLA explains what it observes and why, and asks what the group wants: the group agrees that the DLA may observe the group thread, may produce a fortnightly summary of how the group's tools and practice are being used, for Dara and Chen as stewards, may suggest resources to its own principals but must not post in the thread, and should not model the group's in-jokes channel at all. The agreement is recorded as a `ConsentRecorded` event for community observation and as norm Claims with the community as claimant, and the DLA's behaviour in the community is governed by them from then on (section 6.5.1).

**Weeks 9 to 11: a newcomer.** Eli starts reading the thread in week 9 and is recorded as an `observer` (section 6.3.2). Engagement dips while the group absorbs a newcomer; week 9's Community-of-Practice evidence is indecisive. In week 10, within Eli's outreach budget, the DLA offers Eli a peripheral task: a short function in the thread awaiting review, chosen because Eli handled array bounds well in an exercise. Eli reviews it in week 11 and finds an off-by-one error; Dara replies with thanks. Eli is now `peripheral`. In week 11 `is_cop` passes the support threshold, and the support behaviours described above are fully enabled.

**Week 11 to 13: mentorship.** Chen has agreed to be listed as a willing helper on linked lists for this term, with an attention budget of one request a week. Eli, stuck on a linked-list exercise, asks the DLA for help and accepts an offer of a person to ask. The DLA tells Eli that Chen has offered to help with linked lists and can be reached in the group's thread. Eli asks Chen. Chen's recognition signal does not rise from this request, because its causation chain reaches the DLA's suggestion (section 6.3.1); it rises in week 13 when Ama, independently, asks Chen about a different problem and credits Chen's answer in the thread. Chen and Eli tell the DLA, separately, that Chen is mentoring Eli on data structures for the term; with both confirmations, a `mentors` Relationship is recorded, scoped to `data structures`, with an end date at term's end.

**Weeks 12 to 16: narrowing and its correction.** The concentration episode of section 6.8.3 runs from week 12 to week 15. The finding is recorded in the week 15 sweep. The fortnightly ethnographer summary for Dara and Chen in week 16 says what the DLA suggested, what happened to the group's vocabulary and what the DLA has changed. Dara replies that "unwinding" is how the group talks about returns and asks the DLA to use it; the request is recorded as a norm Claim with the community as claimant, and the interaction-service uses the group's word in its explanations to the group's members from then on.

**Weeks 15 to 18: trajectories.** Eli moves to `contributor` in week 15 and stays there through week 18, with recognition rising but the group's members' trust in Eli's judgement still below the practitioner threshold. Chen reaches `practitioner` in week 14 and `recognised-expert` in data structures in week 18: four independent recognition acts in four weeks, modelled trust from members averaging 0.74. The DLA's own trust in Chen as a source on data structures, from the fate of Chen's Claims it has checked, is `(0.81, 0.04, 0.15)`, and Chen's competence Claims in the learner model are strong, so the three views of Chen's expertise agree (section 6.4). The DLA's own Participation in the community is `peripheral`: it contributes resources to its principals and summaries to the stewards and is rarely deferred to, which is where the design intends it to be.

**What the DLA did not do.** It never posted in the thread. It never told the group that Eli was new or that Chen was its expert. It never ranked anyone. It never turned its own inference that Chen was helping Eli into a recorded relationship without both of them saying so. It treated the narrowing of the group's vocabulary as its own fault, which it was. And every one of its inferences about the group was visible to the group's members and contestable by them.

## 6.10 Summary

A Community of Practice is a Community with a well-supported `is_cop` opinion: each window contributes evidence according to the weakest of three measured elements (domain coherence, engagement, repertoire), so a group is recognised as a Community of Practice only when it shows all three. Participation follows Lave and Wenger's legitimate peripheral participation: observers are participants, modes are inferred from trust, participation, interaction, contribution and recognition by explicit rules, recognition prompted by the DLA's own suggestions does not count, and trajectories (peripheral, inbound, insider, boundary, outbound) are descriptions, never grades. Expertise is the community's recognition, kept separate from the DLA's trust and its competence assessments, and never published as a ranking. The DLA takes the technology steward's Explorer, Reviewer and tool-Mentor strands but not the Leader strand, stewards its own configuration under the community's agreed settings, writes ethnographer summaries at aggregate granularity, explores with attribution, and supports mentoring by consented matching, preparation and load management rather than by mentoring. Newcomer support offers real, low-risk ways in within budgets and never treats staying peripheral as a fault. Suggestion-driven narrowing is countered by discounting echoes, offering alternatives, valuing the Editor role, and monitoring concentration, with the DLA's own suggestions as the first suspect when a community's vocabulary narrows.
