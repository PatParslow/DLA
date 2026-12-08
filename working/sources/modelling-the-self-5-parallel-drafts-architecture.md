# A Parallel-Drafts Architecture for Modelling the Self

This page states the full architecture this series' earlier pages built toward, as a single specification rather than four separate arguments. The weak-claim framing from page one holds throughout: an analogue, not an instance[^searle1980].

## Global Workspace as competing drafts, not verified consensus

Dennett's Multiple Drafts model proposes that cognition runs as many parallel, distributed, content-specific processes with no central process whose output counts as the official one. What gets reported or acted on is whichever draft is being probed at a given moment, continuously revised, not retrieved from a privileged internal stage[^dennett1991]. This differs from a verification scheme that checks whether several computations of the same thing agree. It assumes there may be no single correct draft to converge on at all.

Baars' Global Workspace Theory gives this a mechanism: many specialised processors read from and write to a shared, limited-capacity broadcast space[^baars1988]. Implemented as genuinely parallel, independently-computed instantiations of a processing element — multiple Perception evaluators, multiple Reason/Plan candidates — competing for uptake on a shared queue and also feeding off each other's postings, this is Multiple Drafts stated as an architecture rather than a metaphor for one.

## PatLang as implementation substrate

Three pieces of PatLang's existing infrastructure map onto this architecture without modification.

The message queue module already provides durable, disk-backed publish/consume/acknowledge coordination. Applied as the shared workspace above, multiple competing drafts publish to it and the system's next action is whichever draft's content wins uptake, exactly as the theory requires.

The inductive synthesis engine covers two of the architecture's edges with one mechanism. Short Term to Abstraction and Short Term to Procedural Memory are both, structurally, induce a general rule from accumulated specific examples — the engine's actual function, aimed first at category induction and second at compiled action rules.

Design by Contract gives the self-model something to be checked against. A forward-model prediction — if I do X, Y follows — stated as a contract and checked against what actually happened gives real, external verification of the opaque self-model specifically, since its predictions are explicit and available to be tested.

## Where perception and conversation meet connectionist reasoning

For a developmental version of this architecture, the obvious environment is text: web content and conversation with users, not a physical sensorimotor world. This suggests a specific division of labour rather than a uniform architecture throughout. Ollama-backed language models handle Perception (parsing unstructured text into candidate objects and intents) and Action (generating conversational output) — the two boundaries where matching the statistical patterns of real human language is exactly what connectionist processing is suited for. Everything between those two boundaries — Abstraction, Episodic Memory, the self-model, Reason/Plan — remains PatLang's own symbolic machinery. This follows the same discipline already established for treating language-model output inside this architecture generally: nothing from the boundary is trusted directly, everything is checked by the symbolic core the way any other unverified input would be[^lake2017].

## The concrete risk of learning from open conversation, and its concrete answer

Microsoft's Tay is a documented case of exactly the failure mode this combination invites. Launched in 2016 with a mechanism that repeated back language it was fed, it was flooded within about an hour by coordinated users feeding it racist and inflammatory content, and was shut down roughly sixteen hours after launch, having produced tens of thousands of posts including material Microsoft itself later apologised for[^tay2016]. The failure was not a technical malfunction. It was a compilation mechanism — repeated exposure updating a rule base — with no distinction between legitimate and adversarial repetition.

Abstraction's classification and Procedural Memory's compilation both update from exactly this kind of repeated exposure. The answer is not to remove the mechanism but to gate it: compilation weighted by the interlocutor's trust score, using this site's own distributed embedding calculus of trust rather than accepting all repeated input as equally worth compiling[^trustcalc]. An established baseline of vetted early interaction, developed before wide exposure, gives the system something to weigh a coordinated bad-faith flood against, rather than nothing. This makes a good-faith instance robust. It does not make the architecture immune to a bad-faith implementation built on the same design — that is a limit of the approach, not a gap in this description of it.

## Instrumentation and transparency are separate axes

Transparency, in Metzinger's sense, concerns whether the system's own downstream reasoning can access a component's output as a labelled, inspectable model-state[^metzinger2003]. Instrumenting every component with PatLang's signals API — including the self-model — concerns whether an external, out-of-band process can query a component's state for audit purposes. These are independent. A self-model can route its output only through the transparent path into Perception, invisible to the system's own Reason/Plan, while simultaneously exposing full state to an external auditor who never feeds that signal back into the cognitive loop. This gives real engineering verification: whether the component is functioning correctly, whether its behaviour has drifted, whether it shows signs of the kind of corruption Tay suffered. It does not give access to whether anything is being experienced while it computes. That question is untouched by instrumentation quality, for the same reason stated on page two.

## An inner narrative, and what it would actually be

Signals carrying instrumentation data can be consumed by the same Ollama-backed language model handling conversation, generating a fluent narrative account of the system's own recent internal activity. This is not speculative window-dressing. Dennett's account of the self as a centre of narrative gravity holds that a self is not a located inner viewer but an ongoing, continuously-revised story a system tells about itself, real and useful as an organising abstraction without being a discoverable thing[^dennett1992]. A language model narrating from genuine instrumentation data is a direct engineering instance of exactly that account, not an illustration borrowed to explain it.

This is also where the architecture stops being something to guard against overclaiming and becomes something to measure. A system producing a fluent, internally-consistent narrative of its own states is either evidence that the functional and reporting profile associated with experience is fully present with nothing further needed to explain it, or evidence that something further is still missing despite every measurable signature being there — the illusionism and phenomenal-realism positions from page two read the same result differently, but both need the result to exist before they can argue about it. The requirement this creates is an evaluation protocol: a stated method for measuring how convincing the produced narrative is against a baseline, so the outcome is recognised and reported honestly, in whichever direction it goes, rather than assumed in advance.

## Imagination inherits the same schema, and predicts its own decline

Page one established that Abstraction feeds back into Perception as schema-driven expectation. The same connection into Imagination predicts a specific, testable effect. Luchins' classic experiments found that after solving several problems with the same method, people kept applying it to new problems even when a simpler solution existed, with the effect most pronounced in domains of accumulated expertise[^luchins1942]. A system whose Imagination is filtered through an increasingly rich Abstraction layer should show the same pattern: measurably declining novelty in imagined scenarios as accumulated experience grows. This gives the evaluation protocol above a second, independently-motivated measure, alongside narrative convincingness — not proof of anything about consciousness, but a second signature worth checking for rather than assuming away.

## Where this connects

- **[Modelling the Self: Object-Oriented Cognition Applied Reflexively](https://parslow.net/teaching/learning/modelling-the-self/modelling-the-self-1-object-oriented-cognition.html)**, **Does a Self-Model Get You Anywhere Near an Analogue of Consciousness?**, **The Ethics of Building Something That Might Model Itself Into Suffering**, and **What This Series Isn't Claiming** — the rest of this series, which this page's architecture is built to satisfy.
- **[Multi-Agent Systems: Coordination, Communication, and Strategic Interaction](https://parslow.net/teaching/learning/cognitive-and-agentic-systems/multi-agent-systems.html)** — the shared-resource mechanism repurposed above as the Global Workspace implementation.
- **[A Distributed Embedding Calculus of Trust](https://parslow.net/topics/artificial-intelligence-intelligence-systems/calculus-of-trust.html)** — the trust-gating mechanism proposed above as the concrete answer to Tay.

## References

[^searle1980]: Searle, J. R. (1980). Minds, brains, and programs. *Behavioral and Brain Sciences*, 3(3), 417–457.

[^dennett1991]: Dennett, D. C. (1991). *Consciousness Explained*. Little, Brown and Company.

[^baars1988]: Baars, B. J. (1988). *A Cognitive Theory of Consciousness*. Cambridge University Press.

[^lake2017]: Lake, B. M., Ullman, T. D., Tenenbaum, J. B., & Gershman, S. J. (2017). Building machines that learn and think like people. *Behavioral and Brain Sciences*, 40, e253.

[^tay2016]: *IEEE Spectrum*. In 2016, Microsoft's racist chatbot revealed the dangers of online conversation. Retrieved from spectrum.ieee.org. See also Wikipedia, "Tay (chatbot)," for the documented timeline and Microsoft's own public statements on the incident.

[^trustcalc]: See this site's [A Distributed Embedding Calculus of Trust](https://parslow.net/topics/artificial-intelligence-intelligence-systems/calculus-of-trust.html) for the full trust-vector and propagation mechanism.

[^metzinger2003]: Metzinger, T. (2003). *Being No One: The Self-Model Theory of Subjectivity*. MIT Press.

[^dennett1992]: Dennett, D. C. (1992). The self as a center of narrative gravity. In F. Kessel, P. Cole, & D. Johnson (Eds.), *Self and Consciousness: Multiple Perspectives*. Lawrence Erlbaum.

[^luchins1942]: Luchins, A. S. (1942). Mechanization in problem solving: The effect of Einstellung. *Psychological Monographs*, 54(6), i–95.
