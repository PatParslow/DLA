# ADR-016: Single node before federation

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

The DLA's long-term vision is an ecology: many DLAs, each owned by a person or a community, participating in learner communities, research groups and professional communities, negotiating trust with each other and sharing selectively ([ADD chapter 2, section 2.7](../02-architecture/02-vision-and-thesis.md)). The canonical examples include `dla.pat-01` (a lecturer's DLA), `dla.reading-cop-01` (a reading community's DLA) and `dla.ben-01` (a learner's own DLA), exchanging Claims and attestations (Volume 8, SCN-04). Federation shapes many design choices: Claims carry attribution so receivers can weigh them (ADR-002), trust is directed and domain-scoped so peers can be trusted for some things and not others (ADR-003), identifiers carry the DLA prefix (ADR-015), and Ed25519 signatures exist for signed messages.

It would be possible to build federation in from the start, designing every service as a distributed component and every model as potentially spread across machines. Several forces argue against doing that first.

The core of the DLA is unproven. Whether model maintenance as the primary activity produces a useful learning assistant (ADR-001), whether the trust calculus behaves well with real learners' data, whether community detection finds communities that people recognise: these are open questions that a single instance can answer. Distribution multiplies the difficulty of answering them, because every failure could be a distribution failure.

PatLang's networking constrains the options. Its TCP listeners bind to `127.0.0.1` only (a program can connect out to another host after `tcp_allow_remote()`, but cannot be connected to), and it has a TLS client but no TLS server ([ADD chapter 1, section 1.6](../02-architecture/01-introduction.md), constraint C3). Anything that must be reached from another machine (remote learners, inbound federation traffic, a service on a second host) needs a transport bridge: a TLS-terminating, authenticating reverse proxy outside PatLang ([ADD chapter 12](../02-architecture/12-deployment.md)). Outbound calls, such as the model broker reaching Ollama on a GPU server, need only `tcp_allow_remote()`. The message queue is file-backed and single-writer per topic (constraint C5), suited to processes on one host.

Federation also carries the highest privacy stakes. Exchanging learner-related elements between separately owned DLAs is disclosure to another controller; it requires selective disclosure, consent, negotiated trust and signed, revocable attestations. Getting the single-instance privacy machinery right first (consent records, disclosure classes, erasure in an event-sourced log) is a precondition for getting federation right.

## Problem

In what order are single-instance operation and federation between DLAs built, and what does the single-instance design do to keep federation possible later?

## Options considered

**Option A: distributed from the start.** Services run on separate machines, models are partitioned, and DLAs federate from the first release. This avoids later re-architecture and exercises distribution concerns early.

**Option B: single node only.** The DLA is a single-machine system indefinitely; DLAs never talk to each other. This is simplest and keeps all data local permanently.

**Option C: single node first, federation-ready by design, federation in the final roadmap phase.** One DLA runs all its services on one host. The data model, event envelope, trust structure, identifiers and disclosure classes are designed so that federation can be added through a federation-gateway and a transport bridge without changing the core.

## Decision

The DLA adopts **option C** ([ADD chapter 12](../02-architecture/12-deployment.md); [ADD chapter 13](../02-architecture/13-roadmap.md)).

- The base deployment is one host running all services, communicating through the file-backed queue and loopback signals ports. One DLA has one log and one sequencer (ADR-005).
- Multi-machine deployment of a single DLA (for example, running language models on a separate GPU machine) is an operational variant that requires the transport bridge; it does not change the logical architecture.
- Federation is the final roadmap phase, P7 ([ADD chapter 13, section 13.9](../02-architecture/13-roadmap.md)). It is implemented by federation-gateway, which owns peers, trust negotiation, selective disclosure and signed exchange, and emits `PeerDiscovered`, `PeerTrustNegotiated`, `FederatedMessageSent`, `FederatedMessageReceived`, `AttestationIssued` and `AttestationRevoked`.
- Federation readiness is preserved now through: attributed Claims; directed, faceted trust including benevolence for disclosure decisions; DLA-prefixed identifiers with `origin_id` for received elements; content hashes for alignment; per-element disclosure classes; an envelope with an optional signature field; and Ed25519 signing from the PatLang packages.
- Received federated content enters as observations and proposals in the receiving DLA's own log, ordered by its own sequencer, and is gated by trust like any other source (ADR-014).

## Consequences

**Positive.** The core can be built, tested and evaluated with real learners on one machine, where replay, debugging and privacy control are simplest. Every early failure is a design failure, not a network one. The single-node design is also the long-term unit of federation: each DLA remains a complete, local-first system that federates by exchanging messages, not by sharing state.

**Storage and events.** All storage is local files. Federation adds events but no shared storage: there is never a distributed log.

**Trust.** Trust machinery is exercised on people, Resources and Methods first; trust in peer DLAs uses the same relations when federation arrives, with attestations as an added derivation.

**Privacy.** Learner data never leaves the owner's machine except through consented language-model escalation (ADR-010) until federation is built, and then only through the federation-gateway under selective disclosure. Trust never implies access (AP7).

**Interaction.** Learners interact with one DLA. Cross-DLA features (a learner's own DLA receiving a lecturer DLA's attestation of module completion) wait for the final phase.

**Federation.** The transport bridge (inbound TLS, cross-machine messaging) is a real piece of work that must be designed and secured; until it exists, federation can be prototyped only between DLAs on one host.

**Performance.** A single host bounds capacity: the number of learners, the rate of events, and the size of language models it can run. For one owner and a few modules' learners this is adequate; it must be measured ([ADD chapter 14](../02-architecture/14-risks-gaps-open-questions.md)).

**Implementation effort.** Lower in early phases; federation-readiness features (signatures, origin identifiers, disclosure classes) cost a little now to avoid re-architecture later.

**Negative.** Features that depend on federation, such as community DLAs and cross-institution trust, arrive late. If federation turns up a requirement the single-node design did not anticipate, some rework will be needed.

**Neutral.** Single node constrains where DLA services run and what can connect to them, not where every dependency lives. Ollama may run on a separate GPU machine reached by an outbound connection, since a PatLang program can connect out after `tcp_allow_remote()`; only inbound connections from other machines need the transport bridge.

## Rejected alternatives

**Option A** was rejected because it multiplies risk while the core is unproven, depends on networking PatLang does not yet provide, and forces privacy decisions about cross-controller disclosure before the single-instance privacy machinery is proven. It also tempts designers into a shared distributed log, which would break the per-DLA total order and the local-first principle.

**Option B** was rejected because the DLA's purpose includes participation in a wider ecology of people, communities and DLAs; a permanently isolated instance cannot model or support communities that span institutions or exchange attestations with learners' own DLAs.

## Compliance

1. **Loopback listeners only.** A network scan of a running instance shows no DLA service listening on a non-loopback interface; only the transport bridge, where deployed, listens externally.
2. **One log per DLA.** Deployment review confirms one event-service and one sequencer per DLA identifier.
3. **Federation-ready fields.** Schema checks confirm the envelope's signature field, elements' `origin_id`, content hashes and disclosure classes are present and populated where the Ontology requires.
4. **No federation outside the gateway.** Grep confirms only federation-gateway emits federation events or opens external connections for peer exchange.

## Related

- **Principles:** AP7 (federation-ready, privacy-preserving), AP9.
- **Requirements areas:** FED, DEP, PRV, PER.
- **ADRs:** ADR-005, ADR-010, ADR-011 (PatLang networking), ADR-015, ADR-003.
- **Anti-patterns:** ANTI-07 service coupling.

## Notes since acceptance

*2026-12-08.* PatLang listeners can now take connections from other machines after `tcp_allow_incoming()` (Volume 6, GAP-01, closed), so the Context's "cannot be connected to" no longer holds. Compliance check 1 is replaced by ADR-019's check 1. The rest of this decision stands: one host, one log, federation in P7.
