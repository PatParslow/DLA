# Tools

Scripts that check the specification in `docs/` and regenerate its derived parts. Run them from the repository root. They need Python 3.10 or later; `validate_events.py` and `sign_examples.py` also need the `cryptography` package, and `validate_events.py` and `payload_schemas.py` need `jsonschema`. The PatLang checks need a PatLang checkout ([github.com/PatParslow/PatLang](https://github.com/PatParslow/PatLang)) with the v2 interpreter built. `PATLANG_ROOT` gives its location and defaults to `D:/PatLang`.

| Script | What it does | Exit status |
|--------|--------------|-------------|
| `traceability.py --check` | Confirms that the exit-gate labels in ADD chapter 13 match section T.2, and rebuilds the traceability matrix (`docs/01-requirements/traceability.md`, sections T.3 and T.4) from the requirements' metadata lines and compares it with the committed file. `--write` puts the rebuilt tables in place; `stats` prints the counts quoted in section T.5. | 1 if the matrix is out of date |
| `gherkin_check.py` | Extracts Volume 1's acceptance scenarios into one feature file per area and runs them through PatLang's Gherkin runner. It checks that the runner reports every scenario and every step the Markdown contains, with Background steps counted once per scenario, and that every step fails only as "undefined step". The runner skips a line it does not recognise without an error, which the step count catches. `--keep DIR` keeps the feature files. | 1 on any mismatch |
| `validate_events.py` | Checks every event example in Volume 5 against `event_registry.py` and the canonical-form rules (sorted keys, no floats, reduced rationals, opinions summing to 1, subjects, provenance, no sequencer fields), checks that each event type has exactly one heading, and verifies every signed example in Volumes 5 to 9 with the published test keys. | 1 on any finding |
| `payload_schemas.py --check` | Builds a JSON Schema (draft 2020-12) for every event payload from Volume 5's payload tables, named parts and shared enumerations, with chapter 2's common types, and compares them with the committed files in `schemas/v1/`. Reports any field it cannot type (loose) and every example payload in Volumes 5 to 9 that does not conform. `--write` regenerates `schemas/`; `--free-form` lists the fields typed only as `object`. | 1 if `schemas/` is stale, a field is loose or an example fails |
| `service_contracts.py` | Checks the Produces and Consumes lists of Volume 5, chapter 9 against `event_registry.py`: produced types against the registry's producers, default subscriptions against Consumes, and any other consumed type against the routing rules that could deliver it. Also run by `validate_events.py`. | 1 on any finding |
| `sign_examples.py FILE` | Replaces `"sig": "COMPUTE-SAM"` or `"COMPUTE-DLA"` placeholders in a Markdown file with Ed25519 signatures. Re-sign an example whenever its content changes. | |
| `check_examples.py` | Runs the PatLang programs in `examples/` and checks that each reproduces the output its documentation shows (see `examples/README.md`). `--slow` adds the long-running decay example; `--bench` runs the benchmarks and prints their timings. | 1 if any example fails |
| `event_registry.py` | The event types of Volume 5 with category, producers, subscribers, routing and disclosure. Used by `validate_events.py`. Run it directly to print the subscription-table rows of Volume 5, chapter 8. | |

A change to the docs should leave these passing:

```
python tools/traceability.py --check
python tools/validate_events.py
python tools/payload_schemas.py --check
python -m unittest discover -s tools/tests
python tools/gherkin_check.py
python tools/check_examples.py
```

## Derivations

`derivations/` holds the scripts that computed the opinion values quoted in the Ontology (Volume 4), the Architecture Description (chapter 7), Volume 7 and the scenarios (Volume 8). They use exact rationals (`fractions.Fraction`) through `derivations/sl.py`, which implements the Ontology's operators:

- opinions from evidence counts, with W = 2;
- discounting;
- averaging and cumulative fusion;
- decay with per-whole-day retention;
- quantisation to 1/10^6.

Source trust follows ADR-021: testimony and unreviewed documents are discounted by integrity as well as ability, reviewed publications by doubt about their integrity only, and instruments and the DLA's own observations by ability alone.

| Script | Computes |
|--------|----------|
| `ontology_examples.py` | The worked examples of Ontology chapters 1, 3 and 4, and spot values from Volume 7 and ADD chapter 7. |
| `decay_and_gating.py` | Decay figures and gating weights. |
| `vol7_pair_signal.py` | Volume 7's community-detection pair signal for Ama and Ben. |
| `scn01.py` ... `scn06_*.py` | The opinion values of scenarios SCN-01 to SCN-06. Some scenarios are split over several scripts, one per part of the scenario. |
| `scn07.py` | Every value of SCN-07 and of Ontology sections 3.5.2 and 5.5.4: the integrity-discounted starting confidence, salience, the five studies with decay, the Belief changes and hysteresis, and the erasure example of Volume 1, DLA-PRV-010. |

Run one from inside the folder, for example `cd tools/derivations && python scn04_claim_exchange.py`. These scripts print values; they do not assert them. The scenario text was checked against their output by hand. They are kept so that a figure can be recomputed when a parameter or an operator changes.
