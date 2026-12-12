# Grammar-based response rendering: notes for the DLA

Planning note, 2026-12-12. Nothing here is a design decision. Items that hold up go into the suite through the normal routes: a gap or open question, a new ADR where an accepted decision changes, or rationale and Method content.

## Origin

The question was whether the grammars of Martin O'Leary's *deserts* map generator (https://github.com/mewo2/deserts, MIT licence) could structure what the DLA says to learners. deserts writes its travelogues by expanding a hand-written grammar. Facts about the map come in as context: a city's name, the region, whether the journey crosses the sea. The grammar then chooses only the wording. That split between facts and wording is the one ADD chapter 10, section 10.5 already draws: "the interaction-service decides what to say; the language model decides how to say it".

To try the idea, a PatLang version of the engine was built at `D:\Projects_Organized\patgrammar` (local git only). It covers:

- deserts' grammar format, read unchanged;
- its expansion semantics, with a derivation trace;
- a command line for checking and editing grammars, and a browser editor;
- `examples/feedback.grammar`, a small sketch of the kind of feedback this note discusses.

Its tests check the three deserts grammars against deserts' own parser, and check that a seed gives the same text on the interpreter, a native build and WebAssembly. See its README.

## What the suite already specifies

- **Plan, phrase, check, deliver** (ADD 10.5; DLA-INT-002). A response plan holds moves (answer, explain, ask, suggest a peer, offer an exercise, decline, qualify). Each move refers to Claims, explanation records and Resources, with the confidence to express and constraints such as reading level. A language model phrases the plan, and the broker checks the result.
- **Traceable speech** (DLA-INT-003, gate P4-AC3). Every assertive sentence must map to a plan element. Unmatched sentences cause a retry, or fall back to template rendering.
- **Template rendering is always available** (DLA-INT-007, DLA-LMI-015, ADD 10.10). Every plan, learner-model view and explanation must render with no language model running. The suite says this rendering is "stiffer but accurate". It does not say what a template is.
- **Explanations are template-first** (ADD 9.3). A language model may only smooth the phrasing, and its output is checked against the explanation record.
- **Constraints on the words:**
  - the opinion-to-words mapping, "strong evidence you understand this" and so on (DLA-INT-010, ADD 9.3.2);
  - the reading level the learner chooses (DLA-VAL-008);
  - no pressure techniques (DLA-VAL-010);
  - no anthropomorphic claims, enforced by the expression contract's forbidden-pattern check (ANTI-13, ADR-013).
- **Test doubles** (Volume 10, chapter 4). TD-06 is the scripted language model. Section 2 requires tests that need varied input to use a seeded generator and print its seed when they fail.

The template layer is the gap. The suite relies on it as the accurate fallback, and as the thing a language model smooths, but never specifies it.

## The idea

A grammar would be the template layer. Expanding a grammar would render a response plan: the plan's moves and referents go in as context, and each move type gets a rule.

There are three tiers, and they share the plan, the context and the checks:

1. **Grammar only.** Always available, deterministic for a seed, and traceable by construction. This would be the DLA-INT-007 renderer.
2. **Grammar, then smoothed.** A language model rewrites the grammar's text. It works under the ADD 9.3 discipline: no content beyond the rendered text, checked by comparison. Smoothing is a smaller task than phrasing from scratch, so a weak local model could manage it.
3. **Model-phrased.** The current ADD 10.5 path. The grammar's text could go into the phrasing prompt as a reference rendering.

## Candidate additions

1. **Specify the template layer as a grammar over the response plan.**
   - Each move type gets an entry rule (`explain`, `ask`, `offer-exercise`, `qualify`, and so on).
   - Plan referents are context values. Rules may supply connective and framing words, but never assertive content: every assertive word comes from a plan referent.
   - If this holds, DLA-INT-003 is met by construction for tier 1. The derivation trace shows, for each piece of text, the context value it came from.
   - Route: new requirements in area INT, and ADD 10.5 and 10.10 text. If the accepted design treats templates as fixed strings, it may need an ADR.

2. **Check the possible wordings before any text exists.** A grammar's terminals (every piece of literal text it can produce) form a finite list. The forbidden-pattern check of ANTI-13 and the pressure wording of DLA-VAL-010 can run on that list, before any text is generated, instead of only on sampled output. patgrammar's `examples.feature` does this for "I feel", "I'm worried" and "proud of you".
   - The check is necessary but not sufficient. Two acceptable terminals can combine into an unacceptable sentence ("you are behind" + "everyone else"), so the output-level check stays.
   - DLA-VAL-003 requires every values check to name what its proxy misses. Here the proxy misses composition, and wording that is pressure only in context.
   - Route: an extra detection method under ANTI-13 and DLA-VAL-010, and a Volume 10 test.

3. **Coverage as a test of "every move is realised".** ADD 10.5 checks that each move is realised against key terms and a structural checklist. For the grammar tier, coverage shows which alternatives and optional parts a set of expansions never reached. A wording that never appears in testing has never been reviewed. patgrammar's `coverage` command does this.
   - Route: a Volume 10 test, at component level for the interaction-service.

4. **Reading level and opinion wording as overrides.**
   - deserts' themes replace rules by name, and patgrammar's `--over` does the same. A reading-level override (`introductory`, `intermediate`, `advanced`) would redefine only the rules whose wording changes, leaving the plan untouched (DLA-VAL-008).
   - The DLA-INT-010 opinion mapping is already a small grammar: four bands and their words. `examples/feedback.grammar` renders it.
   - The plan, not the grammar, should choose the band. In the example the grammar picks the band from context flags. That works, but it puts a decision in the wording layer, which ADD 10.5 assigns to the planner.
   - Route: ADD 9.3.2 and 10.5 text, and DLA-VAL-008's scenario.

5. **Variety without invention.** deserts' choices remember which alternatives a session has used and try fresh ones first, so repeated feedback does not read word for word the same. The stiffness ADD 10.10 accepts is partly repetition, and use memory reduces it with no model.
   - Where the variety comes from: a seeded random source. Within each session it is recorded.
   - Determinism: replay needs the seed recorded with `ResponseDelivered`, or the rendered text reused, as model outputs are reused (DLA-LMI-007).
   - Route: an open question on what replay records for tier 1.

6. **Generated test input.** Grammars can produce varied, seeded learner utterances for component tests: questions, contests, off-topic turns, prompts inviting claims of feelings for the ANTI-13 battery, and outreach situations for DLA-VAL-010. They could also produce scripted model outputs for TD-06's adversarial mode, such as malformed or unattributed phrasing. This meets Volume 10's "seeded generator, seed printed on failure" rule.
   - The limit: generated input covers what its grammar's author thought of. It adds to recorded real conversations and does not replace them.
   - Route: Volume 10 chapter 4, as a generator alongside TD-06, or a new test double.

7. **Offering exercises.** The `offer-exercise` move could render parameterised exercises from a grammar: a tracing exercise over a generated small program, for instance. The exercise's correct answer must come from the DLA's checkers or an isolated runner, never from the grammar. A grammar can produce a plausible program whose behaviour nobody has checked.
   - Route: an open question. It overlaps Methods and the checkers, and should wait for P5.

8. **Constraint-driven choice instead of retrying.** deserts handles a dead end by retrying the whole expansion, up to 100 times. A grammar with constraints that span rules ("do not mention the same Resource twice", "at most one question per response") would be better expanded as a search. PatLang's backward chaining (`rule_add`/`solve`) and GOAP planner already provide that search, as Volume 6 chapters 5 and 6 describe.
   - Route: research, after tier 1 exists. Volume 6 chapter 5 is the place for it.

## Risks

- **The grammar becomes a hidden decision-maker.** Rules that choose content, not wording, move decisions out of the plan, where they are recorded and traceable, into the grammar, where they are not. Candidate 1's restriction (no assertive content outside plan referents) is the guard. It needs a lint rule to enforce it.
- **Authoring and maintenance cost.** Each move type and reading level needs grammar work, and each wording needs review. Keeping the grammars small, and testing them with terminals and coverage, limits this. It does not remove it.
- **Localisation.** A grammar is written in one language. A second language needs a second grammar, reviewed in that language.
- **Accessibility.** Variety can work against learners who rely on predictable phrasing. Variety should be something a learner can turn down, next to reading level (DLA-VAL-008).

## Related

- PatLang issue #287 on CSGitLab: `json_escape` leaves tab and other control characters unescaped. It was found while building the patgrammar editor. It sits alongside GAP-05, the json.patlang hang on truncated input that ADD 10.6 already works around. The DLA's own JSON handling should cover both the writing side and the reading side.
- `working/learning-transfer-and-intentional-learning.md`: the contrasting-cases and self-explanation techniques there are candidate move types for candidate 1.

## Next steps, if pursued

1. Write grammars for two move types (`explain` and `ask`) over the SCN-01 plan in DLA-INT-002's scenario. Render them with patgrammar, and check the traces against DLA-INT-003.
2. Add a patgrammar lint rule that reports literal text in a rule meant to carry only plan referents.
3. Run the ANTI-13 and DLA-VAL-010 patterns over the terminals of those grammars, and record what the check misses (DLA-VAL-003).
4. Then decide whether candidate 1 becomes an ADR.
