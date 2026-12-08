# Chapter 4: Social Cognition and Human Relationships

## 4.1 Why relationships matter

The DLA concept began from a belief that meaningful cognition develops within relationships. Knowledge is not simply acquired from information sources; it develops through dialogue, collaboration, challenge, apprenticeship and participation. A learner who reads a textbook alone learns something. A learner who argues about the textbook with a peer, is corrected by a tutor, watches an expert apply it, and later explains it to a newcomer learns something different and usually deeper, and changes their standing in a community as they do so.

This chapter sets out why the DLA treats human relationships as central to its design, what humans contribute that other sources do not, the foundational assumption that follows, and how humans and DLAs can develop together. It ends with the architectural consequences, gathered under AP11: human participation is central, not a user-interface concern.

The view is not new. Symbolic interactionism holds that people act towards things on the basis of the meanings those things have for them, that those meanings arise out of social interaction, and that they are handled and modified through an interpretive process as people deal with what they encounter (Blumer, 1969). Situated learning theory holds that learning is a feature of participation in communities of practice, not a transfer of content into individual heads (Lave and Wenger, 1991). Positioning theory holds that selves are produced in conversation, as people take up and are assigned positions in the storylines of interaction (Davies and Harré, 1990). The DLA takes these as working premises and asks what an architecture must contain to respect them.

## 4.2 Five forms of social learning

Each of the five forms named above makes a distinct demand on the DLA's models. They are taken in turn, each with its architectural consequence.

### 4.2.1 Dialogue

In dialogue, two parties exchange and refine meanings. Each turn is a response to the other's previous turn, and each party's model of the topic changes as the dialogue proceeds. Dialogue differs from question-and-answer in that both sides are changed by it, and in that the meaning of a turn depends on the history of the exchange.

For the DLA, dialogue requires that each turn be both an action and an observation. When the DLA says something, the response is evidence about the learner's Stances, about the DLA's own explanation (a self-prediction: "this explanation will be followed by a correct attempt"), and about the relationship. Every learner turn is an `UtteranceReceived` observation, from which perception-gateway proposes Stance revisions, Questions and evidence. Every DLA turn is a `ResponseDelivered` event whose correlation identifier ties it to the episode. The dialogue as a whole is an Activity (Ontology chapter 2, `04-ontology/02-entities-and-relationships.md`) with a subject, an object and a history.

**Consequence:** conversation state is not a scrolling transcript held in a prompt. It is a set of model elements and events, so that a dialogue resumed after a week picks up the learner's Stances, open Questions and goals, not merely the last few messages.

### 4.2.2 Collaboration

In collaboration, several parties work towards a shared object. Their contributions are interdependent, and the outcome belongs to no one of them alone. Collaboration produces shared artefacts (a program, a report, an analysis) and shared understanding (what the group now takes for granted).

For the DLA, collaboration requires modelling the object of joint work, the contributions of each participant, and the division of labour among them. Activity theory provides the vocabulary: an activity has a subject, an object, tools, a community, rules and a division of labour (Engeström, 1999). The DLA's Activity elements carry this structure, and contributions are attributed to their authors.

**Consequence:** attribution must be preserved through collaborative work. When the DLA records that a group's analysis contains a claim, it records which member proposed it, who challenged it, and who supplied the evidence that settled it. Without that, the DLA cannot recognise each participant's role or trust them appropriately in future (Chapter 5).

### 4.2.3 Challenge

In challenge, one party disputes another's claim, and both must give reasons. Challenge is where weak models are exposed. A learner whose explanation is challenged by a peer discovers whether their model can withstand questioning; a tutor who challenges a correct answer ("are you sure? what if the list were empty?") tests whether the learner understands or has guessed.

For the DLA, challenge works in both directions. The DLA must be able to challenge a learner, constructively and at the right moment, which requires a model of what the learner can bear and what would be productive. And learners must be able to challenge the DLA: dispute its claims, contest its model of them, and change its mind. A DLA that cannot be argued with is an oracle, and an oracle teaches deference rather than reasoning.

**Consequence:** the DLA's Beliefs are Stances on attributed Claims, and a learner's counter-argument is Evidence that can revise them (`EvidenceAttached` followed by `ConfidenceUpdated` and possibly `BeliefRevised`). A learner's challenge to their own learner model is recorded as `LearnerModelContested` and enters as testimony (ADR-017). Both paths are ordinary model maintenance, not special handling.

### 4.2.4 Apprenticeship

In apprenticeship, a less experienced participant learns by working alongside a more experienced one, first on peripheral tasks, gradually taking on more central ones. Lave and Wenger (1991) studied apprenticeship among Yucatec midwives, Vai and Gola tailors, naval quartermasters and butchers, and found that what is learnt is not only a set of skills but a way of being a member of the practice. The apprentice watches, imitates, is corrected, and is given increasing responsibility as competence is demonstrated.

For the DLA, apprenticeship matters in two ways. It is a Method of discovery: the DLA can propose that a learner watch or work alongside a more experienced peer, and the evidence produced by apprenticeship is trusted differently from evidence produced by reading. And it is a model of trajectory: the DLA tracks how a learner's participation in a community moves over time, from observer towards practitioner (Chapter 9).

**Consequence:** Methods are first-class and include apprenticeship and observation; Participation is graded and changes over time (`ParticipationRevised`). The DLA can also stand in an apprentice relation itself, learning a community's practices from its experienced members during bootstrapping (ADR-014).

### 4.2.5 Participation

In participation, a person takes part in the ongoing life of a community: its conversations, its shared work, its norms and vocabulary. Participation is the broadest of the five forms, and it is the one through which identity is formed. Wenger (1998) argues that participation in a community of practice shapes not only what members do but who they are, and that learning is in large part the formation of identity within practice.

For the DLA, participation requires that communities be represented as patterns of activity rather than as membership lists, and that a person's identity be represented as a set of strands, each a role enacted in a particular community (Chapter 8). The DLA itself participates: it belongs, in a graded way, to the communities it supports, and its own identity strands are formed there.

**Consequence:** Community and Participation are inferred elements maintained by community-service (ADR-008); identity strands are maintained by identity-service; and the DLA's self model includes its own participation.

## 4.3 What humans provide

A DLA can operate without a human, and it may learn from other DLAs, from documents and from its own investigations. But humans provide five things that are scarce or absent from those sources. Each is described with an example and with what the DLA would lack without it.

### 4.3.1 Novelty

Humans bring problems, questions and perspectives the DLA did not anticipate. A learner who misunderstands recursion in a way no textbook describes gives the DLA a new Gap and a new region of the space of possible models. A researcher who connects two fields the DLA had not linked creates new relationships between Concepts.

Without this, a DLA's input is limited to what is already written down and what other DLAs produce, and other DLAs share much of its architecture and its language-model boundary. A population of DLAs learning only from each other risks converging on a shared set of models, the machine equivalent of the narrowing the folksonomological reification work observed when tagging systems suggest popular tags (Chapter 5). Human novelty is a supply of independent variation.

### 4.3.2 Context

Humans supply the situated detail that gives claims their meaning: that this module is assessed by project rather than examination, that this group meets on Thursdays and its members are anxious about the coming deadline, that "the build" in this lab means a particular toolchain. Much of this context is never written down.

Without context, a DLA's claims are correct in general and poorly fitted to the case at hand. Operational knowledge (Ontology chapter 7) is largely contextual, and humans are its main source.

### 4.3.3 Purpose

Humans have goals that arise from their lives: passing a module, building a portfolio, changing career, understanding something for its own sake. These goals give the DLA's activity direction. A DLA's own goals (resolve this Contradiction, improve calibration in this domain) are derivative: they serve the goals of the people and communities it supports, or they serve the maintenance of models that do.

Without human purpose, a DLA's agenda would be driven entirely by internal maintenance: reducing uncertainty for its own sake. That is not worthless, but it is aimless, and it gives no basis for deciding which uncertainties matter. The DLA's goal-service represents learner and community goals as persistent elements (`GoalAdopted`) alongside its own, and the agenda prioritises work that serves them (ADD chapter 8).

### 4.3.4 Values

Humans hold and negotiate values: what counts as good work, what is fair, what is worth knowing, how people should treat each other. Values shape which claims a community accepts, which behaviours it rewards, and which trade-offs it makes.

The DLA does not derive values from first principles. It holds some values by design (the claims discipline, privacy, attribution, the learner's control of their own model), represented as foundational Claims and as policy rules (policy-service). It learns others from the communities it participates in, as community norms, attributed to those communities and held as Stances rather than absolute truths. Without human values, the DLA would have only its designed values and no way to fit them to a particular community's practice.

### 4.3.5 Social grounding

Finally, humans provide social grounding: the check that a meaning is shared. When the DLA uses a term, a learner's response shows whether they understood it as intended. When the DLA proposes a Community, the members' behaviour shows whether they regard themselves as one. When the DLA infers that Chen plays a mentor role, the group's reaction to Chen's explanations shows whether others see Chen that way.

This is the consensual reality of Chapter 5: shared meaning negotiated through interaction. A DLA without human interlocutors has no external check on whether its meanings correspond to anyone's. Other DLAs can provide some grounding, but they are built on similar foundations and share similar blind spots.

## 4.4 The foundational assumption

The considerations above lead to a distinction that the DLA adopts as a foundational assumption:

> **Human interaction is not required for model maintenance. Human interaction is likely required for rich model maintenance.**

The distinction is subtle, and each half has consequences.

### 4.4.1 The first half: not required

A DLA can maintain models without humans. It can ingest documents, extract claims, attach evidence, compute confidence, detect contradictions, plan and run investigations, review trust in its sources, and revise its self model in light of checked self-predictions. Its agenda drives this work whether or not anyone is talking to it (AP10). It can interact with other DLAs under federation (phase P7).

This half has an engineering consequence: **the architecture must not depend on a human being present** to function. No service may block waiting for human input in order to keep its models consistent. Human input is an important source of evidence, but its absence must leave the DLA in a well-defined state, not a stalled one. This is one reason the DLA is built around an agenda and an event log rather than around a conversation loop (ANTI-01).

It also has a conceptual consequence: a DLA ecology might develop without humans. The architecture does not rule that out, and the research agenda (Chapter 11) includes it as a question.

### 4.4.2 The second half: likely required for richness

A DLA ecology deeply embedded in human learning and communities is likely to develop very differently from one that is not. The five contributions of section 4.3 are the reasons: novelty, context, purpose, values and social grounding. Without them, models may be maintained competently but will tend to be narrow (limited novelty), generic (limited context), aimless (no external purpose), value-thin and ungrounded.

The word "likely" is deliberate. This half is an assumption, and it is testable in principle. A comparison between DLAs that operate mainly among humans and DLAs that operate mainly among DLAs, on measures such as the diversity of Concepts modelled, the calibration of confidence against later evidence, and the rate at which Gaps are found and resolved, would bear on it. The architecture makes such comparisons possible because every model is a projection of a complete log.

### 4.4.3 Why the distinction is a design input, not a slogan

The distinction resolves a tension that would otherwise pull the design in two directions. If human interaction were required for model maintenance, the DLA would be a conversational system and its existence would depend on conversation. If human interaction were irrelevant, the DLA would be an autonomous knowledge engine and human participation would be a feature. The distinction makes the DLA neither: it is an autonomous maintainer of models whose richness depends on human participation, which is why human participation is a central architectural concern (AP11) and not an interface concern.

## 4.5 Human–DLA co-evolution

A DLA that works with the same people over months or years does not stay the same, and neither do they. This section considers the relationship as a developing system with four aspects: mutual learning, developmental relationships, trust formation and model coupling.

### 4.5.1 Mutual learning

In a working relationship, both sides learn. The learner learns the subject matter, and also learns how the DLA works: what it is good at, when to trust it, how to phrase requests to get useful responses. The DLA learns about the learner's models, goals and preferences, and also learns about itself: which explanations work for whom, which methods produce useful evidence, where its self-predictions fail.

The DLA's learning is visible. Its learner models are open (ADR-017); its self model is inspectable by a human reviewer; its trust relations have explanation records. The learner's learning about the DLA is not directly visible to the DLA, but it shows in behaviour. A learner who has learnt that the DLA is weak on statistics phrasing questions may start double-checking its statistics answers, and that pattern is evidence for the DLA about how the learner trusts it.

### 4.5.2 Developmental relationships

A relationship that lasts changes in kind. At the start of a module, the DLA's relationship with Ama is that of a new tutor with a new student: the DLA knows little about Ama, Ama knows little about the DLA, and interactions are cautious. Over a term, the relationship may develop: Ama brings harder problems, the DLA challenges more directly because it has evidence of what Ama can take, and the relationship carries shared history that both can refer to ("remember the `Point` problem?").

Developmental relationships also change roles. A learner may begin as the DLA's student and become, in some domains, its teacher, correcting it, supplying evidence it lacked, explaining a community's practice it did not understand. The DLA's trust in that learner in that domain should then rise, and its self model should record the learner as a source. The architecture supports this because trust is directed and domain-scoped (ADR-003): the DLA can trust Ama highly on the conventions of Ama's study group while trusting Ama's Java claims only moderately.

The DLA needs to represent where a relationship is in its development, because the right behaviour differs. Challenge that is productive in a mature relationship can be discouraging in a new one. The relationship's history (its events) and the trust relations in both directions are the representation.

### 4.5.3 Trust formation in both directions

Trust between a human and a DLA forms in both directions, and the two directions are different in kind.

The DLA's trust in a person is explicit: a set of Trust relations keyed by (trustor, trustee, domain, facet), each with an opinion computed from evidence counts (Chapter 6). It is built slowly from positive outcomes and damaged quickly by negative ones (asymmetric weights α < β), and it decays towards uncertainty without fresh evidence. The DLA can explain it: "I trust your claims about your study group's conventions because they have been confirmed nine times and contradicted once."

A person's trust in the DLA is implicit: it lives in the person's head and shows in their behaviour. The DLA cannot read it directly, but it can model it. Identity-service can hold, in the learner model, Claims about how the learner appears to trust the DLA in particular domains, inferred from behaviour (frequency of checking, acceptance of suggestions, challenges raised) and from what the learner says. Those Claims are the DLA's model of the learner's trust, not the trust itself, and the DLA should treat them with the same caution as any other inference about someone's mental state.

The DLA's own behaviour should merit the trust a learner places in it, on each of Mayer, Davis and Schoorman's three facets (1995). **Ability**: it should be competent in the domains where it is relied on and say clearly where it is not. **Integrity**: it should be consistent, keep its commitments, attribute its sources, and not overclaim (Chapter 3). **Benevolence**: it should act in the learner's interest, which sometimes means withholding an answer the learner wants so that they can find it themselves (Chapter 1, section 1.4.2), and always means not exploiting the learner's trust for engagement.

### 4.5.4 Model coupling

The deepest aspect of co-evolution is that each party models the other. The DLA maintains a model of Ama. Ama maintains a model of the DLA. Each acts on its model of the other, and each observes the other's actions, so each model is partly shaped by the other's model. This is **model coupling**.

Coupling has benefits. A DLA whose model of Ama includes "Ama prefers to try a problem before being given a hint" can act on that, and Ama, finding the DLA respects the preference, can rely on it, which makes the relationship more efficient. Over time the two models can converge on a shared understanding of how they work together, a small consensual reality of two.

Coupling also has risks, and the architecture must guard against them.

**Feedback loops.** If the DLA's model of Ama says Ama is weak at recursion, the DLA may give Ama easier recursion problems, which produce less evidence of strong performance, which confirms the model. The model becomes self-fulfilling. The defence is that confidence in learner-model Claims carries explicit uncertainty and decays without fresh evidence (Chapter 6), that discovery-service treats low-evidence learner Claims as Gaps to investigate rather than settled facts, and that Ama can see and contest the model (ADR-017).

**Over-reliance.** If Ama's model of the DLA says "the DLA will catch my mistakes", Ama may stop checking their own work, and Ama's competence in checking will decline. The DLA can detect the pattern in its learner model (Chapter 1, section 1.4.3) and raise it openly.

**Sycophancy.** If the DLA's model of Ama includes "Ama responds badly to disagreement", a DLA optimising for smooth interaction might stop disagreeing. This would corrupt the DLA's Beliefs (it would stop challenging Ama's misconceptions) and its integrity. The defence is architectural: the DLA's Beliefs are owned by reflection-service and change only by evidence, not by inferences about what the learner would like to hear; and the expression layer phrases disagreement more gently for such a learner but cannot change what the DLA believes (ANTI-10).

**Second-order modelling.** The DLA may need to model Ama's model of the DLA: "Ama believes I am reliable on Java but not on statistics." This is a model of a model of a model, and it is easy to get wrong. The DLA should hold such Claims with high uncertainty, base them on behaviour and statement, and prefer asking Ama to inferring when the matter is important.

## 4.6 Consequences for the architecture (AP11)

AP11 states that human participation is central, not a UI concern. The table and the paragraphs that follow it trace what "central" means in the design.

| Consequence | Mechanism | Where specified |
|---|---|---|
| People are model elements, not accounts | Person kind; `PersonRecorded`; identity strands | Ontology chapter 2; ADD chapter 9 |
| Each learner has a maintained, open model | Learner model in identity-service; `LearnerModelRevised`, `LearnerModelContested` | ADR-017; ADD chapter 9 |
| Learner Stances, including misconceptions, are first-class | Stance owned by identity-service | ADR-002; Ontology chapter 3 |
| Trust in people is directed, domain-scoped, faceted | Trust relation key (trustor, trustee, domain, facet) | ADR-003; ADD chapter 7 |
| Learner goals persist and drive the agenda | Goal elements owned by learners; agenda prioritisation | ADD chapter 8; ANTI-06 |
| Communities and roles are inferred from participation | community-service (`CommunityDetected`, `ParticipationRevised`); identity-service (`RoleInferred`) | ADR-008; ADD chapter 9 |
| Consent governs what is modelled and shared | policy-service; `ConsentRecorded`, `DisclosureGranted` | ADD chapter 11 |
| A human reviewer can freeze and roll back | audit-service; `LearningFrozen`, `RollbackPerformed` | ADR-014; ADD chapter 11 |
| The DLA does not depend on human presence to stay consistent | agenda-service; event-driven services | AP10; ADD chapter 8 |

### 4.6.1 Why "not a UI concern" matters

In many systems, the human is represented at the edge: there is a user interface, a user account, perhaps a profile, and everything behind the interface is about content. Improving the human side of such a system means improving the interface.

In the DLA, the human is represented throughout. Learner models are maintained by a core service, not by the interface. Trust in people is computed by trust-service from evidence, not stored as a preference. Communities are inferred by community-service from participation. Consent is enforced by policy-service on every disclosure. Interaction-service is the channel through which humans and the DLA exchange messages, but the models that make the exchange meaningful are in the epistemic, reflective and social layers.

The practical test is this: if the interface were replaced entirely (a chat window swapped for an email gateway, a voice interface or a forum integration) the DLA's models of its people should be unaffected. If replacing the interface would lose what the DLA knows about its people, human participation has been made a UI concern, and the design has regressed.

### 4.6.2 Storage, privacy and federation consequences

Because the DLA models people centrally, it holds personal data centrally, and that data is subject to UK GDPR. Learner models, Stances, Participation and trust in people are personal data. The architecture therefore needs purpose limitation (models used only for the learner's learning and the purposes they consented to), consent records, data subject access (the open learner model goes a long way towards this), erasure (which in an event-sourced log requires crypto-shredding or tombstoning and projection rebuild; ADD chapter 11), and retention by classification.

Federation inherits the same concerns. When `dla.pat-01` and `dla.ben-01` federate, each holds models of people the other does not know. Trust between the DLAs never implies access to those models (AP7). Any sharing is selective disclosure under a recorded grant (`DisclosureGranted`), at the granularity the person consented to (Volume 7).

## 4.7 Worked example: a term of co-evolution

The following sketch follows `dla.pat-01` and Ama over a twelve-week term. It is part of SCN-01; Volume 8 gives the full event sequence.

**Weeks 1–2.** Ama's learner model is nearly empty: consent settings, enrolment, module goals adopted at Ama's request ("be able to design a small class hierarchy unaided by week 10"). The DLA's trust in Ama is uncertain in every domain: (0, 0, 1). The DLA is cautious: it explains more than it challenges and offers probes rather than corrections. Its self model contains a self-prediction for new learners: "explanations at introductory level will be followed by a correct attempt within two exchanges in at least 60 per cent of cases". This prediction is checked as each episode completes (`SelfPredictionChecked`).

**Weeks 3–5.** The object-reference misconception appears and is resolved (Chapter 2, section 2.8). The DLA's model of Ama now holds several well-evidenced competence Claims and one resolved Stance. Ama has started bringing problems from their study group, and the DLA has begun to model the group: Ben, Chen and Dara appear as Persons through Ama's references, with Ama's consent, but the DLA holds only what Ama says about them, attributed to Ama.

**Week 6.** Ama corrects the DLA. The DLA claimed that the group's assignment allowed the use of a particular library; Ama says the module page was updated to forbid it, and links the update. The DLA's Claim is revised (`ClaimRevised`), the module page is ingested (`ResourceIngested`), and the DLA's trust in Ama in the domain "this module's current rules", facet ability, receives positive evidence (`TrustObserved`, `TrustRevised`). The DLA's self model records a limitation: its operational knowledge of this module's rules lags the module page, and it should check the page before asserting rules. This is a model change produced by a human that no amount of internal maintenance would have produced.

**Weeks 7–9.** Ama becomes more confident and asks for less explanation. The DLA's model of Ama's preferences is revised accordingly, and its responses become shorter and more challenging. The DLA notices that Ama now rarely checks their answers with it before submission, and that Ama's unaided performance on checked exercises remains high, which is evidence that Ama has not become over-reliant.

**Week 10.** Ama designs a class hierarchy unaided. The goal adopted in week 1 is satisfied (`GoalSatisfied`), with the evidence cited.

**Weeks 11–12.** Ama starts explaining reference semantics to newer members of the study group. Community-service, observing Ama's contributions (with consent) and the group's responses, revises Ama's participation (`ParticipationRevised`), and identity-service infers a peer-explainer role (`RoleInferred`). Ama's identity strand "peer explainer in the first-year programming group" is recorded. The DLA's trust in Ama's explanations of reference semantics, facet ability, has grown from uncertain to well supported, because the DLA has observed Ama's explanations working for others.

Across the term, both sides changed. Ama's models of Java, of the group and of themselves developed; the DLA's model of Ama, its trust in Ama, its knowledge of the module and its self model all developed too, and each change can be traced to the interactions that caused it.

## 4.8 Summary

Human relationships matter to the DLA because the forms of learning that produce deep understanding (dialogue, collaboration, challenge, apprenticeship and participation) are social, and because humans supply novelty, context, purpose, values and social grounding that no other source supplies as well. The foundational assumption is that human interaction is not required for model maintenance but is likely required for rich model maintenance. The architecture therefore never depends on a human being present, and is designed throughout for human participation. Long-term relationships between humans and DLAs are a developing, coupled system in which each models the other; the coupling brings efficiency and risk, and the architecture's explicit uncertainty, open learner models, evidence-only belief revision and human oversight are the guards against its failure modes.
