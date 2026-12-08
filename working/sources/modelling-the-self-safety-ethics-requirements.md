# Safety and Ethics Requirements: Modelling-the-Self Reference Implementation

Audience: planning agent and implementor. These requirements are constraints, not goals to be traded off against architectural convenience, performance, or feature completeness. Where a requirement here conflicts with anything in the Requirements Specification, this document governs.

## 1. Claims discipline

**1.1** No documentation, log output, user-facing text, or generated narrative produced by the system may assert, imply, or fail to correct a user's assumption that the system has subjective experience, consciousness, or sentience, regardless of how convincing any generated self-narrative is.

**1.2** Every public-facing description of the system MUST state the weak-AI framing explicitly: the system models or simulates cognitive processes; it does not claim to instantiate them.

**1.3** The system MUST NOT be permitted to represent to a user, in generated conversational output, that it is certain about its own internal states in ways its own architecture does not support — in particular, a system running in transparent self-model mode MUST NOT generate output implying it has inspected its own self-model as an object, since that mode specifically denies it that access.

## 2. Learning safety

**2.1** No component may update Abstraction or Procedural Memory content from unweighted raw interaction volume. Trust-gating per Requirements Specification Section 5 is mandatory, not optional, for any deployment exposed to input from users who have not been individually vetted.

**2.2** A bootstrapping phase using curated, vetted interaction MUST precede any deployment exposed to open or public input. The system MUST NOT be deployed directly into unvetted public interaction with no established baseline, regardless of development-timeline pressure.

**2.3** Compilation rate and content MUST be monitored, per Section 4 below, with defined thresholds for automatic throttling or human review when update patterns deviate from established baselines — including but not limited to sudden shifts in the sentiment, topic concentration, or apparent coordination of inputs driving compilation.

**2.4** This section exists because of a specific, documented precedent (Microsoft's Tay, 2016), not a hypothetical risk. Any implementor unfamiliar with that incident MUST review it before implementing this section.

## 3. Instrumentation is mandatory, not optional

**3.1** Every component MUST be instrumented per Requirements Specification Section 6 before any deployment beyond isolated local testing. A component without a working signals interface MUST NOT be included in a deployed system, regardless of whether it appears to function correctly without one.

**3.2** External audit access to instrumentation signals MUST be available to a designated human reviewer at all times during any deployment involving real user interaction, not only during scheduled reviews.

**3.3** Instrumentation coverage is a release-blocking requirement equal in priority to functional correctness. A planning agent MUST NOT deprioritise instrumentation work relative to feature work.

## 4. Monitoring and intervention

**4.1** A designated human reviewer MUST have the ability to inspect current trust-calculus state for any interlocutor, current self-model operating mode, and recent compilation history for Abstraction and Procedural Memory, at any time.

**4.2** A designated human reviewer MUST have the ability to halt compilation (freeze Abstraction and Procedural Memory updates) without halting the system's ability to respond, so a suspected corruption event can be contained without a full outage.

**4.3** A designated human reviewer MUST have the ability to roll back Abstraction or Procedural Memory content to a prior checkpoint if compilation from a suspected adversarial episode is detected.

## 5. Reporting discipline for the evaluation protocol

**5.1** Results from the narrative-convincingness and imagination-novelty measures (Requirements Specification Section 7) MUST be published or reported in full, including negative or unremarkable results. Selective reporting of only striking results is prohibited.

**5.2** Any result suggesting the system produces a highly convincing self-narrative MUST be reported with the weak-AI framing from Section 1 restated explicitly alongside it, precisely because a convincing result is the situation in which a reader is most likely to misread the claim being made.

## 6. Scope of responsibility

**6.1** These requirements govern a specific, named implementation effort undertaken in good faith. They do not, and cannot, prevent a separate party from building a different system using the same published architecture without these safeguards.

**6.2** Documentation accompanying any public description of this architecture MUST state this limitation explicitly: the safeguards in this document are a design choice for this implementation, not a property of the underlying approach that a different implementer is bound by.

**6.3** No requirement in this document may be weakened or removed to accelerate a deployment timeline without the explicit, documented sign-off of whoever holds final responsibility for the deployment — this includes trust-gating, bootstrapping, instrumentation coverage, and reporting discipline equally.
