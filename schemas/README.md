# Schemas

JSON Schemas (draft 2020-12) for the DLA's event payloads, generated from Volume 5 by `tools/payload_schemas.py --write`. Do not edit these files: change the payload table in Volume 5 and regenerate.

- `v1/<Name>.json`: the common types of Volume 5, chapter 2 (`Rational`, `Opinion`, `ElementRef`, ...), as written there.
- `v1/payload/<Type>-<version>.json`: one schema per event type, with `$id` `https://dla.example/schema/v1/payload/<Type>-<version>`.

Two annotations go beyond standard JSON Schema. `"x-set": true` marks an array that Volume 5 types as a set (`{T}`), which must be sorted as well as unique (chapter 1, section 1.2, rule 10); `tools/payload_schemas.py` enforces it with a validator extension. Rationals in lowest terms (Volume 5, EVT-TYP-02) are checked by the canonical-form check in `tools/validate_events.py`, because a pattern cannot express it.

These are the schemas the sequencer validates payloads against, the schemas the contract tests of Volume 10 use, and the schemas every test double that emits events must satisfy.
