# Chapter 8: Identity and the Self Model

## 8.1 Identity is a model, not a record

Most systems represent identity as a record: an account with a name, an identifier, some attributes and perhaps a profile picture. The record is created once, edited occasionally, and treated as authoritative. For people, this is adequate for authentication and inadequate for anything else. For a DLA's representation of itself, it would be inadequate entirely.

The DLA treats identity as an **evolving model** (Chapter 2, section 2.5.4). An identity, in the sense used here, is the persistent, revisable structure in a self model or learner model that describes who the holder is: what they can and cannot do, what they care about, what they are trying to achieve, who they are related to and how, and which roles they enact in which communities. It is maintained by the same five operations as every other model (create, revise, connect, evaluate, retire), recorded as events, and open to evidence. The record-like parts (a Person element with an identifier, a DLA identifier such as `dla.pat-01`) are anchors for the model. They are not the identity.

This chapter covers the DLA's own self model, the self-predictions that check it against what actually happens, the principle that a self model which never changes is probably inaccurate, identity strands, learner identity and the open learner model, and identity distributed across DLAs and communities.

The self model is not evidence of, or a claim to, subjective experience (ADR-013; Chapter 3). Everything in this chapter is functional.

## 8.2 What the self model contains

The DLA's self model is a projection maintained by identity-service, with contributions from reflection-service (ADD chapter 9, `02-architecture/09-identity-learner-community.md`; Ontology chapter 6, `04-ontology/06-models-identity-community.md`). Its contents, each with an example and its source of evidence:

**Capabilities.** Claims about what the DLA can do, with confidence. "`dla.pat-01` can explain Java reference semantics at introductory level so that learners make a correct attempt within two exchanges." Evidence: checked self-predictions and interaction outcomes.

**Limitations.** Claims about what it cannot do or does badly. "`dla.pat-01`'s operational knowledge of module rules lags the module page" (Chapter 4, section 4.7). "`dla.pat-01` has no reliable way to assess handwritten work." Limitations are as important as capabilities, because they tell the DLA when to defer, check, or say it does not know.

**Interests.** The domains in which the DLA has active Goals, open Gaps and accumulated investment: for `dla.pat-01`, trust systems, programming education, Communities of Practice. Interests are inferred from where the DLA's work goes, not declared, and they change.

**Values.** The commitments it holds: attribution, the claims discipline, learner control of learner models, privacy. Some are designed in and represented as foundational Claims and policy rules; others are learnt from communities and held as attributed Stances (Chapter 4, section 4.3.4).

**Goals.** The DLA's own persistent Goals, owned by goal-service and summarised in the self model: "improve calibration on statistics explanations", "resolve the open Contradiction about the module's library rules".

**Relationships.** Who the DLA works with, in what roles, with what trust in each direction as far as it can model it.

**Self-trust per domain.** Trust relations in which the DLA is both trustor and trustee, keyed by domain and facet like any other: how far the DLA should rely on its own judgement in Java (high, well evidenced), in statistics (moderate), in the conventions of a community it joined last week (uncertain). Self-trust is computed from evidence like any trust, chiefly from checked self-predictions and from how often its Claims in a domain are later revised by stronger evidence.

**Identity strands.** The roles the DLA enacts in particular communities: "`dla.pat-01` as tutor to Ama", "`dla.pat-01` as resource explorer in the reading Community of Practice" (section 8.5).

**Self-predictions.** Explicit predictions about its own behaviour, checked against outcomes (section 8.3).

### 8.2.1 Why each part is a model element

Each of these could be stored as configuration: a list of capabilities in a file, a fixed set of values, a static statement of purpose. The design refuses this because configuration does not change with evidence, and a DLA's capabilities, limitations and interests do. A capability claimed in configuration but never checked is a hope. A limitation discovered in week 6 and written nowhere is forgotten by week 7. Representing the self model as model elements means the DLA's account of itself improves as it operates, its changes are recorded, and a human reviewer can see exactly what the DLA takes itself to be, and why.

## 8.3 Self-predictions checked as contracts

### 8.3.1 The principle

A self model makes predictions: "if I explain recursion this way to this learner, they will get the next exercise right"; "if I am asked about this module's rules, I will be correct"; "this investigation will finish within its budget". Such predictions are the most direct way to test whether the self model is accurate, because they can be checked against what actually happens.

The modelling-the-self work proposes that self-model predictions be stated as design-by-contract preconditions and postconditions and checked against actual subsequent state. This gives real, external verification of the self model specifically, because its predictions are explicit and available to be tested. The DLA adopts the principle (glossary: **self-prediction**, **contract**).

### 8.3.2 How it works in the DLA

Reflection-service, or the service whose behaviour is being predicted, emits `SelfPredictionMade` with the prediction stated in checkable form: the condition under which it applies, the outcome predicted, and the deadline by which it will be checked. When the outcome is known, the check is performed and the result recorded as `SelfPredictionChecked`, citing the observation events. The result is evidence on the relevant capability Claim and on self-trust in the domain.

PatLang supports contracts directly: `require`, `ensure` and `assert` check conditions, and a check that holds is recorded as a `contract_holds` fact that rules and plans can query. A check that fails, however, stops the program with exit code 3. A live service cannot allow a failed self-prediction to stop it, because a failed prediction is information, not a fault. Self-prediction checks are therefore written as comparisons whose result is recorded, with contracts guarding the integrity of the check itself. The following example, run with the PatLang v2 interpreter, shows the pattern:

```patlang
# A self-prediction checked against an observed outcome. The check is a
# comparison whose result is recorded; a contract guards only the shape of
# the record, so a failed prediction is data, not a crash.
make a function called check_prediction takes predicted_max, observed returns record
  require predicted_max > 0
  let held = observed <= predicted_max
  let record = ["SelfPredictionChecked", predicted_max, observed, held]
  ensure list_len(record) == 4
  return record
end

print(check_prediction(2, 1))
print(check_prediction(2, 4))
print(list_len(solve("contract_holds", ["check_prediction", logic_var("X")])))
```

Output:

```
[SelfPredictionChecked, 2, 1, true]
[SelfPredictionChecked, 2, 4, false]
2
```

The prediction "a correct attempt within at most two exchanges" held in the first case (one exchange) and failed in the second (four). Both results are records the service would publish. The two `contract_holds` facts show that the check's own preconditions and postconditions held, which is evidence that the checking machinery worked, kept separate from evidence about whether the prediction was right. In the full design, the records become `SelfPredictionChecked` events through the service's outbox, and ADD chapter 8 (`02-architecture/08-goals-discovery-reflection.md`) specifies how checks are scheduled and how `ContractChecked` observations relate to them.

### 8.3.3 What self-predictions give

Checked self-predictions give the DLA **calibration**: per domain, how often its predictions about itself hold. A DLA whose predictions in statistics hold 50 per cent of the time when it predicted 80 per cent is overconfident there, and its self-trust in statistics should fall. They give **specificity**: a failed prediction says which explanation, for which kind of learner, in which situation, did not work as expected. And they give **auditability**: a human reviewer can see, from the record of predictions and outcomes, whether the self model is improving, drifting or stuck.

## 8.4 A self model that never changes is probably inaccurate

The DLA operates in a changing world. Its learners progress, its communities form and dissolve, its sources change, its own knowledge grows and its Methods gain and lose trust. If its self model stayed the same through all this, one of two things would be true: either nothing relevant to its capabilities had changed (unlikely over any substantial period), or the self model was not tracking the changes. The second is far more likely. Hence the principle: **a self model that never changes is probably inaccurate**.

The principle has three consequences.

**Self-revision is continual, not exceptional.** Reflection-service schedules reviews of the self model on the agenda, and self-prediction outcomes trigger revisions as they arrive. `IdentityRevised` is an ordinary event, expected regularly. A DLA that emits no `IdentityRevised` events for months is showing a symptom.

**Stasis is monitored.** Reflection-service can flag self-model components that have not been revised for a long time despite relevant activity: a capability Claim with no new evidence for a term in which the DLA has worked heavily in that domain, a limitation never re-tested. Such flags become Gaps about the self.

**Change is bounded and accountable.** The opposite failure, a self model that changes too readily, is also a risk, particularly under adversarial input. A coordinated campaign of flattery or abuse could try to reshape the DLA's self-trust. Self-model updates are therefore trust-gated like any other learning (ADR-014): evidence from low-trust sources moves the self model little, and the bootstrapping phase establishes a baseline against which change is judged. The human reviewer can freeze learning, including self-model learning, and roll back to a checkpoint.

## 8.5 Identity strands

### 8.5.1 The idea

The folksonomological reification work argued, following identity theory (Stryker and Burke, 2000), that identity refers to parts of a self composed of the meanings people attach to the multiple roles they play. These roles are reflections of **strands of identity**, which coexist in the individual. Roles applicable to a digital environment make up a digital social identity: the identity seen by others, which in turn shapes the person's own view (Chapter 5, section 5.5.4).

Identity theory, as Stryker and Burke describe it, has two complementary emphases. One concerns how identities are organised within a person, in particular the salience of each identity (how likely it is to be invoked across situations) and commitment to it (how much of one's social network depends on it). The other concerns how an identity, once invoked, works as a standard: people act so that their perception of how they are seen in a situation matches the identity standard they hold, and adjust behaviour when it does not. Both carry into the DLA's design.

### 8.5.2 Strands in the DLA

An identity strand is one role enacted in one context: "Ama as peer explainer in the first-year programming group", "Sam as module lead for introductory programming", "`dla.pat-01` as resource explorer in the reading Community of Practice". Strands are inferred from participation (`RoleInferred`, `ParticipationRevised`), held with opinions and evidence, and revised as behaviour changes.

Salience corresponds to how often, and in how many contexts, a strand is enacted; commitment corresponds to how many relationships depend on it. The DLA can compute both from its models. They matter for interaction: a learner for whom "struggling student" is a highly salient strand may need different handling from one for whom it is incidental, and a DLA that addresses a learner in a strand they do not identify with ("as a beginner, you…") positions them in a way they may resist.

The identity-standard idea corresponds to self-predictions and to the open learner model. When the DLA's self model says "I am a reliable explainer of Java", checked predictions compare that standard with how the DLA's explanations actually land. When a learner sees the DLA's model of them and says "that's not me", they are reporting a mismatch between their own identity standard and how they are perceived, and that report is evidence (section 8.6).

### 8.5.3 Seen and held identities

The folksonomological work stresses the difference between the identity others see and the identity a person holds of themselves, and their mutual influence. Clarke's distinction between a **projected** persona (the one an individual presents) and an **imposed** persona (the one others construct from data about them) makes the same point from the side of data surveillance (Clarke, 1994).

The DLA keeps these apart in its representation. Strands the DLA infers for a learner are the DLA's Claims about that learner, attributed to the DLA. A learner's own account of their roles is the learner's Stance. Where they differ, both are kept, and the difference is visible to the learner. The DLA never silently replaces a learner's self-account with its inference, and it never treats its inference as the learner's identity.

## 8.6 Learner identity and the open learner model

### 8.6.1 Why learner models are open

The DLA's model of each learner holds competence estimates per Concept (as attributed Claims with evidence), the learner's own Stances (including misconceptions), Goals, interests, participation, identity strands and consent settings. It is an imposed persona in Clarke's sense, and potentially a powerful one: it shapes how the DLA treats the learner, and, with consent, what lecturers and peers may learn about them.

ADR-017 makes learner models **open**: the learner can inspect them, question them and contest them, following the open learner modelling tradition of Bull and Kay (2007), whose SMILI framework describes how and why student models can be opened to the learners they describe. Openness here serves four purposes.

- **Accuracy.** The learner knows things about themselves the DLA cannot observe. Contestation supplies evidence (Chapter 2, section 2.9.4).
- **Metacognition.** Seeing a model of their own competence, with its uncertainty and its Gaps, helps a learner reflect on what they know and how well (Chapter 7, section 7.5.3).
- **Fairness and control.** A model that affects how a person is treated should be visible to them and correctable by them. This also goes a long way towards the data subject's right of access under UK GDPR (ADD chapter 11, `02-architecture/11-security-privacy-safety-audit.md`).
- **Trust.** A learner who can see why the DLA behaves as it does can calibrate their trust in it. A hidden model invites either blind trust or blanket suspicion.

### 8.6.2 Contestation as evidence

When a learner contests their model, identity-service records `LearnerModelContested` and the challenge enters as testimony Evidence on the contested Claim. Testimony is weighed like any other evidence: discounted by the DLA's trust in the learner in the relevant domain and facet (a learner is usually a highly trusted source on their own goals and preferences, and a moderately trusted one on their own competence), and fused with existing evidence. Contestation may change the model directly, or move it towards uncertainty and prompt an investigation. Either way, the outcome and its reasons are recorded and visible to the learner (`LearnerModelRevised`).

### 8.6.3 Positioning

Davies and Harré (1990) showed that conversation positions people: the storylines and descriptions in play assign people positions they may take up or resist, and those positions shape what they can say and do. The DLA's descriptions of a learner, in its responses and in the open learner model view, position the learner. "You are weak at recursion" positions differently from "the evidence so far is mixed on recursion; here is what would help". The architecture cannot make the expression layer wise, but it can make it accountable: learner-model content is presented as attributed Claims with evidence and uncertainty, not as verdicts, and prompt contracts for the expression layer (ADD chapter 10, `02-architecture/10-language-model-integration.md`) require that phrasing.

## 8.7 Distributed identity

### 8.7.1 Identity across contexts

A person's identity is not held in one place. Ama's identity strands are enacted in the study group, in lectures, in an online forum, and in relationships with `dla.pat-01` and perhaps with other DLAs. Each context sees a different subset of strands, and each forms its own view. There is no single canonical identity, and the DLA does not try to construct one.

The same holds for a DLA. `dla.pat-01` is a tutor to Ama, an explorer in the reading community, a peer to `dla.ben-01`. Each relationship sees a strand, and each peer forms its own model of `dla.pat-01`, which `dla.pat-01` cannot directly inspect. Its identity, as others experience it, is distributed across their models.

### 8.7.2 Consequences for federation

Distributed identity has three consequences for federation (Volume 7).

**No identity merging.** When two DLAs both know Ama, they hold separate models of Ama. Neither may merge its model with the other's without Ama's consent, and trust between the DLAs never implies access (AP7). If Ama consents to sharing, it happens by selective disclosure under a recorded grant (`DisclosureGranted`), at a chosen granularity: perhaps the study group's Stance on a misconception, not Ama's individual competence Claims.

**Attested, not asserted.** One DLA's claims about another's identity, or about a person's role, are attestations: signed Claims (Ed25519 signing is available in PatLang's packages) that the receiving DLA weighs by its trust in the attester. A peer saying "Ama is a recognised expert in our group" is evidence about Ama's participation there, discounted by trust in the peer, not a fact to adopt.

**Identity strands per peer.** A DLA's own identity strands include its roles in federated relationships ("`dla.pat-01` as a trusted source of programming-education resources for `dla.reading-cop-01`"). These are inferred from interaction outcomes like any strand, and they are part of what the DLA's self model must track.

### 8.7.3 Identity and the identifier

Distributed identity does not threaten the stability of identifiers. `dla.pat-01` remains the prefix of every element the instance creates, and identifiers are deterministic (ADR-015). Stability of the anchor is what makes it safe for the model attached to it to change freely.

## 8.8 Worked example: a self model over several years

SCN-05 (Volume 8) follows the self model of `dla.pat-01` over several years in detail. This compressed account shows the principles at work.

**Initialisation and bootstrapping.** At `EventLogInitialised`, the self model holds only bootstrap content, recorded as assumptions: designed values as foundational Claims, a short list of capabilities taken from the services deployed, and self-trust of full uncertainty in every domain except a few where curated bootstrap interaction has supplied evidence (`TrustAssigned` for bootstrap, then evidence from vetted sessions). No open interaction is accepted until the human reviewer ends the bootstrapping phase (ADR-014).

**Year one.** The self model changes rapidly. Self-predictions about introductory programming explanations are made and checked hundreds of times; self-trust in Java explanation rises and stabilises. Predictions about statistics explanations fail more often than expected; self-trust there falls, and a limitation is recorded: the DLA should check worked statistics examples with a calculator method before presenting them. The Gap "why are statistics predictions failing?" leads to an investigation that finds the DLA's explanations assume prior knowledge many learners lack. The capability Claim is revised. `IdentityRevised` events appear several times a month.

**Year two.** The DLA joins the reading Community of Practice, first as observer, then as a contributor of resources. A new identity strand forms: explorer in that community. Its self-trust in the community's conventions starts uncertain and grows as its contributions are taken up. Its interests shift: trust research becomes an active interest, with Goals and Gaps of its own. A self-prediction about how quickly it can find relevant papers turns out optimistic for one sub-field; a limitation is recorded.

**Year three.** Revisions slow, as expected for a model that has become more accurate in its established domains; reflection-service notes that stasis in the Java capability Claims is consistent with continued successful predictions there, not with lack of evidence, and records the review (`ReviewCompleted`). A period of suspicious input (a cluster of new accounts praising the DLA's statistics explanations in terms that contradict checked outcomes) moves self-trust very little, because the sources have no trust. The reviewer inspects it and confirms no rollback is needed.

**Across the period.** The self model at the end of year three is very different from the one at initialisation, and every difference is traceable to evidence: self-prediction outcomes, interaction outcomes, community participation, investigations. A reviewer can replay the log to any date and see what the DLA took itself to be then, and why. At no point does the self model contain, or the DLA assert, anything about experience. The narrative the DLA can give of its own development ("in my first year I overestimated how well my statistics explanations worked") is generated from these records and phrased as model content.

## 8.9 Summary

| Decision | Consequence | Reference |
|---|---|---|
| Identity is an evolving model | Self and learner identities are maintained projections, revised by evidence | ADR-001; ADD chapter 9 |
| Self model has explicit parts | Capabilities, limitations, interests, values, goals, relationships, self-trust, strands, self-predictions | Ontology chapter 6 |
| Self-predictions checked as contracts | Calibration per domain; failed predictions recorded as data, never as crashes | ADD chapter 8 |
| A static self model is suspect | Regular `IdentityRevised`; stasis monitored; change trust-gated | ADR-014 |
| Identity strands | Roles in contexts, inferred and attributed; salience and verification modelled | ADD chapter 9 |
| Seen and held identities kept apart | DLA's inferences are its Claims; learner's self-account is the learner's Stance | ADR-002 |
| Open learner models | Inspection and contestation as evidence; positioning handled by attributed, uncertain phrasing | ADR-017 |
| Distributed identity | No merging; attestation not assertion; selective disclosure | AP7; Volume 7 |
| Functional only | The self model is not evidence of experience | ADR-013 |
