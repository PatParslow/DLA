# Chapter 12: Deployment Architecture

This chapter describes how a DLA instance runs: its processes, storage layout, ports, start-up and supervision, the transport bridge, and how deployment changes from a laptop to a workstation, to several machines, and to federation. It also covers backup, recovery and upgrade.

## 12.1 Deployment units

A DLA instance consists of:

| Unit | What it is | Count |
|------|------------|-------|
| Service processes | One PatLang executable per service (chapter 5), built with the v2 compiler | 14 (15 with the federation-gateway) |
| Supervisor | A PatLang program that starts services in order, watches them through their status interfaces, and restarts failed ones | 1 |
| Ollama | Local language-model server with the configured models | 1 (shared with other local uses if the owner wishes) |
| Isolated runner | A separate account and launcher for untrusted code (chapter 11, section 11.5.4) | 0 or 1 |
| Transport bridge | A TLS-terminating, authenticating reverse proxy that accepts connections from other machines and forwards them to localhost | 0 or 1 (required for remote access, and for inbound federation traffic until federation messages are sealed end to end) |
| Data directory | Log, snapshots, queues, configuration, keys | 1 |

Services are compiled to native executables for Windows x64 (PatLang's native target). On other operating systems, PatLang's WebAssembly target runs under Node; the DLA's services can run that way with lower performance. Linux native builds exist in PatLang's toolchain (`--linux`); their use for the DLA is subject to the same testing as Windows builds.

## 12.2 Storage layout

```
dla-home/
  config/
    instance.json          dla-id, owner, policy file references, model routing
    policy/                policy parameter files (loaded as Claims at bootstrap)
    contracts/             prompt contracts (loaded into the broker at bootstrap)
  data/
    log/                   segments, head, indexes (chapter 6, section 6.1.1)
    snapshots/<seq>/       one JSON file per service
    queues/                outbox, inbox and held topics (PatLang queue fs driver)
    journals/              per-service effect journals
    workspaces/            point-in-time replay workspaces (disposable)
    keys/                  instance signing key, reviewer public keys (restricted permissions)
  resources/
    ingest/                documents placed here are ingested
    store/                 retrieved resources by content hash
  runner/                  isolated runner's working area (separate account; no DLA read access)
  logs/                    supervisor and process stdout/stderr
```

Only the DLA's service account can write `data/`. `data/keys/` is readable only by the event-service (for verification) and the federation-gateway (for signing).

## 12.3 Ports and naming

Every service listens on 127.0.0.1. The interaction-service and the federation-gateway may also make one listener on every address with `tcp_listen_incoming`, after declaring `tcp_allow_incoming()`, and only when the deployment configuration names an external port for them; no other service makes the declaration. Services do not need fixed ports: each claims a free port for its signals interface and registers its name with PatLang's port marshal (the `port_marshal` package's well-known local port, 9400), so the supervisor, the audit-service and the interaction-service can reach a service by name. The interaction-service's HTTP interface and the audit console have configured ports so the bridge can forward to them.

The event fabric itself does not use TCP: topics are directories of message files under `data/queues/`, and services poll their inbox topics. Polling intervals are short (default 20 ms when active, backing off to 500 ms when idle), which keeps fabric latency within the responsiveness target (chapter 4, section 4.2.5) while costing negligible CPU.

## 12.4 Start-up and supervision

The supervisor starts services in dependency order:

1. **event-service**: verifies the log's hash chain from the last verified checkpoint, completes or truncates any partial trailing record, and opens the outbox topics.
2. **policy-service** and **audit-service**: policy must be loaded before any disclosure decision; audit must be watching before cognitive services start.
3. **agenda-service**.
4. **model-service**, **trust-service**, **goal-service**.
5. **discovery-service**, **reflection-service**, **identity-service**, **community-service**.
6. **model-broker-service** (checks Ollama availability; records degraded mode if absent).
7. **perception-gateway**, **interaction-service**.
8. **federation-gateway** (if enabled).

Each service, on start, loads its latest snapshot, replays to the head in replay mode, then goes live (chapter 6, section 6.5.3), and reports `live` in its status. The supervisor waits for each stage to report live before starting the next, which guarantees, for example, that the interaction-service never serves a learner model view from a half-rebuilt projection.

The supervisor polls every service's status interface. A service that stops answering is checked against its process state; a dead process is restarted (with exponential backoff and an alert after three restarts in ten minutes). A live process that does not answer is reported to the audit-service as unresponsive, not killed automatically, since a long replay or a large recomputation may be legitimately busy; the reviewer decides.

## 12.5 Deployment profiles

### 12.5.1 Laptop

A single owner experimenting or using the DLA for their own learning and research, possibly with a handful of learners.

- All services, Ollama and the supervisor on one laptop (reference hardware, chapter 4, section 4.3).
- No bridge: interaction through localhost only. Learners, if any, use the owner's machine or the deployment moves to the workstation profile.
- Escalation disabled, or enabled: it is an outbound HTTPS call from the model-broker-service and needs no bridge.
- Backups to an external drive or the owner's chosen storage.

### 12.5.2 Workstation

The reference deployment: a lecturer's DLA supporting the learners on their modules.

- All services, Ollama and the isolated runner on one workstation (8+ cores, 32–64 GB RAM, a GPU able to run the chosen local models).
- The transport bridge on the same machine, terminating TLS with an institutional or public certificate, authenticating learners (institutional single sign-on where available) and the reviewer, forwarding to localhost. Outbound HTTPS (escalation, web resources) does not pass through the bridge: the model-broker-service and perception-gateway connect out directly with PatLang's TLS client.
- Backups nightly to institutional storage, encrypted.

### 12.5.3 Multi-machine

When load or organisation requires (for example, Ollama on a separate GPU server, or the DLA's services on a server with learners' interfaces elsewhere):

- Because the fabric is file-based (GAP-03 in Volume 6), services that share it must share a file system. Incoming listeners do not change this: they let a machine reach a service, not let two services share a queue across machines. The simplest multi-machine split therefore keeps all DLA services on one host and moves **Ollama** to another, reached either directly (the model-broker-service declares `tcp_allow_remote()` and connects to Ollama on the GPU server, appropriate on a trusted private network) or through a bridge pair (a local forwarder on the DLA host presenting Ollama's HTTP API on localhost, tunnelled over TLS to the GPU server, required on any untrusted network because Ollama's API is unencrypted HTTP).
- Splitting DLA services themselves across hosts requires a networked fabric: a queue driver over a network transport, or a fabric relay that mirrors topics between hosts. Neither exists in PatLang today (GAP in Volume 6). The architecture allows it without redesign, because services communicate only through topics and read-only queries; the relay must preserve per-topic single-writer discipline and inbox ordering.
- Until a networked fabric exists, the multi-machine profile is limited to off-host Ollama, off-host isolated runner and off-host bridge.

### 12.5.4 Federation

Federation (phase 7) adds the federation-gateway, which exchanges signed messages with peer DLAs: outbound messages go directly over PatLang's TLS client; inbound messages arrive through the bridge's TLS termination, which forwards them to the gateway's localhost port. When federation messages are sealed end to end (GAP-08 in Volume 6), the gateway can instead take peer connections on its own incoming listener, and the bridge then serves browsers only. Each DLA remains a self-contained deployment with its own log; nothing is shared but messages. Volume 7 specifies the protocol and the bridge requirements.

## 12.6 Sizing

At the reference scale (chapter 4, section 4.3):

| Resource | Estimate | Basis |
|----------|----------|-------|
| Log growth | 1.5–3 GB per year before compaction | 1.5 M events × 1–2 KB |
| Snapshots | 0.5–1.5 GB each after one year; 26 retained | projections serialised |
| Projection memory, all services | 2–4 GB after one year | 250 k Claims, 20 k trust relations, indexes |
| Queue directories | small (messages are deleted after acknowledgement) | |
| Local models | 5–10 GB disk, GPU memory per model | 7–8 B parameter models, quantised |
| CPU | mostly idle; bursts during sweeps and replay | |

These are estimates to be validated by benchmarks at four or more sizes before deployment at scale. Memory is the constraint most likely to bind as models grow: the retention policy (Ontology chapter 7, section 7.10) keeps retired and stable-but-unused Claims out of active projections, and the projection format must be measured, not assumed.

## 12.7 Backup and recovery

- **What is backed up**: closed log segments (immutable, so incremental backup is trivial), the current segment, `head`, the latest snapshots, configuration and keys (keys separately, encrypted).
- **Frequency**: closed segments as they close; the full set nightly.
- **Verification**: each backup run verifies the hash chain of what it copied.
- **Restore**: restore the data directory, verify the chain, apply the erasure register (chapter 11, section 11.4.4) so that any erasure performed after the backup is re-applied, then start normally. Services rebuild projections from the restored snapshots and log.
- **Recovery point**: at most the events committed since the last backup of the current segment; with segment backups as segments close, plus a nightly copy of the current segment, at most one day, typically much less.
- **Disaster test**: a restore into a separate directory and a full verification replay is performed at least termly.

## 12.8 Upgrades

- **Service code changes that do not change projections or events**: stop the service, replace the executable, start it; it replays from its snapshot.
- **Changes to apply functions** (projection logic): stop the service, replace the executable, discard its snapshots, start it; it replays from the earliest snapshot whose format it can read, or from event 1. The verification replay confirms the new projections; differences from the old are expected and are reviewed.
- **Event schema changes**: register the new schema version and upcaster with the event-service first (chapter 6, section 6.10.1), then deploy producers and consumers in either order.
- **Policy changes**: recorded as revised policy Claims; services apply them from the event onward; values computed before the change keep their original policy version in their explanation records.
- **Local model changes**: change the broker's routing configuration; past calls keep their recorded outputs.

Every upgrade is recorded as an operational Claim about the DLA's configuration, so the self model and the audit trail show which code and policy versions produced which events.
