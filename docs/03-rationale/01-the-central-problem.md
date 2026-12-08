# Chapter 1: The Central Problem

## 1.1 Two ways of describing what an educational system is for

There are two broad ways to describe what a piece of educational technology is for.

The first describes it as a means of **information delivery**. Content exists; learners need it; the system's task is to get the right content to the right learner at the right time and to check that it arrived. Under this description the main design questions are about content (how it is authored, stored, indexed and sequenced), assessment (how arrival is measured), recommendation (which item comes next) and communication (how messages move between teachers, learners and the system). Learning management systems, content repositories, adaptive quiz engines and most recommender systems in education are built around this description, and they do useful work under it.

The second describes educational technology as support for **model development**. A learner is not a container that content is put into. A learner builds, tests, repairs and sometimes abandons internal models: of how a programming language evaluates an expression, of what a historian means by "source", of how a group of peers works, of what they themselves are good and bad at. Under this description the main design questions are different. What model does the learner currently hold? Where does it break? What experience would expose the break? Who else holds a better model, and is the learner in a position to learn from them? What does the learner believe about their own competence, and is that belief accurate?

The Digital Learning Assistant (DLA) is built on the second description. This chapter explains why the first description is insufficient, why the arrival of capable language models has made the first description more tempting rather than less, and what the DLA asks instead. The rest of this volume traces the architectural consequences.

## 1.2 The question-to-answer paradigm

Modern AI systems have largely kept the information-delivery perspective and given it a new interface. The dominant interaction pattern is:

```
Question  ->  Answer
```

A person asks; the system responds. The quality of the system is judged by the quality of the response: whether it is correct, fluent, relevant and fast. Retrieval-augmented generation refines this by fetching documents before answering, and agent frameworks extend it by letting the system call tools on the way to an answer, but the unit of work is still a single exchange that begins with a question and ends with an answer.

This paradigm has three properties that matter for education.

First, it is **stateless with respect to understanding**. A question-answering system may keep a conversation history, and it may keep a store of documents, but it does not keep a structured, revisable account of what the person it is talking to understands. Each question is answered on its own merits. If the same learner asks about Java object references on Monday and about parameter passing on Thursday, an answer-centric system has no representation of the fact that both questions come from one underlying misunderstanding.

Second, it **locates value in the response**. The system is optimised so that the answer is good. Whether the learner's model improved as a result is outside its scope, because the learner's model is not something it represents.

Third, it **treats the question as given**. The learner's question is taken as the correct starting point. Often it is not. A learner who asks "why does my loop print the last value five times?" is asking about a symptom; the cause is a model of variable capture or reference semantics that needs repair, and the most useful response may be a question back, a small experiment, or a pointer to a peer who struggled with the same thing last week.

None of these properties is a defect in a search engine or a reference tool. They become defects when the system's purpose is learning.

## 1.3 Why answer-centric AI misses learning

Learning is a change in a learner's models. An answer can contribute to that change, but only under specific conditions: the learner must be ready to integrate it, it must connect to something the learner already holds, and the learner must have some way to check whether the new model works. An answer delivered without those conditions is information the learner possesses for a while and then loses, or worse, a fluent statement the learner accepts without the model that would let them use it.

Three features of learning are invisible to an answer-centric system.

**Misconception is structured.** Learners rarely hold random errors. They hold coherent but wrong models that make correct predictions in familiar cases and wrong ones elsewhere. A learner who believes that assignment copies an object will predict correctly whenever objects are not mutated after assignment, which in early exercises is most of the time. The model survives because it usually works. A system that answers each question correctly, without representing the model that generated the question, will patch symptoms one at a time and leave the model intact.

**Understanding is coherence.** A learner understands a topic when their models of its parts fit together and support each other, so that knowing one thing constrains what they expect of another. This is a property of the relationships between claims, not of any single claim. An answer-centric system that stores documents or conversation turns has no representation of those relationships, so it cannot tell coherent understanding from a collection of memorised answers.

**Learning is social and extended in time.** Learners learn from and with other people, over weeks, terms and years. The trajectory matters: whether a learner is moving from the edge of a community of practice towards its centre, whether their confidence is tracking their competence, whether a misconception from October has returned in March. A system whose unit of work is one exchange cannot represent a trajectory.

## 1.4 What goes wrong when systems are built answer-centric

The failures that follow are not hypothetical failures of bad systems. They are what well-built answer-centric systems do when placed in educational settings, because they are doing what they were designed to do.

### 1.4.1 The correct answer that confirms a wrong model

Ama, a first-year student, writes Java code that adds the same `Point` object to a list three times, changing its coordinates between additions, and is surprised that the list holds three copies of the final point. Ama asks an assistant why. The assistant explains, correctly, that the list holds three references to one object, and shows how to create a new `Point` each time. Ama fixes the code. The exchange is a success by every measure the assistant can see.

Two weeks later Ama passes an `ArrayList` to a method that clears it, and is surprised that the caller's list is empty. Ama asks again. The assistant explains again, correctly. Each answer was accurate; neither touched Ama's model, which is that variables hold values and that the first surprise was a peculiarity of lists. Ama has learnt two facts about lists and nothing about references. The assistant had no way to notice, because it did not hold a model of Ama and so could not see that the second question had the same cause as the first.

A model-centric system records, after the first exchange, a learner Stance: Ama holds, with moderate confidence, a claim that assignment copies objects. It records a Gap: the DLA does not know whether the misconception extends beyond lists. When the second question arrives, it is evidence about that Stance, and the right response is not another local fix but an activity that exposes the model directly (see Chapter 2, section 2.8, for the full worked example).

### 1.4.2 The fluent explanation that replaces the struggle

Chen is working through a recursion exercise and is stuck. An answer-centric assistant, asked for help, produces a complete, well-commented solution. Chen reads it, understands each line, and submits it. In the examination, Chen cannot write a recursive function from scratch.

The explanation removed the productive part of the struggle: the moment at which Chen would have had to construct a model of how the call stack unwinds. Reading a correct solution and understanding each line is a different activity from generating one, and it builds a different, weaker model. The assistant could not distinguish "Chen needs the answer" from "Chen needs to be helped to find the answer" because that distinction lives in a model of Chen's current state and goals, which it did not have.

A model-centric system holds Chen's goal (to be able to write recursive functions unaided, adopted at the start of the module), Chen's competence estimate for recursion as an attributed Claim with evidence, and Chen's stated preference for hints over solutions. The question "how should this request be answered?" is then a reasoning task with inputs, not a reflex.

### 1.4.3 Confidence without calibration

Dara uses an assistant heavily through a statistics module, asking it to check every answer before submission. Dara's marks are good. Dara's self-assessment, recorded in a module survey, is "confident". In the final, unassisted examination, Dara performs poorly.

The assistant was, in effect, part of Dara's cognitive system for the whole module, and neither Dara nor the assistant had any representation of how much of the performance came from which part. An answer-centric system does not model the learner's self-model, so it cannot detect a growing gap between how competent a learner believes they are and how competent the evidence says they are. The DLA represents both: Dara's own Stance on the Claim "Dara can carry out a two-sample t-test unaided", and the DLA's evidence-based confidence in the same Claim. A divergence between the two is a Gap that the DLA can raise with Dara, openly, through the open learner model (ADR-017).

### 1.4.4 Answers without sources, sources without trust

Eli asks an assistant whether a particular claim about learning styles is supported by research. The assistant gives a confident, fluent answer. Eli cannot tell whether the answer reflects the weight of evidence, a popular misconception repeated widely in its training data, or a single persuasive source.

The answer-centric paradigm treats the response as the product, so provenance is optional decoration. For learning it is the substance. A learner who is told "this is true" learns a fact. A learner who is shown "these three sources claim this; this meta-analysis claims the opposite; here is why the meta-analysis carries more weight in this domain" learns how claims are weighed, which is a model they can reuse. The DLA stores Claims with claimants and evidence, never bare facts (AP2, ADR-002), and keeps confidence (how well supported) separate from trust (how far to rely on the source) so that it can show Eli both (Chapter 6).

### 1.4.5 The community the system cannot see

Ben belongs to a study group of six first-year students who meet weekly. Over a term, the group develops shared vocabulary for debugging ("print the boundary", "rubber-duck it"), a habit of reviewing each other's pull requests, and an informal division of labour in which one member explains data structures and another knows the build tools. None of this is visible to an answer-centric assistant that each student uses separately. Each student's questions are answered individually, sometimes with explanations that cut across the group's shared vocabulary, and the assistant cannot suggest "ask Chen, who explained exactly this last week", because it has no model of the group, of Chen's role in it, or of the trust the group places in Chen on this topic.

The DLA treats communities as inferred patterns of participation (AP11, ADR-008) and roles as trust domains (Chapter 5, Chapter 9). Pointing Ben towards Chen is a consequence of modelling who knows what, who trusts whom for what, and whether Chen's participation and consent settings make the suggestion appropriate.

### 1.4.6 The system that only exists when spoken to

Finally, an answer-centric system does nothing between questions. It does not notice that a contradiction has appeared between two claims it accepted last week, that a learner's goal has gone untouched for a month, or that a source it relied on has since been retracted. Its existence is driven by conversation.

Learning does not happen only during conversations, and neither does model maintenance. The DLA has an agenda of cognitive work (reviews due, gaps to consider, goals to advance) that runs whether or not anyone is talking to it (AP10; ADD chapter 8, `02-architecture/08-goals-discovery-reflection.md`).

## 1.5 What the DLA asks instead

The DLA replaces "How can information be delivered?" with a different question:

> How do learners develop increasingly sophisticated models of themselves, others and the world, and how can a persistent participant in their learning support that development?

The question has three parts, each with architectural weight.

**"Models of themselves, others and the world."** The DLA must represent models of all three kinds: knowledge (claims about the world, with evidence), social structure (people, roles, communities, trust), and selves (learner models and the DLA's own self model). An architecture that represents only one of these, typically knowledge as documents, cannot support the development of the others.

**"Increasingly sophisticated."** Development is change over time. The architecture must represent change as a first-class thing, so that it can show a learner how their model has moved, explain why its own beliefs changed, and roll back changes that turn out to be harmful. This is why the DLA is event-sourced (ADR-004; Chapter 10).

**"A persistent participant."** The DLA is not a tool picked up and put down. It holds goals that last months, maintains relationships, and develops its own models alongside the learner's. Being a participant also means being accountable: its claims are attributed, its trust judgements explainable, and its learning subject to human oversight (ADR-014).

### 1.5.1 The consequence in one sentence

The architectural consequence of this shift is that **model maintenance takes priority over response generation**. An answer has value only because it reflects a model; a recommendation has value only because it reflects a model; a decision has value only because it reflects a model. If the models are poor, no amount of fluency in the response will make the system useful for learning, and if the models are good, the response can be generated by a comparatively simple process. This is ADR-001, and Chapter 2 develops it as a theory.

### 1.5.2 What this does not mean

The shift does not mean the DLA refuses to answer questions. A learner who needs a quick fact gets one. It does not mean the DLA is slow or ponderous in conversation: language models phrase its output (AP8), and most exchanges are short. And it does not mean that answer-centric tools are useless. A DLA may use a retrieval system, a search engine or a language model as an instrument, the way a researcher uses a library.

What it means is that every answer the DLA gives is a consequence of its models, and that every exchange is also an opportunity to improve those models: a learner's response is evidence about their Stances; a question is evidence about a Gap; a correction is evidence about a source's trustworthiness. The exchange is where evidence is gathered, not where the work ends.

## 1.6 Why the pressure towards answer-centric design is strong

It is worth stating plainly why future developers will be drawn back towards the answer-centric design, because the pressure is real and recurring.

Language models make answer-centric systems cheap to build and impressive to demonstrate. A prototype that wraps a capable language model in a chat interface, adds a vector store of course materials, and gives it a few tools will answer a wide range of questions well on the first day. A model-centric system that maintains claims, stances, trust relations and goals takes longer to build, and on the first day it may answer questions no better than the prototype, because its advantage lies in what it accumulates over weeks.

Evaluation practice reinforces this. It is easy to measure whether an answer is correct; it is hard to measure whether a learner's model improved over a term. Systems are tuned to what is measured.

And each individual shortcut looks reasonable. Storing a learner's misconceptions in a prompt rather than as model elements saves a service. Using a single reliability score for sources saves a table. Letting the language model write directly to the knowledge store saves a validation step. Each saving moves the system one step towards "chatbot plus memory store with DLA vocabulary", which is the conceptual regression that Chapter 11 describes and that Volume 9 lists as anti-patterns (ANTI-01 to ANTI-14).

The remaining chapters of this volume exist so that each of those shortcuts can be recognised for what it costs.

## 1.7 Summary of consequences

| Answer-centric assumption | DLA position | Where justified |
|---|---|---|
| The unit of work is one exchange | The unit of work is a model element; exchanges produce evidence | Chapter 2; ADR-001 |
| Knowledge is content or documents | Knowledge is attributed Claims with evidence and confidence | Chapter 7; ADR-002 |
| Source reliability is a property of the source | Trust is directed, domain-scoped and faceted | Chapter 6; ADR-003 |
| The learner is a query source | The learner is modelled, openly, and can contest the model | Chapter 8; ADR-017 |
| Groups are user lists | Communities are inferred patterns of participation | Chapter 9; ADR-008 |
| Ignorance is absence of data | Gaps, Questions and Contradictions are first-class | Chapter 7; ADR-006 |
| The system acts when spoken to | The system maintains an agenda and runs continuously | Chapter 10; AP10 |
| The language model is the system | Language models work at the boundary and propose | Chapter 10; ADR-009 |
