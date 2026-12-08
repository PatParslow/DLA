# Chapter 5: Folksonomological Reification Revisited

## 5.1 Why this work matters to the DLA

The DLA's treatment of attribution, roles, identity strands, trust built through activity, and community-converged meaning descends from one piece of earlier work: *Folksonomological Reification* by Parslow, Lundqvist, Porter-Daniels, Hussey and Williams (University of Reading). That chapter studied tagging and social networking sites in the late 2000s, but its argument is general. It concerns how meaning emerges from what many people do, how that emergent meaning could be made available to computation without flattening it, and what individuals' roles and identities have to do with it.

This chapter sets out the paper's argument in full, then shows how the DLA extends it and turns each of its ideas into a design decision. The first half (sections 5.2 to 5.8) is about the paper; the second half (sections 5.9 to 5.15) is about the DLA.

## 5.2 The Ontology–Folksonomy Divide

The paper begins from a gap between two communities and two kinds of knowledge representation.

On one side are **ontologies**: formal specifications of a domain that define the classes of individuals in it, the individuals themselves, and the properties (relationships) between them. An ontology's great benefit is that many applications can use the same domain consistently and reason over its relationships automatically. Its weakness is what the paper, following Horrocks, calls the "crispness" of ontologies: a relationship either exists or does not, with no room for degrees or probabilities. Crispness becomes a problem at scale, because users must agree on a common ontology, and in most domains experts and users disagree about some of its properties. Fuzzy ontologies have been proposed to soften crispness by attaching degrees to relationships, but, the paper observes, they still represent knowledge from **one viewpoint**: they say how strongly a relationship holds, not who thinks so.

On the other side are **folksonomies**: representations of domains built up through processes performed by many people, such as tagging content on a social bookmarking site (Vander Wal, 2005). A folksonomy carries a natural ranking or fuzziness: a tag applied to a page by hundreds of people is more strongly associated with it than one applied by two. It captures many viewpoints at once. But at the time the paper was written, that richness was available only to humans, as a tag cloud to look at or a corpus to search by hand. Computational semantic tools could not use it.

The paper names this lack of interoperability the **Ontology–Folksonomy Divide**. It would be valuable to connect the two, so that the semantics people create in folksonomies could be used by computational semantic tools, and the paper sets out to explore what that would take.

## 5.3 Two ways across the divide

The paper considers two architectures.

In the first, the knowledge accumulated by each individual's activity is represented as that individual's own ontology, and the many ontologies are combined so that algorithms can navigate the whole knowledge space. The paper finds three problems with this. The fuzziness of knowledge at the individual level is still not represented. Shared knowledge may remain separated because different ontologies use incompatible terms and identifiers for it. And the system retains redundant information.

In the second, the body of knowledge is stored in **one crisp ontology** that describes everything, including diverging knowledge, so that it is searchable and consistent across different views. The knowledge is then connected to the individuals who hold it by **reifications in a folksonomic layer**. A reification makes a statement into a thing that can itself be described: not merely "this page is about rabbits" but "Gwen tagged this page 'rabbit' on this date", a statement about a statement, which can carry who, when and with what weight. The paper argues that this second approach allows diversity, keeps the shared structure consistent, and makes it possible to study emergent behaviours in the body of knowledge.

The second architecture is the one the DLA adopts, and section 5.10 shows how.

## 5.4 Folksonomology and its reification

The paper defines **folksonomology** as "the study of emergent ontological properties arising from collaborative knowledge bases". The approach uses the emergent properties of the implicit relationships in tag clouds to create formalised semantics: the relationships loosely define the contextual environments of shared items, and through that context, and through both explicit and implicit relationships, meaning can be established.

Folksonomology is not limited to the meaning of tagged resources. The paper argues that studying tagging behaviour gives insight into the **roles** an individual or group occupies in a tagging-enabled social network, and into the digital identities involved.

**Folksonomological reification** is the next step. Producing tools that help individuals study these emergent relationships, discuss them with their communities and share their conclusions would let users undertake collaborative folksonomology. The study of emergent ontological properties would itself become an explicit, shared activity. That is what "reifying" folksonomology means: making the study a first-class thing people do together, not an analysis performed on them.

## 5.5 Theoretical strands

The paper draws on several fields, because folksonomies are an emergent semiotic phenomenon arising from community activity, and studying them needs psychology, sociology and computing together. It notes that a folksonomy may represent the development of new language: it reuses existing words, but the way they are combined and the meanings attached to them reflect the community that produces them.

### 5.5.1 Activity theory, modified

The paper uses Engeström's activity theory (Engeström, 1999), in which an activity system has six parts: subject, object, tools, rules, community and division of labour. It modifies the usual triangle for social software. Treating rules and division of labour as defining the community's formal and semi-formal roles, and grouping the multiplicity of individual goals with communal objectives in the object, it places **tools at the centre**: the folksonomy is a dynamic tool, created and used by the community's members, and in communities that form around social software there would be no community without the tools. There is accordingly no direct link between individual subjects and the community in the modified model; the connection runs through the tools. The paper notes that in other settings, such as a technology steward choosing tools for a community of practice, the object and community become more central and the key concern is choosing tools that link individual goals closely to community objectives.

### 5.5.2 The wisdom of the crowd, and its conditions

Folksonomology, the paper says, is the study of the formation of rules by "the wisdom of the crowd" (Surowiecki, 2004). It recalls Galton's analysis of estimates of the weight of an ox at a country fair: the median estimate was within one per cent of the true value, though the distribution of estimates was not normal. But Galton's estimates were independent, because they were entries in a guessing competition. Tagging data is not like that: people choosing a tag can see the existing tags, although not all of them use that information, so there is no reason to expect the same statistical behaviour. Independence is a condition of crowd wisdom, and social tools erode it.

### 5.5.3 Roles

The paper proposes a taxonomy of roles to support discussion. In social bookmarking: the **Bookmarker** tags for personal use, in their own terms; the **Explorer** tags to raise awareness of content for others, using pre-agreed or easily found tags; the **Editor** deliberately adds tags that seem appropriate but are missing from the existing set; the **Translator** adds tags in other languages; and there are disruptive individuals who poison the system with inappropriate tags. In fuller social networking there are more: **Explorers** who find content outside the local network and post it; **Writers** who produce their own content (a subset of whom are **Diarists**); **Reviewers** who analyse existing content, bridging Explorers and Writers; **Socialites** who add content in the course of conversation; **Readers** who consume without contributing; **Classifiers** who devote time to meaningful, consistent tagging; **Ambassadors** who carry content between services and communities; and the **Troll** and **Flamer** inherited from Usenet. Any role can be domain-specific (an Academic Explorer, a News Explorer). Roles can also be composites: the **Technology Steward** (after Wenger and colleagues) combines Explorer, Reviewer, Leader and Mentor strands in selecting and supporting technology for a community's benefit; the **Ethnographer** is a Reviewer of the community's practices and tools rather than its content, and is well placed to see how tools change through use.

The paper insists the names are provisional: their final definitions will come about as a folksonomy.

### 5.5.4 Identity as meaning

Taking identity theory's view that identity refers to parts of a self composed of the meanings people attach to the multiple roles they play (Stryker and Burke, 2000), the paper argues that the roles a person adopts form a large part of their concept of self, and give meaning to their place in the group. These roles are reflections of **strands of identity**, which coexist in the individual although only one is active at a time. Roles relevant to the digital environment form a **digital social identity**: the identity of the person as seen by others in that environment, which in turn shapes the person's own view, because others' views determine their social interactions. This is reminiscent of symbolic interactionism, in which the self is a social construct (Blumer, 1969). The paper adopts Clarke's notion of the **digital persona**, the model of an individual that can be built from information about them (Clarke, 1994), and treats it as the sum of the person's digital identities, each a strand representing the person in a role in a context.

### 5.5.5 Communities and shared experience

Any community has norms, a lingo, ideals and shared experience. The lingo is emergent and evolves within sub-cultures. Newcomers, by definition, do not share the long-standing members' experience, which is why older forums recommended "lurking" before contributing. In social networks, where everyone sets their own agenda, tags can serve as topics followed across distributed sources: content is produced and tagged, discovered and re-tagged by Explorers, used by Reviewers as the basis of their own précis, and discovered again. Individuals are no longer confined to the role a topic-specific forum assigned them.

## 5.6 Activities modify trust: Amanda and Bob

The paper's central worked example concerns trust. Amanda has a social network, S. Its members hold experience-based opinions of Amanda, formed from the content Amanda shares and their communication with Amanda: that is, from the roles Amanda adopts in the group. Every member also has a model of how far they trust the others, in relation to their roles: whether an individual's expressed opinions match the member's own experience, whether they reliably do what they commit to, and whether it is reasonable to expect them to rise to a particular challenge.

Bob re-shares a link Amanda posted, so that members of Bob's network, T, who are not in S can see it. Even this simple act is a positive affirmation of Amanda in the Explorer role. There are two cases.

**Without attribution**, Bob (or the technology Bob uses) does not credit Amanda. Members of both S and T may be aware of the relationship, but members of T who are not in S cannot know that Bob is drawing on Amanda. Only those in both networks benefit from Bob's expression of trust in Amanda's Explorer role. There may be a negative effect on S's trust in Bob, because Bob gives no credit, and members of T may form a false impression of Bob's exploratory abilities.

**With attribution**, Bob makes clear that the re-post is something Amanda drew to Bob's attention. Everyone who sees the re-post learns about the relationship between Bob's and Amanda's roles. Bob does not gain credit at Amanda's expense, and both benefit appropriately from the exchange that actually took place.

The impact of Bob's decision depends on three things: whether Bob attributes Amanda, the size of T, and the overlap between S and T. The paper argues that T's interest in the resource itself matters less than one might expect: even if T find the item dull, they learn that Bob sometimes posts dull things, and, if Bob attributed it, that Bob sometimes re-posts things Amanda posted.

With attribution, members of T learn about the subject matter, about Amanda's interests, about Bob's interests, and about Bob's interest in Amanda's interests. They gain two contacts for the topic, for active dialogue or passive enquiry. Without attribution, most of T learn only of the resource and Bob's interest in it. If they find it dull, it reflects on Bob; even if they find it interesting, Bob loses out, because Bob's network cannot expand its communal knowledge as fast as it otherwise would.

Attribution also increases T's trust in Bob. Without it, Bob may have found the item unaided or may be passing on someone else's find. With it, there is a tendency to trust the information more, since two or more people have now recommended it, and to trust Bob's behaviour in the Explorer role, since someone who attributes Amanda is likely to attribute others.

The paper adds a structural observation: each member of T is at the centre of their own network, and T exists only because Bob is at its centre. Networks are useful neither when very small (no room for synergy) nor when nearly universal (information overload and lack of classification).

## 5.7 Trust in ontologies, and consensual reality

### 5.7.1 The binary problem

Ontologies do not directly support the fuzzy nature of trust; that is more the territory of belief networks and probabilistic inference. Most folksonomical tools also support only a binary view: a resource is tagged "rabbit" or it is not; Manu likes seeing Gwen's tagged content or does not; Louise is Manu's "friend" or is not. What is missing is the fine grain of "this is 90 per cent likely to be a picture of a rabbit", "I like Gwen's posts about fluffy mammals but not about shotguns", and rules for friendship of the kind "Geoff can see anything I post; Randolph can see anything not tagged 'socialising'". The examples anticipate three things the DLA needs: graded belief, domain-scoped trust, and selective disclosure.

### 5.7.2 Parallels between folksonomies and selves

In folksonomology, semantics emerge from social behaviour with reference to resources and relationships. The paper sees a close parallel in the emergence of the semantics of the individual: the roles a person occupies in a community give the person meaning; digital identities are the meaning of the digital persona in specific contexts. Meaning comes from implicit behavioural relationships as well as from explicit acts of creating relationships.

### 5.7.3 Consensual reality

To communicate about something we need shared ground. The paper calls this **consensual reality**: the shared reality formed by negotiating our subjective realities through ordinary social discourse and formal interaction; the meaning we extract from relationships we observe, after checking with others that our view of the meaning is sufficiently similar to theirs. Consensual reality is the often implicit ontology produced through multi-agent collaboration: the folksonomy.

The meaning of a symbol is formed subjectively from past experience, but people make it usable socially by negotiating iteratively with the community. Negotiation happens only where there is enough shared interest, so symbols at the periphery of communal interest stay vague, while those at the core are well defined, in the sense of having better consensus. The same holds for roles: roles central to how a community works are better defined because they are negotiated more. People with well-defined roles have more connections, and tend to define themselves in terms of the community's shared experience. Community membership drives interest, since interest is influenced by peers' responsiveness, so communities have a positive feedback mechanism that focuses them on particular issues. From an educational perspective, the paper concludes, this is a reason to encourage membership of multiple communities, to broaden a learner's interests.

## 5.8 The paper's conclusions

The paper concludes that personal identity is best represented as a multi-faceted whole, with strands of identity making up the perception of self; that within a community, the strands are reflected outwards as roles; that roles can be emergent or more or less rigidly defined; and that people tend to adopt roles that suit them, given the other members available. Emergent roles are described by the folksonomy; formal ones by an ontology. As communities become more transient and ad hoc, the divide grows and methods for analysing and supporting folksonomical community become more important. Folksonomies enable automated semantic role analysis and tools for collaborative working and communities of practice; the parallel between the role model and the strands-of-identity model of self suggests such tools may also help individuals introspect about their role choices.

It ends with a forward-looking remark: if the psychological aspects of the modelling are well founded, further folksonomological research might even provide a basis for work towards the development of emergent conscious computing. In the shorter term, the next steps are tools that identify roles from behaviour, support collaborative working and learning, and build explicit representations of trust networks from communities' social interactions.

The DLA can be read as a sustained attempt at those shorter-term steps, under a much stricter discipline about the longer-term remark (Chapter 3).

## 5.9 The extension: meaning as a property of relationships

The DLA extends the paper's argument in one direction. The paper showed that meaning in a folksonomy emerges from relationships among people, tags and resources. The DLA generalises this:

> Meaning is not a property of information alone. It is a property of the relationships in which information stands.

A Claim becomes meaningful, on this view, through five kinds of relationship:

- **Attribution**: who asserted it, in what role, on whose behalf. "Recursion requires a base case" means something different as a textbook's claim, a confused learner's claim, and a peer explainer's claim.
- **Use**: what it has been used for, what it supported, which investigations relied on it, which learners it helped.
- **Trust**: how far its claimant is trusted in its domain, by whom, and why.
- **Context**: the Activity, Community and Concepts it belongs to; whether it is foundational, operational or ephemeral.
- **Community participation**: whether a community has taken it up, contested it, or converged on it.

A Claim stripped of all five is a string. The architecture therefore places relationships alongside entities as fundamental (AP1), and the architectural thesis names relationships as the primary social substrate. This decision directly shapes trust modelling (trust is a relationship, not a property), identity modelling (identity is a pattern of roles in relationships), community modelling (a community is a pattern of relationships, not a container), and knowledge representation (knowledge is attributed claims in relationships, not bare facts).

## 5.10 The reified layer becomes attributed Claims and Stances over a shared concept graph

The paper's preferred architecture was one crisp ontology plus a reified folksonomic layer. The DLA implements it directly.

| Paper | DLA | Owner |
|---|---|---|
| One crisp ontology | The shared Concept graph and the ontology's element kinds (Concept, Resource, Relationship) | model-service |
| A statement in the ontology | A Claim: a reified proposition with a content hash so that the same proposition asserted by different claimants is recognised as the same | model-service |
| A reification connecting a statement to an individual | The Claim's claimant and Evidence; a Stance (holder, Claim, position, opinion, rationale) | model-service; identity-service for learner Stances; reflection-service for the DLA's own |
| Fuzziness at the individual level | The opinion on each Stance, with explicit uncertainty | as above |
| Diverging knowledge stored consistently | Conflicting Claims coexist; conflicting Stances on one Claim coexist; Contradictions are recorded, not suppressed | reflection-service |
| Emergent behaviour in the body of knowledge | Community-converged Claims, inferred roles, trust networks | community-service; trust-service |

The design works because the shared layer and the reified layer are kept apart. The Concept graph is shared: there is one Concept for "object reference in Java", not one per learner. That is what makes it searchable and consistent across viewpoints, as the paper wanted. Claims are statements over that graph, de-duplicated by content hash so that one proposition is one Claim. The reified layer is Stances and attributions: who holds what position on which Claim, with what opinion. Ama's misconception, the textbook's statement, the DLA's Belief and Sam's lecture notes all attach to the same Claim, as different Stances and different evidence. Nothing is lost by sharing, and nothing is forced into agreement.

The paper's worry about the first architecture, that many separate ontologies would keep shared knowledge separated by incompatible terms, is answered by the shared Concept graph. Its worry that fuzzy ontologies represent one viewpoint is answered by putting opinions on Stances, which have holders, rather than on Claims, which do not.

## 5.11 Roles and identity strands become model elements

The paper's taxonomy of roles becomes the DLA's Role element kind (Ontology chapter 6, `04-ontology/06-models-identity-community.md`). Roles are inferred from behaviour, not declared: community-service observes participation (`ParticipationObserved`) and identity-service records `RoleInferred` when a pattern supports it, with an opinion and evidence. The paper's taxonomy (explorer, writer, reviewer, classifier, editor, translator, ambassador, socialite, reader, technology steward, mentor, ethnographer) appears in the glossary's definition of Role as the starting vocabulary, with the paper's own proviso: the final definitions will emerge from use. A community may develop roles the taxonomy lacks, and the DLA should be able to name them from the community's own lingo.

Roles serve as **trust domains**. Trust is keyed by (trustor, trustee, domain, facet), and a domain can be a Concept or a Role (ADR-003). This lets the DLA say, as the paper's members of S do, that it trusts Amanda highly in the Explorer role (Amanda finds good material) without saying anything about Amanda as a Reviewer (Amanda's analysis may be weak). It also gives the paper's distinction between trusting someone's opinions, trusting their reliability to do what they committed to, and trusting that a challenge is reasonable to place on them a place in the model: these correspond closely to Mayer, Davis and Schoorman's (1995) ability, integrity and benevolence facets, which the DLA uses (Chapter 6).

**Identity strands** become a structure in the identity model: each strand is one role enacted in one community ("Ama as peer explainer in the first-year programming group"). Strands coexist, as the paper says, and together form the digital persona as others experience it. The DLA keeps the paper's distinction between the identity others see and the identity a person holds of themselves: the DLA's inferred strands for Ama are the DLA's Claims, attributed to the DLA; Ama's own account of their roles is Ama's Stance. Chapter 8 develops this.

## 5.12 Attribution builds trust: Amanda and Bob in DLA event terms

The Amanda and Bob example can be replayed in the DLA's event vocabulary. Suppose `dla.reading-cop-01` supports a reading community. Amanda and Bob are Persons known to it, and its consent records permit modelling their contributions to the community. Bob's own network T includes people who are not in Amanda's network S. Sequence numbers are illustrative; schemas are in Volume 5.

### 5.12.1 With attribution

| Seq | Event | Producer | Content |
|---|---|---|---|
| 7001 | `ResourceIngested` | perception-gateway | Amanda posts a paper on peer assessment to the community |
| 7002 | `ParticipationObserved` | perception-gateway | Amanda contributes a resource; activity: community discussion |
| 7003 | `ClaimRecorded` | model-service | Claimant Amanda: "this paper is relevant to the community's current topic, formative assessment" |
| 7004 | `ResourceIngested` | perception-gateway | Bob re-shares the same resource (same content hash) to a wider channel, crediting Amanda |
| 7005 | `RelationshipChanged` | model-service | Attribution relationship: Bob's share derives from Amanda's |
| 7006 | `EvidenceAttached` | model-service | Bob's re-share attached to Claim 7003 as supporting evidence (an independent endorsement) |
| 7007 | `ConfidenceUpdated` | model-service | Confidence in Claim 7003 rises: two endorsements |
| 7008 | `TrustObserved` | trust-service | Evidence for trustor community, trustee Amanda, domain Role explorer, facet ability: a find endorsed by another member |
| 7009 | `TrustObserved` | trust-service | Evidence for trustee Bob, domain Role explorer, facet integrity: attribution given |
| 7010 | `TrustRevised` | trust-service | Amanda's explorer-ability opinion and Bob's explorer-integrity opinion updated, each with an explanation record citing 7004–7006 |
| 7011 | `RoleInferred` | identity-service | Amanda's explorer role in this community gains support |

Every one of the paper's claims about the attributed case has a counterpart. Members of T learn of Amanda (the attribution relationship at 7005 is visible to anyone the share is visible to). The information is trusted more (7007: two endorsements). Bob's integrity as an explorer is credited (7009). Amanda's ability as an explorer is credited (7008). And T gains two contacts for the topic, because the DLA can now suggest either Amanda or Bob to someone asking about formative assessment.

### 5.12.2 Without attribution

| Seq | Event | Producer | Content |
|---|---|---|---|
| 7004′ | `ResourceIngested` | perception-gateway | Bob re-shares the resource with no credit |
| 7005′ | `EvidenceAttached` | model-service | Bob's post asserts the same proposition (same content hash as 7003), so no new Claim is created; Bob's assertion is attached to Claim 7003 as evidence, with Bob as its source |
| 7006′ | `TrustObserved` | trust-service | For members who can see both posts: weak negative evidence on Bob, domain Role explorer, facet integrity (re-share without credit of a find visibly made by another) |

Row 7005′ shows what the shared Concept graph and content hashing buy. Because the DLA recognises the proposition as the same, it can see what members of T who are not in S cannot: that Bob's post repeats Amanda's find. Whether that counts as evidence about Bob's integrity depends on whether the original was visible to Bob's audience and whether the community's norms expect credit, which is a community-specific Claim the DLA holds as a Stance of the community, not an absolute rule. The DLA does not punish Bob for not attributing; it records what was observed, attributes the observation, and lets trust follow from evidence.

### 5.12.3 What the DLA adds

The DLA can do something the paper's networks could not: it can **restore attribution** that the technology dropped. If Bob's share arrives through a tool that strips credit, the DLA can still relate it to Amanda's post by content hash, and when it suggests the resource to someone, it can credit Amanda. In doing so the DLA itself acts in the Explorer role with good integrity, and the paper's argument applies to it: attributing its sources makes the DLA more trustworthy to the people it serves. This is why the DLA never discards attribution (ANTI-08) and why its own outputs cite the Claims and claimants they rest on.

## 5.13 Consensual reality as community-converged Claims

The paper's consensual reality, the often implicit ontology a group produces through collaboration, becomes in the DLA a computed, explicit, and always attributed structure.

A community's consensual reality, as the DLA represents it, consists of the Claims, Concepts and vocabulary its members converge on. Convergence is computed from members' Stances, weighted by their participation in the community and by trust in them in the relevant domain, and fused (Chapter 6). The result is itself a Stance held by the Community: "the first-year programming group accepts that 'print the boundary' means adding output at loop boundaries to check off-by-one errors", with an opinion and an explanation record listing whose Stances contributed.

Three properties carry over from the paper.

**Vagueness at the periphery.** Symbols at the periphery of communal interest are vague; those at the core are well defined. In the DLA this is literal: a Community's Stance on a peripheral Claim has high uncertainty, because few members have taken positions and their positions have little support; its Stance on a core Claim has low uncertainty. The DLA does not need a separate representation of "core" and "periphery". Uncertainty already represents it.

**Negotiation.** Consensual reality is negotiated. In the DLA, changes in members' Stances revise the community's Stance; a newcomer's dissent is weighted by their (initially small) participation and (initially uncertain) trust, but it is recorded, and if it is taken up by others it moves the consensus. The DLA's record of how a community's Stance changed over time is a record of the negotiation.

**Positive feedback.** Communities focus themselves. The DLA can observe this as narrowing concentration of the community's Claims and vocabulary on a few Concepts, and, following the paper's educational conclusion, can encourage learners to participate in more than one community.

Consensual reality is never presented as truth. A community's converged Stance is attributed to the community, and the DLA's own Belief on the same Claim may differ. A study group may converge on a misconception; the DLA records the group's Stance, holds its own, and treats the divergence as a Gap worth raising with the group, carefully.

## 5.14 The Editor and the danger of suggestion

The paper contains a short passage that is perhaps its most important lesson for a system like the DLA. Seeing the existing tags for an item tends to make most users choose from them, especially when the system "helpfully" suggests commonly used ones. This may make the body of tags more coherent, but it may harm the value of the exercise: individuals accept suggestions even when the suggested word is not the one they would have used, and the community ends up with a narrower focus in its tag cloud that does not express the richness of the content. The strongest defence, the paper says, is to foster the **Editor** role: people who examine the existing tag set and extend it with less obvious but still relevant tags.

The DLA suggests things constantly: resources, explanations, methods, peers to consult, terms for Concepts. Every suggestion carries the same risk. If the DLA always suggests the most trusted resource, the most common explanation, the most successful method, it will narrow the learner's and the community's view, and because its suggestions are taken up and then count as evidence of the resource's or method's value, the narrowing will reinforce itself. This is the Surowiecki point in another form: crowd wisdom depends on independence, and a system that coordinates everyone's choices erodes it.

The architecture responds in four ways.

1. **Suggestions are traceable as interventions.** When a learner adopts something the DLA suggested, the causation identifiers on the resulting events lead back to the `ResponseDelivered` event that carried the suggestion, so evidence that followed a DLA suggestion can be told apart from independently arrived-at endorsements without any new field. Trust-service and model-service should discount suggestion-following evidence relative to independent endorsements, so that the DLA's own suggestions do not inflate the trust and confidence in what it suggests. (The discount rule is proposed for ADD chapter 7; see the Additions section of this volume's README.)
2. **Diversity is a goal.** Discovery-service and interaction-service are given standing goals to include, where appropriate, a less obvious alternative alongside the most supported one, and to show where opinion is divided. A suggestion phrased as "most people in your group found X useful; Y takes a different approach that some prefer" leaves room for an Editor.
3. **The Editor role is recognised and valued.** Role inference includes editor-like behaviour (adding relevant but missing Concepts, links or perspectives). The DLA trusts people in that role for what it is: a source of variation the community needs.
4. **Concentration is monitored.** Reflection-service can track how concentrated a community's vocabulary and resource use are over time, and how much of that concentration follows DLA suggestions. A sharp narrowing that tracks the DLA's suggestions is a signal for review. The same monitoring supports the Einstellung concern of Chapter 3, section 3.7.2, applied to the DLA's own method choice.

## 5.15 Summary of design consequences

| Idea from the paper | DLA design decision | Reference |
|---|---|---|
| Ontology–Folksonomy Divide; one crisp ontology plus reified layer | Shared Concept graph; Claims de-duplicated by content hash; Stances and attributions as the reified layer | ADR-002; Ontology chapter 3 |
| Fuzzy ontologies represent one viewpoint | Opinions sit on Stances, which have holders | Chapter 6; Ontology chapter 1 |
| Folksonomological reification: the study made shared | Communities, roles and trust are explicit model elements people can inspect and contest | ADR-008; ADR-017 |
| Roles taxonomy | Role kind, inferred from participation; roles as trust domains | Ontology chapter 6; ADR-003 |
| Identity strands; digital persona | Identity model as a set of strands; DLA's view kept separate from the person's own | Chapter 8; ADD chapter 9 |
| Activities modify trust; Amanda and Bob | Attribution as trust evidence (integrity facet); endorsements as confidence evidence | Chapter 6; ADD chapter 7 |
| Binary tools lack fine grain | Graded opinions; domain-scoped trust; selective disclosure | ADR-003; AP7 |
| Consensual reality | Community Stances computed from members' Stances, weighted and attributed | Chapter 9; Volume 7 |
| Vagueness at the periphery | Uncertainty in community Stances | Chapter 6 |
| Suggestion-driven narrowing; the Editor | Suggestions recorded and discounted; diversity goals; Editor role valued; concentration monitored | Chapter 7; ADD chapter 8 |
| Emergent conscious computing as a distant possibility | A research hypothesis only, under the weak-AI claims discipline | Chapter 3; ADR-013 |
