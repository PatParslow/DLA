# Chapter 2: The Service Skeleton and Lifecycle

Every DLA service except the event-service has the same shape: it reads configuration, claims a signals port and announces itself, rebuilds its projections from a snapshot and the log, switches to live mode, and then loops, taking committed events from its inbox, applying them, reacting to some of them by publishing to its outbox, and answering `status` and `quit` between events. This chapter gives that shape as PatLang code, explains each part against the ADD (chapter 6, sections 6.5 and 6.8) and Volume 5 (chapter 8 and chapter 9, section 9.1), and runs a cut-down model-service through a restart after a crash, with a simulated inbox and a stand-in for the event-service.

The code is the P0 deliverable "service skeleton: signals lifecycle (claim, announce, status, quit), outbox/inbox loop, replay and live modes, effect journal" of ADD chapter 13, section 13.2, reduced to what fits in a chapter. The reductions are named where they occur.

## 2.1 The parts of a service

A service is one PatLang program, compiled with `v2.exe` to its own executable (ADD chapter 12, section 12.1). Its state falls into five parts, and the skeleton keeps them apart because each has different durability and different rules.

| Part | Where it lives | Durable? | Rebuilt how |
|---|---|---|---|
| Configuration | `config/instance.json`, policy files | yes, outside the log | read at start |
| Projections | memory: objects, vecs, named rule stores | no | snapshot plus replay from the log |
| Watermark | memory, written into every snapshot | through the log | the highest sequence number applied |
| Producer counter | `data/journals/<service>/counter` | yes, written before use | read at start |
| Effect journal | `data/journals/<service>/journal` | yes, appended before and after each effect | read at start |

The projections are the service's model state, the thing the ADD calls "the knowledge model" or "the trust model". They are the only part whose content is about the world, and the only part that need never be written to disk, because the log is the system of record (ADR-004). The other durable parts exist to make the service's *actions* safe to repeat: the counter gives every published event a key that is never reused (Volume 5, EVT-ENV-16), and the journal lets a restarted service tell which of its effects already happened (Volume 5, EVT-SUB-16 and EVT-SUB-17).

### 2.1.1 Configuration

Configuration is read once, at start, from files the deployment owns: the service name and instance identifier (`model-service`, `ms-1`), the DLA identifier (`dla.pat-01`), the data directory, polling intervals and, for the model broker, model routing. It is not taken from the log and it is not a projection, because it describes how this process runs, not what the DLA knows. Anything that affects *decisions* (trust asymmetry, decay factors, thresholds, prompt contracts) is not configuration: it is policy, recorded as Claims and read from the policy projection at the sequence number of each event (chapter 4, section 4.5.1; ADD chapter 5, section 5.3.3), so that a replay applies the parameters that were in force when each event was first processed.

In the skeleton, `svc_config` builds a `Service` object from four values; a production service reads them from `instance.json` with the JSON parser of chapter 3.

### 2.1.2 Why a class and not top-level variables

A top-level `let` in PatLang belongs to the program's synthesised main function, and functions declared elsewhere cannot see it (PatLang `CLAUDE.md`, section 4.6). Service state that many functions read and change is therefore held in one object of class `Service`, passed to every function. The signal handlers are written at top level and can see the top-level `svc` binding, which is how the `status` handler reads the service's state.

## 2.2 The lifecycle

The lifecycle follows ADD chapter 12, section 12.4 and Volume 5, SVC-ALL-07.

1. **Start.** Read configuration. Load the effect journal and the producer counter.
2. **Claim and announce.** `signal_claim(0)` takes a free loopback port and writes the run's token; `signal_allow(["status", "quit"])` names the signals a peer may send; `signal_announce(name, port, actions)` writes the task-registry beacon so the supervisor and the audit-service can find the service, and the service re-announces every few seconds while it runs (the self-model project found that a component announced once dropped out of a live dashboard's list after about fifteen seconds, `F:\self-model\lib\component_base.patlang`). A service may also register its name with the port marshal. If `signal_claim` on a fixed port gives -1, another instance holds it, and the new process exits rather than becoming a second consumer of the same inbox (Volume 5, EVT-SUB-02).
3. **Rebuild.** Mode `replaying`. Load the newest snapshot of this service's projections and set the watermark to its sequence number; read the log from the watermark onwards (through the event-service's `read_range` query, Volume 5, EVT-SUB-20) and apply each event the service subscribes to, in replay mode.
4. **Live.** Mode `live`. Publish `ServiceStarted`. Loop: take the next inbox message; apply it if it is above the watermark; react to it if it calls for a reaction and the reaction has not already happened; acknowledge it; poll signals.
5. **Stop.** On `quit`, finish the current event (never stop half way through applying one), publish `ServiceStopped`, release the port, exit. On a poison event, halt as Volume 5, EVT-SUB-18 prescribes: stop applying, do not acknowledge, report mode `halted` and the failing sequence number, keep answering status and read-only queries.

The supervisor does not consider a service started until its status says `live` (ADD chapter 12, section 12.4), which guarantees, for example, that the interaction-service never shows a learner a half-rebuilt learner model.

## 2.3 Replay mode and live mode

The ADD's rule is short: in replay mode a service updates its projections and does nothing else (chapter 6, section 6.5.3). The skeleton enforces it structurally by splitting the handling of an event into two functions.

- **`apply_event(svc, ev)`** changes projections only. It is deterministic, total and free of side effects; it runs in both modes; and it is the only function that changes projections. Applying the same events in either mode gives the same projections (Volume 5, EVT-SUB-21).
- **`react(svc, ev)`** decides what the service does about an event: accept a proposal by building a state-change envelope, reject it with `ProposalRejected`, request a model call, deliver a message. It runs only in live mode, and it does not change projections. The service learns the consequences of its own reactions the same way every other service does, when its own state-change event comes back through its inbox and `apply_event` applies it. This is what Volume 5 means by "services apply their own events from their inbox": the projection is always a function of the log, never of what the service intended.

The split removes a class of replay bug at the root. A projection change made inside a reaction would happen in live mode and not in replay, so a rebuilt projection would differ from the live one (R11, replay divergence). With the split, a reviewer reading `react` can see at a glance that it publishes and returns, and a reviewer reading `apply_event` can see that it touches nothing outside the projections.

A reaction is a decision taken *now*, in live mode, from the projection as it stands. It is not re-taken in replay: replay applies the decision event the reaction produced. That is why a decision that consulted another service's projection records what it read and at which sequence number (`provenance.reads`, Volume 5, chapter 1, section 1.12.3): replay must not ask again.

## 2.4 Publishing: producer keys and the effect journal

### 2.4.1 The producer counter

A producer event key has the form `<service>/<instance>.<epoch>/<counter12>` (Volume 5, section 1.6). The counter must never be reused within an epoch, so `svc_next_key` writes the next value to disk *before* returning the current one. If the service crashes after writing the counter and before publishing, a value is skipped, which is harmless; reusing a value would make the sequencer treat a new event as a redelivery and drop it silently, which is not. If the counter file is lost or restored from an old backup, the service starts a new epoch (`e2`), and the keys of the two epochs can never collide.

### 2.4.2 The reaction journal

A crash can fall between any two steps of a reaction. The two dangerous places are after the outbox message has been published but before the service has recorded that fact, and after the decision has been made but before it has been published. On restart, the inbox message that caused the reaction is still pending (it is acknowledged last), so the service will meet the same event again. It must then neither react twice nor fail to react.

The skeleton treats publishing a reaction as an external effect and applies the effect-journal protocol of Volume 5, EVT-SUB-16 and EVT-SUB-17 to it. The journal key is the causing event's identifier with an effect index, `dla.pat-01/event/0000000005#0`. Before publishing, the service writes the complete outbox message (canonical JSON, producer key included) to the journal with state `intended`; after publishing, it writes `published`. On meeting the event again:

- journal says `published`: nothing to do;
- journal says `intended`: publish the *journalled bytes* again. If the earlier publication reached the outbox, the sequencer sees the same producer event key and treats the copy as a redelivery (Volume 5, EVT-ENV-17); if it did not, this is the first publication. Either way exactly one event is committed;
- no journal entry, but the projection shows the proposal already decided: nothing to do. This guard covers an inbox redelivery of an old event whose journal entry has since been pruned (journals are pruned once the recording event is older than the newest snapshot, EVT-SUB-17);
- otherwise: decide now, journal, publish.

The `decided` facts come from `apply_event`, which records the `proposal` field of every `ClaimRecorded` and `ProposalRejected` it applies. They are part of the projection, so they survive in snapshots and are rebuilt by replay. The journal covers the short window between publishing a decision and seeing it come back committed; the projection covers everything after.

The same journal serves effects that leave the DLA: a message delivered to a learner by the interaction-service, a call to Ollama by the model broker, a federation message. For those, the "publish again" branch is replaced by the effect's own idempotency mechanism where one exists, or by recording the possible duplicate (EVT-SUB-16). Chapter 8, section 8.5 shows the broker's case, where the journal holds the raw model output so that a restarted broker never calls the model twice for one request.

### 2.4.3 Acknowledgement and the watermark

An inbox message is acknowledged only after its application and any journal entries it implies are durable (Volume 5, EVT-SUB-09). The watermark (`svc.applied`) is the highest sequence number applied; an event at or below it is not applied again. In the skeleton the watermark is kept in memory and written into every snapshot. That satisfies EVT-SUB-08's requirement that it be durable "atomically with the projection change", because the projection itself is durable only through the snapshot and the log: after a crash both are rebuilt together, by loading the snapshot (projection and watermark as of its sequence number) and replaying. A service that kept a projection on disk outside the snapshot mechanism would have to write its watermark in the same atomic step; no DLA service does.

## 2.5 The skeleton

The listing below is the complete skeleton library, `svc.patlang`. It includes the canonical JSON module `cj.patlang` of chapter 3 (section 3.3), the signals package and the queue library. Its domain logic is a cut-down model-service that accepts or rejects `ClaimProposed` and projects `ClaimRecorded` into the `claims` rule store; a real model-service has validation steps 1 to 6 of ADD chapter 6, section 6.7.1, confidence computation and many more event types, all of which slot into `apply_event` and `react` without changing anything else.

```patlang
# svc.patlang: the DLA service skeleton, shown with a cut-down model-service.
include "D:/PatLang/packages/signals/signals.patlang"
include "D:/PatLang/self_hosting/lib/queue.patlang"
include "cj.patlang"

class Service {
  field name = ""
  field instance = ""
  field epoch = 1
  field dla = ""
  field dir = ""
  field mode = "starting"
  field applied = 0
  field current = ""
  field store = 0
  field journal = 0
  field stop = false
  field published = 0
  field republished = 0
  field skipped = 0
  field poll_ms = 20
}

# ---- configuration ----
make a function called svc_config takes name, instance, dla, dir returns svc
  let svc = new("Service")
  svc.name = name
  svc.instance = instance
  svc.dla = dla
  svc.dir = dir
  svc.store = logic_store_named("claims")
  svc.journal = logic_store_named("journal")
  return svc
end

make a function called svc_inbox takes svc returns t
  return "dla." + svc.name + ".inbox"
end

make a function called svc_outbox takes svc returns t
  return "dla." + svc.name + ".outbox"
end

make a function called pad takes n, width returns s
  let s = "" + n
  while str_len(s) < width do
    let s = "0" + s
  end
  return s
end

# ---- producer event keys (EVT-ENV-16: persist the next value first) ----
make a function called svc_next_key takes svc returns key
  let path = svc.dir + "/counter"
  let n = 1
  if file_exists(path) then
    let n = to_num(read_file(path))
  end
  write_file(path, "" + (n + 1))
  return svc.name + "/" + svc.instance + ".e" + svc.epoch + "/" + pad(n, 12)
end

# ---- the effect journal: one line per step, key TAB status TAB data ----
make a function called split_tabs takes line returns parts
  let b = bytes_from_str(line)
  let parts = []
  let start = 0
  let i = 0
  while i < bytes_len(b) do
    if bytes_get(b, i) == 9 then
      let parts = list_push(parts, bytes_to_str(bytes_slice(b, start, i - start)))
      let start = i + 1
    end
    let i = i + 1
  end
  return list_push(parts, bytes_to_str(bytes_slice(b, start, bytes_len(b) - start)))
end

make a function called journal_load takes svc returns n
  let path = svc.dir + "/journal"
  if not file_exists(path) then
    return 0
  end
  let lines = split_lines(read_file(path))
  let i = 0
  while i < list_len(lines) do
    let parts = split_tabs(lines[i])
    if list_len(parts) == 3 then
      journal_fact(svc, parts[0], parts[1], parts[2])
    end
    let i = i + 1
  end
  return list_len(lines)
end

make a function called journal_fact takes svc, key, status, data returns done
  let old = solve_in(svc.journal, "j", [key, logic_var("S"), logic_var("D")])
  let i = 0
  while i < list_len(old) do
    fact_remove_in(svc.journal, "j", old[i])
    let i = i + 1
  end
  rule_add_to(svc.journal, "j", [key, status, data], [])
  return true
end

make a function called journal_put takes svc, key, status, data returns done
  append_file(svc.dir + "/journal", key + chr(9) + status + chr(9) + data + chr(10))
  return journal_fact(svc, key, status, data)
end

make a function called journal_get takes svc, key returns entry
  let found = solve_up_to_in(svc.journal, "j", [key, logic_var("S"), logic_var("D")], 1)
  if list_len(found) == 0 then
    return []
  end
  return [found[0][1], found[0][2]]
end

# ---- envelopes ----
make a function called str_of takes v returns s
  if v[0] == "str" then
    return v[1]
  end
  return ""
end

make a function called envelope takes svc, type_name, category, causation, payload, subjects returns env
  return ["obj", [
    ["actor", cj_s(svc.dla + "/dla/0000000001")],
    ["category", cj_s(category)],
    ["causation_id", cj_s(causation)],
    ["disclosure", cj_s("personal")],
    ["occurred_at", cj_n(1794049300000)],
    ["payload", payload],
    ["producer", ["obj", [["instance", cj_s(svc.instance)], ["service", cj_s(svc.name)]]]],
    ["provenance", ["obj", [["origin", cj_s("proposed")]]]],
    ["subjects", ["arr", subjects]],
    ["type", cj_s(type_name)],
    ["type_version", cj_s("1.0")]]]
end

# ---- apply functions: projection only, deterministic, total ----
make a function called apply_event takes svc, ev returns done
  let t = str_of(cj_get(ev, "type"))
  let seq = cj_get(ev, "seq")[1]
  if t == "ClaimRecorded" then
    let p = cj_get(ev, "payload")
    let id = svc.dla + "/claim/" + pad(seq, 10)
    rule_add_to(svc.store, "claim", [id, str_of(cj_get(p, "text")), str_of(cj_get(p, "claimant"))], [])
  end
  if (t == "ClaimRecorded") or (t == "ProposalRejected") then
    rule_add_to(svc.store, "decided", [str_of(cj_get(cj_get(ev, "payload"), "proposal"))], [])
  end
  return true
end

# ---- reactions: live mode only; give an outbox envelope or [] ----
make a function called react takes svc, ev returns env
  let t = str_of(cj_get(ev, "type"))
  if t != "ClaimProposed" then
    return []
  end
  let p = cj_get(ev, "payload")
  let text = str_of(cj_get(p, "text"))
  let claimant = str_of(cj_get(p, "claimant"))
  let cause = str_of(cj_get(ev, "event_id"))
  if (text == "") or (claimant == "") then
    return envelope(svc, "ProposalRejected", "state", cause, ["obj", [["proposal", cj_s(cause)], ["reason", cj_s("schema: text and claimant are required")]]], [cj_s(cause)])
  end
  return envelope(svc, "ClaimRecorded", "state", cause, ["obj", [["claim", cj_s("@self")], ["claimant", cj_s(claimant)], ["proposal", cj_s(cause)], ["text", cj_s(text)]]], [cj_s("@self"), cj_s(claimant)])
end

# The reaction to one event, at most once in effect: the journal names the
# outbox message before it is published, so a restart republishes the same bytes.
make a function called react_once takes svc, ev returns outcome
  let seq = cj_get(ev, "seq")[1]
  let jkey = str_of(cj_get(ev, "event_id")) + "#0"
  let j = journal_get(svc, jkey)
  if (list_len(j) > 0) and (j[0] == "published") then
    return "already published"
  end
  if (list_len(j) > 0) and (j[0] == "intended") then
    queue_publish(svc_outbox(svc), j[1])
    journal_put(svc, jkey, "published", j[1])
    svc.republished = svc.republished + 1
    return "republished the journalled message"
  end
  let cause = str_of(cj_get(ev, "event_id"))
  if list_len(solve_up_to_in(svc.store, "decided", [cause], 1)) > 0 then
    return "already decided in the log"
  end
  let env = react(svc, ev)
  if list_len(env) == 0 then
    return "no reaction"
  end
  let text = canonical(cj_with(env, "producer_event_key", cj_s(svc_next_key(svc))))
  journal_put(svc, jkey, "intended", text)
  queue_publish(svc_outbox(svc), text)
  journal_put(svc, jkey, "published", text)
  svc.published = svc.published + 1
  return "published " + str_of(cj_get(env, "type"))
end

# One sequenced event, in either mode.
make a function called handle takes svc, ev, live returns outcome
  let seq = cj_get(ev, "seq")[1]
  let note = ""
  if seq > svc.applied then
    apply_event(svc, ev)
    svc.applied = seq
    let note = "applied"
  else
    let note = "already applied"
  end
  if live then
    let note = note + "; " + react_once(svc, ev)
  end
  return note
end

# ---- start: snapshot, then replay from the log, then live ----
make a function called load_snapshot takes svc, path returns seq
  let v = cj_parse(read_file(path))[1]
  let claims = cj_get(v, "claims")[1]
  let i = 0
  while i < list_len(claims) do
    let c = claims[i][1]
    rule_add_to(svc.store, "claim", [c[0][1], c[1][1], c[2][1]], [])
    let i = i + 1
  end
  let decided = cj_get(v, "decided")[1]
  let k = 0
  while k < list_len(decided) do
    rule_add_to(svc.store, "decided", [decided[k][1]], [])
    let k = k + 1
  end
  svc.applied = cj_get(v, "seq")[1]
  return svc.applied
end

make a function called replay takes svc, segment returns n
  svc.mode = "replaying"
  let lines = split_lines(read_file(segment))
  let n = 0
  let i = 0
  while i < list_len(lines) do
    if lines[i] != "" then
      let ev = cj_parse(lines[i])[1]
      if cj_get(ev, "seq")[1] > svc.applied then
        print("  replay seq " + cj_get(ev, "seq")[1] + " " + str_of(cj_get(ev, "type")) + ": " + handle(svc, ev, false))
        let n = n + 1
      end
    end
    let i = i + 1
  end
  return n
end

make a function called status_text takes svc returns s
  return canonical(["obj", [["service", cj_s(svc.name)], ["mode", cj_s(svc.mode)],
    ["watermark", cj_n(svc.applied)], ["instance", cj_s(svc.instance)], ["current_work", cj_s(svc.current)],
    ["inbox_depth", cj_n(list_len(queue_pending(svc_inbox(svc))))],
    ["published", cj_n(svc.published)], ["republished", cj_n(svc.republished)],
    ["skipped", cj_n(svc.skipped)],
    ["claims", cj_n(list_len(solve_in(svc.store, "claim", [logic_var("I"), logic_var("T"), logic_var("C")])))]]])
end

# One pass of the live loop: take the next inbox message, if any.
make a function called live_step takes svc returns worked
  let text = queue_consume(svc_inbox(svc))
  if text == "" then
    return false
  end
  let id = q_first_pending(svc_inbox(svc))
  let parsed = cj_parse(text)
  let ev = parsed[1]
  let seq = cj_get(ev, "seq")[1]
  svc.current = str_of(cj_get(ev, "type")) + " " + seq
  if seq <= svc.applied then
    svc.skipped = svc.skipped + 1
  end
  print("  live   seq " + seq + " " + str_of(cj_get(ev, "type")) + ": " + handle(svc, ev, true))
  queue_ack(svc_inbox(svc), id)
  svc.current = ""
  return true
end
```

### 2.5.1 Notes on the listing

**Inbox message identifiers.** `queue_consume` gives the payload but not the message's identifier, which `queue_ack` needs. `live_step` finds it with the queue library's `q_first_pending`, which reads from the topic's head and so costs the same however long the backlog is. The more obvious `queue_pending(topic)[0]` lists every pending message first; chapter 3, section 3.9 measured that choice making the sequencer quadratic. The interface gap is GAP-12.

**The journal as a rule store.** The journal is appended to a file and mirrored in a small rule store, keyed by its first argument, so that a lookup by idempotency key is constant-time however large the journal has grown (chapter 5, section 5.9 measures first-argument indexing). `journal_fact` removes an entry's older state before adding the new one, so the store holds one state per key.

**Status.** `status_text` gives a canonical JSON object with a subset of the fields SVC-ALL-07 requires (`service`, `instance`, `mode`, `watermark`, `current_work`, `inbox_depth`) and some of the skeleton's own counters. A production service adds `build`, `head_seen`, `outbox_unacknowledged`, `pending`, `errors_recent`, `halted_at` and its service-specific fields (Volume 5, chapter 9). The status text is never published on the fabric (ANTI-12; chapter 7).

**What is left out.** `signal_announce` and periodic re-announcement, `ServiceStarted` and `ServiceStopped`, the poison-event halt, snapshot writing, the `read_range` query (the skeleton reads the segment file directly) and budgeted application of long events are omitted to keep the listing readable. Each is a few lines in the places marked by the lifecycle of section 2.2, and chapter 3 gives the snapshot protocol.

## 2.6 A run: restart after a crash

The demonstration program `svc_demo.patlang` sets up the state a crashed model-service would leave behind, then starts the service on it. A stand-in for the event-service, in the same program, takes messages from the outboxes, drops redeliveries by producer key, assigns the next sequence number, appends to the segment and delivers to the model-service's inbox. The stand-in uses the `vfs` queue driver so that the run is self-contained and repeatable, and it omits the envelope checks and the hash chain, which are the subject of chapter 3; the log records it writes are therefore abbreviated envelopes. An "operator console" thread waits until the service is idle, asks for its status and then tells it to quit.

The state before the run:

- the log holds six events: Ben's proposal (1) and its acceptance (2); an empty proposal from Ama (3) and its rejection (4); a proposal from Ama (5); a proposal from Sam (6);
- a snapshot was taken at sequence 4;
- the previous run had decided to accept proposal 5, written the outbox message to its journal as `intended`, and crashed before recording that it published it;
- the previous run never reacted to proposal 6;
- the inbox still holds 5 and 6 unacknowledged, and an old redelivery of 1 (as can happen when a sequencer restart re-runs fan-out, Volume 5, EVT-SUB-07).

```patlang
include "svc.patlang"

# ---------- the world before this run (a previous run crashed) ----------
make a function called rec takes seq, type_name, category, producer, key, causation, payload returns v
  let pairs = [["event_id", cj_s("dla.pat-01/event/" + pad(seq, 10))], ["seq", cj_n(seq)],
    ["type", cj_s(type_name)], ["category", cj_s(category)],
    ["producer", ["obj", [["instance", cj_s("x-1")], ["service", cj_s(producer)]]]],
    ["producer_event_key", cj_s(key)], ["payload", payload]]
  if causation != "" then
    let pairs = list_push(pairs, ["causation_id", cj_s(causation)])
  end
  return ["obj", pairs]
end

make a function called proposal takes seq, key, text, claimant returns v
  return rec(seq, "ClaimProposed", "proposal", "perception-gateway", key, "", ["obj", [["claimant", cj_s(claimant)], ["text", cj_s(text)]]])
end

make a function called eid takes seq returns s
  return "dla.pat-01/event/" + pad(seq, 10)
end

let dir = "svc-demo"
if file_exists(dir + "/journal") then
  remove_file(dir + "/journal")
end
make_directory(dir)
let ben = "dla.pat-01/person/0000000219"
let ama = "dla.pat-01/person/0000000214"
let sam = "dla.pat-01/person/0000000203"
let r1 = proposal(1, "perception-gateway/pg-1.e1/000000000041", "Assigning one object variable to another copies the object.", ben)
let r2 = rec(2, "ClaimRecorded", "state", "model-service", "model-service/ms-1.e1/000000000001", eid(1), ["obj", [["claim", cj_s("@self")], ["claimant", cj_s(ben)], ["proposal", cj_s(eid(1))], ["text", cj_s("Assigning one object variable to another copies the object.")]]])
let r3 = proposal(3, "perception-gateway/pg-1.e1/000000000042", "", ama)
let r4 = rec(4, "ProposalRejected", "state", "model-service", "model-service/ms-1.e1/000000000002", eid(3), ["obj", [["proposal", cj_s(eid(3))], ["reason", cj_s("schema: text and claimant are required")]]])
let r5 = proposal(5, "perception-gateway/pg-1.e1/000000000043", "Java classes support single inheritance only.", ama)
let r6 = proposal(6, "perception-gateway/pg-1.e1/000000000044", "Spaced practice improves retention compared with massed practice.", sam)
let seg = sb_new()
let all = [r1, r2, r3, r4, r5, r6]
let i = 0
while i < list_len(all) do
  sb_push(seg, canonical(all[i]) + chr(10))
  let i = i + 1
end
write_file(dir + "/segment-0000000001.evl", sb_str(seg))
# a snapshot taken at seq 4
write_file(dir + "/snapshot-4.json", canonical(["obj", [["seq", cj_n(4)],
  ["claims", ["arr", [["arr", [cj_s("dla.pat-01/claim/0000000002"), cj_s("Assigning one object variable to another copies the object."), cj_s(ben)]]]]],
  ["decided", ["arr", [cj_s(eid(1)), cj_s(eid(3))]]]]]))
# the crash: the reaction to seq 5 was journalled but its publication not confirmed
write_file(dir + "/counter", "4")
let svc0 = svc_config("model-service", "ms-1", "dla.pat-01", dir)
let pending5 = canonical(cj_with(envelope(svc0, "ClaimRecorded", "state", eid(5), ["obj", [["claim", cj_s("@self")], ["claimant", cj_s(ama)], ["proposal", cj_s(eid(5))], ["text", cj_s("Java classes support single inheritance only.")]]], [cj_s("@self"), cj_s(ama)]), "producer_event_key", cj_s("model-service/ms-1.e1/000000000003")))
write_file(dir + "/journal", eid(5) + "#0" + chr(9) + "intended" + chr(9) + pending5 + chr(10))
# the inbox still holds what was never acked, plus a stale redelivery of seq 1
queue_use_driver("vfs")
queue_publish("dla.model-service.inbox", canonical(r5))
queue_publish("dla.model-service.inbox", canonical(r6))
queue_publish("dla.model-service.inbox", canonical(r1))

# ---------- a stand-in for the event-service ----------
make a function called stub_sequencer takes dir, head, keys returns new_head
  let got = queue_consume_multi(["dla.model-service.outbox", "dla.perception-gateway.outbox"])
  if got[0] == "" then
    return head
  end
  let topic = got[0]
  let id = q_first_pending(topic)
  let env = cj_parse(got[1])[1]
  let key = str_of(cj_get(env, "producer_event_key"))
  if list_len(solve_up_to_in(keys, "k", [key], 1)) > 0 then
    print("  sequencer: " + key + " already committed, redelivery dropped")
    queue_ack(topic, id)
    return head
  end
  let seq = head + 1
  let ev = cj_with(cj_with(env, "seq", cj_n(seq)), "event_id", cj_s(eid(seq)))
  rule_add_to(keys, "k", [key], [])
  append_file(dir + "/segment-0000000001.evl", canonical(ev) + chr(10))
  queue_publish("dla.model-service.inbox", canonical(ev))
  queue_ack(topic, id)
  print("  sequencer: committed " + str_of(cj_get(ev, "type")) + " as seq " + seq + " (" + key + ")")
  return seq
end

# ---------- this run ----------
let svc = svc_config("model-service", "ms-1", "dla.pat-01", dir)
print("journal lines loaded: " + journal_load(svc))
print("snapshot at seq " + load_snapshot(svc, dir + "/snapshot-4.json"))
print("replayed " + replay(svc, dir + "/segment-0000000001.evl") + " events")

when status do
  signal_reply(status_text(svc))
end
when quit do
  svc.stop = true
  signal_reply("stopping at seq " + svc.applied)
end
let port_id = signal_claim(0)
signal_allow(["status", "quit"])

# an operator's console, here a thread: once the service is idle, ask, then stop it
let console = thread_spawn(|p| do
  while not vfs_exists("idle") do
    sleep_ms(10)
  end
  let a = signal_query(p, "status", "")
  let b = signal_query(p, "quit", "")
  return [a, b]
end, port_id)

svc.mode = "live"
let keys = logic_store_new()
rule_add_to(keys, "k", ["model-service/ms-1.e1/000000000001"], [])
rule_add_to(keys, "k", ["model-service/ms-1.e1/000000000002"], [])
let head = 6
let stage = 0
while not svc.stop do
  if not live_step(svc) then
    let moved = stub_sequencer(dir, head, keys)
    if moved != head then
      let head = moved
    elif stage == 0 then
      # the perception-gateway publishes a new proposal; the sequencer commits it
      queue_publish("dla.perception-gateway.outbox", canonical(cj_without(proposal(0, "perception-gateway/pg-1.e1/000000000045", "Interfaces in Java can declare default methods.", ben), ["seq", "event_id"])))
      let stage = 1
    elif stage == 1 then
      # a crashed producer republishes the same message: same key, same bytes
      queue_publish("dla.perception-gateway.outbox", canonical(cj_without(proposal(0, "perception-gateway/pg-1.e1/000000000045", "Interfaces in Java can declare default methods.", ben), ["seq", "event_id"])))
      let stage = 2
    else
      vfs_write("idle", "yes")
      signal_poll(port_id, svc.poll_ms)
    end
  end
end
signal_release(port_id)
let answers = thread_result(console)
print("status: " + answers[0])
print("quit:   " + answers[1])
print("claims in the projection:")
let cs = solve_in(svc.store, "claim", [logic_var("I"), logic_var("T"), logic_var("C")])
let k = 0
while k < list_len(cs) do
  print("  " + cs[k][0] + "  " + cs[k][1])
  let k = k + 1
end
print("log now holds " + list_len(split_lines(read_file(dir + "/segment-0000000001.evl"))) + " records; next producer counter " + read_file(dir + "/counter"))
```

Output:

```
journal lines loaded: 1
snapshot at seq 4
  replay seq 5 ClaimProposed: applied
  replay seq 6 ClaimProposed: applied
replayed 2 events
  live   seq 5 ClaimProposed: already applied; republished the journalled message
  live   seq 6 ClaimProposed: already applied; published ClaimRecorded
  live   seq 1 ClaimProposed: already applied; already decided in the log
  sequencer: committed ClaimRecorded as seq 7 (model-service/ms-1.e1/000000000003)
  live   seq 7 ClaimRecorded: applied; no reaction
  sequencer: committed ClaimRecorded as seq 8 (model-service/ms-1.e1/000000000004)
  live   seq 8 ClaimRecorded: applied; no reaction
  sequencer: committed ClaimProposed as seq 9 (perception-gateway/pg-1.e1/000000000045)
  live   seq 9 ClaimProposed: applied; published ClaimRecorded
  sequencer: committed ClaimRecorded as seq 10 (model-service/ms-1.e1/000000000005)
  live   seq 10 ClaimRecorded: applied; no reaction
  sequencer: perception-gateway/pg-1.e1/000000000045 already committed, redelivery dropped
status: {"claims":4,"current_work":"","inbox_depth":0,"instance":"ms-1","mode":"live","published":2,"republished":1,"service":"model-service","skipped":3,"watermark":10}
quit:   stopping at seq 10
claims in the projection:
  dla.pat-01/claim/0000000002  Assigning one object variable to another copies the object.
  dla.pat-01/claim/0000000007  Java classes support single inheritance only.
  dla.pat-01/claim/0000000008  Spaced practice improves retention compared with massed practice.
  dla.pat-01/claim/0000000010  Interfaces in Java can declare default methods.
```

(The program's last line, `log now holds 10 records; next producer counter 6`, follows.)

### 2.6.1 Reading the run

**Replay.** The snapshot restores the projection as of sequence 4: one Claim, and two decided proposals. Replay applies 5 and 6. Both are proposals, which change nothing in the model-service's projection, so "applied" here only advances the watermark. No reaction runs in replay, even though neither proposal has yet been decided: deciding is a live act.

**Event 5: the journalled reaction.** In live mode the inbox delivers 5 again. Its projection effect is already applied (it is at or below the watermark), but the journal holds an `intended` entry for `dla.pat-01/event/0000000005#0`. The service publishes the journalled bytes, which carry the producer key `model-service/ms-1.e1/000000000003` chosen before the crash. The stand-in sequencer has never committed that key, so it commits it as sequence 7. Had the earlier publication reached the outbox, the sequencer would have dropped this copy as a redelivery, and the result would have been the same single `ClaimRecorded`. The service did not have to know which case it was in.

**Event 6: the missing reaction.** There is no journal entry and the proposal is not decided, so the service decides it now, using the next key from its counter (`...000000000004`); it is committed as 8.

**Event 1: the stale redelivery.** There is no journal entry (in a long-running system it would have been pruned), but the projection holds `decided("dla.pat-01/event/0000000001")`, restored from the snapshot, so the service does nothing. Without that guard it would have accepted Ben's proposal a second time and created a duplicate Claim.

**Events 7 and 8.** The service's own `ClaimRecorded` events come back through its inbox. Only now do the Claims `dla.pat-01/claim/0000000007` and `.../0000000008` exist in its projection; their identifiers come from the sequence numbers the sequencer assigned, which is ADR-015 in action. The `@self` placeholders in the payloads were resolved by the consumer, not rewritten by the sequencer (Volume 5, EVT-ENV-14).

**Events 9 and 10, and the republished proposal.** The perception-gateway's new proposal is committed as 9, accepted, and its acceptance committed as 10. The gateway then republishes the same message, as a producer recovering from a crash would (EVT-ENV-17); the sequencer finds the key already committed and drops it. The model-service never sees it.

**Status and quit.** The console thread's `status` query is answered from inside `signal_poll` while the main loop idles. The reply shows watermark 10, four Claims, two new publications, one republication and three events met at or below the watermark (5, 6 and 1). The `quit` handler sets `svc.stop`; the main loop finishes its current poll and exits cleanly. The producer counter ends at 6, having issued keys 3 (before the crash), 4 and 5.

The run exercises every recovery path of section 2.4 once. A production test harness (ADD chapter 13, section 13.2) runs the same scenario with a crash injected at each step of `react_once` in turn and checks that the log ends with exactly one decision per proposal.

## 2.7 Long work and responsiveness

A service must answer `status` while it works (PatLang `CLAUDE.md`, section 6; ADD chapter 8, section 8.1.2 forbids the agenda-service from inferring failure from elapsed time, so a silent service is reported as unresponsive). The skeleton polls between events, which is enough when every event is quick to apply. Three kinds of work are not quick: replay from an old snapshot, a large recomputation (a trust change that touches thousands of Claims), and sweeps (the nightly contradiction pass). Each is run in `budgeted` slices, as chapter 1, section 1.6 shows, with `signal_poll(port_id, 0)` between slices; the status reply then reports progress (`current_work` with the item and the time it started, and for replay the position reached). This is the "tick manager" discipline the agenda-service applies across the DLA (ADD chapter 5, section 5.3.2), applied inside one service: the loop that hands out units of work is the place that can always say what is being done, so no phase of work goes unreported.

## 2.8 How the services differ

The skeleton is the same for every service; what differs is the content of `apply_event`, `react` and the status fields, and the effects a service performs.

| Service | Distinctive reactions and effects |
|---|---|
| model-service | validation of Claim, Evidence, Concept proposals; confidence recomputation emitting `ConfidenceUpdated` with explanation records in the payload (Volume 5, EVT-TYP-15) |
| trust-service | `TrustObserved` applied with asymmetric weights and lazy decay (chapter 4, section 4.5.1); propagation on demand (chapter 5, section 5.5) |
| goal-service, discovery-service | goal satisfaction and gap detection by rules (chapter 5); planning in worlds (chapter 6) |
| reflection-service | contradiction detection, beliefs, self-prediction checks (chapters 5 and 7) |
| interaction-service | deliveries to people, journalled with the channel's message identifier |
| model-broker-service | language-model calls, journalled with the raw output (chapter 8) |
| agenda-service | dispatch, budgets, status queries to performers |
| audit-service | reads every service's status out of band; publishes only reviewer commands (chapter 7) |
| event-service | not built on this skeleton: it is the sequencer of chapter 3 |

The event-service is the exception because it is the fabric: it consumes outboxes, not an inbox, and its durable state is the log itself. Chapter 3 gives it.
