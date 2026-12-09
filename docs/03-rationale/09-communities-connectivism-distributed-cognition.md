# Chapter 9: Communities, Connectivism and Distributed Cognition

## 9.1 Communities are patterns, not containers

Most software represents a community as a container:

```
Community
└── Members
```

A group has a name, a list of members, perhaps an owner and some permissions. Joining adds a row; leaving removes it. The community exists because someone created it, and its membership is whatever the list says.

This representation is adequate for access control and inadequate for almost everything the DLA needs to know about communities. It cannot say that Ben, who is on the list, has not taken part for two months; that Chen, who is not on the list, contributes more to the group's discussions than most members; that the group has developed its own debugging vocabulary; that two sub-groups have formed around different projects; or that the group is turning into a Community of Practice. Communities in which learning happens are not defined by lists. They are defined by what people do together.

The DLA therefore treats a community as a **dynamic gestalt**: an emergent, inferred pattern of participation among people and DLAs around shared practices, language and goals (ADR-008; glossary: **Community**). A community exists, in the DLA's model, because participants interact, trust develops among them, a shared language evolves, practices emerge and goals converge. Membership is inferred and graded. Participation matters more than registration. Representing communities as user lists is an anti-pattern (ANTI-05).

This chapter sets out the theories behind this view (Communities of Practice, legitimate peripheral participation, connectivism, distributed cognition and the extended mind), shows how each shapes the DLA, explains why the DLA's system boundaries are soft, and draws out the implications for federation between DLAs.

## 9.2 What follows from treating communities as patterns

### 9.2.1 Detection, not declaration

A community enters the DLA's model when community-service detects a pattern that supports it: recurring interaction among a set of people around shared topics, with signs of shared vocabulary and mutual reference. Detection begins as a proposal (`CommunityProposed`), which community-service evaluates and, if the evidence supports it, records as `CommunityDetected` with an opinion and an explanation record listing the observations it rests on. A declared group (a module's tutorial group, a club with a name) is evidence for a community, often strong evidence, but not the community itself. A declared group whose members never interact is a list, and the DLA's model says so.

### 9.2.2 Graded, evidenced membership

A person's relationship to a community is a **Participation** element: a graded, inferred relationship with a mode (section 9.5), an opinion expressing how strongly it is supported, and the evidence it was inferred from (`ParticipationObserved`, `ParticipationRevised`). There is no binary "member" flag. Ben may have strong, long-standing participation that has recently weakened; Chen may have no formal standing and growing participation. Both are represented accurately.

### 9.2.3 Lifecycle

Communities change. They grow, split, merge, change focus and dissolve. The DLA records each change: `CommunityRevised` when the pattern changes materially (new focus, changed composition), `CommunityDissolved` when it no longer holds. A dissolved community remains in the log, so the DLA can say "this group was active for two terms and dissolved when its members graduated", and the identity strands formed in it remain part of its members' histories.

### 9.2.4 A community has a model of its own

Because a community is a pattern, the DLA maintains a **community model** (Ontology chapter 6, `04-ontology/06-models-identity-community.md`): its participants and their modes, its roles, its vocabulary, its Stances (the consensual reality of Chapter 5, section 5.13), its Goals, and its practices. The model is a projection like any other, maintained by community-service.

### 9.2.5 Consequences

**Storage**: communities are model elements with evidence, not tables of members. **Events**: community changes are recorded as events, so the history of a community can be replayed. **Trust**: a Community can be a trustee ("how far to rely on this group's converged view of good practice") and roles within it are trust domains. **Privacy**: detecting communities means modelling patterns of interaction among people, which is personal data; detection runs only over interactions people have consented to the DLA modelling, and community models are disclosed only under grants (ADD chapter 11, `02-architecture/11-security-privacy-safety-audit.md`). **Interaction**: the DLA can address a community, not just individuals, and can suggest peers within it. **Federation**: communities can span DLAs (section 9.11).

## 9.3 Communities of Practice

### 9.3.1 Wenger's account

Etienne Wenger's *Communities of Practice* (Wenger, 1998), developed from an ethnographic study of insurance claims processors, characterises a community of practice by three dimensions of practice:

- **Mutual engagement**: members interact with each other in the course of their practice, and the community exists because of that engagement, not because of a shared category or location.
- **Joint enterprise**: members negotiate, among themselves, what they are doing and what counts as doing it well. The enterprise is theirs, even when it is set within constraints imposed from outside.
- **Shared repertoire**: over time, the community develops routines, words, tools, stories, gestures and concepts that carry its practice and that newcomers have to learn.

Each dimension has a counterpart in what the DLA can observe. Mutual engagement shows as recurring interaction among particular people (`ParticipationObserved`). Joint enterprise shows as converging Goals and shared Stances about what good work is. Shared repertoire shows as distinctive vocabulary, recurring resources and characteristic ways of doing things, which the DLA can record as community Claims and Concepts. When all three are present and strengthening, the DLA has evidence that a community is a Community of Practice, not merely a group.

### 9.3.2 Participation and reification

Wenger describes meaning in practice as negotiated through the interplay of two processes: **participation** (taking part, engaging with others) and **reification** (giving form to experience by producing objects that congeal it: documents, terms, procedures, tools). Each needs the other: reifications without participation are dead letters, and participation without reification leaves nothing to point to.

The correspondence with folksonomological reification (Chapter 5) is close. A folksonomy is a community's reification of its shared understanding, produced through participation; folksonomological reification makes the study of that process itself a shared activity. The DLA's models are reifications too. A community model, a Claim the community has converged on, a Role the DLA has inferred: each gives form to the community's experience. The DLA's design follows Wenger's warning by keeping its reifications open to participation. The community's members can see and contest what the DLA has reified about them, just as learners can contest their learner models.

### 9.3.3 Identity in practice

Wenger argues that learning in a community of practice is in large part the formation of identity: becoming a certain kind of person in relation to the community. This is the same idea, from a different tradition, as the folksonomological reification work's identity strands (Chapter 5, section 5.5.4; Chapter 8, section 8.5). The DLA's identity strands are formed in communities and recorded against them.

### 9.3.4 Boundaries and brokers

Communities have boundaries, and some people work across them, carrying practices and artefacts from one community to another. Wenger calls this brokering, and the artefacts that work across boundaries boundary objects. The folksonomological reification work's Ambassador role, who carries content between services and communities, is a broker.

A DLA is well placed to act as a broker between communities it participates in, and it must do so with care: carrying a Claim from one community to another is a disclosure, governed by consent and policy (AP7), and attribution must travel with it (Chapter 5, section 5.12).

### 9.3.5 Technology stewardship

Wenger, White and Smith (2009) describe the role of **technology steward**: a community member who attends to the community's technology on the community's behalf, choosing and configuring tools so that they fit how the community works, and helping members use them. The folksonomological reification work treats the Technology Steward as a composite role (Explorer, Reviewer, Leader, Mentor).

A DLA embedded in a community takes on some stewardship functions, and its design should respect the steward's ethic: the DLA's features are for the community's benefit, chosen and configured to fit its practice, not imposed because they are available. In practice, this means community-level settings (what the DLA models, what it suggests, how it presents community Stances) are negotiated with the community and recorded as the community's policy, not set unilaterally.

## 9.4 Legitimate peripheral participation

Lave and Wenger (1991) introduced **legitimate peripheral participation** to describe how newcomers become members of communities of practice. Each word matters.

- **Legitimate**: the newcomer's participation is recognised as a valid form of membership, not as trespass or mere observation. They are allowed to be there and to take part.
- **Peripheral**: the newcomer starts with tasks at the edge of the practice, which are real and useful but lower in risk and complexity than those at the centre.
- **Participation**: learning comes from taking part, not from instruction separated from practice.

Lave and Wenger drew on studies of apprenticeship among midwives, tailors, naval quartermasters, butchers and members of Alcoholics Anonymous. Across these, what newcomers learn is not only skills but how to talk, act and be within the practice, and their movement from periphery towards centre is the trajectory of their learning.

The folksonomological reification work notes an online analogue: the older recommendation to "lurk" in a forum, reading without contributing until one understands how the group works. Lurking is peripheral participation, and its legitimacy is part of what makes it useful.

For the DLA this has three consequences.

**Peripheral participation is participation.** A learner who reads the group's discussions but rarely posts is participating peripherally, and the DLA should model that as a mode, not as absence. The Reader role in the folksonomological taxonomy is a legitimate role.

**Trajectories matter more than positions.** A learner moving from observer towards contributor is learning even if their current participation is modest. The DLA tracks participation over time and represents the trajectory: the sequence of `ParticipationRevised` events is the trajectory.

**Legitimacy can be supported.** A newcomer who is not recognised as a legitimate participant struggles to move inwards. The DLA can help, with consent and care: suggesting peripheral tasks within the community's practice that suit the newcomer, crediting their contributions (attribution builds trust, Chapter 5), and pointing them towards members whose role includes mentoring.

## 9.5 Participation modes

### 9.5.1 The modes

The DLA models a participant's relationship to a Community of Practice with five modes, from the periphery inwards:

| Mode | Typical evidence |
|---|---|
| **Observer** | Reads, attends; contributes little or nothing; may ask occasional questions |
| **Peripheral participant** | Contributes in low-risk ways: questions, small fixes, reactions, re-shares |
| **Contributor** | Contributes regularly and substantively; contributions are taken up by others |
| **Practitioner** | Engages fully in the practice; uses the shared repertoire fluently; takes part in negotiating the enterprise |
| **Recognised expert** | Others turn to them; their contributions shape the community's Stances; they mentor |

### 9.5.2 How modes are inferred

Mode is inferred from five kinds of evidence: **trust** (how far other members rely on the participant, in which domains and roles), **participation** (frequency and continuity of engagement), **interaction** (with whom, and how centrally in the community's network), **contribution** (what they produce and whether it is taken up), and **recognition** (whether others refer to them, credit them, seek them out). Each is observable in events. Community-service combines them into a Participation opinion per mode, with an explanation record. A recognised expert is not someone the DLA has decided is expert; it is someone the community's behaviour shows is recognised.

### 9.5.3 Trajectories

Wenger (1998) distinguishes kinds of trajectory: **peripheral** trajectories that never lead to full participation but still matter to identity; **inbound** trajectories of newcomers heading towards full participation; **insider** trajectories of full members whose identities continue to develop as practice changes; **boundary** trajectories that span communities; and **outbound** trajectories leading out of a community. The DLA's participation history makes these visible. A boundary trajectory, for example, shows as sustained contributor-level participation in two communities with brokering behaviour between them.

The modes are not grades of worth. An observer may be a legitimate peripheral participant with good reasons for staying peripheral; an outbound trajectory may be healthy. The DLA uses modes to understand and support participation, not to rank people, and learners can see and contest their own participation records like any part of their learner model.

## 9.6 Connectivism

### 9.6.1 Siemens's account

George Siemens (2005) proposed **connectivism** as a learning theory for a period in which knowledge changes quickly and is distributed across networks of people and technologies. Its principles include the following: learning and knowledge rest in a diversity of opinions; learning is a process of connecting specialised nodes or information sources; learning may reside in non-human appliances; the capacity to know more is more important than what is currently known; nurturing and maintaining connections is needed to support continual learning; the ability to see connections between fields, ideas and concepts is a core skill; currency (accurate, up-to-date knowledge) is the intent of connectivist learning activities; and decision-making is itself a learning process, because what is right today may be wrong tomorrow as the information landscape changes.

### 9.6.2 What the DLA takes from it

**Knowledge may reside in relationships.** The DLA's architectural thesis names relationships as the primary social substrate, and its models put relationships alongside entities (AP1). Knowing who knows what, which source is trusted for what, and how Concepts relate is knowledge in its own right, often more useful than knowing the content itself. The DLA represents it directly: trust relations, roles, participation and Concept relationships are all model elements.

**Knowing where matters as much as knowing what.** Siemens's "capacity to know more" corresponds to the DLA's ability to route a question to the right person, resource or method. When the DLA suggests that Ama ask Chen, it is using a connection rather than content (Chapter 1, section 1.4.5).

**Diversity of opinion.** Learning resting in diversity supports the DLA's Claims-and-Stances design (many positions on one Claim) and its defences against suggestion-driven narrowing (Chapter 5, section 5.14).

**Currency and revision.** Siemens's emphasis on currency and on decisions that may need revisiting is the DLA's emphasis on revision, decay and review: trust decays without fresh evidence, operational knowledge is reviewed as activities change, and nothing is exempt from revision.

**Maintaining connections.** If connections must be nurtured, the DLA can hold Goals about connections: maintaining a learner's link to a peer who supports them, or keeping a resource relationship current. Goals persist (ANTI-06), so such maintenance does not depend on someone remembering to ask.

**Learning in non-human appliances.** Connectivism treats technologies as nodes in learning networks. The DLA is such a node. That raises the question, taken up in section 9.8, of what responsibilities follow.

### 9.6.3 Where the DLA departs

Connectivism is sometimes read as implying that content knowledge matters less than connections. The DLA does not adopt that reading. A learner still needs a working model of reference semantics; knowing who to ask is not a substitute. The DLA's position is that both content models and network models are models to be maintained, and that connections are often the route to better content models.

## 9.7 Distributed cognition

### 9.7.1 Hutchins: cognition in the wild

Edwin Hutchins's *Cognition in the Wild* (Hutchins, 1995) studied navigation on a US Navy ship. Fixing the ship's position is a cognitive task, but no single person performs it. Bearings are taken by sailors at different stations, relayed by phone, recorded in a log, plotted on a chart with specialised tools, and checked by a navigator. The computation is distributed across people, instruments, representations and practices, and the system as a whole does what no individual could. Hutchins argued that cognition should be studied at the level of such systems, and that the properties of the system (its division of labour, the representations passed between members, the way errors are caught) are cognitive properties.

### 9.7.2 What the DLA takes from it

**The unit of analysis can be larger than an individual.** A study group solving a programming assignment, with its members, their laptops, a shared repository, a forum thread and a DLA, is a distributed cognitive system. The DLA should model it as such: who holds which part of the task, which artefacts carry which information, where the group's errors are caught. The DLA's Activity elements, following activity theory, record subject, object, tools, community, rules and division of labour, which is close to what Hutchins analyses.

**Artefacts carry cognition.** In Hutchins's navigation team, the chart and the tools do part of the cognitive work. In the DLA, Resources (documents, code, datasets) are model elements with their own claims and trust, and a learner's notes or a group's wiki are part of how they think.

**Error-catching is a system property.** Hutchins observed that navigation teams catch errors because several people see overlapping parts of the work. A DLA in a group should strengthen this, not weaken it: by encouraging members to check each other, not by becoming the single checker everyone relies on (section 9.8.3).

### 9.7.3 The DLA as one participant among many

The architecture's description of itself as a participant in a distributed socio-cognitive ecology comes from this tradition. The DLA is not the cognitive system; it is one part of several. Its models are partial, held alongside the models in its learners' heads, in documents, in other DLAs. This is why its claims are attributed and its confidence explicit: it is one voice in a system, not the system's verdict.

## 9.8 The extended mind

### 9.8.1 Clark and Chalmers

Andy Clark and David Chalmers (1998) argued that cognitive processes can extend beyond the skin. Their central example contrasts Inga, who remembers that a museum is on 53rd Street and walks there, with Otto, who has a memory impairment and relies on a notebook that Otto always carries, in which Otto has written that the museum is on 53rd Street. When Otto consults the notebook and walks there, they argue, the notebook plays the same functional role as Inga's biological memory, and so Otto's belief is partly constituted by the notebook. Their **parity principle** holds that if a part of the world functions as a process which, were it done in the head, we would recognise as cognitive, then that part of the world is part of the cognitive process.

Clark and Chalmers suggested conditions for such coupling: the external resource is reliably available and typically invoked; its information is more or less automatically endorsed when retrieved; it is easily accessible; and its information was consciously endorsed at some point in the past.

### 9.8.2 What follows for a DLA

A DLA that a learner uses daily, over a long period, for checking, remembering and reasoning, may meet some of these conditions. It is reliably available, typically invoked, easily accessible. To that extent it may become part of the learner's extended cognitive system, and the DLA's design must take that seriously.

**Responsibility.** If the DLA is part of how a learner thinks, its errors become the learner's errors in a direct way, and its biases shape the learner's cognition. This raises the stakes of attribution, calibration and the claims discipline.

**Calibrated, not automatic, endorsement.** The second condition (information automatically endorsed when retrieved) is the one the DLA should resist. A learner who automatically endorses whatever the DLA says has handed their judgement to it. The DLA's design aims for coupling with calibrated trust: it presents Claims with attribution and confidence so that endorsement is reasoned, it encourages learners to check its claims where checking is cheap (Chapter 7, section 7.8), and it supports learners' own competence rather than substituting for it.

**Over-reliance as a model property.** Dara's case (Chapter 1, section 1.4.3) is an extended-mind case: the DLA was part of Dara's cognition in assisted work and absent in the examination. The DLA's learner model can represent this directly, with Claims about how much of a learner's performance depends on the DLA, and the DLA can raise it with the learner.

### 9.8.3 Extended cognition and the group

The same reasoning applies to groups. A study group that comes to rely on a DLA as its shared memory and checker has extended its collective cognition to include the DLA. That can be valuable, but it concentrates error-catching in one place, against Hutchins's observation that distributed checking is what makes teams robust. The DLA should support the group's own checking practices and avoid becoming a single point of failure in the group's cognition.

## 9.9 Soft system boundaries

The theories in this chapter point the same way: cognition may be distributed across humans, DLAs, communities, artefacts and relationships, and the boundaries of a cognitive system are not fixed. The DLA's architecture assumes **soft boundaries**.

This has concrete design consequences.

**No closed-world assumption.** The DLA's models are never treated as complete. The absence of a Claim is not evidence that the proposition is false; it is, at most, a Gap. Knowledge held by learners, in documents and in other DLAs is assumed to exist even when the DLA does not represent it.

**Two boundaries, kept distinct.** There is a firm boundary around the DLA's **models and data**: what it holds, which is governed by consent, policy and data protection law. And there is a soft boundary around the **cognitive systems** it participates in, which include people and artefacts it does not control. The firmness of the first is what makes the softness of the second safe. The DLA can participate openly in distributed cognition because what it records and discloses is governed strictly.

**Attribution across the boundary.** Because the DLA's knowledge is partly drawn from, and partly feeds into, systems beyond it, attribution is what keeps track of where things came from and where they went.

**Federation as a natural extension, not a bolt-on.** If cognition is distributed, DLA-to-DLA interaction is part of the conceptual model from the start, not a deployment feature added later (section 9.11).

## 9.10 Worked example: a Community of Practice emerging

SCN-03 (Volume 8) follows a first-year programming peer group becoming a Community of Practice in detail. In outline:

**Weeks 1–3.** Six first-year students, all using `dla.pat-01` with consent to community modelling, begin meeting. Community-service sees recurring interaction among them around the same assignments and proposes a community (`CommunityProposed`). Evidence is thin; the proposal is held until evidence accumulates, then recorded with a modest opinion (`CommunityDetected`). Participation modes are mostly observer and peripheral participant; one student, who arranges the meetings, is a contributor.

**Weeks 4–8.** Mutual engagement deepens: members review each other's code. A shared repertoire appears: the phrase "print the boundary" for adding output at loop edges, a shared checklist for pull requests. The DLA records these as community Claims and Concepts (`ClaimRecorded` with claimant the community, `ConceptRecorded`). Chen's explanations of data structures are repeatedly taken up; identity-service infers a peer-explainer role for Chen (`RoleInferred`) and community-service revises Chen's participation towards practitioner (`ParticipationRevised`). The DLA's trust in Chen on data structures, facet ability, grows from observed outcomes.

**Weeks 9–12.** The group negotiates its enterprise: it decides to work through extra exercises beyond the module, and adopts a shared Goal (`GoalAdopted`, owned by the community). A newcomer, Eli, joins and mostly reads. The DLA models Eli as an observer on an inbound trajectory, suggests a small, peripheral task in the group's practice that suits Eli (reviewing a short function), and credits Eli's first contribution when it is taken up. Community-service revises the community: its evidence now supports all three of Wenger's dimensions, and its opinion as a Community of Practice strengthens (`CommunityRevised`).

**Throughout.** The DLA never adds or removes anyone from a list. Every change in the community model is inferred from evidence and recorded with an explanation. Members can see the community model, including the roles and vocabulary the DLA has recorded, and can contest it; when one member says the group's checklist is "Dara's checklist, not ours", the attribution is corrected.

## 9.11 Implications for federation

Federation, interaction between separately owned DLAs under negotiated trust and selective disclosure, is phase P7 of the roadmap and the subject of Volume 7. The theories in this chapter explain why it is part of the conceptual model rather than a late feature.

### 9.11.1 Communities span DLAs

If a community is a pattern of participation, nothing restricts it to people who use the same DLA. Ama uses `dla.pat-01`; Ben uses `dla.ben-01`; both belong to the study group. Each DLA sees part of the pattern. Through federation, with consent, the DLAs can exchange evidence about the community (attributed and signed), and each can build a better community model than either could alone. A community-focused DLA such as `dla.reading-cop-01` may exist specifically to support a community across many individual DLAs (SCN-04).

### 9.11.2 DLAs participate in communities

DLAs themselves participate in communities, with participation modes and identity strands of their own. A DLA newly federated into a community of DLAs starts as an observer, and its trust and participation develop from evidence, as a human newcomer's would. This is legitimate peripheral participation applied to machines, and it is also a safety property: a new peer's attestations are discounted until it has a history.

### 9.11.3 Consensual reality across DLAs

When several DLAs model the same community, they may converge or diverge on its Stances. Convergence across DLAs is a form of consensual reality, and it inherits the same risks as convergence within a community: positive feedback, narrowing, and loss of independence (Chapter 5). DLAs that simply adopt each other's conclusions would create a federation-wide echo. The architecture prevents this by requiring that received Claims be weighed by trust in the sender and that each DLA keep its own Stances (Chapter 7, section 7.2.5), and by recording which evidence came through federation so that federated echoes can be detected and discounted.

### 9.11.4 Trust, privacy and the calculus's architecture

The distributed architecture of the calculus of trust (Chapter 6, section 6.5) is the natural shape for federation: each DLA is a local trust node, peers exchange signed attestations, and expensive coordination is reserved for rare shared facts such as revocations. Trust between DLAs never implies access to each other's models (AP7). Each DLA's people are its responsibility, and sharing their data across a federation requires their consent and a recorded grant.

### 9.11.5 What the platform does not yet provide

Federation also faces present technical limits, stated plainly in Volume 6 and ADD chapter 14 (`02-architecture/14-risks-gaps-open-questions.md`). PatLang's TLS package has a server, but its handshakes are too slow to face the network directly. A DLA can send to a peer directly (after `tcp_allow_remote()`, over the TLS client), and PatLang lets a program that declares `tcp_allow_incoming()` take connections from other machines. So a DLA receives from peers through a transport bridge that terminates TLS and forwards to localhost, or, once every message body is sealed end to end, on its federation-gateway's own listener (ADR-019). Ed25519 signing is available for signed federation messages and attestations. The single-node-first decision (ADR-016) reflects both these limits and the principle that distributed complexity should not arrive before cognitive stability.

## 9.12 Summary

| Idea | DLA decision | Reference |
|---|---|---|
| Communities are dynamic gestalts | Detected, revised, dissolved from evidence; no user lists | ADR-008; ANTI-05 |
| Communities of Practice (Wenger) | Three dimensions as detection evidence; community models; identity in practice | ADD chapter 9; Volume 7 |
| Participation and reification | DLA's reifications kept open to members' contestation | ADR-017 |
| Legitimate peripheral participation (Lave and Wenger) | Peripheral modes are participation; trajectories tracked; newcomers supported | ADD chapter 9 |
| Participation modes | Five modes inferred from trust, participation, interaction, contribution, recognition | Ontology chapter 6 |
| Connectivism (Siemens) | Knowledge in relationships; knowing where; currency through revision and decay | AP1; Chapter 6 |
| Distributed cognition (Hutchins) | Activities model distributed systems; artefacts as Resources; support group error-catching | Ontology chapter 2 |
| Extended mind (Clark and Chalmers) | Calibrated rather than automatic endorsement; over-reliance modelled | ADR-017; Chapter 8 |
| Soft system boundaries | No closed world; firm data boundary, soft cognitive boundary | AP7; AP9 |
| Federation | Communities and consensual reality across DLAs; trust as local nodes; transport gap acknowledged | ADR-016; Volume 7 |
