# Conventions

This chapter fixes how every volume of the suite is written and how its identifiers, names, diagrams and examples are formed. Where a volume and this chapter disagree, this chapter governs and the volume is wrong.

## 1. Normative language

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY and OPTIONAL are used as defined in RFC 2119 and RFC 8174, and only when written in capitals. A lower-case "must" is ordinary English and imposes nothing.

Normative statements appear in three places only:

1. The Requirements Specification (Volume 1), as numbered requirements.
2. The Interface Specification (Volume 5), as contract clauses on schemas and services.
3. The Architectural Principles (ADD chapter 3) and the Anti-Patterns (Volume 9), as constraints on any design.

Every other volume explains, justifies and illustrates. When an explanatory volume says something MUST happen, it cites the requirement or contract clause that makes it so.

## 2. Identifier schemes

| Kind | Format | Example | Defined in |
|------|--------|---------|-----------|
| Requirement | `DLA-<AREA>-<NNN>` | `DLA-TRU-014` | Volume 1 |
| Architectural principle | `AP<n>` | `AP3` | ADD chapter 3 |
| Architecture decision record | `ADR-<NNN>` | `ADR-004` | Volume 9 |
| Anti-pattern | `ANTI-<NN>` | `ANTI-03` | Volume 9 |
| Risk | `R<n>` | `R2` | ADD chapter 14 |
| Open question | `OQ-<NN>` | `OQ-07` | ADD chapter 14 |
| Scenario | `SCN-<NN>` | `SCN-02` | Volume 8 |
| Service | `<name>-service` | `trust-service` | ADD chapter 5 |
| Event type | PascalCase, past tense | `EvidenceAttached` | Volume 5 |
| Capability gap (PatLang) | `GAP-<NN>` | `GAP-03` | Volume 6 |
| Test double | `TD-<NN>` | `TD-06` | Volume 10 |

Requirement areas:

| Area | Covers |
|------|--------|
| `EPI` | Claims, stances, evidence, confidence, classification, contradiction |
| `TRU` | Trust representation, update, propagation, review, explanation |
| `GOL` | Goals and the agenda |
| `DIS` | Questions, gaps, methods, investigations |
| `REF` | Reflection and model review |
| `IDN` | Self model, identity, learner models |
| `COM` | Communities, participation, Communities of Practice |
| `EVT` | Event log, delivery, replay, versioning, retention |
| `LMI` | Language model integration and escalation |
| `INT` | Interaction with people (conversation, notifications, open learner model views) |
| `PRV` | Privacy, consent, disclosure, data subject rights |
| `SAF` | Safety, claims discipline, trust-gated learning, human intervention |
| `AUD` | Instrumentation, audit, explanation of decisions |
| `FED` | Federation between DLAs |
| `DEP` | Deployment, operation, backup, recovery |
| `PER` | Performance, capacity, scaling |
| `VAL` | Values: the stakeholder panel's reviews, fairness across learner groups, accessibility, reliance, persuasion, values concerns |

### 2.1 Model element identifiers

Every model element has an identifier of the form:

```
<dla-id>/<kind>/<seq>
```

- `<dla-id>` names the DLA instance that created the element, for example `dla.pat-01`. It is fixed when the instance is first initialised.
- `<kind>` is the lower-case element kind from the Ontology (Volume 4): `claim`, `stance`, `evidence`, `trust`, `goal`, `question`, `gap`, `method`, `investigation`, `contradiction`, `person`, `dla`, `community`, `concept`, `resource`, `organisation`, `role`, `relationship`, `participation`, `activity`.
- `<seq>` is the global sequence number of the event that created the element, zero-padded to ten digits.

Example: `dla.pat-01/claim/0000001834` is the claim created by event 1834 of DLA `dla.pat-01`.

Identifiers are deterministic: replaying the same event log produces the same identifiers. This matters because deterministic replay is a requirement in its own right (ADR-015; `DLA-EVT` requirements). PatLang's random source (`random_bytes`) is used only for secrets (ADD constraint C2).

Event identifiers have the same shape with kind `event`: `dla.pat-01/event/0000001834`.

### 2.2 Content hashes

Where two elements might describe the same thing (two claims with the same proposition, two copies of one document), the element also carries a content hash: the lower-case hex SHA-256 of a normalised form defined per kind in Volume 4. Content hashes support de-duplication and federation; they never replace identifiers.

## 3. Naming

- **Event types** are past-tense facts about something that has happened: `ClaimRecorded`, `TrustRevised`, `GapIdentified`. An event type MUST NOT be an imperative (`RecordClaim`) or a present-tense state (`ClaimExists`).
- **Proposals** are events too, named `<Thing>Proposed`: `ClaimProposed`, `GoalProposed`. A proposal records that some component suggested a change. It does not change the model. See ADD chapter 6.
- **Services** are named for the models they maintain, not for the actions they perform: `trust-service`, not `trust-calculator`.
- **Topics** on the message fabric are dotted lower case: `dla.<service>.outbox`, `dla.<service>.inbox`. See Volume 5.
- **Element kinds** are singular nouns.
- **Capitalised terms** (Claim, Stance, Gap, Community) refer to the ontology's defined kinds. Lower case refers to the ordinary English idea. "A Claim" is a model element; "a claim" is something someone says.

## 4. Numbers and opinions

Confidence and trust values are subjective-logic opinions, written as `(b, d, u; a)`: belief, disbelief, uncertainty and base rate, with `b + d + u = 1`. See Ontology chapter 1.

All opinion arithmetic in the reference implementation uses exact rationals, not floats. PatLang divides integers to rationals natively. Replaying a log on two machines MUST give identical opinions, and exact arithmetic is what guarantees that. Documents show values as decimals rounded to three places for readability, for example `(0.62, 0.08, 0.30; 0.5)`.

## 5. Diagrams

Diagrams are written in Mermaid inside fenced code blocks marked `mermaid`, so they render in common Markdown viewers and stay diffable as text. Every diagram:

1. Has a caption line directly above it in bold: `**Figure 5.2: Service topology.**` (chapter.sequence).
2. Is followed by explanatory prose that walks through it. A diagram with no explanation is incomplete.
3. Uses the canonical names from the glossary for every node and edge.

ASCII diagrams are acceptable for small inline structures (trees, short flows) where Mermaid adds nothing.

## 6. Cross-references

- Within a volume: "see section 4.3".
- Across volumes: "see ADD chapter 6" or "see Volume 5, section 3.2", or a relative Markdown link.
- To requirements, ADRs and anti-patterns: cite the identifier, for example "(DLA-TRU-014, ADR-003)".

Any statement whose justification lives in another volume must cite it. Repeating a justification in full in several places invites drift, so restate briefly and cite.

## 7. Examples and example data

- Example people are fictional and named neutrally: learners Ama, Ben, Chen, Dara, Eli; a researcher Rowan; a lecturer Sam. A pronoun for any of them, when needed, is "they".
- The principal DLA instance in examples is `dla.pat-01`. Peer DLAs are `dla.reading-cop-01` and `dla.ben-01`.
- Example claims use real, checkable subject matter (programming, trust research, teaching practice), so a reader can tell whether a worked example reasons correctly.
- PatLang code in any volume MUST compile and run on the current PatLang v2 toolchain, or be marked `pseudocode` in its code fence with a sentence saying why. Every runnable example states its expected output.

## 8. Writing standards

The suite is a technical and conceptual reference work. These standards apply to every volume:

1. **Define, explain, justify, relate, map, illustrate.** Every significant concept is defined, explained, justified, related to other concepts, mapped to implementation consequences, and illustrated with an example.
2. **Consequences over assertions.** An architectural statement is followed by its consequences for storage, events, trust, privacy, interaction, federation and reasoning, as far as they apply.
3. **No reliance on unstated context.** Never assume the reader already understands a term or knows how a design came about.
4. **Plain statement.** State findings and positions directly. Do not vouch for the writing's own candour ("to be frank", "in all honesty"). Use ordinary verbs for finding things out ("found", "showed", "exposed", "turned up"), not a stock reveal-verb repeated throughout.
5. **The deliverable stands alone.** No volume refers to how it was drafted, commissioned or reviewed, to a brief, to word targets, or to any work-in-progress status. Volumes present the design as it is.
6. **Claims discipline.** No volume asserts or implies that the DLA is conscious, sentient or has subjective experience. The consciousness hypothesis (Rationale chapter on consciousness, ADR-013) is a research hypothesis about what rich model maintenance might give rise to. It is never presented as achieved, as a design goal that is being met, or as something a user should believe about the system.
7. **Citations are real.** Cite only sources in the suite bibliography ([`bibliography.md`](bibliography.md)) or sources whose existence and content the author has checked. An uncertain citation is left out, not guessed.
8. **British spelling** (modelling, organisation, behaviour), matching the existing DLA material.

## 9. Status of PatLang facts

Volume 6 and parts of the ADD describe PatLang features. Every such statement is about PatLang as it exists in the v2 toolchain. Where the DLA needs something PatLang does not yet provide, the text says so and cites a capability gap (`GAP-<NN>`) from Volume 6. It does not describe the missing feature as if it existed.
