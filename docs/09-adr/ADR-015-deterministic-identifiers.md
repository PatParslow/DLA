# ADR-015: Deterministic identifiers

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

Every model element needs an identifier that other elements can refer to: a Stance refers to its Claim, Evidence refers to its source and Activity, an explanation record refers to the events and elements it used, a learner's open-model view links each Claim to its evidence. The DLA has tens of thousands of such references after a year. Identifiers must be unique, stable for the element's whole life, and meaningful across federation once qualified by the DLA that created them.

The conventional choice is a random UUID generated when the element is created. Two facts make that unsuitable here.

First, random identifiers would have to be stored rather than recomputed. PatLang can produce them (`random_bytes(n)` draws from the system's random source; the project README's "No random source yet" predates it), but an identifier drawn at random during live processing cannot be drawn again on replay, so every event would have to carry every identifier it created and every reference would depend on carried values.

Second, and more fundamentally, the DLA's models are projections rebuilt by replay (ADR-004). If identifiers were random, replaying the log would mint new identifiers for every element, and every reference between elements would break unless the identifiers were stored in the events. Storing them works, but then the identifier is a value chosen outside the log's order and must be trusted rather than recomputed; two services racing to create elements could collide; and a replay on another machine depends on carrying those values exactly. Deterministic replay is a requirement in its own right: replaying the same log must produce the same models, the same decisions and the same identifiers on every machine (conventions, section 2.1).

The DLA already has a source of unique, ordered, durable numbers: the sequencer assigns each event a gap-free sequence number (ADR-005).

## Problem

How are model elements and events identified, given that replay must be deterministic?

## Options considered

**Option A: random UUIDs from an external generator.** A helper process or operating-system call provides UUIDs, which are stored in creating events. This is the industry default, needs no coordination, and identifiers can be minted before an event is sequenced.

**Option B: content-hash identifiers.** An element's identifier is the SHA-256 of its normalised content. This is deterministic, de-duplicates identical content automatically, and works across DLAs without coordination.

**Option C: sequence-derived identifiers.** An element's identifier is `<dla-id>/<kind>/<seq10>`, where `seq10` is the ten-digit zero-padded sequence number of the event that created it. Events use the same form with kind `event`. Content hashes are kept as a separate field for de-duplication.

## Decision

The DLA adopts **option C** (conventions, section 2.1; [Ontology chapter 1, section 1.3](../04-ontology/01-foundations.md)).

- Element identifiers are `<dla-id>/<kind>/<seq>`, with `<seq>` the creating event's sequence number zero-padded to ten digits: `dla.pat-01/claim/0000001834`. Event identifiers are `dla.pat-01/event/0000001834`.
- The self element is always `<dla-id>/dla/0000000001`, created by `EventLogInitialised`.
- Proposals allocate no element identifier; the acceptance event's sequence number becomes the element's identifier, and its provenance records the proposal event.
- Content hashes (lower-case hex SHA-256 of a per-kind normalised form) are a separate field. A content-hash match produces a proposal to relate or merge; it never replaces an identifier and never causes an automatic merge.
- Federated elements keep their original identifier as `origin_id` and receive a local identifier when recorded.

The construction, in PatLang:

```patlang
make a function called pad10 takes n returns s
  let s = to_s(n)
  while str_len(s) < 10 do
    let s = "0" + s
  end
  return s
end

make a function called element_id takes dla, kind, seq returns id
  return dla + "/" + kind + "/" + pad10(seq)
end

print(element_id("dla.pat-01", "claim", 1834))
print(element_id("dla.pat-01", "dla", 1))
print(element_id("dla.pat-01", "claim", 1834) == element_id("dla.pat-01", "claim", 1834))
```

Output, from `v2_interp.exe`:

```
dla.pat-01/claim/0000001834
dla.pat-01/dla/0000000001
true
```

## Consequences

**Positive.** Replay reproduces every identifier without storing it, so references recompute exactly and two machines replaying the same log agree on every identifier. Every identifier is a pointer into the log: `claim/0000001834` tells a reviewer to look at event 1834 for its origin. Uniqueness within a DLA follows from the sequencer's gap-free numbering; global uniqueness follows from the DLA identifier prefix. No random source is needed.

**Storage.** Identifiers are short, readable strings. Ten digits allow ten billion events per DLA, far beyond a multi-year single-owner life.

**Events.** An element's identifier is not known until its creating event is sequenced. A service that needs to refer to an element it is about to create (a Claim and its first Evidence in one step) must either wait for the acceptance event or refer to the proposal by its event identifier and let the owning service resolve it. This shapes the proposal flow in [ADD chapter 6](../02-architecture/06-event-architecture.md).

**Trust and federation.** Identifiers are local; cross-DLA identity uses `origin_id` and content hashes. A peer cannot choose identifiers in another DLA's namespace, which removes a class of spoofing.

**Privacy.** Identifiers encode creation order and kind, which leaks a little information (roughly when an element was created relative to others) to anyone who sees them. Identifiers shared in federation are therefore treated as `internal`-class data unless disclosure allows.

**Reasoning.** Rule stores use identifiers as atoms; determinism means a rebuilt store is identical to the live one.

**Implementation effort.** Small. The main discipline is never minting identifiers anywhere except from a sequence number.

**Negative.** Identifiers depend on log order, so a log cannot be re-sequenced (for example, merging two DLAs' logs) without renumbering, which ADR-016 avoids by keeping one log per DLA.

**Neutral.** Identifiers carry no meaning beyond origin and kind. They are not content hashes, so two content-equal Claims have different identifiers, and de-duplication relies on content hashes and `same_as`, not on identity. Human-readable names, titles and labels live in element fields and can change freely without affecting references.

## Rejected alternatives

**Option A** was rejected because stored random identifiers make replay depend on carried values rather than recomputation, undermining the determinism the log exists to provide.

**Option B** was rejected as the identifier scheme because attribution requires distinct elements for identical content: the same proposition asserted by five claimants must be five Claims with five identities ([Ontology chapter 3, section 3.2.4](../04-ontology/03-epistemic-elements.md)). Content also changes under revision, while identity must not. Content hashes are kept for what they are good at: de-duplication proposals and federation alignment.

## Compliance

1. **Format check.** Every element and event identifier matches `^<dla-id>/<kind>/[0-9]{10}$` and its numeric part equals the creating event's `seq`.
2. **Replay identity.** After a full replay, the set of identifiers is identical to the live set.
3. **No minted identifiers.** Grep for identifier construction outside the sequencer and owning services' acceptance code; any other construction fails review.
4. **No automatic merges.** A test records two Claims with equal content hashes from different claimants and confirms both persist, linked by a `same_as` proposal.

## Related

- **Principles:** AP9, AP6.
- **Requirements areas:** EVT, FED, AUD.
- **ADRs:** ADR-004, ADR-005, ADR-011 (randomness for secrets only), ADR-018 (determinism), ADR-002.
- **Anti-patterns:** ANTI-08 unattributed knowledge.

## Notes since acceptance

*2026-12-08.* PatLang's README now documents `random_bytes(n)`. The Context's remark that the README predates it no longer applies. The decision is unaffected: identifiers stay deterministic so that replay reproduces them.
