# Chapter 2: Vision and Architectural Thesis

## 2.1 Why the DLA exists

Most educational technology is organised around information delivery: content, assessment, recommendations, communication. Modern AI systems have largely kept that orientation and sharpened it into a single exchange: a question goes in, an answer comes out. That exchange is useful, and the DLA can perform it. But it leaves out what learning actually consists of. A learner does not improve by receiving answers. They improve when their models of the subject, of themselves and of the people around them become more accurate, more connected and more useful. A teacher's real work is noticing what a learner's model is, where it is wrong, and what experience would change it.

The DLA exists to take that second view seriously in software. Instead of asking "how can information be delivered?", it asks "how do learners develop increasingly sophisticated models of themselves, others and the world, and how can a persistent participant help?". Rationale chapter 1 develops the argument. This chapter states the architecture that follows from it.

## 2.2 Intended outcomes

A mature DLA:

1. **Maintains an accurate, explainable model of each learner it supports**: what they can do, what they believe (including misconceptions), what they want, how they participate, and how this has changed. The learner can inspect and contest it.
2. **Maintains a knowledge model in which every proposition is attributed and weighed**, so it can tell a learner not just what it thinks but on whose authority and how confidently, and can represent disagreement without forcing a winner.
3. **Maintains explicit, contextual trust** in people, resources, methods, communities and other DLAs, and in itself, and can explain every trust judgement.
4. **Pursues long-term goals**, its own and those it adopts on behalf of learners and communities, across months and years, without needing a conversation to prompt it.
5. **Knows what it does not know**, represents gaps and contradictions explicitly, and plans investigations to reduce uncertainty.
6. **Models and supports communities**, recognising Communities of Practice as they form and supporting newcomers' movement towards fuller participation.
7. **Maintains a model of itself**, including its capabilities and limitations, tested against its own predictions.
8. **Participates in a wider ecology** of people, communities and other DLAs, sharing selectively under negotiated trust.

## 2.3 Relationship to learning, communities and cognition

**To learning.** The DLA's model of a learner is organised the way a good teacher's understanding of a student is organised: competence on one side, the learner's own conceptions on the other, connected by evidence. Teaching acts (an explanation, an exercise, an introduction to a peer) are chosen to reduce specific uncertainties or address specific misconceptions, and their effects are checked. The DLA's own learning works the same way: it improves by revising its models in the light of evidence, including evidence about its own predictions.

**To communities.** Learning is social. The DLA treats communities as patterns of participation to be detected and supported, not lists to be administered. It models roles and identity strands, notices when a group of learners has become a Community of Practice, and can act within communities (as explorer, ethnographer, mentor support, technology steward) under the community's norms.

**To cognition.** The DLA rests on the hypothesis that cognition consists mainly of model maintenance (ADR-001). The architecture is built so that the DLA's own operation is model maintenance: it is an experiment in that hypothesis as well as a tool. It also leaves room for a further, more speculative hypothesis: that higher-order cognition, perhaps including something like consciousness, is what sufficiently rich model maintenance in a social setting amounts to. The architecture supports the conditions under which that hypothesis could be studied (self-modelling, reflection, long-term memory, social participation) without claiming, aiming at or implying that it is realised (ADR-013, Rationale chapter 3).

## 2.4 The architectural thesis

> The Digital Learning Assistant is a persistent, event-driven socio-cognitive system whose primary activity is the maintenance of interconnected models of self, learners, communities, knowledge, trust, goals and discovery processes.
>
> Models are the primary computational substrate.
> Events are the primary communication substrate.
> Trust is the primary epistemic substrate.
> Goals are the primary motivational substrate.
> Relationships are the primary social substrate.
> Identity emerges from the interactions between these systems.
>
> The architecture is therefore not agent-centric but model-centric, with agents, services and language models acting as specialised participants in a larger ecology of model maintenance.

Each substrate maps to concrete parts of the design.

| Substrate | Meaning | Where it lives |
|-----------|---------|----------------|
| Models (computational) | All computation reads and writes model elements. Nothing important lives only in a prompt, a cache or a service's private variables. | Ontology; model-owning services (chapter 5); projections (chapter 6). |
| Events (communication) | Every change is an event; services coordinate by events, not calls. | Event log and sequencer (chapter 6); Volume 5. |
| Trust (epistemic) | What the DLA accepts depends on whom and what it trusts, in which domain and respect. | Trust relations (Ontology chapter 4); confidence computation (chapter 7). |
| Goals (motivational) | What the DLA works on is decided by persistent goals and the gaps they make salient. | Goal model, agenda (chapter 8). |
| Relationships (social) | Meaning, trust and community arise in relationships. | Relationship elements (Ontology chapter 2); community detection (chapter 9). |
| Identity (emergent) | Who the DLA and its learners are is a revisable model, not a record. | Self and learner models, identity strands (Ontology chapter 6; chapter 9). |

### 2.4.1 A distributed, event-driven model ecology

The DLA is best described not as an agent framework but as a distributed, event-driven model ecology. Agent frameworks answer the question "how does the system act?". The DLA's architecture answers different questions:

- How do models emerge?
- How are models maintained?
- How is trust established?
- How are identities formed?
- How are communities sustained?
- How are gaps discovered?
- How is knowledge generated?

Action is a consequence. The DLA explains, asks, suggests and investigates because its models, goals and gaps make those actions worthwhile, and the outcomes of its actions feed back into its models as evidence.

The ecology metaphor is meant literally in one respect. The DLA's services are specialised participants, each maintaining its own models and reacting to changes in others', with no central controller deciding everything. The agenda-service schedules work and the event-service orders events, but neither decides what the trust-service concludes or what the reflection-service flags. Coordination emerges from shared events, the way the folksonomological reification work describes meaning emerging from many participants' individual acts.

## 2.5 Four layers of cognition

The DLA's activity falls into four layers, resting on a substrate.

**Figure 2.1: Layers of cognition.**

```mermaid
flowchart TB
    subgraph L4[Social layer]
      S1[Community detection and CoP support]
      S2[Collaborative discovery]
      S3[Trust network evolution]
      S4[Federation]
    end
    subgraph L3[Reflective layer]
      R1[Contradiction detection]
      R2[Confidence and trust review]
      R3[Self-prediction checks]
      R4[Identity revision]
    end
    subgraph L2[Epistemic layer]
      E1[Claim evaluation]
      E2[Confidence computation]
      E3[Trust assessment]
      E4[Goal progress]
    end
    subgraph L1[Operational layer]
      O1[Extract candidate claims from text]
      O2[Classify and summarise]
      O3[Phrase responses]
      O4[Generate hypotheses]
    end
    subgraph SUB[Substrate]
      B1[Event log and sequencer]
      B2[Agenda]
      B3[Policy and consent]
      B4[Audit and instrumentation]
    end
    L1 --> L2 --> L3 --> L4
    SUB --- L1
    SUB --- L2
    SUB --- L3
    SUB --- L4
```

**Layer 1, operational.** Immediate tasks at the boundary with the world: extracting candidate entities and Claims from a conversation or document, classifying, summarising, phrasing a reply, generating candidate hypotheses. Usually performed by local language models through the model broker. Everything this layer produces enters the layers above as proposals or observations, never as accepted state (AP8).

**Layer 2, epistemic.** Beliefs and their support: validating proposals into Claims, attaching evidence, computing confidence, assessing and updating trust, tracking goal progress. Performed by PatLang's symbolic machinery in the model-, trust- and goal-services.

**Layer 3, reflective.** Model maintenance applied to models: detecting contradictions, reviewing confidence and trust, checking self-predictions, revising identity, consolidating and retiring knowledge. Performed by the reflection-, discovery- and identity-services, scheduled by the agenda.

**Layer 4, social.** Community cognition: detecting communities and their phases, inferring participation and roles, supporting Communities of Practice, evolving trust networks, collaborative discovery, and federation with other DLAs. Performed by the community-service and, later, the federation-gateway.

**Substrate.** The event log and sequencer, the agenda, policy and consent, and audit. Every layer depends on the substrate; the substrate depends on no layer.

The layers are a way of organising responsibilities, not a strict call hierarchy. Events flow in all directions: a social-layer community detection can trigger epistemic-layer trust revisions; a reflective-layer contradiction can cause an operational-layer request to a learner. What the layering fixes is where authority lies: the operational layer proposes, the epistemic layer decides what is recorded, the reflective layer revises, and the social layer situates.

## 2.6 The role of people

Human interaction is not required for model maintenance. Human interaction is likely required for *rich* model maintenance.

The distinction matters. A DLA could run without people, reading documents, exchanging Claims with other DLAs and reflecting on its own models. Nothing in the architecture prevents that, and some research uses of the DLA may involve exactly that. But people supply what a closed system cannot supply for itself: novelty (questions nobody anticipated), context (why something matters here and now), purpose (goals worth adopting), values (what counts as support rather than substitution), and social grounding (the communities in which meaning is negotiated). A DLA ecology that develops without people would develop very differently from one deeply embedded in human learning and communities.

The architecture therefore treats human participation as a central design consideration, not a user-interface concern (AP11):

- People are entities with Claims, Stances, trust relations, goals and identity strands, not "users" with sessions.
- People's testimony is evidence, weighed like any evidence; learners are the best authority on their own goals and interests and are treated as such.
- People can inspect and contest what the DLA thinks of them (the open learner model, ADR-017).
- Methods that involve people never run without them: investigations ask, and people may decline (Ontology chapter 5, section 5.5.3).
- A human reviewer can always inspect, freeze and roll back (ADR-014).
- The DLA and the people it works with co-evolve: each maintains a model of the other, and each model improves through the relationship. Rationale chapter 4 develops this idea of human–DLA co-evolution.

## 2.7 Long-term vision

The long-term goal is a distributed ecology of human and machine participants that supports individual learning, community learning and Communities of Practice; maintains dynamic trust structures; discovers and creates knowledge; and maintains evolving self-models. Individual DLAs, each owned by a person or a community, would participate in learner communities, research communities, professional communities and DLA collectives, with trust negotiated between them and personal information protected by selective disclosure (Volume 7).

At maturity, a DLA is a persistent participant in a distributed socio-cognitive ecology of humans, communities and DLAs, continuously engaged in creating, evaluating, maintaining and revising interconnected models, and doing so without relying on a conversation to drive its existence.
