# ADR-022: Crypto-shredding by cut-over, with opportunistic re-encryption

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-08 |
| Deciders | DLA architecture group |

## Context

Erasure of a person's data is done by rewriting the closed log segments that hold it (ADD chapter 11, section 11.4.4):

- payload fields are replaced with erasure markers;
- the hash chain is repaired, as recorded by `ErasureCompleted`;
- snapshots are regenerated.

It works. But every erasure rewrites history, every rewrite needs a chain repair that auditors must accept, and backups need the erasure register to re-apply erasures on restore.

Crypto-shredding avoids most of this. Each person's personal payload fields are sealed under a key belonging to that person, and erasure destroys the key. The ciphertext stays in the log, the chain is untouched, and backups are covered because a backup of ciphertext without the key holds nothing recoverable.

PatLang has the primitives, ChaCha20-Poly1305, HKDF and X25519, but only inside its `tls` package. They are being moved into a package of their own (Volume 6, GAP-08). DLA-PRV-018 permits the move to crypto-shredding only by an ADR that settles the transition for existing events. That is open question OQ-12 (ADD chapter 14). This record settles it now, so the work can start as soon as the package is published.

The reference DLA holds about 1.5 million events a year (ADD chapter 4, section 4.3). Most carry no personal payload, but learner-model, conversation and participation events do.

## Problem

When crypto-shredding becomes available, what happens to the personal data already in the log, and how do the two erasure mechanisms coexist?

## Options considered

**Option A: Re-encrypt the whole log at cut-over.** Rewrite every segment once, sealing all existing personal fields under per-person keys, then use crypto-shredding only. There is then one mechanism afterwards. But it is one very large rewrite and chain repair across the entire history, it must be done while the DLA runs or during long downtime, and it gives a single fault the chance to damage the whole log.

**Option B: Cut-over by sequence number only.** Events sequenced from a recorded cut-over onwards seal personal fields. Earlier events stay as they are, and erasure of them keeps using segment rewriting. There is no bulk rewrite. But the two mechanisms coexist for as long as the oldest personal data is retained (two years after last reference by default), and old segments keep needing chain repairs.

**Option C: Cut-over by sequence number, with opportunistic re-encryption.** As option B, and whenever an old segment is rewritten anyway, for an erasure or for compaction (ADD chapter 6, section 6.10.2), the rewrite also seals the segment's remaining personal fields under their owners' keys. The chain repair is paid once for both purposes. The plaintext region shrinks as old segments are touched, and disappears by retention expiry at the latest.

**Option D: Separate personal store.** Move personal payloads out of the log into a deletable store referenced by identifier. This is erasure without cryptography. But it breaks the log's role as the complete system of record, makes replay depend on a second store, and is a larger architectural change than the problem calls for.

## Decision

The DLA adopts **option C** (ADD chapter 11, section 11.4.4; Volume 6, GAP-08; DLA-PRV-009, DLA-PRV-018).

- **Cut-over.** When the package is published and adopted, the cut-over is recorded as a policy parameter Claim (`erasure-mechanism@2`, naming the cut-over sequence number), proposed by the policy-service and recorded by the model-service (`ClaimRecorded`), as every policy parameter is (ADD chapter 5). Every event sequenced after it seals its personal payload fields. Non-personal fields, the envelope and `subjects` stay in clear so that routing, authorisation and erasure can find events without keys.
- **Sealing.** Each data subject has a 256-bit data key drawn with `random_bytes(32)` when their first personal field is sealed. Keys are held in a key store outside the log (GAP-07), keyed by person identifier, and backed up separately. A sealed field is `{"sealed": {"key": "<key id>", "nonce": "<96-bit, from random_bytes>", "ct": "<base64>"}}`, with ChaCha20-Poly1305 and the event's canonical envelope without its payload as associated data. The hash chain covers the ciphertext.
- **Erasure after cut-over.** Destroy the person's key in the key store and in its backups, as tracked by the erasure register. Then purge projections and snapshots as now, and record `ErasureCompleted` with `mechanism: key-destroyed` and no chain repair.
- **Erasure before cut-over.** Segment rewrite as now. While rewriting, seal every other person's personal fields in that segment under their keys (opportunistic re-encryption), and record it in the same `ErasureCompleted` chain-repair record.
- **Compaction.** When compaction rewrites a pre-cut-over segment, it re-encrypts in the same way.
- **Replay.** A sealed field whose key no longer exists is applied as an erasure marker, so replay after crypto-shredding yields the same projections as replay after rewriting.

## Consequences

**Positive.** No bulk rewrite. Erasure of anyone whose data is all after the cut-over becomes instant and needs no chain repair. Backups taken after the cut-over hold nothing recoverable about an erased person once the key is gone. The plaintext region shrinks with each rewrite that was going to happen anyway.

**Privacy.** Personal data in the log is unreadable without the key store, so a copied log or segment backup alone discloses no personal payloads. The key store becomes the most sensitive asset after the signing keys, and is protected and backed up as they are (Volume 7, chapter 2, section 2.2.3).

**Events.** `ErasureCompleted` gains `mechanism` (`segment-rewrite` | `key-destroyed`). Payload schemas allow a `Sealed` object in place of any field classed personal (Volume 5, chapter 2, section 2.15). The cut-over is a policy parameter Claim.

**Performance.** Sealing a field costs one ChaCha20-Poly1305 operation, which is small beside canonical serialisation and hashing. This must be benchmarked at four sizes on the interpreter and the compiled build before adoption (ADD chapter 4, section 4.3).

**Implementation effort.** Moderate:
- the key store and its backup and erasure handling;
- sealing in the producers' envelope library;
- opening in apply functions, with the erased-marker rule;
- the opportunistic re-encryption in the rewrite path;
- tests reproducing replay equality between the two mechanisms.

**Negative.** Two erasure mechanisms coexist until the last pre-cut-over personal data expires, so both must be tested and maintained. Losing the key store loses every person's sealed data, which makes its backup as critical as the log's.

**Neutral.** Erasure of pre-cut-over data is unchanged. The audit trail of erasures stays complete. Nothing is done until the package is published.

## Rejected alternatives

**Option A** was rejected because it concentrates risk in one rewrite of the entire history for little benefit over option C, whose rewrites happen anyway. It would be reconsidered if a regulator or the owner required all historic personal data to be sealed by a date.

**Option B** was rejected because it leaves old segments in plaintext for their whole retention period, when the rewrites that erasure and compaction perform anyway could seal them at no extra chain-repair cost.

**Option D** was rejected because it splits the system of record and makes replay depend on a second, mutable store (ADR-004).

## Compliance

1. **Cut-over recorded.** The log contains exactly one policy parameter Claim `erasure-mechanism@2`, and every event sequenced after its cut-over has no personal field in clear.
2. **Replay equality.** For a fixture with one person erased by key destruction and another by segment rewrite, replay yields projections identical to those of a fixture in which both were removed by rewriting.
3. **Opportunistic sealing.** After an erasure rewrite of a pre-cut-over segment, no personal field of any other person in that segment is in clear.
4. **No key in the log.** A scan of the log, snapshots and backups finds no data-key bytes.

## Related

- **Principles:** AP9 (local-first and auditable), AP7 (privacy-preserving).
- **Requirements areas:** PRV (DLA-PRV-009, DLA-PRV-018), EVT.
- **ADRs:** ADR-004 (event-sourced log), ADR-011 (PatLang), ADR-020 (synced commits apply to the key store).
- **Anti-patterns:** —.

## Notes since acceptance

*2026-12-08, later.* PatLang published the package as `aead` 0.1.0 (PatLang#291; Volume 6, GAP-08, closed). It holds ChaCha20-Poly1305 and AES-128-GCM: `chacha20_poly1305_seal(key, nonce, aad, plaintext)` and `chacha20_poly1305_open`, which returns `false` for a wrong tag. HKDF stayed in the `tls` package and X25519 is in `curve25519`. Sealing as decided needs only the AEAD, so the decision is unaffected.

The Performance consequence above was wrong. The benchmark it asked for, at four field sizes on both builds (Volume 6, GAP-27), measured 9 to 47 ms to seal a field of 64 to 512 bytes compiled, and about the same to open it: 40 to 80 times SHA-256 of the same bytes. Sealing at the producers is still acceptable. Opening on replay is not negligible: two weeks of events at reference scale, each with one 150-byte field, would take about 16 minutes to open per service that reads them, against DLA-PER-005's 30. The cut-over is therefore recorded only after replay with the deployment's measured share of personal events meets DLA-PER-005 and DLA-PER-006 (DLA-PRV-018). Sealing one object per subject per event instead of per field would save about 5 ms per extra field; it would change the `Sealed` format and is recorded in GAP-27 as an option, not adopted.
