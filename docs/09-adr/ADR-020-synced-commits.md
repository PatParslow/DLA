# ADR-020: Commits are synced to stable storage before acknowledgement

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-08 |
| Deciders | DLA architecture group |

## Context

The event log is the DLA's system of record (ADR-004), and the single sequencer acknowledges a producer's outbox message only after it has committed the corresponding record (ADR-005; ADD chapter 6, section 6.4). An acknowledgement is a promise: the producer moves on, and the event's subscribers will act on it. ADD chapter 4, section 4.2.7 sets the measure "zero lost accepted events" for a service crash and for a host losing power.

Until now PatLang could not meet the second half of that measure. `append_file` and `write_file` hand data to the operating system, which writes it back to the disk later. A process crash loses nothing the system has taken, but a power cut can lose the last few seconds of writes. The register recorded this as GAP-25, and the requirements accepted it as a stated limitation, with an uninterruptible power supply as the mitigation.

PatLang now provides `file_sync(path)`. It asks the operating system to put a file's contents, or a directory's entries, on the disk, and returns whether it did. It maps to `FlushFileBuffers` on Windows and `fsync` on Linux, and returns `false` for a path that does not exist. Under the WebAssembly host with `--real-files` it syncs files but returns `false` for directories, and in a browser it returns `false` (`docs/spec/values-and-memory.md`, section 1.13; Volume 6, chapter 1, section 1.7).

Measured on the reference workstation's SSD, a sync costs about 1.1 ms, linearly across 250 to 2,000 appends. Syncing once per 100 records adds 5 to 10% to the cost of the writes alone (Volume 6, chapter 9, GAP-25). On the interpreted sequencer, whose cost is about 16 ms per event, the difference made by three syncs per commit was smaller than the variation between runs (Volume 6, chapter 3, section 3.9).

A concrete case: in SCN-01, Ama's tutorial turn is committed as a run of proposals and state changes in quick succession. If the host lost power after the sequencer had acknowledged the turn's `ClaimProposed` records but before the operating system wrote them back, the perception-gateway would consider them published, the model-service might have read them from its inbox, and the log would not contain them. The restart check would find a consistent but shorter log, and nothing would say that anything was missing.

## Problem

When must the sequencer, and every other writer that guards an effect, put its writes on stable storage, and what happens when it cannot?

## Options considered

**Option A: Rely on the operating system's write-back.** Keep the current writes and the stated limitation. This costs nothing at run time. But it leaves the availability measure unmet for power loss, and the loss is silent, because what is lost is a consistent suffix of the log.

**Option B: Sync every record individually.** Each record is synced before the next is processed, and every acknowledgement follows its own sync. This is the simplest to reason about. Its cost is three syncs per event, about 3.3 ms, which matters for bulk ingestion and for replay-driven re-emission, and more so in a compiled build, where the rest of the work per event is cheaper.

**Option C: Sync once per commit batch, before any acknowledgement in it.** The sequencer already groups commits (up to 100 events or 20 ms, ADD chapter 6, section 6.4.1). Within a batch, it appends the records, then syncs the segment, the segment directory when a new segment was opened, `head` and the producer-key index, and only then acknowledges the batch's outbox messages. A refused sync halts the event-service with an alert. Producers, snapshot writers and backup writers follow the same rule for the files that guard their own effects.

## Decision

The DLA adopts **option C** (ADD chapter 6, section 6.4, steps 5 and 6; ADD chapter 4, section 4.2.7; Volume 6, chapter 3, section 3.5; DLA-DEP-018).

- **Sequencer.** For each commit batch: append the records; `file_sync` the segment; `file_sync` the segment directory if the batch opened a new segment; write and `file_sync` `head` and the producer-key index; then acknowledge the outbox messages. Nothing is fanned out or acknowledged before every sync in the batch has returned `true`.
- **A refused sync is fatal.** If `file_sync` returns `false`, the event-service halts with an alert naming the file and acknowledges nothing. A refused sync means the storage cannot be trusted, which is a condition for an operator, not a case for the program to handle. In the PatLang implementation the check is a contract (`ensure`), whose failure halts the program, as GAP-21 describes.
- **Other writers.** Producers sync their counter files and effect journals before publishing the event or performing the effect they guard (DLA-EVT-008; Volume 5, EVT-ENV-16, EVT-SUB-17). Snapshot and backup writers sync each file and then its directory before recording the snapshot or backup as complete.
- **Recovery is kept.** The restart procedure still truncates a torn trailing record and completes a whole record beyond `head`, because storage that does not honour a sync would otherwise go unnoticed.
- **Supported targets.** The event-service runs only as a native Windows or Linux build. A WebAssembly host cannot sync directories, so it is not a supported target for the event-service.

## Consequences

**Positive.** The availability measure of ADD chapter 4, section 4.2.7 is met for power loss as well as for crashes. The power-loss limitation and its mitigation through an uninterruptible power supply are withdrawn from the deployment documentation. An acknowledgement now means the event is on the disk.

**Events.** No schema changes. The order of writes in the sequencer is unchanged; the syncs are inserted between them.

**Performance.** About 1.1 ms per sync on the reference SSD. Under load, a batch shares one set of syncs, so the cost per event falls as the batch grows. A batch of one event, the case under light load, costs about 3.3 ms, when latency matters least. On slower storage, such as a network share or a spinning disk, a sync can take tens of milliseconds. The benchmark discipline of ADD chapter 4, section 4.3 must then be repeated on that storage before it is used.

**Implementation effort.** Small: a helper that syncs and halts on refusal, called at the points listed above, and a fault-injection hook in the storage layer so the refusal path can be tested.

**Negative.** Each commit is slower, and a storage fault now stops the DLA instead of degrading silently. That is the intended behaviour, but it makes storage health an availability concern that operators must watch.

**Neutral.** The decision does not change what is written or in what order, the hash chain, or replay. It does not make storage hardware reliable: a disk that acknowledges a sync it has not performed defeats any software discipline, which is why the restart check remains.

## Rejected alternatives

**Option A** was rejected because it fails the availability measure for power loss and loses data silently. It would be reconsidered only for a throwaway test instance.

**Option B** was rejected because it pays for three syncs on every event even when the sequencer is draining a backlog, where batching gives the same guarantee for each acknowledged message at a fraction of the cost. It would be reconsidered if batching were found to delay acknowledgements beyond the responsiveness budget of ADD chapter 4, section 4.2.5 (under 50 ms at the 95th percentile for sequencing and fan-out), which a 20 ms batch window does not.

## Compliance

1. **Sync before acknowledgement.** Code review and a trace test confirm that, in every commit path, the `queue_ack` for a message follows a successful `file_sync` of the segment, `head` and the producer-key index for its record.
2. **Refusal halts.** A fault-injection test makes `file_sync` return `false` for the current segment, publishes a proposal, and confirms that the event-service halts with an alert and the message stays unacknowledged (DLA-DEP-018).
3. **New segments.** A test that commits across a segment boundary confirms that the directory is synced when the new segment is opened.
4. **Producers and snapshots.** Code review confirms the same pattern for counter files, effect journals, snapshots and backups.
5. **Benchmarked.** The sequencer benchmark is run with syncs at four doubling sizes on each storage class a deployment uses, and the per-event cost is recorded against ADD chapter 6, section 6.4.1.

## Related

- **Principles:** AP6 (event-driven cognition), AP9 (local-first and auditable), AP10 (continuous operation).
- **Requirements areas:** EVT (DLA-EVT-007, DLA-EVT-008), DEP (DLA-DEP-018).
- **ADRs:** ADR-004 (event-sourced log), ADR-005 (single sequencer), ADR-011 (PatLang).
