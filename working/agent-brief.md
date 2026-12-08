# Brief for documentation-writing agents (internal)

You are writing one volume of the Digital Learning Assistant (DLA) architecture and specification suite in `D:\Projects_Organized\DLA\docs\`. The lead author has written the shared core. Your volume must agree with it exactly.

## Read before writing (in this order)

1. `D:\Projects_Organized\DLA\working\suite-plan.md`: the fixed design decisions, canonical service list, event catalogue, principle/ADR/anti-pattern/scenario numbering. Binding.
2. `D:\Projects_Organized\DLA\docs\00-conventions\conventions.md`: identifier schemes, naming, diagrams, writing standards. Binding.
3. `D:\Projects_Organized\DLA\docs\00-conventions\glossary.md`: canonical terms. Use them with these meanings only.
4. `D:\Projects_Organized\DLA\docs\00-conventions\bibliography.md`: the only citable sources unless you check a source yourself.
5. Every file in `D:\Projects_Organized\DLA\docs\04-ontology\` and `D:\Projects_Organized\DLA\docs\02-architecture\` that exists when you start: the ontology schemas and the ADD. Cite them by chapter.
6. The sources your task names in `D:\Projects_Organized\DLA\working\sources\`.

## The defect you exist to fix

Earlier attempts at this documentation produced outlines and summaries: a heading, two sentences, a bullet list. That is the failure mode. **Expansion is required; summarising is a defect.**

- If a concept can be summarised in a paragraph, give it a section. If it fits in a section, consider a chapter.
- Every architectural statement is followed by its consequences (storage, events, trust, privacy, interaction, federation, reasoning, as far as they apply).
- Every claim gets an example. Every mechanism gets implementation implications.
- Prefer worked, concrete detail (actual field values, actual event sequences, actual opinions computed with actual numbers) over abstract description.
- Bullet lists are for genuinely list-shaped content. Reasoning is written as prose paragraphs.
- Never assume the reader already understands.

The word target your task gives is a floor, not a ceiling. Check your word count with `wc -w` before finishing. If you are under the floor, you have summarised somewhere: find it and expand it with substance, never with padding or repetition.

## Hard rules

- **Write in files only.** Split your volume into chapter files of roughly 2,000–5,000 words each (one Write call per chapter file), plus a `README.md` for the volume listing its chapters with one-paragraph abstracts. Use the file names your task gives.
- **No drafting talk in the deliverable.** Never mention the brief, the plan, Copilot, the chat, word counts, "this draft", "TODO", "WIP", "playtest", or how the document was produced. The text presents the design as it is.
- **Claims discipline.** Never assert or imply that the DLA is or may already be conscious or sentient. The consciousness hypothesis is a research hypothesis (ADR-013).
- **Style.** British spelling. No words built on "honest" to vouch for your own statements. Do not use "surface/surfaces/surfaced/surfacing" as a verb meaning reveal. Don't open sections with throat-clearing. No marketing tone.
- **Pronouns.** Fictional people (Ama, Ben, Chen, Dara, Eli, Rowan, Sam) are "they".
- **Names and IDs.** Use only the event names, service names, element kinds, ADR/AP/ANTI/SCN numbers in the plan. If you genuinely need a new event type or field, add it in a clearly marked "Additions" section at the end of your volume's README, with justification, so the lead can integrate it. Do not silently invent.
- **PatLang code** must be checked: write it to a scratch file and run `D:\PatLang\self_hosting\build\v2_interp.exe FILE.patlang < /dev/null` (from Git Bash) and include the real output. If it cannot run (because it depends on infrastructure that does not exist yet), mark the fence `pseudocode` and say why in a sentence. Never present unrun code as runnable. Use your scratch directory (not the docs tree) for scratch files.
- **Citations:** only from the bibliography, or sources you have opened and checked. No invented page numbers.
- **Do not edit files outside your own volume directory**, and do not edit the core (conventions, glossary, bibliography, ontology, ADD, plan). Report inconsistencies you find in the core in your final message instead.

## Final message

Report: files written with word counts (`wc -w`), any Additions you proposed, any inconsistencies or gaps you found in the core documents, and any PatLang examples you could not run.

## Corrections and decisions since the first agents started (binding)

- **PatLang TCP** (updated 2026-12-08): `tcp_listen` binds 127.0.0.1; a program that declares `tcp_allow_incoming()` can listen on every address with `tcp_listen_incoming(port)`, and `tcp_disallow_incoming()` withdraws it; `tcp_allow_remote()` allows outbound connections and `dns_resolve` (spec section 1.8). Still no TLS server (GAP-02). Only the interaction-service and federation-gateway may declare incoming (ADR-019); browser traffic stays behind the TLS bridge; a direct federation inbox only for sealed messages (Vol 7 4.8.5).
- **Durability** (2026-12-08): `file_sync(path)` exists (FlushFileBuffers/fsync; WASM: files only; browser: false). GAP-25 closed; sequencer syncs each commit batch before acking (ADR-020).
- **Logic syntax**: TUTORIAL logic examples don't run as written on current v2_interp: capitalised strings are NOT variables in solve/solve_in — use `logic_var("Who")`; `rule ... in store.` with a body fails to parse; `plan` returns `[[name, [], []], ...]`. Show real behaviour.
- **Contracts**: a failing require/ensure halts the program (exit 3). Self-predictions record the comparison result as data (`SelfPredictionChecked`); contracts guard only invariants of the checking code.
- **queue_consume_multi** returns the first pending topic in list order; the sequencer rotates the list after each consume (round-robin).
- **Transparency** is used in Metzinger's sense: transparent = output used downstream without being available as a labelled representation; opaque = available to reasoning as labelled model state. Self-model per-component setting `reasoning_access: transparent | opaque`.
- **Roadmap** (ADD ch 13, final): P0 Foundations; P1 Core substrate; P2 Trust; P3 Goals and discovery; P4 Language models and interaction; P5 Identity, learners and reflection (+ privacy/safety completion, then pilot); P6 Communities; P7 Federation.
- **ADD is complete**: docs/02-architecture chapters 01–14 + README. Risks R1–R11 and open questions OQ-01..OQ-12 are in ch 14. Cite real section numbers.
- **Event additions accepted**: see the plan's final section "Additions accepted after the Interface agent's report (binding)".
- **Volume 5 (interfaces)** chapters 01 (envelope, clauses EVT-ENV-01..31) and 02 (common types, EVT-TYP-01..18) exist; read them for wire-level details.
- **Randomness**: PatLang DOES have `random_bytes(n)` (system random source, fit for secrets; verified on v2_interp). Its README's "No random source yet" is out of date. The DLA uses it for secrets only (installation seed, per-person keys later); identifiers stay deterministic; random choices affecting state are recorded in events. The real crypto gap is no public authenticated-encryption interface (ChaCha20-Poly1305/HKDF internal to the tls package), which is what blocks crypto-shredding and sealed federation; PatLang is splitting these into a separate package (GAP-08). PatLang's README now documents random_bytes.
