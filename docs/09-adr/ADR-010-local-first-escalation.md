# ADR-010: Local-first operation with logged, consented Claude escalation

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

A DLA holds detailed models of the people it works with: what each learner understands, what they believe wrongly, what they want, how they participate, what they have said in tutorials. Under UK GDPR this is personal data, and some of it (wellbeing disclosures, safeguarding concerns) is in the `sensitive` disclosure class ([Ontology chapter 1, section 1.8](../04-ontology/01-foundations.md)). Sending it to an external service is a disclosure that needs a lawful basis, purpose limitation and, for the DLA's design, the learner's consent.

The DLA also needs to keep working. It is meant to persist for years and operate continuously (AP10). A design whose core depends on an external API inherits that API's outages, price changes, rate limits, terms of service and model retirements. A lecturer's DLA that stops reasoning when a provider changes its pricing or retires a model version has handed its continuity to someone else.

At the same time, local language models are weaker than the strongest hosted ones. A Qwen or Llama model running under Ollama on a workstation extracts Claims from a tutorial transcript adequately, but may struggle to phrase a careful explanation of a subtle point in trust propagation or to judge whether two dense paragraphs from different papers conflict. Claude, reached through Anthropic's API, does these better. There are moments when the stronger model is worth its cost and its disclosure.

PatLang provides `ollama_chat_once(ctx, model, system_prompt, user_content)` in `self_hosting/lib/ollama.patlang` for local calls, and a TLS client sufficient for outbound HTTPS. It has no embeddings call yet, which is a capability gap recorded in Volume 6.

## Problem

Where do the DLA's language-model calls run by default, under what conditions may it use an external model, and how is such use controlled and recorded?

## Options considered

**Option A: cloud-first.** All language-model calls go to the strongest available hosted model. Local models are not used. This gives the best extraction and phrasing quality from the first day and the least local hardware burden.

**Option B: local only.** All calls go to local models; external models are never used. This gives complete control over data and continuity, and the simplest privacy story.

**Option C: local-first, with escalation that is logged, budgeted and consented.** Local models under Ollama handle calls by default. The model broker may escalate a call to Claude when policy conditions hold (task difficulty, low self-trust in the domain combined with a consequential decision, repeated local failure on a prompt contract), only within a budget, only when the disclosure policy permits the call's content to leave the machine, and with every escalation recorded as events.

## Decision

The DLA adopts **option C** ([ADD chapter 10](../02-architecture/10-language-model-integration.md); constraint C6 in [ADD chapter 1, section 1.6](../02-architecture/01-introduction.md)).

- **Local by default.** The model broker routes every call to a local model (Qwen, Llama or another Ollama-hosted model named by the prompt contract) unless escalation applies. The DLA must run every core function with no network access to external services.
- **Escalation conditions** are policy and prompt-contract routing, not code buried in the broker: a task the contract marks as escalation-eligible (large synthesis, complex design), a local attempt that has failed validation twice, or a consequential decision in a domain where self-trust is low ([Ontology chapter 4, section 4.8](../04-ontology/04-trust.md); [ADD chapter 10, section 10.8](../02-architecture/10-language-model-integration.md)).
- **Escalation events.** The broker records `EscalationRequested`, checks disclosure, budget and approval conditions (a reviewer's approval for task classes the owner has marked "approve each time"), records `EscalationApproved` or `EscalationDenied` with the failed condition, and on completion records `EscalationCompleted` with model identifier, token counts, cost and output, alongside `ModelCallCompleted`. The call is an outbound HTTPS connection made with PatLang's TLS client, so it needs no inbound bridge.
- **Disclosure gate.** `personal` content goes to an external model only with the data subject's recorded consent to external processing (`ConsentRecorded`); `sensitive` content is never sent. Inputs are minimised and pseudonymised where possible (learner names replaced by stable pseudonyms, irrelevant personal detail removed). Where consent is absent, the broker either strips the personal content or denies the escalation.
- **Budget.** Escalation spending is budgeted per period; the budget and its consumption are operating-state Claims in the self model.
- **Output status is unchanged.** Escalated output enters as proposals exactly like local output (ADR-009).

## Consequences

**Positive.** The DLA's continuity and its learners' data stay with its owner. When the network is down, the DLA keeps working with local models; when a provider changes terms, only escalation is affected. Where the stronger model is worth it, it is available, and every use is visible to the reviewer with its reason, cost and disclosure basis.

**Storage and events.** Four escalation events plus `ModelCallCompleted` per escalated call; prompt and response text retained for 90 days, metadata indefinitely.

**Trust.** Self-trust drives escalation, so the DLA's record of being wrong in a domain has a concrete consequence. The extraction quality of each model can itself be tracked as method trust, so routing can learn which tasks local models do adequately.

**Privacy.** The strongest privacy property is structural: data that never leaves the machine cannot be disclosed by a third party. Escalation is the only path off the machine for language-model content, and it passes one gate. Consent must be specific to purpose: consent to use Claude for phrasing explanations does not cover sending a learner's history for analysis.

**Interaction.** Local models are slower on modest hardware and weaker at subtle phrasing. Learners may notice the difference between local and escalated responses; the interaction-service does not hide which was used if asked.

**Performance.** The base deployment needs hardware able to run a capable local model at conversational speed: a workstation with a suitable GPU, or acceptance of slower responses on a laptop ([ADD chapter 12](../02-architecture/12-deployment.md)).

**Implementation effort.** Routing rules, consent checks, redaction, budgets and the approval flow add work to the broker. Prompt contracts must be written to work with weaker local models first, which constrains their complexity.

**Negative.** Quality is lower by default than option A would give, and some tasks will be escalated repeatedly, costing money. The lack of a local embeddings call limits similarity-based candidate finding until the gap is closed.

**Neutral.** Escalation is disabled by default and the DLA is complete without it. The phase P4 acceptance criteria go further: with Ollama stopped, all P1 to P3 acceptance criteria still pass and the interaction-service serves template responses ([ADD chapter 13, section 13.6](../02-architecture/13-roadmap.md)), so even local models improve the DLA rather than being a precondition for its state to change. Which external provider is used is broker configuration, not a property of the architecture.

## Rejected alternatives

**Option A** was rejected because it sends learners' data off the machine as a matter of course, makes the DLA's core depend on an external provider's availability and terms, and makes every replay of decisions depend on a model version the DLA does not control. It also contradicts AP9.

**Option B** was rejected because it gives up quality where quality matters and the disclosure is justified, for example phrasing a careful explanation for the DLA's owner from public material. With escalation logged, budgeted and consented, the privacy and continuity benefits of option B are kept for the default path.

## Compliance

1. **Offline test.** With external network access blocked, a test instance must complete a scripted tutorial, an ingestion and a review cycle without errors.
2. **Escalation trail.** Every external call in the broker's log has a matching `EscalationRequested`, `EscalationApproved` and `EscalationCompleted` sequence.
3. **Disclosure gate.** A test escalates a call whose content includes a `personal` element for a learner with no matching consent, and confirms denial or removal of that content; a second test confirms that any call containing a `sensitive` element is always denied.
4. **Budget enforcement.** A test exhausts the escalation budget and confirms subsequent requests are denied.
5. **Single exit.** Grep for external API endpoints outside model-broker-service (and the federation-gateway's own channel) fails the review.

## Related

- **Principles:** AP9 (local-first and auditable), AP8, AP7.
- **Requirements areas:** LMI, PRV, DEP, AUD.
- **ADRs:** ADR-009, ADR-016 (single node first), ADR-011 (PatLang's Ollama client), ADR-017.
- **Anti-patterns:** ANTI-10 LM as decision-maker.
