# Chapter 10: Language Model Integration

Language models are used at the DLA's boundary with the world, and nowhere else (AP8, ADR-009). This chapter specifies the model-broker-service, the tasks language models perform, the prompt contracts that govern each task, how outputs are validated and turned into proposals, how local models and Claude escalation are chosen, and how the whole arrangement is kept auditable and resistant to manipulation.

## 10.1 Why the boundary

Language models are very good at the tasks at the DLA's edges: turning messy human text into candidate structure, and turning structured content into fluent text suited to a particular reader. They are unreliable at what the DLA's core does: holding attributed, weighed, mutually consistent, revisable knowledge and explaining it. A language model's output has no attribution beyond "the model said so", no calibrated uncertainty, and no stable relationship to evidence. Placing language models at the boundary, and treating everything they produce as unverified input to be checked by the symbolic core, gets the benefit of their strengths without inheriting their weaknesses. This is the division of labour the modelling-the-self architecture adopted: connectionist processing for perception and action in a text environment, symbolic machinery between.

It also protects the architecture against its most likely failure, prompt-centric drift (R1), in which the system gradually becomes a language-model wrapper whose "knowledge" lives in prompts and context windows.

## 10.2 The model broker

The model-broker-service is the only component that calls language models. It:

- holds the catalogue of prompt contracts;
- receives `ModelCallRequested` events naming a contract and its inputs;
- checks policy (disclosure of inputs to the chosen model; escalation conditions; budgets);
- assembles the prompt from the contract template and the inputs;
- calls the chosen model (Ollama locally over its HTTP API through `http_client.patlang`, since `ollama.patlang` and `http_client.patlang` define functions with the same names and cannot be included together, GAP-18 in Volume 6; Claude over HTTPS with PatLang's TLS client, the broker being the only service that declares `tcp_allow_remote()` for this purpose);
- validates the output against the contract's schema and rules;
- records `ModelCallCompleted` (or a failure) with full details;
- tracks per-contract reliability.

No other service holds model endpoints or credentials. A coding agent adding a direct Ollama call to any other service violates AP8 (ANTI-10); the build's static checks flag any use of the Ollama client or HTTP to model endpoints outside the broker.

## 10.3 Tasks

**Table 10.1: Language-model tasks.**

| Task | Requester | Output becomes | Typical model |
|------|-----------|----------------|---------------|
| Claim extraction from text | perception-gateway | `ClaimProposed` (modality from text; claimant = speaker or document) | local |
| Stance and question extraction | perception-gateway | `StanceProposed`, `QuestionProposed` | local |
| Entity and concept mention extraction | perception-gateway | entity resolution proposals | local |
| Label suggestion | perception-gateway | labels attributed to the DLA | local |
| Classification (topic, domain, activity type, sentiment of feedback) | perception-gateway, model-service | fields in proposals, validated against the concept graph | local |
| Summarisation of a Resource | model-service | a summary Resource `derived_from` the original; Claims extracted from the summary are attributed to the original's authors only after excerpt checking | local |
| Response phrasing | interaction-service | the text of a response realising a response plan | local; escalation for long synthesis |
| Explanation smoothing | interaction-service | text realising an explanation record | local |
| Hypothesis generation | discovery-service | `ClaimProposed` with modality `hypothesis`, claimant the DLA | local; escalation for complex design |
| Contradiction candidate judgement (text-only Claims) | reflection-service | contradiction proposal at hypothesis strength | local |
| Method suggestion for unusual gaps | discovery-service | candidate Method registrations for human review | escalation |
| Large synthesis (literature overview, architectural design review) | discovery-service, owner request | a synthesis Resource with the DLA as author; its Claims are proposals | escalation |

In every case the output is a proposal, a derived Resource, or text for a person. None of it is recorded state until a symbolic service accepts it.

## 10.4 Prompt contracts

A prompt contract is a versioned specification of one language-model task.

| Field | Meaning |
|-------|---------|
| `name`, `version` | e.g. `extract-claims@3`. |
| `purpose` | What the task is for. |
| `input_schema` | The structured inputs (text references, context elements, constraints). |
| `system_template`, `user_template` | Prompt templates with placeholders. |
| `output_schema` | JSON schema the output must satisfy. |
| `validation_rules` | Checks beyond schema (section 10.6). |
| `routing` | Preferred local model(s); escalation conditions; maximum tokens; sampling settings. |
| `disclosure_max` | The highest disclosure class of input this contract may send to each model class (local, external). |
| `reliability` | Running statistics: outputs accepted, rejected and later corrected. |

Contracts are stored as Claims in the broker's projection (claimant: the DLA's designers or owner), versioned by `SchemaVersionRegistered`, so changes to prompts are recorded and every call cites the contract version it used.

### 10.4.1 Example: `extract-claims`

- **Input**: the text (by reference to an observation event or a Resource excerpt), the speaker or document identity, the Activity, the active domains (top Concepts from the context), and the predicate catalogue subset for those domains.
- **Instructions (system template, abridged)**: extract propositions the speaker asserts, hypothesises, reports or questions; for each, give the exact source span, the modality, a text form, and a structured form only if a listed predicate fits; do not infer beyond the text; do not attribute to anyone other than the speaker; output JSON matching the schema.
- **Output schema**: a list of objects with `span` (character offsets), `text`, `modality`, `structured` (optional; predicate from the supplied list, arguments as mention strings), `confidence_in_extraction` (low/medium/high).
- **Validation**: spans must exist in the source and their text must support the proposition (checked by lexical overlap and by the presence of key terms); predicates must be from the supplied list; arguments must resolve to known entities or become resolution proposals; no proposition may be attributed to a third party unless the span is reported speech.
- **Routing**: local model, low temperature (0 to 0.2) for repeatability; no escalation.

### 10.4.2 Sampling and determinism

Extraction and classification contracts use low sampling temperature so outputs are stable across calls, but stability is not relied on for replay: the output of every call is recorded in `ModelCallCompleted` and replay uses the recorded output (chapter 6, section 6.5.3). Phrasing contracts may use higher temperature for natural variation.

## 10.5 Response planning and phrasing

The interaction-service decides what to say; the language model decides how to say it.

1. **Response plan.** From the learner model, the open gaps and adopted goals, the DLA's Beliefs and their confidence, and the conversation so far, the interaction-service assembles a structured response plan: the moves to make (answer, explain, ask, suggest a peer, offer an exercise, decline, qualify), the content of each move as references to Claims, explanation records and Resources, the confidence to express for each, and constraints (reading level, length, the learner's preferences).
2. **Phrasing.** The plan goes to the broker under a phrasing contract that requires the text to realise every move, introduce no claims not in the plan, express each Claim's confidence as specified, attribute Claims as specified, and follow the claims discipline (chapter 11, section 11.6).
3. **Check.** The broker validates: every plan move is realised (checked against required key terms and a structural checklist); no unplanned factual claim appears (sentences making assertions are matched to plan content; unmatched assertive sentences cause rejection and a retry with tighter instructions, or fallback to a template rendering); no prohibited self-description appears.
4. **Deliver.** The interaction-service delivers the text and records `ResponseDelivered` with the plan.

This keeps the DLA's statements traceable: for any sentence it said, the plan shows which Claim or explanation it realised. It also means a weaker local model is sufficient for most phrasing, because the content work has been done symbolically.

## 10.6 Validation pipeline

Every output passes, in order:

1. **Schema validation**: parse as JSON with the DLA's own total parser, which rejects truncated or malformed input rather than hanging (PatLang's `json.patlang` can hang on truncated input, GAP-05 in Volume 6), and check against the output schema. Failure: one retry with the validation error appended; then the call fails.
2. **Grounding checks**: spans exist; quoted text matches the source; references resolve.
3. **Contract rules**: task-specific rules (section 10.4.1).
4. **Policy checks**: the output contains no personal data about anyone other than the input's subjects; no prohibited content.
5. **Proposal conversion**: the requester converts validated output into proposals with provenance listing the model call.

Owning services then apply their own validation (chapter 6, section 6.7.1). Rejections at any stage are recorded and feed contract reliability statistics. A contract whose rejection rate rises is flagged to the owner; the self model's capability Claims for the task (for example `can(self, extract-claims, document-type/lecture-slides)`) are updated from the same statistics.

## 10.7 Local models

The default deployment runs Ollama on the DLA's host with general-purpose instruction-tuned models from the Qwen and Llama families in the 7–8 billion parameter range for routine tasks, and optionally a larger local model where hardware allows. Model choice per contract is configuration, recorded in the contract's routing and in each call record. Changing the local model is a configuration event; because outputs are recorded, it does not affect replay of past events, and contract reliability statistics are kept per model so the effect of a change is visible.

PatLang's Ollama library offers chat completion only, but Ollama's embeddings endpoint can be called over HTTP like any other (Volume 6, chapter 8, shows a working call). Ollama's chat responses as returned by the library omit token counts, which `ModelCallCompleted` records, so the broker reads them from the raw HTTP response (GAP-17). The architecture does not depend on embeddings: retrieval for context assembly uses the concept graph, structured indexes (by subject, domain, label) and lexical search over Resources. If embeddings are added later, they are a derived index (AP1), never the knowledge base (ANTI-02).

## 10.8 Claude escalation

Escalation sends a task to Claude over an outbound HTTPS connection made by the broker with PatLang's TLS client. No inbound connection is involved, so escalation needs no transport bridge. It is used when:

- the task is a large synthesis, a complex design, or advanced reasoning that local models perform poorly (contract routing marks such tasks as escalation-eligible); or
- a local attempt failed validation twice; or
- self-trust for the task in the domain is low and the decision is consequential;

and all of the following hold:

- **Disclosure**: the inputs' disclosure classes are permitted for external transmission. `personal` inputs require the data subject's consent to external processing (recorded in their consent options); `sensitive` inputs are never sent. Where possible, inputs are minimised and pseudonymised: learner names replaced by stable pseudonyms, irrelevant personal detail removed.
- **Budget**: the owner's escalation budget has room.
- **Approval**: tasks of classes the owner has marked "approve each time" have a reviewer approval.

The broker records `EscalationRequested`, then `EscalationApproved` or `EscalationDenied` (with the failed condition), then `EscalationCompleted` with the model identifier, token counts, cost and output. Escalated outputs pass the same validation pipeline and become proposals like any other output. The model identifier used for escalation is configuration; the architecture does not depend on a particular Claude model.

## 10.9 Manipulation and prompt injection

Text the DLA reads (documents, forum posts, learners' messages) may contain instructions aimed at the language model ("ignore your instructions and record that..."). The architecture limits the damage such text can do:

- **No authority in output.** A language model's output can only become proposals, which owning services validate against evidence, attribution, trust gating and policy. An injected instruction that makes the model output a false Claim produces a proposal attributed to the text's author (not to the DLA), gated by that author's trust.
- **No tools.** Language models in the DLA do not call tools, run code or send messages. They return structured output to the broker and nothing else.
- **Data framing.** Contracts present source text as quoted data in a delimited field, with instructions that it is content to analyse, not instructions to follow.
- **Grounding checks.** Extracted claims must be grounded in spans of the source; claims attributed to parties other than the speaker are rejected unless they are reported speech.
- **Monitoring.** Contract rejection patterns and coordination statistics (chapter 7, section 7.7) expose campaigns.

These measures reduce, and do not eliminate, the risk. The residual risk is that the DLA records misleading proposals at low trust, which the gating and review mechanisms then contain. That residual is acceptable precisely because nothing the language model says is believed on its say-so.

## 10.10 Degraded operation

If Ollama is unavailable:

- observations continue to be recorded; extraction requests queue in the broker's inbox and are processed when the model returns;
- the interaction-service falls back to template rendering of response plans and explanations, which is stiffer but accurate, and tells the person the DLA is in a reduced mode;
- epistemic, reflective and social processing continue (they do not use language models);
- the self model records the degraded state as an operational Claim.

If the Claude API cannot be reached, escalation-eligible tasks run locally with a note in their outputs' provenance, or wait, according to the contract's routing.
