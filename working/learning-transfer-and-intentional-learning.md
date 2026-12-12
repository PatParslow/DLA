# Learning transfer and intentional learning: notes for the DLA

Planning note, 2026-12-12. Nothing here is a design decision. Items that hold up go into the suite through the normal routes: a gap or open question, a new ADR where an accepted decision changes, or rationale and Method content.

## Origin

The parslow.net page *Learning That Transfers* (`topics/knowledge-half-life/learning-that-transfers.html`) summarises four frameworks for transfer: high-road and low-road transfer (Salomon and Perkins), preparation for future learning (Bransford and Schwartz), structure-mapping (Gentner), and schemas with rapid assimilation (Tse et al.). It also covers four techniques that build transfer: contrasting cases, productive failure, analogical comparison and self-explanation. A follow-up discussion asked how these could improve LLM training. The answer was that the unit of learning should be the whole system, not the model's weights: the model together with the framework it operates in, its memory, its goals and its checks. The DLA specifies such a system.

The page's citations were checked against Crossref and can be reused here:

- Gick, M. L., & Holyoak, K. J. (1983). Schema induction and analogical transfer. *Cognitive Psychology*, 15(1), 1–38. doi:10.1016/0010-0285(83)90002-6
- Salomon, G., & Perkins, D. N. (1989). Rocky roads to transfer. *Educational Psychologist*, 24(2), 113–142. doi:10.1207/s15326985ep2402_1
- Bransford, J. D., & Schwartz, D. L. (1999). Rethinking transfer. *Review of Research in Education*, 24, 61–100. doi:10.2307/1167267
- Schwartz, D. L., & Martin, T. (2004). Inventing to prepare for future learning. *Cognition and Instruction*, 22(2), 129–184. doi:10.1207/s1532690xci2202_1
- Chi, M. T. H., Feltovich, P. J., & Glaser, R. (1981). Categorization and representation of physics problems by experts and novices. *Cognitive Science*, 5(2), 121–152. doi:10.1207/s15516709cog0502_2
- Gentner, D. (1983). Structure-mapping: A theoretical framework for analogy. *Cognitive Science*, 7(2), 155–170. doi:10.1016/S0364-0213(83)80009-3
- Tse, D., Langston, R. F., Kakeyama, M., Bethus, I., Spooner, P. A., Wood, E. R., Witter, M. P., & Morris, R. G. M. (2007). Schemas and memory consolidation. *Science*, 316(5821), 76–82. doi:10.1126/science.1135935
- Kapur, M. (2008). Productive failure. *Cognition and Instruction*, 26(3), 379–424. doi:10.1080/07370000802212669
- Sinha, T., & Kapur, M. (2021). When problem solving followed by instruction works. *Review of Educational Research*, 91(5), 761–798. doi:10.3102/00346543211019105
- Gentner, D., Loewenstein, J., & Thompson, L. (2003). Learning and transfer: A general role for analogical encoding. *Journal of Educational Psychology*, 95(2), 393–408. doi:10.1037/0022-0663.95.2.393
- Chi, M. T. H., de Leeuw, N., Chiu, M.-H., & LaVancher, C. (1994). Eliciting self-explanations improves understanding. *Cognitive Science*, 18(3), 439–477. doi:10.1016/0364-0213(94)90016-7

Not yet verified for the suite: McClelland, McNaughton and O'Reilly (1995) on complementary learning systems, and Gekhman et al. (2024) on fine-tuning on new knowledge and hallucination. Check them before they are cited.

## What the DLA already has

- **A drive to learn.** The goal engine, the agenda, and gaps held as knowledge that support curiosity (Rationale chapter 7, section 7.5). The model-centric thesis (Rationale chapter 2, section 2.6) is the system-level answer to the "stochastic parrot" objection. ANTI-01 (chatbot drift) and ANTI-10 (language model as decision-maker) rule out the system becoming a parrot, because language models only propose.
- **Consolidation.** Knowledge moves from ephemeral to operational to foundational, with a different decay rate for each tier, a nightly sweep, and demanding entry conditions for foundational (Ontology chapter 7, section 7.9; DLA-EPI-020, DLA-REF-015). This is consolidation in the sense of complementary learning systems.
- **Productive failure, for the DLA itself.** Misconceptions are first-class learner Stances (Rationale 7.3.2). A wrong self-prediction is recorded as an outcome to learn from, not a fault (ADD 8.4.4). Methods earn trust from their outcomes (Rationale 7.7).
- **Self-explanation and connection.** Connect is one of the five model-maintenance operations (Rationale 2.2.3). Self-predictions make the self-model falsifiable (ADD 8.4.4).
- **Retrieval stays in its place.** ANTI-02 (vector-store centrism): similarity is not support, and retrieval may only supply candidate evidence for proposals.

## Candidate additions

1. **Consolidation review ordered by fit to existing structure.** Tse et al. found that rats with a well-learned schema learned new associations consistent with it after a single trial, and those memories became independent of the hippocampus within about two days, much faster than usual. The DLA's foundational entry conditions concern confidence, source independence and stability, not fit with what is already connected. Proposal: a measure of fit to connected Claims raises the review priority of a candidate. A candidate that does not fit and has support opens an investigation into revising the connected structure (accommodation), instead of only decaying.
   - Fit changes the order of review, never the entry bar. Lowering the bar for material that fits would entrench confirmation bias, which trust gating exists to prevent.
   - Route: new ADR, because it changes the accepted consolidation decision.

2. **Structural-analogy relations, separate from trust transfer.** The domain graph transfers trust between related domains with a discount (Rationale chapter 6; Ontology chapter 4). A structure-mapping analogy between distant domains (for example, an immune system and an intrusion-detection system with the same causal graph) is a different relation: it carries relational structure and no credibility. A source's ability on immune systems is no evidence of its ability on intrusion detection.
   - Detection: compare text-embedding similarity with similarity of graph role (typed neighbourhood, relation signature). High role similarity with low text similarity marks a candidate analogy. High text similarity with low role similarity marks a false friend, which is a contrasting-cases candidate.
   - node2vec (Grover and Leskovec, 2016) is cited now only for trust embeddings. Structural-role similarity for analogy would be a second use and needs its own relation type.
   - Route: new ADR for the relation type; Ontology change.

3. **Explanations of relations checked by self-prediction.** Apply the `SelfPredictionMade` / `SelfPredictionChecked` mechanism to proposed relations. A proposed analogy or bridge states a prediction that can be checked, for example that, given one endpoint and the stated relation, the other endpoint can be retrieved against distractors, or that the two share a dependent concept. Its confidence then follows its record. This is the check that separates self-explanation from paraphrase (Chi et al., 1994), and it stops language-model proposals of fluent but empty relations from being accepted on plausibility.
   - Route: requirement plus ADD section 8.4.4 extension.

4. **Transfer probes in learner assessment.** Planning predictions are already checked against external assessment (ADD 8.4.4). The checks should include problems with the same structure and a new surface, not only problems resembling those practised, which is sequestered problem solving in Bransford and Schwartz's sense. Chi, Feltovich and Glaser (1981) also give a diagnostic: whether a learner sorts problems by surface features or by underlying principle can be recorded as a competence Claim with its own evidence.
   - Route: requirements in Volume 1 (goals and assessment); worked scenario.

5. **Transfer techniques as Methods with their own trust.** Contrasting cases, productive failure, analogical comparison and self-explanation prompts join the existing Methods (tracing exercise, peer discussion, asking the learner). Method trust is scoped, so the DLA would learn the moderators Sinha and Kapur report (fidelity of implementation, learner level, domain-general versus domain-specific outcomes) for its own learners, starting from initial Claims attributed to the papers.
   - Route: Rationale chapter 7 and Ontology Method content; no ADR needed.

6. **Transfer literature in the rationale.** Volume 3 cites none of Gentner, Bransford and Schwartz, Kapur, or Chi's self-explanation work. A section belongs in Rationale chapter 2 (where learning is defined as model improvement) or chapter 7.

## Weight training behind the model broker

The explicit foundational store is the slow, authoritative layer, and the event log can rebuild it. Fine-tuning a local model on validated foundational Claims would make the weights a compiled cache of that store, not an authority. Catastrophic forgetting then costs a cache rebuild, not knowledge. The weight-level mechanisms discussed (contrastive alignment of structurally isomorphic problems, training on failed attempts before teacher solutions, process rewards for principled steps) belong behind the model broker (ADD chapter 10), and any such model still only proposes.

## Experiments to run first, in memsearch

memsearch (`D:/Projects_Organized/tools/memsearch`) is a retrieval system and on its own is what ANTI-02 warns against. It has a concept graph, embeddings, a gap-driven synthesis step and dated feedback records, so it is a cheap place to test two of the ideas before they are specified here.

1. **Structural-analogue detector** (item 2): compare embedding similarity with graph-role similarity over the existing concept graph; inspect the top candidates in each quadrant by hand.
2. **Mistake-class recurrence after a rule is written** (a transfer measure): from dated feedback memories, CLAUDE.md "caught doing this" entries and transcripts, measure whether a class of mistake recurs in a new surface form after its rule exists. A rule learned structurally should stop new phrasings; a rule learned as a word list will not.

Results from either go back into this note, then into the suite through the routes above.
