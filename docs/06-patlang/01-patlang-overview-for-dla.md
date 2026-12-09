# Chapter 1: PatLang for the DLA

The DLA is written in PatLang (ADR-011). This chapter goes through the parts of the language the DLA relies on, says for each what the DLA uses it for and why it fits, and shows each working in a small program run on the v2 interpreter. Where the behaviour of the current toolchain differs from older PatLang documentation, the chapter shows what the interpreter does today, because that is what the services will run on. Capability gaps are cited by their identifiers in the register of chapter 9.

Every program in this chapter was run with `D:/PatLang/self_hosting/build/v2_interp.exe FILE.patlang < /dev/null` from Git Bash, with libraries included by absolute path (`include "D:/PatLang/..."`; an include path is resolved relative to the including file, and an absolute path works from anywhere). The output shown is what the interpreter printed.

## 1.1 What the DLA needs from its language

The ADD (chapter 1, section 1.6, constraint C1) commits the DLA to PatLang, and the architecture is shaped by that choice as much as it is served by it. The services need:

- **values that can be compared and replayed exactly**: opinions are exact rationals (ADR-018), identifiers derive from sequence numbers (ADR-015), and every projection must be the same whenever it is rebuilt (ADD chapter 6, section 6.8.1);
- **rules**: contradiction detection, gap detection, goal satisfaction and disclosure policy are logic over the projections (ADD chapter 5, section 5.9);
- **a planner**: Methods are planner actions, and investigations are plans (ADR-007; Ontology chapter 5, section 5.5.2);
- **contracts**: the boundaries of the opinion library and of every apply function have preconditions and postconditions that must never fail;
- **long-running processes that can be asked what they are doing**: every service answers `status` and `quit` (ADD chapter 11, section 11.7.1);
- **durable messaging between processes**: the outbox and inbox topics of the fabric (ADD chapter 6, section 6.5);
- **files**: segments, snapshots, journals and blobs (ADD chapter 12, section 12.2);
- **hashing and signatures**: the hash chain and signed reviewer commands (Volume 5, chapter 1, sections 1.8 and 1.9);
- **outbound network access**: Ollama on the same host, and Claude escalation over HTTPS (ADD chapter 10).

PatLang has each of these in its runtime or its standard libraries and packages. What it lacks is listed in chapter 9; the most consequential absences are a fabric that spans hosts (GAP-03) and a sandbox (GAP-16), and the most consequential limits are the speed of its hashing, encryption and TLS handshakes (GAP-26 to GAP-28).

The rest of this section is a tour, in the order the services meet each feature.

## 1.2 Objects, named objects and events

### 1.2.1 Classes and objects

A PatLang class has fields and methods, single inheritance and traits; every value is an object, and an operator is a method of its left operand's class. The DLA uses classes for long-lived service state (the `Service` object of chapter 2 and the `Sequencer` of chapter 3) and for elements while a service is working on them. It does not use objects for opinions, which are plain lists so that they behave as values (chapter 4, section 4.2).

A method can declare that it raises an event, and a `when` handler runs every time it does, with `event_data` holding the method's arguments followed by its result. An object can be given a name with `new("Class", "name")` and reached from anywhere in the program with `get` and `send`.

```patlang
# A Claim as an object: fields, a method that raises an event, a when handler.
class Claim {
  field id = ""
  field text = ""
  field claimant = ""
  field r = 0
  field s = 0
  make a function called attach takes self, direction, weight returns opinion raises evidence_attached
    if direction == "supports" then
      self.r = self.r + weight
    else
      self.s = self.s + weight
    end
    let t = self.r + self.s + 2
    return [self.r / t, self.s / t, 2 / t]
  end
}

when evidence_attached do
  # event_data is the method's arguments, then its result
  print("evidence on " + event_data[0].id + ": " + event_data[1] + " " + event_data[2] + " -> " + event_data[3])
end

let c = new("Claim", "claim-14630")
c.id = "dla.pat-01/claim/0000014630"
c.text = "Assigning one object variable to another copies the object."
c.claimant = "dla.pat-01/person/0000000219"
c.attach("refutes", 1)
c.attach("refutes", 3)
print(get("claim-14630", "s"))
print(type_of(c))

# emit with a list as data, as an apply function would receive an event
when ClaimRecorded do
  print("apply ClaimRecorded seq " + event_data[0] + " for " + event_data[1])
end
emit("ClaimRecorded", [20523, "dla.pat-01/claim/0000020523"])
```

Output:

```
evidence on dla.pat-01/claim/0000014630: refutes 1 -> [0, 1/3, 2/3]
evidence on dla.pat-01/claim/0000014630: refutes 3 -> [0, 2/3, 1/3]
4
Claim
apply ClaimRecorded seq 20523 for dla.pat-01/claim/0000020523
```

The first element of `event_data` is the object itself, which is why the handler can print `event_data[0].id`.

### 1.2.2 Why the DLA's events are not PatLang events

PatLang's `when`/`emit` and the DLA's events share a word and little else. A PatLang event is raised and handled inside one process, synchronously, and leaves no record. A DLA event is a canonical JSON record with a sequence number, a hash chain and a durable place in the log, delivered across processes by the fabric (ADD chapter 6). The DLA uses PatLang events in two places only:

1. **Signals.** The signals package raises a received `status` or `quit` signal as a PatLang event, so a service answers it with a `when status do ... end` handler (section 1.8 and chapter 2).
2. **Dispatch inside a service.** A service may route each inbox record to its apply function with `emit(type, record)` and a `when` handler per type, which keeps apply functions small and separately testable. The skeleton of chapter 2 uses a plain conditional instead, which is easier to read in a listing; either is acceptable, provided the handler for a type is deterministic and total (ADD chapter 6, section 6.8.1).

A service must never treat a PatLang `emit` as publication. Publication is a call to `queue_publish` on the service's outbox topic, after the producer event key has been made durable (chapter 2, section 2.4). Using `emit` to tell another part of the same service that something changed is harmless; using it as a substitute for an event would recreate hidden state (ANTI-03) and the direct coupling the fabric exists to prevent (ANTI-07).

## 1.3 Rules and named stores

### 1.3.1 What the services keep in rule stores

PatLang solves rules by backward chaining, as Prolog does, in stores a program can make and name. The DLA keeps one named store per projection domain, as ADD chapter 5, section 5.9 lists: `claims`, `contradiction`, `trust`, `goals`, `discovery`, `community` and `policy`. Each is rebuilt from the log when its service starts. Chapter 5 gives the rules; this section gives the mechanics as the current interpreter implements them.

`logic_store_named(name)` gives the store with that name, made the first time the name is used; it lasts until `store_delete(name)`. `rule_add_to(store, predicate, args, body)` adds a fact (empty body) or a rule. `solve_in(stores, predicate, args)` solves against one store or a list of stores, which is how a rule kept in the `contradiction` store can range over facts kept in the `claims` store. `solve_up_to_in` stops after the first `n` solutions. `fact_remove_in` takes a ground fact out. The body of a rule may use the built-in goals `neq`, `lt`, `le`, `gt`, `ge` and `not` (negation as failure).

### 1.3.2 Variables are values: `logic_var`

The single most important fact about the current solver is how variables are written. In the TUTORIAL, a query string starting with a capital letter is a variable (`solve("grandparent", ["tom", "Who"])`). The v2 interpreter no longer works that way: every string is a constant in every call (`rule_add`, `rule_add_to`, `solve`, `solve_in`, `action_add`, `plan`), and a variable is a value made with `logic_var(name)` (values-and-memory specification, section 1.13). In a `rule` *declaration*, a bare capitalised name is still a variable. The change was deliberate: before it, a fact about the person `"Bob"` matched every query, which in a DLA would have let a learner's name act as a wildcard.

The TUTORIAL's examples, run unchanged and then corrected:

```patlang
# The TUTORIAL's logic examples, as the v2 interpreter runs them today.
rule parent(tom, bob).
rule parent(bob, ann).
rule grandparent(X, Z) :- parent(X, Y), parent(Y, Z).
print(solve("grandparent", ["tom", "Who"]))
print(solve("grandparent", ["tom", logic_var("Who")]))

let pets = logic_store_new()
rule_add_to(pets, "owns", ["kim", "cat"], [])
print(solve_in(pets, "owns", ["Who", "What"]))
print(solve_in(pets, "owns", [logic_var("Who"), logic_var("What")]))

rule likes(sam, tea) in drinks.
print(solve_in(logic_store_named("drinks"), "likes", ["sam", logic_var("D")]))

action_add("compile_b", [], [["compiled", ["b"]]], [], 5)
action_add("compile_a", [["compiled", ["b"]]], [["compiled", ["a"]]], [], 3)
action_add("link", [["compiled", ["a"]], ["compiled", ["b"]]], [["shipped", []]], [], 2)
let p = plan([["shipped", []]])
print(p)
print(plan_labels(p))
```

Output:

```
[]
[[tom, ann]]
[]
[[kim, cat]]
[[sam, tea]]
[[compile_b, [], []], [compile_a, [], []], [link, [], []]]
[compile_b, compile_a, link]
```

Three differences from the TUTORIAL appear. The capitalised strings `"Who"` and `"What"` are constants, so the queries written with them find nothing (`[]`). The same queries with `logic_var` find the answers. And `plan` gives steps of the form `[name, values, variable names]`, not labels; `plan_labels` writes the labels the TUTORIAL shows.

### 1.3.3 Rules with bodies in a named store

A rule with a body can be declared directly into a named store, provided the store name comes before the body:

```patlang
rule rec(dla, sam) in trust.
rule rec(sam, ama) in trust.
rule reach(X, Y) in trust :- rec(X, Y).
rule reach2(X, Z) in trust :- rec(X, Y), rec(Y, Z).
let t = logic_store_named("trust")
print(solve_in(t, "reach", [logic_var("A"), logic_var("B")]))
print(solve_in(t, "reach2", ["dla", logic_var("B")]))
```

Output:

```
[[dla, sam], [sam, ama]]
[[dla, ama]]
```

Placing `in trust` after the body, as some older notes do, does not parse:

```patlang
rule reach(X, Y) :- rec(X, Y) in trust.
print("parsed")
```

Output (exit code 1):

```
error: ex_logic3.patlang: line 1: expected name after .
error: ex_logic3.patlang: line 1: unexpected OP '.'
```

The DLA's services do not use declarations for their rules in any case. Rules are added with `rule_add_to` from code, because the arguments of many rules are values computed at start-up (thresholds read from policy Claims, rational constants such as `7/10`) and because a rule added from code can be versioned with the rest of the service. Chapter 5 shows the pattern. The drift between documentation and behaviour is GAP-22.

### 1.3.4 Limits that shape the design

Two properties of the solver matter to every service that keeps a store.

**Indexing.** A goal whose first argument is bound looks only at the rules whose head's first argument matches, so a lookup by first argument costs about the same however large the store is. A goal whose first argument is unbound scans every rule of the predicate. Chapter 5, section 5.9 measures the consequence for contradiction detection and shows that the choice of which argument comes first decides whether an incremental check is constant-time or linear.

**Depth.** A search follows rules up to 2,000 deep and then stops the program (exit code 89), because an answer cut short would read as "no". A recursive rule over a graph with a cycle, such as a recommender graph in which Sam recommends Ama and Ama recommends Sam, can reach that depth on a query whose answer is "no" (chapter 4, section 4.5.2, shows it). The DLA therefore writes no recursive rule over data that may contain cycles; it walks such graphs in PatLang code with an explicit visited list (chapter 5, section 5.5). The lack of tabling is GAP-23.

## 1.4 The planner, goals and activation

`action_add(name, preconditions, effects, removed, cost)` declares an action; `plan(goals)` gives a cheapest sequence of action steps from the ground facts of the default and contracts stores to a state meeting every goal. Actions may have variables, bound from facts. `goal NAME { ... }` declares a goal, `pursue` plans for it, `action_bind` attaches a closure to an action, and `activate` runs a plan, calling each step's closure with its bound values and stopping at the first that returns `false`.

The DLA's discovery-service registers each Method as an action (ADR-007). A small version:

```patlang
# Methods as planner actions; a goal pursued and activated.
let R = logic_var("R")
rule_add("local_resource", ["review-r1"], [])
rule_add("search_access", [], [])
action_add("literature_review", [["search_access", []]], [["local_resource", ["primary-studies"]]], [], 4)
action_add("desk_study", [["local_resource", [R]]], [["read", [R]]], [], 1)
print(plan([["read", ["primary-studies"]]]))
action_bind("literature_review", |args| do
  print("  retrieving primary studies")
  return true
end)
action_bind("desk_study", |args| do
  print("  reading " + args[0])
  return true
end)
goal close_gap { read("primary-studies") }
let p = pursue close_gap
print(plan_labels(p))
print(activate p)
```

Output:

```
[[literature_review, [], []], [desk_study, [primary-studies], [R]]]
[literature_review, desk_study(R=primary-studies)]
  retrieving primary studies
  reading primary-studies
true
```

Two details deserve attention. A goal declaration takes its arguments as expressions, so a hyphenated name must be quoted: `read(primary-studies)` was read as a subtraction of two undefined variables and the program stopped. And action costs may be rationals: the planner compares them exactly, which is what lets the discovery-service divide a Method's cost by the projected probability of its trust (Ontology chapter 5, section 5.5.2) without rounding. Chapter 6 uses numeric fluents (`action_add_numeric`, `plan_numeric`) to express "total expected evidence weight at least 3", and runs each planning problem in a world of its own so that actions of different investigations never meet; actions and goals belong to the world, not to a store (GAP-24).

## 1.5 Contracts

`require`, `ensure` and `assert` check conditions. A clause that holds is recorded as a `contract_holds` fact in the store named `contracts`, which `solve` consults alongside the default store. A clause that fails stops the program with exit code 3, naming the function and the clause. There is no exception handling.

The DLA uses contracts for invariants that must never fail on valid data: every opinion has `b + d + u = 1`; an apply function receives a committed event of the type it handles; a counter never goes backwards. It does not use them for outcomes that may legitimately go either way, such as a self-prediction (chapter 7). The one way to keep a contract failure from ending the program is to run the code in a world: a stop inside `world_call` ends the call, which returns `["stopped", code]`, and the caller continues.

```patlang
# require/ensure at a boundary; contract_holds facts; a stop contained by a world.
make a function called opinion_from_evidence takes r, s returns o
  require (r >= 0) and (s >= 0)
  let t = r + s + 2
  let o = [r / t, s / t, 2 / t]
  ensure (o[0] + o[1] + o[2]) == 1
  return o
end

print(opinion_from_evidence(4, 1))
print(solve("contract_holds", ["opinion_from_evidence", logic_var("K")]))

let w = world_new()
let r = world_call(w, || do
  return opinion_from_evidence(0 - 1, 0)
end)
print(r)
print(world_output(w))
print("the service is still running")
print(opinion_from_evidence(0 - 1, 0))
print("never printed")
```

Output (exit code 3):

```
[4/7, 1/7, 2/7]
[[opinion_from_evidence, require:r >= 0 and s >= 0], [opinion_from_evidence, ensure:o[0] + o[1] + o[2] == 1]]
[stopped, 3]
contract violation: precondition failed in opinion_from_evidence(): r >= 0 and s >= 0

the service is still running
contract violation: precondition failed in opinion_from_evidence(): r >= 0 and s >= 0
```

The `contract_holds` facts record which clauses have held at least once (a store holds each ground fact once), in the form `[function, "kind:text"]`. They are evidence that the checking machinery ran, which chapter 7 uses. The halting behaviour is GAP-21; the world is its workaround, used sparingly because a world isolates state, not authority (section 1.6).

## 1.6 Threads, fibres, budgeted blocks and worlds

**Threads.** `parallel_map(list, "function")` runs a named function over a list on several threads; `thread_spawn(closure, args...)` runs a closure on a thread of its own; `thread_result` waits for it. The runtime's own tables (virtual files, named objects, named rule stores, actions) may be changed from any thread, one change at a time; a vec, a string builder or a rule store belongs to one thread at a time, and a program that changes one from two threads at once stops (exit code 98). PatLang has no lock. A service therefore gives each worker its own store and merges afterwards, or does the work on one thread.

**Fibres.** A fibre runs a function until it yields and continues when resumed. The DLA uses fibres for resumable sweeps: a nightly reflection sweep can yield after each Claim, so the service answers signals between Claims.

**Budgeted blocks.** `budgeted(ms, handle) { body }` runs the body on a fibre until `ms` have passed and then pauses it, giving `["paused", handle]`; passing the handle back continues the body. This is how a service doing a long computation (a full contradiction pass, a replay) remains answerable: between slices it polls its signals port.

```patlang
# parallel_map for independent recomputation; a fibre as a resumable sweep;
# a budgeted block that yields so a service can answer signals mid-work.
make a function called projected takes ev returns p
  let t = ev[0] + ev[1] + 2
  return ev[0] / t + (1/2) * (2 / t)
end
print(parallel_map([[4, 1], [20, 5], [0, 0], [8, 2]], "projected"))

make a function called sweep takes claims returns n
  let i = 0
  while i < list_len(claims) do
    fiber_yield("reviewed " + claims[i])
    let i = i + 1
  end
  return "sweep complete"
end
let f = fiber_new("sweep")
print(fiber_resume(f, ["c1", "c2"]))
print(fiber_resume(f, 0))
print(fiber_resume(f, 0))
print(fiber_alive(f))

let total = vec_new()
vec_push(total, 0)
let handle = false
let slices = 0
let finished = false
while not finished do
  let r = budgeted(5, handle) {
    let k = vec_get(total, 0)
    while k < 2000000 do
      let k = k + 1
      vec_set(total, 0, k)
    end
    return k
  }
  let slices = slices + 1
  if r[0] == "done" then
    let finished = true
  else
    let handle = r[1]
    # between slices a service calls signal_poll(port_id, 0) here
  end
end
print("done after " + slices + " slices; iterations " + vec_get(total, 0))
```

Output:

```
[5/7, 7/9, 1/2, 3/4]
reviewed c1
reviewed c2
sweep complete
false
done after 398 slices; iterations 2000000
```

The number of slices depends on the machine's speed and load and will differ between runs; the iteration count does not.

**Worlds.** A world holds a program's state: named objects, classes, handlers, functions reached by name, logic stores, actions and goals, contract facts and virtual files. `world_new()` makes one and `world_call(w, closure)` runs code in it. The DLA uses worlds in two ways: to contain a stop (section 1.5), and to give each planning problem fresh actions and facts (chapter 6). A world isolates *state*, not *authority*: code in a world can read and write real files, start processes and open sockets exactly as the program can. A step budget (`world_steps`) bounds interpreted loops and calls only. Worlds are therefore not a sandbox for untrusted code (GAP-16), and the DLA runs no untrusted code inside its services (ADD chapter 11, section 11.5.4).

## 1.7 Files, the virtual filesystem and TCP

The log, the snapshots, the effect journals, the blobs and the queue topics are files. `write_file`, `append_file`, `read_file`, `remove_file`, `file_exists`, `list_dir`, `make_directory` and `try_rename_file` are the calls the DLA uses; `write_file_bytes` and `append_file_bytes` write lists of bytes. The in-memory filesystem (`vfs_write`, `vfs_read`, `vfs_list`, ...) behaves the same in every target, including the browser, and is used by tests and by the queue library's `vfs` driver.

TCP stays on this machine unless the program declares otherwise: a listener made with `tcp_listen` binds 127.0.0.1, and `tcp_connect` accepts `localhost` or a `127.x.x.x` address. A program that declares `tcp_allow_remote()` may connect *out* to any IPv4 address or name and use `dns_resolve`. A program that declares `tcp_allow_incoming()` may make a listener on every address with `tcp_listen_incoming(port)`, which takes connections from other machines; `tcp_disallow_incoming()` withdraws that, and an incoming listener then closes connections from other machines as it accepts them. Both declarations are visible in the source, so the DLA can restrict them to named services (ADD chapter 12, section 12.3).

A file written survives the program's crash but stays in the operating system's cache until it is written back. `file_sync(path)` puts a file's contents, or a directory's entries, on the disk and returns whether it did (`FlushFileBuffers` on Windows, `fsync` on Linux; spec section 1.13).

```patlang
include "D:/PatLang/packages/signals/signals.patlang"
include "D:/PatLang/self_hosting/lib/queue.patlang"

# Files: write a record, append another, read back by lines.
write_file("seg-demo.evl", "{\"seq\":1}" + chr(10))
append_file("seg-demo.evl", "{\"seq\":2}" + chr(10))
print(split_lines(read_file("seg-demo.evl")))
print(try_rename_file("seg-demo.evl", "seg-demo.old"))
remove_file("seg-demo.old")

# The in-memory filesystem: the same calls in a browser or a test.
vfs_write("snap/model-service.json", "{}")
print(vfs_list("snap/"))

# TCP on this machine: a listener, a client on a thread.
let port = tcp_listen(0)
let client = thread_spawn(|p| do
  let c = tcp_connect("127.0.0.1", p)
  tcp_write(c, "ping")
  let reply = tcp_read(c)
  tcp_close(c)
  return reply
end, port)
let conn = tcp_accept(port)
let got = tcp_read(conn)
tcp_write(conn, "pong for " + got)
tcp_close(conn)
print(thread_result(client))

# Reaching another machine is refused unless the program declares it.
let w = world_new()
print(world_call(w, || do
  return tcp_try_connect("192.0.2.10", 443)
end))
print(world_output(w))

# Signals: a status query answered while the main loop polls.
let state = vec_new()
vec_push(state, "replaying to 20512")
when status do
  signal_reply(vec_get(state, 0))
end
let port_id = signal_claim(0)
signal_allow(["status", "quit"])
let asker = thread_spawn(|p| do
  return signal_query(p, "status", "")
end, port_id)
let i = 0
while i < 50 do
  signal_poll(port_id, 20)
  let i = i + 1
end
print(thread_result(asker))
signal_release(port_id)

# The durable queue: one topic per writer; consume does not ack.
queue_use_driver("vfs")
queue_publish("dla.model-service.outbox", "m1")
queue_publish("dla.trust-service.outbox", "t1")
queue_publish("dla.model-service.outbox", "m2")
let topics = ["dla.model-service.outbox", "dla.trust-service.outbox"]
print(queue_consume_multi(topics))
print(queue_consume_multi(topics))
let first = queue_pending("dla.model-service.outbox")[0]
queue_ack("dla.model-service.outbox", first)
print(queue_consume_multi(topics))
print(queue_pending("dla.model-service.outbox"))
```

Output:

```
[{"seq":1}, {"seq":2}]
true
[snap/model-service.json]
pong for ping
[stopped, 96]
tcp_connect: 192.0.2.10 is not this machine: TCP connects to localhost or 127.x.x.x

replaying to 20512
[dla.model-service.outbox, m1]
[dla.model-service.outbox, m1]
[dla.model-service.outbox, m2]
[1]
```

The address `192.0.2.10` is a documentation address that routes nowhere; the call never reached the network, because the runtime refused it before connecting (exit code 96, contained by the world). The signals and queue parts of the program are taken up in the next two sections.

A second program shows `file_sync` and incoming listeners:

```patlang
# Durable writes: sync a file and the directory that holds it.
make_directory("sync-demo")
append_file("sync-demo/segment-0000000001.evl", "{\"seq\":1}" + chr(10))
print(file_sync("sync-demo/segment-0000000001.evl"))
print(file_sync("sync-demo"))
print(file_sync("sync-demo/not-there.evl"))

# An incoming listener without the declaration stops its world.
let w = world_new()
print(world_call(w, || do
  return tcp_listen_incoming(0)
end))
print(world_output(w))

# With the declaration: a listener on every address, then withdrawn.
tcp_allow_incoming()
let p = tcp_listen_incoming(0)
print(p > 0)
tcp_disallow_incoming()
let c = tcp_connect("127.0.0.1", p)
print(tcp_accept_timeout(p, 2000) >= 1)
```

Output:

```
true
true
false
[stopped, 96]
tcp_listen_incoming: the program has not declared tcp_allow_incoming(), so it listens only on this machine

true
true
```

`file_sync` returns `true` for the written segment and for its directory, and `false` for a path that does not exist. Without the declaration, `tcp_listen_incoming` stops the world that called it, with exit code 96 and a message naming the missing declaration. After `tcp_disallow_incoming()` the listener still accepts a connection from 127.0.0.1. Chapter 3, section 3.5 uses `file_sync` in the sequencer, and chapter 9 (GAP-01, GAP-25) records how the DLA restricts incoming listeners.

## 1.8 Signals

The signals package (`packages/signals`) lets one program ask another what it is doing. A program claims a port (`signal_claim`), names the signals a peer may send (`signal_allow`), answers them in `when` handlers with `signal_reply`, and polls in its main loop (`signal_poll`). Another program sends with `signal_query`. A message carries a per-run token that `signal_claim` writes to a file in the user's profile, so only a process that can read that file can signal the service. `signal_announce` (in `self_hosting/lib/signal_discovery.patlang`) puts a beacon in the task registry so the supervisor and the audit-service can find a service by name; the port marshal (`packages/port_marshal`, well-known port 9400) offers a second way, by registered name.

Every DLA service implements the signals lifecycle (claim, announce, `status`, `quit`; Volume 5, SVC-ALL-07), and the audit-service reads every service's status this way, out of band, never through the fabric (ADD chapter 11, section 11.7.2). In the program above, a thread of the same program plays the part of the audit-service: it sends `status`, the main loop's `signal_poll` raises it as a PatLang event, the handler replies, and the thread prints the reply (`replaying to 20512`). Chapter 2 builds the full lifecycle into the service skeleton, and chapter 7 builds the reasoning-access separation on top of it.

## 1.9 The message queue

`self_hosting/lib/queue.patlang` is a durable, file-backed queue: one file per message under `PATLANG_QUEUE_DIR` (or `.patlang_queue` in the working directory) with the `fs` driver, or in the virtual filesystem with the `vfs` driver. `queue_publish(topic, payload)` appends a pending message; `queue_consume(topic)` gives the oldest pending payload without acknowledging it; `queue_ack(topic, id)` marks it done; `queue_pending(topic)` lists what is still pending. A crash between consume and ack leaves the message pending, so delivery is at least once. The DLA's fabric is built from these topics (ADD chapter 6, section 6.5; Volume 5, chapter 8).

The output above shows the three properties that shape the sequencer (chapter 3):

1. **`queue_consume_multi` serves the first topic in list order that has anything pending**, and because consuming does not acknowledge, it keeps returning the same message (`m1` twice) until it is acknowledged. A fixed list would let a busy producer early in the list starve the rest, so the sequencer rotates the list after every consume (GAP-12).
2. **Consuming does not give the message identifier.** The program had to look it up (`queue_pending(...)[0]`) before acknowledging. `queue_pending` lists every pending message, which makes that lookup cost grow with the backlog; chapter 3, section 3.9 measures the effect and uses the library's `q_first_pending` instead (GAP-12).
3. **Each topic must have exactly one writer.** The message counter is a read-then-write value, and two concurrent writers to one topic can allocate the same identifier. Every service therefore writes only its own outbox, and only the event-service writes inboxes, held topics and rejection topics (Volume 5, EVT-SUB-01; GAP-11).

An empty payload is indistinguishable from "nothing pending" (`queue_consume` returns `""` in both cases). DLA envelopes are never empty, so this does not arise in practice, but a service must not publish an empty message.

## 1.10 Exact rationals and bigints

An int is 64 bits and overflows into a bigint; dividing two ints gives a rational when the result is not whole; rationals are kept in lowest terms and compared exactly. Chapter 4 gives the opinion library built on these properties and the measurements behind quantisation. Two facts from it are needed everywhere else in this volume: a rational prints and parses in the form `n/d` (`to_s(3/4)` is `3/4`, `to_num("3/4")` gives the rational back), which is how rationals travel in canonical JSON (chapter 3, section 3.3; Volume 5, chapter 2, section 2.2); and `to_num("0.5")` gives a float, which is why decimal fractions never appear on the wire.

## 1.11 Packages, hashing, signatures and randomness

Packages live in `D:/PatLang/packages/`, one directory each, with a manifest, SHA-256 hashes of every shipped file and a signed release certificate. A program includes a package's entry file. The DLA uses:

| Package | Used for |
|---|---|
| `sha256` | the hash chain, content hashes of Claims, blob names, HMAC-SHA-256 |
| `curve25519` (with `sha512`) | Ed25519 signatures on reviewer commands, attestations and federated messages |
| `signals` | the service lifecycle |
| `tls` (through `self_hosting/lib/http_client.patlang`) | outbound HTTPS for escalation and resource fetching; HKDF for federation keys |
| `aead` | sealing personal payload fields (ADR-022) and federation bodies (Volume 7, chapter 4, section 4.8.4), from phase P5 |
| `trust` | key files and group records for federation (Volume 7) |
| `port_marshal` | reaching services by name on one well-known local port |
| `file_marshal` | not used by the services in version 1 (its single-owner file service is a candidate for the resource store) |

```patlang
include "D:/PatLang/packages/sha256/sha256.patlang"

# Content hash of a normalised Claim proposition (Ontology 3.2.4).
print(sha256_string_hex("copies_on_assignment(java-object-variable,true)"))
# HMAC-SHA-256, e.g. for a keyed generator or a message authenticator.
print(hmac_sha256_hex(utf8_encode("key"), utf8_encode("The quick brown fox jumps over the lazy dog")))
# 32 bytes from the operating system's random source.
let seed = random_bytes(32)
print(list_len(seed))
print(bytes_to_hex(seed) != bytes_to_hex(random_bytes(32)))
# bigints and rationals need no library.
print(pow(2, 64) + 1)
print(type_of(pow(2, 64) + 1))
print((2/3) * (3/4))
```

Output:

```
8134886d55463677013ee88c379eecc0e42335b3f9297aa20b26aee85f1e370c
f7bc83f430538424b13298e6aa6fb143ef4d59a14946175997479dbc2d1a3cd8
32
true
18446744073709551617
bigint
1/2
```

The HMAC value is the well-known test vector for that key and message. The third and fourth lines show that `random_bytes(n)` gives bytes from the operating system's random source (`BCryptGenRandom` on Windows; values-and-memory specification, section 1.8). The signals package already uses `random_bytes` for its per-run tokens. The DLA uses randomness only for secrets (signing keys, nonces, per-person encryption keys once PatLang's authenticated-encryption package is published, GAP-08). It never uses it for identifiers, which stay deterministic (ADR-015), and any random choice that could affect model state is recorded in the event it influences, so that replay reuses it rather than drawing again (Volume 5, EVT-SUB-20). Chapter 9 records the README as out of date and the remaining cryptographic gaps (GAP-07, GAP-08, GAP-14).

Chapter 3, section 3.4 reproduces the Ed25519 signature of Volume 5's signed reviewer command with the `curve25519` package; in the interpreter, one verification took about 2.6 seconds and one signature about 1.9 seconds, which is acceptable for reviewer commands and federation messages (a few a day) and is the reason the sequencer verifies only the event types that must be signed.

## 1.12 Text and bytes

Text scanning is the commonest performance trap in PatLang. In the v2 runtime `str_len` gives a string's length in bytes of UTF-8 (`str_len("héllo")` is 6), and indexing a string by character may walk from its start when the string holds any non-ASCII character, so a character-by-character scan of a large text can be quadratic. The DLA's code scans `bytes` values instead: `bytes_from_str` converts once, `bytes_get` reads one byte in constant time, and `bytes_to_str` converts back. The canonical JSON writer and parser of chapter 3 work entirely on bytes, and so does every parser in this volume. Strings are built with `sb_new`/`sb_push`/`sb_str` or as byte buffers, never by repeated `s = s + x` in a loop, which copies the whole string each time.

## 1.13 Summary: features and their DLA uses

| PatLang feature | DLA use | Chapter |
|---|---|---|
| exact rationals, bigints | opinions, evidence weights, thresholds, costs | 4 |
| classes, named objects | service state, the sequencer | 2, 3 |
| `when`/`emit` | signal handlers; optional dispatch inside a service | 2, 7 |
| named rule stores, `logic_var`, `not`, comparisons | claims, contradiction, trust, goals, discovery, community, policy stores | 5 |
| planner, numeric fluents, `goal`/`pursue`/`activate` | Methods as actions; investigations | 6 |
| contracts, `contract_holds` | invariants at boundaries; evidence that checkers ran | 4, 7 |
| worlds | containing a stop; isolating planning problems | 6, 7 |
| threads, fibres, `budgeted` | answering signals during long work | 2, 7 |
| files, VFS | log segments, snapshots, journals, blobs, tests | 2, 3 |
| queue library | the fabric's outbox, inbox, held and rejected topics | 2, 3 |
| signals, task registry, port marshal | the service lifecycle; out-of-band audit | 2, 7 |
| `sha256`, `curve25519` | hash chain, content hashes, signatures | 3 |
| `ollama.patlang`, `http_client.patlang` | the model broker | 8 |
| TCP (loopback; outbound after `tcp_allow_remote()`; incoming after `tcp_allow_incoming()`) | Ollama, escalation; a direct federation inbox for sealed messages | 4 of Volume 7, 8, 9 |
| `file_sync` | durable commits, journals, counters, snapshots | 3, 9 |
| `random_bytes` | secrets only | 9 |
