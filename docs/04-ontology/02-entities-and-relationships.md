# Chapter 2: Entities, Relationships and Activities

This chapter defines the things the DLA's models are about (entities), the connections between them (relationships) and the bounded episodes in which they interact (activities). Claims, Trust, Goals and the other epistemic and motivational kinds, defined in later chapters, all refer to the kinds defined here.

**Figure 2.1: Top-level ontology.**

```mermaid
classDiagram
    class ModelElement {
      id
      kind
      revision
      state
      provenance
      labels
      disclosure
    }
    ModelElement <|-- Entity
    ModelElement <|-- Relationship
    ModelElement <|-- Activity
    ModelElement <|-- EpistemicElement
    ModelElement <|-- MotivationalElement
    Entity <|-- Person
    Entity <|-- DLA
    Entity <|-- Community
    Entity <|-- Concept
    Entity <|-- Resource
    Entity <|-- Organisation
    Entity <|-- Role
    Entity <|-- Method
    EpistemicElement <|-- Claim
    EpistemicElement <|-- Stance
    EpistemicElement <|-- Evidence
    EpistemicElement <|-- Contradiction
    EpistemicElement <|-- Trust
    MotivationalElement <|-- Goal
    MotivationalElement <|-- Question
    MotivationalElement <|-- Gap
    MotivationalElement <|-- Investigation
    Relationship <|-- Participation
```

The figure shows the inheritance structure. Every kind inherits the base fields of Chapter 1. Entities are things that exist independently of any particular assertion about them; Relationships connect elements; Activities are episodes in time; epistemic elements carry knowledge and its support; motivational elements carry intent and uncertainty that the DLA wants to reduce. Trust is drawn as an epistemic element because it is an opinion with evidence, even though it relates two entities; Participation is drawn as a Relationship because it connects an entity to a Community, even though its mode is inferred. Method is an entity because it exists independently of any one investigation and accumulates its own trust; it is specified with the discovery kinds in Chapter 5.

## 2.1 Entity

An **entity** is anything the DLA can make Claims about, trust, or relate to other things. Entities add these fields to the base:

| Field | Type | Meaning |
|-------|------|---------|
| `display_name` | string | Human-readable name. Not unique. |
| `aliases` | list of strings | Other names, handles and spellings, each attributed. |
| `external_refs` | list of (scheme, value) | Identifiers in other systems: an institutional user id, a DOI, a URL, a peer DLA identifier. |

Entities have few intrinsic fields deliberately. What the DLA knows about an entity is held as Claims about it, so that every piece of that knowledge is attributed, evidenced and revisable. "Ama is a first-year student" is a Claim with Ama as subject, not a field on Ama's record. The field approach would make the fact unattributed and exempt from revision, which AP2 forbids.

### 2.1.1 Person

A human being the DLA knows about: a learner, a lecturer, a researcher, a community member, an author.

| Field | Type | Meaning |
|-------|------|---------|
| `is_principal` | boolean | True for the person or people the DLA primarily serves (its owner, its learners). |
| `consent_ref` | id or null | The current consent record (ADD chapter 11), required before any personal model is built for a principal. |
| `contact_channels` | list | How the interaction-service can reach the person, if at all. |

A Person element exists for anyone who appears in the DLA's world, including authors of documents the DLA has read and people mentioned in conversation. Only principals who have consented get learner models (ADD chapter 11; DLA-PRV requirements). For non-principals the DLA records only what is needed to attribute Claims and weigh their sources: a name, aliases and references.

**Consequences.** Because Persons are entities and not user accounts, the DLA can reason about people who never use it: the author of a textbook, a cited researcher, a community member who is not a learner. Because personal knowledge is held as Claims with `personal` disclosure, a person's data can be found, shown and erased by querying for Claims whose subject or claimant is that person (ADD chapter 11).

### 2.1.2 DLA

Another DLA instance, or the DLA itself.

| Field | Type | Meaning |
|-------|------|---------|
| `dla_id` | string | Its DLA identifier (`dla.reading-cop-01`). |
| `is_self` | boolean | True for exactly one DLA element: the DLA's representation of itself. |
| `owner` | person/organisation id | Who operates it. |
| `endpoint` | federation endpoint or null | How to reach it (Volume 7). |
| `public_key` | Ed25519 public key or null | For verifying its signed messages and attestations. |

The self element (`is_self = true`) is the subject of the self model (Chapter 6) and the holder of the DLA's own Stances (Beliefs). It is created by the first event in the log, `EventLogInitialised`, so its identifier is always `<dla-id>/dla/0000000001`.

**Why the DLA represents itself as an entity like any other.** Self-trust, self-predictions, the DLA's own Claims and its Beliefs all need a subject and a holder. Making the self an ordinary entity means the same machinery that represents a learner's competence represents the DLA's competence, and the same operators that weigh a person's testimony weigh the DLA's own past conclusions. This is what lets the reflection-service apply models to models (Rationale chapter 2) without a special case for "self".

### 2.1.3 Community

An inferred pattern of participation. Fully specified in Chapter 6, section 6.6.

### 2.1.4 Concept

An idea, topic, skill or practice: `recursion`, `object reference semantics`, `trust propagation`, `code review`, `legitimate peripheral participation`. Concepts are the nodes of the concept graph that Claims are about and that trust domains are drawn from.

| Field | Type | Meaning |
|-------|------|---------|
| `concept_type` | enum | `topic`, `skill`, `practice`, `value`, `misconception-pattern`. |
| `preferred_label` | string | The label currently used in displays. Changes as usage changes. |
| `definition_claims` | list of claim ids | Claims that define or characterise the Concept, possibly conflicting. |
| `scope_note` | string or null | A short attributed note on usage. |

A Concept has no authoritative definition field. Its meaning is carried by its definition Claims and by its Relationships to other Concepts, each attributed. When communities disagree about what a term means, the Concept has several definition Claims, each supported by a different community (section 1.1.2).

#### 2.1.4.1 Concept relationships

Concepts are connected by Relationships of these kinds (section 2.2):

| Kind | Meaning | Use |
|------|---------|-----|
| `broader` / `narrower` | Generalisation. `recursion` is narrower than `control flow`. | Domain transfer for trust; curriculum structure. |
| `prerequisite_of` | Understanding A normally precedes understanding B. | Learner gap detection (Chapter 5); sequencing. |
| `related` | Associated, without hierarchy. | Discovery; trust transfer with larger discount. |
| `part_of` | Component. | Breaking a skill into sub-skills. |
| `same_as` | Two Concepts are judged to be the same idea. | Merging; federation alignment. |
| `contrasts_with` | Commonly confused or opposed. | Misconception detection. |

All of these are attributed Relationships with opinions. "Recursion is a prerequisite of tree traversal" is asserted by someone (a module specification, a lecturer, the DLA's inference from learner data) and held with a confidence. The concept graph is therefore itself a body of Claims, which is what lets it evolve.

#### 2.1.4.2 From labels to Concepts

Labels (Chapter 1, section 1.7) are the raw folksonomic vocabulary. A Concept is proposed from labels when the community-service or model-service observes that:

1. a label (or a cluster of labels judged equivalent) has been applied by at least three distinct participants,
2. across at least five elements,
3. with consistent co-occurrence (the labelled elements are about related Concepts),

and no existing Concept already covers it. The thresholds are policy. The proposal (`ConceptRecorded` follows acceptance) carries the label occurrences as evidence and names the labellers as the Concept's originating community. This is the operational form of folksonomology: emergent ontological properties of a collaborative knowledge base, detected and made explicit, remaining attributed to the people they emerged from.

### 2.1.5 Resource

A knowledge artefact: a document, web page, book, paper, video, dataset, code repository, slide deck, module specification, assignment.

| Field | Type | Meaning |
|-------|------|---------|
| `resource_type` | enum | `document`, `web-page`, `book`, `paper`, `video`, `dataset`, `code`, `specification`, `assessment`, `conversation-transcript`, `other`. |
| `locator` | string | Where it is: file path, URL, DOI. |
| `content_hash` | hex | SHA-256 of the retrieved bytes, per retrieval. |
| `retrieved_at` | timestamp | When the DLA last obtained it. |
| `authors` | list of entity ids | Persons or organisations credited. |
| `published_at` | date or null | |
| `editorial_control` | enum | `peer-reviewed` (refereed journal or conference), `edited` (a publisher's or standards body's editorial process: textbooks, specifications), `none` (blogs, personal web pages, forum posts, unrefereed preprints, transcripts) or `unknown`. Taken from the Resource's metadata at ingestion and correctable by `EntityRevised`. It decides how integrity weighs the Resource's evidence (Chapter 4, section 4.5.1). |
| `excerpts` | list of excerpt refs | Passages the DLA has extracted, each addressable (section 2.1.5.1). |

A Resource is a claimant: when the DLA extracts Claims from a textbook, the textbook is the claimant and its authors are linked to it by `authored` Relationships. Trust in a Resource (in a domain) and trust in its authors are separate Trust relations, related by a propagation rule (Chapter 4).

#### 2.1.5.1 Excerpts

Evidence that comes from a Resource cites an excerpt: the Resource identifier, a locator within it (page, section, character range, timestamp), and the content hash of the excerpt text. Excerpts make document evidence checkable: anyone with access to the Resource can verify that the passage says what the Evidence claims. Excerpt text is stored only where the Resource's licence and disclosure class allow; otherwise only the locator and hash are kept.

### 2.1.6 Organisation

A formal body: a university, a department, a publisher, a standards body, a company. Organisations can be trusted, can be claimants (a standards body asserts a specification), and can own DLAs. Organisations differ from Communities in being formally constituted: membership is declared, not inferred. The DLA can hold both, for example the Organisation "School of Computer Science" and the inferred Community of its students who actually help each other with programming, which overlaps with but is not the same as the Organisation's enrolment list.

### 2.1.7 Role

A pattern of behaviour enacted in a community. Roles come from the folksonomological reification work's taxonomy and from Wenger's work on Communities of Practice.

| Field | Type | Meaning |
|-------|------|---------|
| `role_family` | enum | `content` (explorer, writer, diarist, reviewer, classifier, editor, translator, ambassador), `social` (socialite, reader, mentor, leader), `stewardship` (technology steward, ethnographer, moderator), `disruptive` (troll, flamer, poisoner), `learning` (novice, peer explainer, apprentice), `other`. |
| `behaviour_signature` | rule reference | The rule (in the community rule store) that infers enactment of the role from observed behaviour. |
| `composite_of` | list of role ids | For composite roles. The technology steward combines explorer, reviewer, leader and mentor. |

Roles are entities so that they can be trust domains. The folksonomological reification work observes that members of a network trust each other "in relation to their roles": Amanda may be trusted as an explorer (they find good material) without being trusted as a reviewer (their analysis may be thin). A Trust relation with domain = Role captures exactly this (Chapter 4). Role enactment is recorded as a `enacts_role` Relationship between an entity and a Role, scoped to a Community, and an enacted role in a community is an identity strand (Chapter 6).

Roles are not fixed by this ontology. The list above is a starting vocabulary. As the folksonomological reification work puts it, "the names, and indeed descriptions, are there to stimulate discussion; the 'final definitions' will come about as a folksonomy." New Roles are proposed the same way new Concepts are (section 2.1.4.2), from consistently labelled behaviour.

### 2.1.8 Method

A means of acquiring knowledge. Specified with the discovery kinds in Chapter 5, section 5.4.

## 2.2 Relationship

A **Relationship** is a typed, directed, attributed connection between two elements. It is a model element in its own right: it has an identifier, a lifecycle, evidence and an opinion.

| Field | Type | Meaning |
|-------|------|---------|
| `rel_kind` | enum | One of the kinds in Table 2.1. |
| `from` | element id | Source end. |
| `to` | element id | Target end. |
| `scope` | element id or null | Context in which the relationship holds: a Community, a Concept (domain), an Activity. |
| `asserted_by` | entity id | Who asserted it (attribution). The DLA itself for inferred relationships. |
| `opinion` | Opinion | How well supported the relationship is. |
| `evidence` | list of evidence ids | |
| `valid_from` / `valid_to` | timestamps | Temporal validity. |
| `attributes` | map | Kind-specific attributes (for `labelled`, the label text; for `cites`, the citation context). |

### 2.2.1 Why relationships are elements, not edges

"Relationships are often more important than entities" (ADD chapter 3, AP1; Rationale chapter 5). In the folksonomological reification work, meaning comes from implicit behavioural relationships as well as explicit acts of relating things. If relationships were bare edges, the DLA could not say who asserted one, how sure it is, when it started holding, or what evidence supports it, and so could not reason about relationships, which is exactly where the meaning lies. Making every relationship a full element costs storage and indexing, and buys the ability to treat "Bob re-shared Amanda's find with attribution" as a first-class, trust-relevant fact.

### 2.2.2 Relationship kinds

**Table 2.1: Relationship kinds.**

| Kind | From → To | Meaning |
|------|-----------|---------|
| `member_of` | Person/DLA → Organisation | Declared formal membership. (Community membership uses Participation, section 6.7.) |
| `participates_in` | Entity → Community | Specialised as the Participation kind (Chapter 6). |
| `enacts_role` | Entity → Role | Role enactment, scoped to a Community. |
| `authored` | Person/Organisation → Resource | Authorship. |
| `cites` | Resource → Resource | Citation. |
| `derived_from` | Element → Element | One element was produced from another (a summary from a document, a Claim from an excerpt). Used for dependence in fusion. |
| `about` | Element → Entity | Subject matter. A Claim is about its subject Concepts and entities. |
| `labelled` | Entity → Element | A label assignment, with the label text as an attribute. |
| `influence` | Entity → Entity | One entity's views shape another's (a supervisor and a student, a popular author and a community). Used for dependence in fusion and in community detection. |
| `affinity` | Entity → Entity | Shared interests or frequent positive interaction. |
| `mentors` | Person/DLA → Person/DLA | Mentoring, scoped to a domain. |
| `dependency` | Goal/Concept/Investigation → same | One thing depends on another. |
| `shared_with` | Entity → Entity | Re-sharing a contribution, with attribution flag (section 2.2.3). |
| `responds_to` | Activity/Utterance → Activity/Utterance | Conversational structure. |
| `broader`, `narrower`, `prerequisite_of`, `related`, `part_of`, `same_as`, `contrasts_with` | Concept → Concept | Concept graph (section 2.1.4.1). |

Trust is not in this table because Trust relations carry facets, evidence counts and propagation status that do not fit the generic shape; they have their own kind (Chapter 4). Participation likewise has its own specialised kind (Chapter 6).

### 2.2.3 Worked example: attribution as a relationship

Amanda posts a link to a paper in a study group the DLA observes. Bob re-shares it to a second group, crediting Amanda. The DLA records:

1. `ResourceIngested` for the paper (observation), producing Resource `R`.
2. An Activity for Amanda's post, and `RelationshipChanged` creating `shared_with(Amanda → study-group-S, scope = R)`.
3. An Activity for Bob's re-share, and `RelationshipChanged` creating `shared_with(Bob → group-T, scope = R)` with attribute `credited = Amanda`.
4. `TrustObserved` events: the re-share with credit is positive evidence for Bob's integrity facet (they give attribution) and positive evidence for Amanda's ability facet in the role domain `explorer` (Bob found Amanda's find worth passing on).

Without the credit, step 4 would record positive evidence for Bob in the role `explorer` among observers in T who could not see Amanda's original post, and no evidence about Amanda: precisely the asymmetry the folksonomological reification paper describes between its two figures. Volume 8, SCN-03, follows this pattern through a community's formation.

## 2.3 Activity

An **Activity** is a bounded episode of interaction or work. Activities are where evidence comes from: every observation event belongs to an Activity, and every Evidence element cites the Activity in which it arose.

| Field | Type | Meaning |
|-------|------|---------|
| `activity_type` | enum | `conversation`, `tutorial`, `reading`, `assessment`, `experiment`, `simulation`, `discussion`, `review`, `reflection-cycle`, `investigation-step`, `federation-exchange`, `observation-session`. |
| `subject` | entity ids | Who is acting (activity theory's subject). |
| `object` | element ids | What the activity is directed at: a Goal, a Concept, a Question, an assignment Resource. |
| `tools` | element ids | Resources, Methods, software involved. |
| `community` | community id or null | The community context. |
| `rules` | claim ids | Norms that applied (module rules, community norms, consent conditions). |
| `division_of_labour` | list of (entity, role) | Who did what. |
| `started_at`, `ended_at` | timestamps | |
| `correlation_id` | string | The correlation identifier shared by all events in the Activity. |
| `outcome` | summary + evidence ids | What came of it. |

### 2.3.1 Why activity theory

The folksonomological reification work chose activity theory (Engeström) because its dynamic structure suits interactions among people, communities and tools. The DLA uses the same structure for three reasons.

1. **Evidence needs context.** A learner's correct answer in an open-book assessment is weaker evidence of understanding than the same answer in a live explanation to a peer. The Activity's type, rules and tools let the evidence weighting take that into account.
2. **Community emerges from shared activity.** Community detection (Chapter 6) looks for recurring Activities with overlapping subjects, shared objects and shared tools. Activity records are its raw material.
3. **Roles are divisions of labour.** Who explained, who asked, who reviewed: the division of labour in Activities is the evidence from which Role enactment is inferred.

### 2.3.2 Activities and correlation

Every event produced within an Activity carries the Activity's `correlation_id`. This gives a direct way to retrieve "everything that happened in this tutorial" or "everything this investigation did" from the log, and lets explanation records refer to an episode rather than to dozens of individual events.

### 2.3.3 Example

A tutorial conversation between Ama and the DLA about Java object references:

```json
{
  "id": "dla.pat-01/activity/0000020417",
  "kind": "activity",
  "activity_type": "tutorial",
  "subject": ["dla.pat-01/person/0000000214", "dla.pat-01/dla/0000000001"],
  "object": ["dla.pat-01/concept/0000000903"],
  "tools": ["dla.pat-01/resource/0000011870"],
  "community": null,
  "rules": ["dla.pat-01/claim/0000000250"],
  "division_of_labour": [["dla.pat-01/person/0000000214", "learner"], ["dla.pat-01/dla/0000000001", "tutor"]],
  "started_at": 1793872800000,
  "ended_at": 1793874420000,
  "correlation_id": "act-0000020417",
  "outcome": {"summary": "Ama predicted aliasing correctly in 3 of 4 exercises.", "evidence": ["dla.pat-01/evidence/0000020466", "dla.pat-01/evidence/0000020471"]},
  "state": "ended",
  "disclosure": "personal"
}
```

Here `concept/0000000903` is `object reference semantics`, `resource/0000011870` is the exercise sheet, and `claim/0000000250` is the consent condition under which the tutorial is recorded.

## 2.4 Entity resolution

People, resources and concepts arrive under many names. The DLA resolves entities conservatively:

- **Exact external references** (an institutional id, a DOI, a peer DLA identifier) resolve automatically.
- **Content hash matches** on Resources resolve automatically to the same Resource with a new retrieval record.
- **Everything else** (name matches, label similarity, language-model judgements that two mentions are the same person) produces a `same_as` Relationship proposal with an opinion, never an automatic merge. Merges of Persons always require either the person's own confirmation or a human reviewer, because a wrong merge combines two people's personal data.

An accepted `same_as` with sufficient confidence causes the owning service to treat the two elements as one for reasoning, while both identifiers remain valid and both histories remain intact. Unmerging closes the `same_as` Relationship's validity; nothing has to be reconstructed.
