# ADR-019: Declared incoming listeners, with TLS at the bridge

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-08 |
| Deciders | DLA architecture group |

## Context

ADR-016 placed every DLA service on one host and routed everything that arrives from another machine through a transport bridge, because PatLang's listeners bound only `127.0.0.1`. Its first compliance check reads: "A network scan of a running instance shows no DLA service listening on a non-loopback interface; only the transport bridge, where deployed, listens externally."

PatLang now lets a program take connections from other machines, behind a declaration in its source (`docs/spec/values-and-memory.md`, section 1.8; Volume 6, chapter 1, section 1.7):

- `tcp_allow_incoming()` declares that the program, in its world, takes connections from other machines;
- `tcp_listen_incoming(port)` and `tcp_try_listen_incoming(port)` make a listener on every address, and stop a program that has not made the declaration (exit code 96);
- `tcp_listen` and `tcp_try_listen` still bind `127.0.0.1` whatever is declared;
- `tcp_disallow_incoming()` withdraws the declaration: no further incoming listeners can be made, and an incoming listener closes a connection from another machine as it accepts it, while still taking connections from `127.x.x.x`.

Two facts limit what the new capability is worth to the DLA. PatLang still has no TLS server (Volume 6, GAP-02), so a connection taken this way is plain TCP. And the end-to-end encryption that Volume 7, chapter 4, section 4.8.4 specifies for federation payloads waits for PatLang's authenticated-encryption primitives to be published as a package separate from `tls` (GAP-08).

The services that face other machines are the interaction-service (learners on their own devices; the reviewer console through the audit-service's pages) and the federation-gateway (peer DLAs posting to `/dla/v1/inbox`). In SCN-04, `dla.ben-01` posts a signed `claim.offer` to `dla.pat-01`'s inbox. Today that request is terminated by the bridge on `dla.pat-01`'s host and forwarded to the gateway on `127.0.0.1:9471`.

## Problem

Which DLA services may take connections from other machines now that PatLang allows it, and what still has to pass through the transport bridge?

## Options considered

**Option A: Keep every listener on loopback.** No service declares `tcp_allow_incoming()`, and the bridge carries all inbound traffic, as ADR-016 assumed. This is simple, and ADR-016's network-scan check stays as it is. But every federation-only deployment needs a non-PatLang component, even when every byte it carries is already signed and could be sealed end to end. The bridge also remains a component the DLA's audit trail sees only through its own access logs.

**Option B: Let any service listen where it needs to.** Services that serve other machines declare incoming connections and listen directly, and the bridge becomes optional. This removes the bridge, but without a TLS server it would put learners' personal data on the network in plain text. Plain HTTP also cannot serve browsers acceptably. Option B fails the privacy requirements (DLA-DEP-002; ADD chapter 11, section 11.3).

**Option C: Declared incoming listeners for two services, TLS at the bridge, direct delivery only for sealed federation messages.** Only the interaction-service and the federation-gateway may declare `tcp_allow_incoming()`, and only when the deployment configuration names an external port for them. No listener on another address carries personal data unencrypted. Browser traffic keeps the bridge, because only the bridge terminates TLS. The federation-gateway may take peer messages on its own listener once every body it receives is sealed end to end (Volume 7, chapter 4, section 4.8.5). Every service can withdraw the declaration during an incident.

## Decision

The DLA adopts **option C** (ADD chapter 1, constraint C3; ADD chapter 11, section 11.3.1; ADD chapter 12, section 12.3; Volume 7, chapter 4, section 4.8.5).

- **Who may declare.** Only the interaction-service and the federation-gateway may call `tcp_allow_incoming()`. Each calls it only when its deployment configuration names an external port. Every other service listens on `127.0.0.1` with `tcp_listen`.
- **What may arrive unencrypted.** Nothing that carries personal data. Learner, owner and reviewer traffic arrives through the TLS-terminating bridge, which forwards to loopback ports, as before (DLA-DEP-002).
- **Direct federation inbox.** A DLA may advertise a direct inbox (`"sealed_only": true` in its `endpoint`) once PatLang's authenticated-encryption package is in use and every message body to that inbox is sealed, public Claims included. The gateway then enforces the bridge's filtering itself: one `POST` path and two public `GET` documents, a 256 KiB body limit, per-source rate limits before any signature work, and a 10-second request deadline. Until then, inbound federation traffic arrives through the bridge (DLA-FED-003).
- **Withdrawal.** During an incident, the operator's command makes both services call `tcp_disallow_incoming()`. Connections from other machines are refused at once, and loopback connections, including the bridge's and the signals ports, keep working. Both the command and the withdrawal are recorded in the audit trail.
- **ADR-016.** This record replaces ADR-016's first compliance check with check 1 below. The rest of ADR-016 stands: one host, one log, federation in P7.

## Consequences

**Positive.** The decision to be reachable from another machine is written in the source of exactly two services and can be checked mechanically. A federation-only DLA (a reading group's hub on a small server) can run without any non-PatLang component once sealing is in place. Incident response gains a switch that takes effect inside the process, without reconfiguring the bridge or the host firewall.

**Privacy.** No personal data crosses the network unencrypted under any configuration this decision permits. A network observer of a direct inbox sees what a relay sees (Volume 7, chapter 4, section 4.8.3): envelope headers, sizes and timing. Deployments that want to hide which peers write to them keep the bridge.

**Federation.** The `endpoint` object gains the `sealed_only` flag (Volume 7, chapter 4, sections 4.3.1 and 4.8.5). A sender that does not know the flag treats such an inbox as unusable. Switching an inbox between bridged and direct is an owner's configuration change, announced in the public identity document and in the next `peer.hello`.

**Events.** `FederatedMessageReceived` records `transport.via` as `bridge`, `relay` or `direct` (Volume 5, chapter 7). The operator's incident command and the withdrawal it causes are recorded like any other reviewer or operator action.

**Implementation effort.** A build check over service sources; the gateway's request filter (path, size, rate, deadline), about the size of the HTTP parsing it already needs (GAP-04); one configuration key per service; the incident command. The direct inbox itself waits for GAP-08.

**Negative.** Two transport paths for federation have to be tested and kept in step. The gateway takes on denial-of-service filtering that a mature reverse proxy does better. A misconfiguration that names an external port for the interaction-service without the bridge in front would expose plain HTTP; check 3 below exists for that.

**Neutral.** Outbound connections are unchanged: the model-broker-service and the federation-gateway declare `tcp_allow_remote()` and use the TLS client. The fabric is unchanged and still confines DLA services to one host (GAP-03).

## Rejected alternatives

**Option A** was rejected because it keeps a non-PatLang component in deployments that do not need one, and does not use a control the language now provides. It would be reconsidered if the gateway's own filtering proved inadequate under load testing, in which case the bridge would stay in front of every inbox.

**Option B** was rejected because it would put personal data on the network unencrypted. It would be reconsidered only if PatLang gained a TLS server (GAP-02). Even then, the restriction to named services would remain.

## Compliance

1. **Declared listeners only.** A network scan of a running instance shows non-loopback listeners only for the transport bridge and for services whose configuration names an external port, and only the interaction-service and the federation-gateway are ever among them. This replaces ADR-016's check 1.
2. **Declaration confined in source.** The build check finds `tcp_allow_incoming` only in the interaction-service and the federation-gateway, each call guarded by a configured external port (DLA-DEP-002).
3. **No plaintext personal data.** A deployment with an external port configured for the interaction-service fails its start-up check unless the bridge is configured in front of it. A deployment with a direct federation inbox fails its start-up check unless sealing is enabled.
4. **Sealed-only inbox.** A test posts an unsealed body to a direct inbox and confirms that it is rejected before parsing, with nothing recorded but the rejection count.
5. **Withdrawal works.** A test declares incoming, connects from a non-loopback address, issues the incident command, and confirms that the next connection from that address is closed while a loopback connection is accepted (the pattern of PatLang's own scenario for `tcp_disallow_incoming`).

## Related

- **Principles:** AP7 (federation-ready, privacy-preserving), AP9.
- **Requirements areas:** DEP (DLA-DEP-002), FED (DLA-FED-003), PRV.
- **ADRs:** ADR-016 (replaces its compliance check 1), ADR-011 (PatLang networking), ADR-010 (outbound escalation unchanged).
- **Anti-patterns:** ANTI-07 service coupling.

## Notes since acceptance

*2026-12-09.* Confirmed by the owner. Option C keeps personal data off unencrypted connections in every configuration, confines `tcp_allow_incoming()` to two services, and gives an in-process switch for incidents.

Two facts in the Context have since changed:

- PatLang's authenticated encryption is published as the `aead` package (Volume 6, GAP-08, closed), so a direct federation inbox can be built.
- PatLang's `tls` package has a TLS 1.3 server (0.2.6; GAP-02, closed). That is the condition under which the rejected alternatives said option B would be reconsidered.

The owner confirmed option C knowing of the server, and the decision stands:

- The restriction to two named services would remain under any option, as the rejected alternatives already said.
- Each server handshake costs about 3 seconds of computation, with no session resumption (GAP-28). Terminating learners' TLS in the interaction-service would delay every new connection and make floods of connections cheap to send and expensive to serve. The bridge keeps native handshakes, resumption and rate limits.
- PatLang has no HTTP server side (GAP-04).

"Only the bridge terminates TLS" in option C now reads "the bridge terminates TLS". Moving TLS termination into the two services is open question OQ-15 (ADD chapter 14), and would be decided by a new ADR.
