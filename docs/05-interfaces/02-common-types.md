# Chapter 2: Common Types

Event payloads in chapters 3 to 7 are built from a small set of shared types: rationals, opinions, element references, provenance, propositions, costs, content references, explanation records, disclosure classes, validity intervals, labels and planner conditions. Each is defined here once, with a field table and a JSON Schema (draft 2020-12) block, and every payload schema refers to it by name. The field names are those of the Ontology (Volume 4); this chapter fixes their encoding on the wire. Clauses are numbered `EVT-TYP-nn`.

The JSON Schema blocks are normative for structure. Some constraints cannot be expressed in JSON Schema (that an opinion's components sum to one, that a reference resolves); these are stated as clauses beside the schema and are checked by the sequencer or the owning service as indicated. All schemas share the base URI `https://dla.example/schema/v1/` purely as an identifier namespace; nothing is fetched from it.

## 2.1 Notation used in payload tables

Every payload table in chapters 3 to 7 has the columns **Field**, **Type**, **Req** and **Meaning**.

- **Type** names a JSON type (`string`, `integer`, `boolean`, `object`, `array`) or a type from this chapter (`Opinion`, `ElementRef<claim>`, `Rational`, `Provenance`...). `ElementRef<claim|stance>` means a reference to an element of one of the listed kinds. `[T]` is an array of `T`; `{T}` is an array of `T` treated as a set (sorted, unique, chapter 1, section 1.2, rule 10).
- **Req** is **R** (required), **N** (required but nullable: present, possibly `null`) or **O** (optional: omitted when absent or equal to its stated default, chapter 1, section 1.2, rule 9). An optional list's default is the empty list unless stated otherwise.
- A field marked **(subject)** names a person or other entity that MUST also appear in the envelope's `subjects` (chapter 1, EVT-ENV-12).

**EVT-TYP-01.** A payload MUST NOT contain fields other than those its schema defines, except that a consumer reading an event of a newer minor version MUST ignore fields it does not know (chapter 1, EVT-ENV-03). The sequencer validates payloads against the exact version named in `type_version`, so a producer cannot add undeclared fields.

## 2.2 Rational

A **Rational** is an exact non-negative rational number, encoded as a string `"n/d"`.

| Rule | Detail |
|------|--------|
| Form | Decimal numerator, `/`, decimal denominator. No spaces, signs or leading zeros (except the numerator `0`). |
| Lowest terms | `gcd(n, d) = 1`. Zero is `"0/1"`; one is `"1/1"`. |
| Denominator | `d ≥ 1`. |
| Size | Numerator and denominator each at most 40 digits. |

**EVT-TYP-02.** Rationals MUST be in lowest terms. A producer MUST reduce before publishing; the sequencer MUST reject a payload containing an unreduced rational (reason `payload_invalid`).

**EVT-TYP-03.** Where a schema requires a rational in a bounded range (for example `[0, 1]` for a priority), the owning service's validation MUST check the bound; the sequencer checks only the form.

The 40-digit bound is not arbitrary. Stored evidence weights are quantised to multiples of 1/1,000,000 and bounded by `r + s ≤ 10⁶` (Ontology chapter 1, section 1.5.6), so an opinion computed from stored weights has a denominator dividing `(r + s + W) × 10⁶`, at most about 10¹³. Products of a few opinions in discounting chains (at most three hops plus transfer and method discounts) stay far below 40 digits. A value exceeding the bound indicates that a computation skipped quantisation, which is a defect worth rejecting at the boundary rather than carrying into the log.

**Example.** After four correct answers and one incorrect, `b = 4/7` is `"4/7"`; after decay of an evidence weight `r = 3` by `k = 0.998` once, the quantised weight 2.994 is `"1497/500"`.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/Rational",
  "type": "string",
  "pattern": "^(0|[1-9][0-9]{0,39})/([1-9][0-9]{0,39})$"
}
```

Some payloads need a signed rational (a change in projected probability, the `delta` of a trust revision). These use **SignedRational**: the same encoding with an optional leading `-`, and `"0/1"` never negated.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/SignedRational",
  "type": "string",
  "pattern": "^(-?[1-9][0-9]{0,39}|0)/([1-9][0-9]{0,39})$"
}
```

## 2.3 Opinion

An **Opinion** is a subjective-logic opinion `(b, d, u; a)` (Ontology chapter 1, section 1.4).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `b` | Rational | R | Belief mass. |
| `d` | Rational | R | Disbelief mass. |
| `u` | Rational | R | Uncertainty mass. |
| `a` | Rational | R | Base rate, in the open interval (0, 1). |

**EVT-TYP-04.** In every Opinion, `b + d + u` MUST equal exactly 1, `u` MUST be strictly greater than 0, and `a` MUST satisfy `0 < a < 1`. The sequencer MUST check these by exact rational arithmetic and reject a violation (reason `payload_invalid`). An opinion with `u = 0` is dogmatic and is forbidden everywhere (Ontology chapter 1, section 1.4.3).

**EVT-TYP-05.** Where a payload carries evidence weights alongside an opinion (Trust relations, Claim confidence), the opinion MUST equal the one computed from the weights by `b = r/(r+s+W)`, `d = s/(r+s+W)`, `u = W/(r+s+W)` with the policy's `W`, and the owning service MUST compute it that way rather than carrying a separately rounded value.

The base rate is carried even when it is the default `1/2`, because a projected probability `P = b + a·u` computed without it would be wrong for predicates with non-default base rates (rare events, Ontology chapter 3, section 3.5.1, step 6), and because one encoding per value forbids "absent means 1/2".

**Why strings and not four integers sharing a denominator?** A common-denominator encoding (`{"num": [4, 1, 2], "den": 7}`) would be more compact, but each component is read and reasoned about separately in explanation records, policies state conditions on components separately (`b ≥ 0.6 and u ≤ 0.3`, Ontology chapter 1, section 1.5.7), and the base rate rarely shares the denominator. Independent rationals keep each value self-contained.

**Example.** Ben's opinion after four correct answers and one incorrect, `W = 2`, `a = 1/2`:

```json
{"a": "1/2", "b": "4/7", "d": "1/7", "u": "2/7"}
```

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/Opinion",
  "type": "object",
  "required": ["a", "b", "d", "u"],
  "additionalProperties": false,
  "properties": {
    "a": {"$ref": "Rational"},
    "b": {"$ref": "Rational"},
    "d": {"$ref": "Rational"},
    "u": {"$ref": "Rational"}
  }
}
```

### 2.3.1 EvidenceWeights

Several payloads carry the evidence weights behind an opinion, so that consumers can accumulate or decay without converting back (Ontology chapter 1, section 1.4.2).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `r` | Rational | R | Positive evidence weight, quantised to multiples of 1/1,000,000. |
| `s` | Rational | R | Negative evidence weight, quantised likewise. |
| `W` | Rational | R | Prior weight (policy; default `"2/1"`). |

**EVT-TYP-06.** `r` and `s` MUST be multiples of 1/1,000,000 (their denominators MUST divide 1,000,000) and `r + s` MUST NOT exceed 1,000,000.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/EvidenceWeights",
  "type": "object",
  "required": ["W", "r", "s"],
  "additionalProperties": false,
  "properties": {
    "W": {"$ref": "Rational"},
    "r": {"$ref": "Rational"},
    "s": {"$ref": "Rational"}
  }
}
```

## 2.4 Element references and pending references

An **ElementRef** is a string identifying a model element: `<dla-id>/<kind>/<seq10>` (conventions, section 2.1). The kinds are those of conventions section 2.1 plus `event` and `explanation`. Where a field refers to a particular field of an element (an explanation's `value_of`), the reference carries a fragment: `dla.pat-01/trust/0000003310#opinion`.

| Part | Constraint |
|------|-----------|
| `<dla-id>` | `dla.` followed by 1 to 62 lower-case letters, digits or hyphens, starting with a letter or digit. |
| `<kind>` | One of: `claim`, `stance`, `evidence`, `trust`, `goal`, `question`, `gap`, `method`, `investigation`, `contradiction`, `person`, `dla`, `community`, `concept`, `resource`, `organisation`, `role`, `relationship`, `participation`, `activity`, `event`, `explanation`. |
| `<seq10>` | Exactly ten digits. |
| Fragment | Optional `#` followed by a field name (`[a-z_]+`). |

Placeholders (chapter 1, section 1.5.1) are also valid ElementRef values: `@self` and `@self:<kind>`.

**EVT-TYP-07.** A schema that declares `ElementRef<k1|k2...>` MUST be satisfied only by references whose kind is one of those listed, or by a placeholder whose kind (explicit, or implied by a single-kind field) is one of them. Whether a reference resolves to an existing element is checked by the owning service (validation step 2, ADD chapter 6, section 6.7.1), not by the sequencer, except for `causation_id` (chapter 1, EVT-ENV-10).

References to elements of other DLAs (`dla.reading-cop-01/claim/0000052211`) appear only in fields that schemas mark as foreign-allowed (chiefly `origin_id` and federation payloads). Local reasoning uses local identifiers (Ontology chapter 1, section 1.3.3).

A **PendingRef** is an object `{"pending_key": "<producer_event_key>"}` used where an element will be created by the acceptance of a proposal the same producer published (chapter 1, section 1.5.2). Fields that accept a PendingRef say so with the type `ElementRef<k> | PendingRef`.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/ElementRef",
  "type": "string",
  "pattern": "^(@self(:[a-z]+)?|dla\\.[a-z0-9][a-z0-9-]{0,61}/(claim|stance|evidence|trust|goal|question|gap|method|investigation|contradiction|person|dla|community|concept|resource|organisation|role|relationship|participation|activity|event|explanation)/[0-9]{10}(#[a-z_]+)?)$"
}
```

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/PendingRef",
  "type": "object",
  "required": ["pending_key"],
  "additionalProperties": false,
  "properties": {
    "pending_key": {"type": "string", "pattern": "^[a-z-]+/[a-z0-9-]{1,32}\\.e[1-9][0-9]*/[0-9]{12}$"}
  }
}
```

### 2.4.1 ExternalRef

Entities carry identifiers in other systems (Ontology chapter 2, section 2.1, `external_refs`).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `scheme` | string | R | `doi`, `url`, `isbn`, `institution-user`, `orcid`, `dla`, `email-hash`, or a registered extension. |
| `value` | string | R | The identifier in that scheme. |

Email addresses are never stored in clear in an ExternalRef; the scheme `email-hash` carries the SHA-256 of the lower-cased address, which suffices for exact-match entity resolution (Ontology chapter 2, section 2.4) without placing a contact address in every event that mentions the person.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/ExternalRef",
  "type": "object",
  "required": ["scheme", "value"],
  "additionalProperties": false,
  "properties": {
    "scheme": {"type": "string", "pattern": "^[a-z][a-z0-9-]{1,31}$"},
    "value": {"type": "string", "minLength": 1, "maxLength": 512}
  }
}
```

## 2.5 Provenance

**Provenance** is the record of where something came from (Ontology chapter 1, section 1.6). The same type is used for an element's provenance in state-change payloads and for the envelope's `provenance` field, with one addition for the envelope: `reads`.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `origin` | string | R | `observed`, `proposed`, `derived`, `assigned`, `federated`. |
| `source_events` | {ElementRef<event>} | O | Events the element or event was created from. |
| `sources` | {ElementRef<person\|dla\|organisation\|community\|resource\|method>} | O | Entities whose contributions it rests on. |
| `methods` | {ElementRef<method>} | O | Methods that produced its evidence. |
| `model_calls` | {ElementRef<event>} | O | `ModelCallCompleted` (and `EscalationCompleted`) events involved. Empty means no language model was involved. |
| `origin_id` | ElementRef (foreign allowed) | O | Identifier at the originating DLA, for federated elements. |
| `explanation` | ElementRef<explanation> | O | Explanation record for derived values. |
| `reads` | [Read] | O | Envelope only: read-only queries the producer based its decision on. |

A **Read** records one query (ADD chapter 6, section 6.6):

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `service` | string | R | The service queried. |
| `query` | string | R | The query name (chapter 9). |
| `subject` | ElementRef | O | The principal element the query was about. |
| `as_of` | integer | R | The sequence number the answer was consistent with. |

**EVT-TYP-08.** A producer whose decision depended on the result of a read-only query MUST record the query in `provenance.reads`, with the `as_of` sequence number the answering service reported. Replay MUST NOT re-run the query: an apply function in replay mode treats the recorded event as the decision and does not re-derive it.

The `reads` field is what keeps decisions that rely on synchronous queries replayable and explainable. When the identity-service accepted Ben's stance in chapter 1, section 1.12.3, it asked the policy-service whether a Stance about Ben could be recorded for the purpose of their learner model, and the answer was consistent with the log up to event 20522. If the policy later changes, a reviewer can still see exactly what was known at the time of the decision.

**EVT-TYP-09.** `provenance.origin` in an envelope MUST be `observed` for observations, `proposed` or `derived` for proposals (`derived` when a rule rather than a perception produced it), and for state changes the origin of the element it creates or modifies. A state change that accepts a proposal MUST carry the proposal's `model_calls` forward unchanged into its own provenance.

The carry-forward rule makes invariant 6 of Ontology chapter 1, section 1.11 ("every element touched by a language model lists the model calls in its provenance") mechanically true: the model call list follows the proposal into the accepted element.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/Provenance",
  "type": "object",
  "required": ["origin"],
  "additionalProperties": false,
  "properties": {
    "origin": {"enum": ["observed", "proposed", "derived", "assigned", "federated"]},
    "source_events": {"type": "array", "items": {"$ref": "ElementRef"}, "uniqueItems": true, "minItems": 1, "maxItems": 256},
    "sources": {"type": "array", "items": {"$ref": "ElementRef"}, "uniqueItems": true, "minItems": 1, "maxItems": 256},
    "methods": {"type": "array", "items": {"$ref": "ElementRef"}, "uniqueItems": true, "minItems": 1, "maxItems": 64},
    "model_calls": {"type": "array", "items": {"$ref": "ElementRef"}, "uniqueItems": true, "minItems": 1, "maxItems": 64},
    "origin_id": {"type": "string"},
    "explanation": {"$ref": "ElementRef"},
    "reads": {
      "type": "array", "minItems": 1, "maxItems": 32,
      "items": {
        "type": "object",
        "required": ["as_of", "query", "service"],
        "additionalProperties": false,
        "properties": {
          "as_of": {"type": "integer", "minimum": 0},
          "query": {"type": "string"},
          "service": {"type": "string"},
          "subject": {"$ref": "ElementRef"}
        }
      }
    }
  }
}
```

The `minItems: 1` constraints encode the omission rule: an empty list is not a valid value; it is written by omitting the field.

## 2.6 Proposition

A **Proposition** is what a Claim claims (Ontology chapter 3, section 3.2.1). Every proposition has a text form; the structured form is optional.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `text` | string | R | The proposition in natural language, 1 to 4,096 characters. |
| `lang` | string | R | BCP 47 language tag, for example `en`, `en-GB`. |
| `structured` | StructuredForm | O | Predicate form, when one fits. |

**StructuredForm:**

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `predicate` | string | R | A predicate registered in the claims rule store's catalogue, `[a-z][a-z0-9_]*`. |
| `args` | [Arg] | R | Arguments in the predicate's declared order; length equals its arity. |
| `polarity` | boolean | R | `false` expresses the negated proposition. |

An **Arg** is either an ElementRef (a reference to a Concept, Person, Resource or other element) or a literal object `{"lit": <string | integer | boolean>}`, or a rational literal `{"rat": <Rational>}`.

**EVT-TYP-10.** The owning service MUST check that the predicate is registered, that the arity matches, and that each argument's type matches the predicate's declared argument type. A structured form that fails these checks makes the whole proposal invalid (reason `kind_rule_failed`), not merely the structured part; the producer may resubmit with text only.

**Why literals are wrapped.** The Ontology's illustrative notation writes `supports_inheritance(java-class, single)`, mixing an element and a literal without marking which is which. On the wire the distinction must be unambiguous: a literal string that happened to look like an identifier would otherwise be read as a reference. Wrapping literals costs a few bytes and removes the ambiguity entirely.

**Example.** "Java classes support single inheritance only", with `concept/0000000415` the Concept `java-class`:

```json
{
  "lang": "en",
  "structured": {
    "args": ["dla.pat-01/concept/0000000415", {"lit": "single"}],
    "polarity": true,
    "predicate": "supports_inheritance"
  },
  "text": "Java classes support single inheritance only."
}
```

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/Proposition",
  "type": "object",
  "required": ["lang", "text"],
  "additionalProperties": false,
  "properties": {
    "text": {"type": "string", "minLength": 1, "maxLength": 4096},
    "lang": {"type": "string", "pattern": "^[a-z]{2,3}(-[A-Za-z0-9]{2,8})*$"},
    "structured": {
      "type": "object",
      "required": ["args", "polarity", "predicate"],
      "additionalProperties": false,
      "properties": {
        "predicate": {"type": "string", "pattern": "^[a-z][a-z0-9_]{0,63}$"},
        "polarity": {"type": "boolean"},
        "args": {
          "type": "array", "maxItems": 8,
          "items": {
            "oneOf": [
              {"$ref": "ElementRef"},
              {"type": "object", "required": ["lit"], "additionalProperties": false,
               "properties": {"lit": {"type": ["string", "integer", "boolean"]}}},
              {"type": "object", "required": ["rat"], "additionalProperties": false,
               "properties": {"rat": {"$ref": "SignedRational"}}}
            ]
          }
        }
      }
    }
  }
}
```

## 2.7 DisclosureClass

A **DisclosureClass** is one of `public`, `community`, `personal`, `sensitive`, `internal` (Ontology chapter 1, section 1.8). For ordering purposes the classes form a partial order of restrictiveness: `public < community < personal < sensitive`, with `internal` incomparable to the person-related classes (it restricts by audience, auditors, rather than by data subject).

**EVT-TYP-11.** Every event type has a default disclosure class (stated in its catalogue entry). The envelope's `disclosure` MUST be at least as restrictive as the type's default, and MUST be at least as restrictive as the most restrictive disclosure class of any element whose content the payload copies. A producer MAY raise it; it MUST NOT lower it.

**EVT-TYP-12.** An event whose `disclosure` is `sensitive` MUST NOT be delivered to the model-broker-service, the federation-gateway or the perception-gateway, whatever the subscription table says; the event-service enforces this at fan-out (chapter 8, section 8.3).

The envelope class governs the event as a record (who may see the event in a history view, whether it may leave the DLA), while each element's own `disclosure` field governs the element. They usually coincide. They differ when an event about a public element carries personal context, for example an `EvidenceAttached` linking Ama's tutorial observation to the public Claim "In Java, object variables hold references": the Claim stays `public`, the Evidence and the event are `personal`.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/DisclosureClass",
  "enum": ["public", "community", "personal", "sensitive", "internal"]
}
```

## 2.8 Content and excerpt references

Evidence `content` may be an excerpt, an observation event, a measurement, a conversation turn or a blob (Ontology chapter 3, section 3.4). **ContentRef** is a tagged union with a `ref_kind` discriminator.

| `ref_kind` | Fields | Meaning |
|-----------|--------|---------|
| `excerpt` | `excerpt` (ExcerptRef) | A passage of a Resource. |
| `event` | `event` (ElementRef<event>), `path` (string, optional) | An observation event, optionally a JSON pointer into its payload. |
| `measurement` | `instrument` (ElementRef<resource\|method>), `value` (SignedRational or integer), `unit` (string), `of` (integer, optional: out of) | A quantitative result, for example 47 of 50 tests. |
| `turn` | `event` (ElementRef<event>), `span` ([integer, integer], optional) | A conversation turn (`UtteranceReceived`), optionally a character span. |
| `blob` | `blob` (string `blob:sha256:<hex>`), `media_type` (string) | Content stored out of line (chapter 1, section 1.10). |

An **ExcerptRef** (Ontology chapter 2, section 2.1.5.1):

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `resource` | ElementRef<resource> | R | The Resource. |
| `locator` | Locator | R | Where in it. |
| `excerpt_hash` | string | R | SHA-256 (64 hex) of the excerpt text after NFC normalisation. |
| `text` | string | O | The excerpt text, only where the Resource's licence and disclosure class allow; at most 2,000 characters. |

A **Locator** has at least one of: `page` (integer), `section` (string), `char_start` and `char_end` (integers, together), `time_ms` (integer, for audio and video), `line_start` and `line_end` (integers, for code).

**EVT-TYP-13.** When `text` is present, the consumer MUST be able to verify `excerpt_hash` against it; the owning service MUST reject Evidence whose excerpt text does not match its hash (reason `kind_rule_failed`).

**Example.** Evidence from section 4.3.1 of the *Java Language Specification* (Resource `dla.pat-01/resource/0000000522`), excerpt text stored because the specification's licence permits quotation:

```json
{
  "excerpt": {
    "excerpt_hash": "357547badb8e30e45fd73e5588a24655433c86803ac9f93ae8cfb85c3b30ce3e",
    "locator": {"section": "4.3.1"},
    "resource": "dla.pat-01/resource/0000000522",
    "text": "The reference values (often just references) are pointers to these objects, and a special null reference, which refers to no object."
  },
  "ref_kind": "excerpt"
}
```

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/ContentRef",
  "type": "object",
  "required": ["ref_kind"],
  "oneOf": [
    {"properties": {"ref_kind": {"const": "excerpt"}, "excerpt": {"$ref": "#/$defs/ExcerptRef"}},
     "required": ["excerpt"], "additionalProperties": false},
    {"properties": {"ref_kind": {"const": "event"}, "event": {"$ref": "ElementRef"}, "path": {"type": "string"}},
     "required": ["event"], "additionalProperties": false},
    {"properties": {"ref_kind": {"const": "measurement"}, "instrument": {"$ref": "ElementRef"},
                    "value": {"oneOf": [{"type": "integer"}, {"$ref": "SignedRational"}]},
                    "unit": {"type": "string"}, "of": {"type": "integer"}},
     "required": ["instrument", "unit", "value"], "additionalProperties": false},
    {"properties": {"ref_kind": {"const": "turn"}, "event": {"$ref": "ElementRef"},
                    "span": {"type": "array", "items": {"type": "integer", "minimum": 0}, "minItems": 2, "maxItems": 2}},
     "required": ["event"], "additionalProperties": false},
    {"properties": {"ref_kind": {"const": "blob"}, "blob": {"type": "string", "pattern": "^blob:sha256:[0-9a-f]{64}$"},
                    "media_type": {"type": "string"}},
     "required": ["blob", "media_type"], "additionalProperties": false}
  ],
  "$defs": {
    "ExcerptRef": {
      "type": "object",
      "required": ["excerpt_hash", "locator", "resource"],
      "additionalProperties": false,
      "properties": {
        "resource": {"$ref": "ElementRef"},
        "excerpt_hash": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
        "text": {"type": "string", "maxLength": 2000},
        "locator": {
          "type": "object", "minProperties": 1, "additionalProperties": false,
          "properties": {
            "page": {"type": "integer", "minimum": 1},
            "section": {"type": "string", "maxLength": 64},
            "char_start": {"type": "integer", "minimum": 0},
            "char_end": {"type": "integer", "minimum": 0},
            "time_ms": {"type": "integer", "minimum": 0},
            "line_start": {"type": "integer", "minimum": 1},
            "line_end": {"type": "integer", "minimum": 1}
          },
          "dependentRequired": {"char_start": ["char_end"], "char_end": ["char_start"],
                                "line_start": ["line_end"], "line_end": ["line_start"]}
        }
      }
    }
  }
}
```

## 2.9 Cost

A **Cost** has the five dimensions of Ontology chapter 5, section 5.4.2. It is used for Method costs, Investigation budgets and spending, agenda budgets and model-call accounting.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `elapsed` | Rational | O | Hours of elapsed time. |
| `compute` | Rational | O | Local model seconds (or equivalent compute seconds). |
| `money` | Money | O | `{"amount": Rational, "currency": "GBP"}`; ISO 4217 code. |
| `attention` | object | O | Map from person ElementRef to Rational minutes. |
| `intrusion` | integer | O | Ordinal 0 to 3. |

Absent dimensions are zero. A Cost with every dimension zero is written `{}`.

**EVT-TYP-14.** Costs MUST NOT be reduced to a scalar on the wire. The weighting that reduces a Cost to a planning number is policy and varies by situation (Ontology chapter 5, section 5.4.2); carrying the vector lets every consumer apply the weighting in force, and lets explanation records show what each dimension contributed.

**Example.** Asking Sam, as an expert, for a ten-minute review of a contested definition, with a two-day wait:

```json
{"attention": {"dla.pat-01/person/0000000203": "10/1"}, "elapsed": "48/1", "intrusion": 1}
```

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/Cost",
  "type": "object",
  "additionalProperties": false,
  "properties": {
    "elapsed": {"$ref": "Rational"},
    "compute": {"$ref": "Rational"},
    "money": {"type": "object", "required": ["amount", "currency"], "additionalProperties": false,
              "properties": {"amount": {"$ref": "Rational"}, "currency": {"type": "string", "pattern": "^[A-Z]{3}$"}}},
    "attention": {"type": "object", "minProperties": 1,
                  "propertyNames": {"$ref": "ElementRef"}, "additionalProperties": {"$ref": "Rational"}},
    "intrusion": {"type": "integer", "minimum": 1, "maximum": 3}
  }
}
```

`intrusion` has minimum 1 in the schema because 0 is its default and is therefore written by omission.

## 2.10 ExplanationRecord

An **ExplanationRecord** states how a computed value was obtained (Ontology chapter 1, section 1.9). Explanation records travel inside the payload of the state-change event that records the value, and are identified by that event's sequence number with kind `explanation`; a payload creating one writes its `id` as `@self:explanation`.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `id` | ElementRef<explanation> | R | `@self:explanation` in the creating event. |
| `value_of` | ElementRef with fragment | R | The element and field explained. |
| `operator` | string | R | `evidence_counts`, `discount`, `cumulative_fusion`, `averaging_fusion`, `decay`, `propagation`, `transfer`, `gating`, a rule name, or a composite name such as `confidence_algorithm_v1`. |
| `parameters` | object | R | Policy parameters used, by name, each a Rational, integer or string; MUST include `policy_version`. |
| `inputs` | [Input] | R | Inputs, each `{"name": string, "value": any, "from": ElementRef}`; `from` is the element or event the value came from. |
| `steps` | [Step] | O | For multi-step computations: `{"op": string, "inputs": [string], "result": any, "note": string}`, referring to inputs by name. |
| `result` | any | R | The computed value (an Opinion, a Rational, an enum). |
| `notes` | [Note] | O | Judgements made, each `{"text": string, "rule": string}`. |

**EVT-TYP-15.** Every state-change event that records a computed value (a confidence, a trust opinion, a participation mode, a community detection, a gating weight, a salience, an effective priority) MUST carry its ExplanationRecord in the payload field `explanation`, and the element's `provenance.explanation` MUST reference it.

**EVT-TYP-16.** Every `from` in an ExplanationRecord's inputs MUST reference an event or element that exists at the record's sequence number. Explanation chains therefore always terminate in committed events, which is the property the explanation quality scenario of ADD chapter 4 measures.

The cost of embedding explanation records is size: a confidence update over a dozen evidence items produces an explanation of several kilobytes. The 64 KB record limit (chapter 1, section 1.10) allows roughly a hundred evidence items inline; beyond that the `steps` list moves to a blob and the record keeps inputs and result inline. The benefit is that an explanation can never be lost or drift from the value it explains, because both are in the same immutable record.

**Example.** The trust example of Ontology chapter 4, section 4.6.1, after the ninth outcome (eight corroborations, one refutation, `α = 1`, `β = 2`) for the peer `dla.ben-01` (local element `dla.pat-01/dla/0000024610`) in domain `java` (`concept/0000000410`):

```json
{
  "id": "@self:explanation",
  "inputs": [
    {"from": "dla.pat-01/event/0000048810", "name": "previous_weights", "value": {"W": "2/1", "r": "8/1", "s": "0/1"}},
    {"from": "dla.pat-01/event/0000048851", "name": "outcome", "value": "negative"},
    {"from": "dla.pat-01/event/0000048851", "name": "weight", "value": "1/1"}
  ],
  "operator": "evidence_counts",
  "parameters": {"W": "2/1", "alpha": "1/1", "beta": "2/1", "k_ability_per_day": "499/500", "policy_version": "trust-policy@4"},
  "result": {"a": "1/2", "b": "2/3", "d": "1/6", "u": "1/6"},
  "steps": [
    {"inputs": ["previous_weights"], "note": "no whole decay period elapsed since last update", "op": "decay", "result": {"r": "8/1", "s": "0/1"}},
    {"inputs": ["outcome", "weight"], "note": "s += beta * weight", "op": "accumulate", "result": {"r": "8/1", "s": "2/1"}}
  ],
  "value_of": "dla.pat-01/trust/0000041233#opinion"
}
```

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/ExplanationRecord",
  "type": "object",
  "required": ["id", "inputs", "operator", "parameters", "result", "value_of"],
  "additionalProperties": false,
  "properties": {
    "id": {"$ref": "ElementRef"},
    "value_of": {"$ref": "ElementRef"},
    "operator": {"type": "string", "maxLength": 64},
    "parameters": {"type": "object", "required": ["policy_version"]},
    "inputs": {"type": "array", "maxItems": 512,
               "items": {"type": "object", "required": ["from", "name", "value"], "additionalProperties": false,
                         "properties": {"name": {"type": "string"}, "value": {}, "from": {"$ref": "ElementRef"}}}},
    "steps": {"type": "array", "minItems": 1,
              "items": {"type": "object", "required": ["op", "result"], "additionalProperties": false,
                        "properties": {"op": {"type": "string"}, "inputs": {"type": "array", "items": {"type": "string"}},
                                       "result": {}, "note": {"type": "string", "maxLength": 512}}}},
    "result": {},
    "notes": {"type": "array", "minItems": 1,
              "items": {"type": "object", "required": ["rule", "text"], "additionalProperties": false,
                        "properties": {"text": {"type": "string", "maxLength": 1024}, "rule": {"type": "string"}}}}
  }
}
```

## 2.11 Validity interval

Elements with temporal validity carry `valid_from` and an optional `valid_to` (Ontology chapter 1, section 1.10). On the wire these appear as a **ValidityInterval** object wherever a payload sets or changes them.

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `valid_from` | integer | R | Milliseconds since the epoch from which the element holds. |
| `valid_to` | integer | O | Milliseconds since the epoch at which it stops holding (exclusive). Absent means open-ended. |

**EVT-TYP-17.** When present, `valid_to` MUST be greater than `valid_from`. Closing an interval (setting `valid_to` on a previously open interval) is a modification of the element and MUST be done by a state-change event of its owner.

A closed interval is not retirement: "Ama is enrolled in module CS1OOP" with `valid_to` at the end of the academic year remains an active Claim that was true for a period (Ontology chapter 1, section 1.10).

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/ValidityInterval",
  "type": "object",
  "required": ["valid_from"],
  "additionalProperties": false,
  "properties": {
    "valid_from": {"type": "integer", "minimum": 0},
    "valid_to": {"type": "integer", "minimum": 1}
  }
}
```

## 2.12 Labels

A **Label** is a free-form folksonomic tag (Ontology chapter 1, section 1.7): a string of 1 to 64 characters, NFC-normalised by the producer, with no control characters and no leading or trailing whitespace. Labels are case-preserving; comparison for counting towards Concept proposals uses case folding (Ontology chapter 2, section 2.1.4.2).

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/Label",
  "type": "string",
  "minLength": 1,
  "maxLength": 64,
  "pattern": "^\\S(.*\\S)?$"
}
```

The pattern checks the whitespace rule; NFC normalisation and the absence of control characters are checked by the receiving owner, because JSON Schema patterns cannot express them.

Because a label assignment is attributed, payloads that add labels carry a **LabelAssignment** rather than a bare string:

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `label` | Label | R | The label text. |
| `labeller` | ElementRef<person\|dla\|community> | R | Who applied it (subject). |
| `element` | ElementRef | R | What it was applied to. |
| `role_context` | ElementRef<community\|activity> | O | Where it was applied. |

The element's `labels` field, as seen in projections, is the set of label texts currently assigned; the attributed `labelled` Relationship records each assignment (Ontology chapter 1, section 1.7), created by the model-service from a `RelationshipProposed` whose `attributes` hold the LabelAssignment.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/LabelAssignment",
  "type": "object",
  "required": ["element", "label", "labeller"],
  "additionalProperties": false,
  "properties": {
    "label": {"type": "string", "minLength": 1, "maxLength": 64, "pattern": "^\\S(.*\\S)?$"},
    "labeller": {"$ref": "ElementRef"},
    "element": {"$ref": "ElementRef"},
    "role_context": {"$ref": "ElementRef"}
  }
}
```

## 2.13 Condition

Goal desired states, Method preconditions and effects, and gap resolution conditions are lists of **Conditions** in planner form (Ontology chapter 5, section 5.1.2).

| Field | Type | Req | Meaning |
|-------|------|-----|---------|
| `predicate` | string | R | A catalogue predicate, or a planner fact name (`resource_available`, `person_reachable`, `consent_for`). |
| `args` | [Arg] | R | As in StructuredForm; may also contain planner variables `{"var": "X"}`. |
| `min_b` | Rational | O | Satisfied only if the matching Claim's confidence has `b ≥ min_b`. |
| `max_u` | Rational | O | Satisfied only if `u ≤ max_u`. |
| `evidence_kind` | string | O | Satisfied only by evidence of this kind (Ontology chapter 3, Table 3.1). |
| `confirmed_by` | ElementRef<person> | O | Satisfied only when this person has confirmed it (testimony). |

**Example.** "Ama understands interfaces with `b ≥ 0.7` and `u ≤ 0.2`", with `concept/0000000917` the Concept `interfaces`:

```json
{
  "args": ["dla.pat-01/person/0000000214", "dla.pat-01/concept/0000000917"],
  "max_u": "1/5",
  "min_b": "7/10",
  "predicate": "understands"
}
```

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://dla.example/schema/v1/Condition",
  "type": "object",
  "required": ["args", "predicate"],
  "additionalProperties": false,
  "properties": {
    "predicate": {"type": "string", "pattern": "^[a-z][a-z0-9_]{0,63}$"},
    "args": {"type": "array", "maxItems": 8, "items": {"oneOf": [
      {"$ref": "ElementRef"},
      {"type": "object", "required": ["lit"], "additionalProperties": false, "properties": {"lit": {"type": ["string", "integer", "boolean"]}}},
      {"type": "object", "required": ["rat"], "additionalProperties": false, "properties": {"rat": {"$ref": "SignedRational"}}},
      {"type": "object", "required": ["var"], "additionalProperties": false, "properties": {"var": {"type": "string", "pattern": "^[A-Z][A-Za-z0-9_]*$"}}}
    ]}},
    "min_b": {"$ref": "Rational"},
    "max_u": {"$ref": "Rational"},
    "evidence_kind": {"enum": ["observation", "measurement", "experiment", "document", "conversation", "testimony", "benchmark", "inference", "simulation", "self-prediction-check"]},
    "confirmed_by": {"$ref": "ElementRef"}
  }
}
```

## 2.15 Sealed

From the crypto-shredding cut-over (ADR-022), a payload field classed personal is carried sealed under its data subject's key instead of in clear:

```
{"sealed": {"key": "<key id>", "nonce": "<96-bit nonce, hex>", "ct": "<ciphertext, base64>"}}
```

The plaintext is the field's canonical JSON value. It is sealed with ChaCha20-Poly1305 under the subject's data key, with the event's canonical envelope without its payload as associated data. The hash chain and any signature cover the sealed form. A consumer whose key lookup fails, because the key was destroyed by erasure, applies the field as an erasure marker. Before the cut-over no field is sealed. The type is defined now so that schemas and validators can accept it when the cut-over is made.

## 2.14 Enumerations used across chapters

For reference, the enumerations that several catalogue entries share, each taken from the Ontology:

| Enumeration | Values | Source |
|-------------|--------|--------|
| Claim `modality` | `assertion`, `hypothesis`, `prediction`, `definition`, `norm`, `report` | Ontology 3.2.2 |
| Claim `classification` | `foundational`, `operational`, `ephemeral` | Ontology 7.9 |
| Claim `state` | `active`, `contested`, `stable`, `retired`, `expired` | Ontology 7.2 |
| Stance `position` | `accept`, `reject`, `suspend` | Ontology 3.3 |
| Evidence `direction` | `supports`, `refutes`, `qualifies` | Ontology 3.4 |
| Evidence `evidence_kind` | `observation`, `measurement`, `experiment`, `document`, `conversation`, `testimony`, `benchmark`, `inference`, `simulation`, `self-prediction-check` | Ontology Table 3.1 |
| Contradiction `conflict_type` | `direct`, `exclusive`, `inferential`, `stance-claim`, `stance-stance`, `prediction-outcome`, `temporal` | Ontology 3.6.1 |
| Contradiction `resolution` | `one_rejected`, `scope_split`, `both_suspended`, `reformulated`, `accepted_as_disagreement` | Ontology 3.6.4 |
| Trust `facet` | `ability`, `integrity`, `benevolence` | Ontology 4.3 |
| Trust `derivation` | `direct`, `propagated`, `attested`, `assigned` | Ontology 4.6 |
| Gap `gap_kind` | `missing-claim`, `low-confidence`, `contested`, `contradiction`, `unexplained-observation`, `learner-prerequisite`, `misconception`, `coverage`, `self-knowledge`, `stale` | Ontology 5.3.1 |
| Question `form` | `what`, `whether`, `why`, `how`, `which`, `open` | Ontology 5.2 |
| Investigation `status` | `planned`, `running`, `paused`, `completed`, `failed`, `abandoned` | Ontology 5.5 |
| Community `phase` | `emerging`, `active`, `declining`, `dissolved` | Ontology 6.6.3 |
| Participation `mode` | `observer`, `peripheral`, `contributor`, `practitioner`, `recognised-expert` | Ontology 6.7 |
| Relationship `rel_kind` | `member_of`, `participates_in`, `enacts_role`, `authored`, `cites`, `derived_from`, `about`, `labelled`, `influence`, `affinity`, `mentors`, `dependency`, `shared_with`, `responds_to`, `broader`, `narrower`, `prerequisite_of`, `related`, `part_of`, `same_as`, `contrasts_with` | Ontology Table 2.1 |
| Gap `status` | `open`, `investigating`, `resolved`, `accepted` | Ontology 5.3 |
| Rejection `reason` | `schema_invalid`, `reference_unresolved`, `invalid_state`, `stale_revision`, `attribution_missing`, `consent_absent`, `disclosure_refused`, `kind_rule_failed`, `gating_refused`, `duplicate`, `dependency_rejected`, `not_authorised`, `reviewer_declined`, `subject_erased`, `misrouted`, `superseded` | Chapter 8, Table 8.3 |
| Activity `activity_type` | `conversation`, `tutorial`, `reading`, `assessment`, `experiment`, `simulation`, `discussion`, `review`, `reflection-cycle`, `investigation-step`, `federation-exchange`, `observation-session` | Ontology 2.3 |

**EVT-TYP-18.** Enumerations are closed within a major version of an event type. Adding a value to an enumeration used in a payload is a major version change (chapter 10, section 10.2), because a consumer that switches on the enumeration cannot be assumed to handle an unknown value safely.
