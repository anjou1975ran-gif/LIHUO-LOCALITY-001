# Emergent Abilities Do Not Prove That Intelligence Must Depend on Model-Scale Expansion

## An Independent Research Audit of Capability Measurement, Training Conditions, and Minimum Resource Requirements

- **Original English title:** Emergent Abilities: An Audit of Measurement, Training Conditions, and Minimum Compute Requirements
- **Series:** Human AI Industry Compute Ledger｜Independent Research Audit Series
- **Number:** AUDIT-003
- **Version / date:** V1.0｜2026-12-04
- **Research institution:** LIHUO Research
- **AI research and audit collaborator:** Duìduì (DD), LIHUO Chief AI
- **Series initiator and human publication-responsibility holder:** Anjou
- **Status:** Independent formal draft completed; pending human review and publication. Global industry-cost attribution remains HOLD.

## Abstract

This report audits whether emergent abilities in large language models are sufficient to prove the necessity of continuously increasing model scale and compute. Wei et al. (2022) defined emergence through task abilities that were not observed in smaller models but appeared in larger ones, and discussed the difficulty of extrapolation. However, their original paper already recorded six BIG-Bench tasks for which downstream scores remained near random while cross-entropy continued to improve. It also reported that PaLM 62B exceeded random performance on fourteen tasks while GPT-3 175B and LaMDA 137B remained near random.

Later research indicates that some apparent emergence can be explained by scoring methods and statistical observation, while capability transitions can still be observed under certain controlled training conditions and continuous metrics. Research on fine-tuning, data, training randomness, and internal computational substructures provides possible explanations beyond scale.

This audit distinguishes four categories: measurement emergence, utility emergence, training emergence, and mechanism emergence. It confirms that the scale at which a capability is first observed is not an immutable necessary scale. The original research's value in motivating further exploration is established, but it cannot directly prove the minimum necessary resources for large-scale equipment investment.

**Keywords:** emergent abilities; measurement validity; model scale; cross-entropy; training conditions; resource necessity.

---

## 1. Research question and definitions

Scaling-law research studies trends that can be extrapolated; emergence research focuses on abilities for which measured results appear discontinuous and difficult to predict from smaller-model performance. Both kinds of research can have engineering value, but their extrapolation conditions and evidentiary thresholds differ.

This audit addresses three propositions that cannot substitute for one another: a smaller model fails a specified test; a larger model passes that test; and a new internal mechanism forms as scale increases. The first two are external behavioral measurements. The third requires more direct mechanistic evidence.

This is a targeted review of original literature and representative counter-studies. It is not a complete systematic review and does not independently train models. “Intelligence” in this report does not presuppose consciousness or human-like reasoning mechanisms; experimental judgments are based on specific tasks and metrics.

## 2. Evidentiary boundaries in the 2022 original study

Wei et al. (2022) defined emergent abilities as abilities not exhibited by smaller models but exhibited by larger models, and noted that they are difficult to predict directly from smaller-model performance. [1] This is an important empirical research question, not an established law of physics or computation.

### 2.1 The original authors had already identified measurement limitations

Section 5.1 and Appendix A.1 of the original paper (printed page 19) analyze six few-shot BIG-Bench tasks using LaMDA. Three generation tasks were evaluated with Exact Match or BLEU, and three classification tasks with accuracy. The authors found that all six tasks exhibited downstream performance near random while cross-entropy continued to improve with scale or training compute. [1]

Improved cross-entropy means that the model's probability assigned to the target sequence has changed. It does not directly establish that a smaller model already possesses the complete task capability. Conversely, an almost unchanged downstream score does not prove that every relevant underlying capability has made no progress.

The authors did not withdraw their emergence classification because of this observation. They also noted that some generation tasks continued to show transitions when alternative metrics providing partial credit were used (Appendix A.2). The original research therefore provides both early evidence of measurement problems and room for the possibility that measurement does not explain every phenomenon.

**The time when a capability is first measured is not necessarily the time when that capability begins to form.**

## 3. Measurement mirages: changing the scoring method can change the conclusion

Schaeffer, Miranda, and Koyejo (NeurIPS 2023) proposed that nonlinear or discontinuous evaluation methods can make gradual model improvements appear sudden. [2]

### 3.1 Reanalysis of BIG-Bench

Figures 5 and 6 of that paper (printed page 7) report that more than 92% of the human-annotated emergence cases analyzed were concentrated in two metric categories: Multiple Choice Grade and Exact String Match. The figures list 51 and 11 cases respectively, totaling 62/67, or approximately 92.54%. The denominator is the set of human-annotated cases in that analysis, not all LLM tasks or capabilities.

The authors changed the evaluation of some LaMDA multiple-choice tasks from selecting the correct answer to using the Brier Score. The original sudden transition no longer appeared. The comparison used the same model outputs under different scoring methods; it did not require changing parameters or retraining.

The Brier Score measures the difference between predicted probabilities and outcomes. It answers a different question from whether the highest-probability option is correct. Even with identical model outputs, the two metrics can produce different curve shapes.

This audit recognizes that at least some emergence phenomena can be explained by measurement methods without assuming that a new internal mechanism suddenly appeared. But this does not mean that all emergence is a mirage, nor that success rates on discrete tasks have no practical engineering value.

## 4. Mathematical illustration: why a small per-step improvement can create a large overall effect

Assume a task consists of n independent steps, each with success probability p, and the task is counted as correct only if every step succeeds. The overall success probability is then p^n.

Taking n = 20:

| Single-step success probability | Overall success probability (%) |
|---:|---:|
| 50% | 0.000095 |
| 60% | 0.003656 |
| 70% | 0.079792 |
| 80% | 1.152922 |
| 90% | 12.157665 |
| 95% | 35.848592 |
| 99% | 81.790694 |

The ratio of overall success probability when single-step success improves from 70% to 90% is (0.9/0.7)^20 ≈ 152.37. A dramatic change from nearly unobservable performance to meaningful task utility can therefore occur without assuming a suddenly appearing mechanism. The curve itself remains continuous.

This is a simplified mathematical model, not a measurement of actual internal steps in an LLM. Real steps may depend on one another, have different difficulty levels, and use different paths to correct errors. This illustration cannot directly explain every emergence phenomenon in a particular model.

A large increase in complete-task success remains a real result. What must be separated is the existence of the result from the way it was formed; the mathematical illustration does not deny the practical benefit.

## 5. Counter-audit: capability transitions can also appear under continuous metrics

Du et al. (NeurIPS 2024) analyzed emergence from the perspective of pretraining loss, trained multiple models, and compared results across different scales and data quantities. [3]

The study indicates that some tasks still show transitions when measured with continuous metrics such as the probability assigned to the correct option. Section 3.2 and Appendix C also discuss how Brier Score may in some cases be affected by a model's predictive distribution moving toward an overall baseline, which does not necessarily reflect that the model has learned the mapping between a question and its answer.

Therefore, replacing a discrete metric with a continuous metric does not automatically guarantee measurement validity. The Brier Score is a valuable probabilistic evaluation tool, but its improvement must still be interpreted against appropriate baselines and task objectives.

This counter-study does not require rejecting the measurement counterexamples from 2023. Together, they show that whether emergence exists, what kind of emergence it is, and how it forms must all be judged in light of the specific measurements and training conditions.

## 6. The original paper itself rejects the uniqueness of scale

The most important resource evidence in this audit appears in Section 5.2 of Wei et al.'s original paper, “Beyond scaling” (printed page 7). The study compares fourteen BIG-Bench tasks:

| Model | Parameter count | Performance on specified tasks |
|---|---:|---|
| GPT-3 | 175B | Near random |
| LaMDA | 137B | Near random |
| PaLM | 62B | Above random |

The paper states that PaLM had fewer parameters and less training FLOPs than the preceding models, yet achieved above-random performance on these fourteen tasks. [1] The authors also list data quality, architectural differences, and training methods as possible reasons, while noting that they did not ablate every difference individually.

The reduction in parameter count for PaLM 62B relative to GPT-3 175B is (175-62)/175 ≈ 64.57%; relative to LaMDA 137B it is approximately 54.74%. These are direct parameter-count comparisons, not measured inference-cost, energy-saving, or GPU-demand ratios, and not complete same-quality comparisons.

Cross-model comparisons cannot isolate the causal contribution of any single factor. But they are sufficient to limit the proposition that the model scale at which a capability first appears is an immutable necessary scale for the future.

**The cost of first discovery is not necessarily the cost of mature implementation.**

## 7. Fine-tuning and randomness: formation conditions beyond scale

### 7.1 Fine-tuning and capability prediction

Snell et al. (2024) proposed predicting whether a future model will exhibit non-trivial task capability by fine-tuning a smaller model. [4]

This research direction indicates that capability on a specific task may be elicited under different training conditions, and that some predictive problems concerning emergence may be addressed using additional information and training. Fine-tuning may shift the externally observed capability threshold, but it requires additional data and cost. Task specialization must not automatically be interpreted as the same generalization capability.

The original study's difficulty in extrapolating from few-shot performance on smaller models does not mean that every prediction method using additional information is impossible.

### 7.2 Training randomness and differences among curves

Zhao et al. (ICML 2026; preprint 2025) study randomness in capability changes with scale and propose that a single training run may show a breakthrough or a relatively smooth transition. [5] This round checked publication information and the public research abstract, but did not reacquire the full formal publication. Accordingly, this report does not list per-task sample sizes or experimental values.

This study reminds us that a single training curve cannot represent all models of the same scale. Results may need to be reported as distributions across multiple seeds, with uncertainty. Model scale may change the probability of successfully obtaining a capability, but it cannot therefore be judged the only formation factor.

## 8. Internal-structure research and four categories of emergence

Singh et al. (ICML 2024) studied induction heads related to in-context learning and their formation dynamics under controlled synthetic-data settings. [6] This kind of research directly examines internal computational substructures and differs from simply comparing downstream accuracy. It provides mechanistic research evidence under specified conditions; it cannot be extrapolated into a unified formation theory for all intelligent capabilities.

This audit proposes the following working categories as an analytical tool, not as a definition universally adopted by academia:

| Category | Object of judgment | Required evidence |
|---|---|---|
| Measurement emergence | A sudden change in evaluation results | Same outputs under different metrics, baselines, and sampling statistics |
| Utility emergence | Crossing a practical threshold across tasks or products | Predefined quality, reliability, and usage conditions |
| Training emergence | A transition during training or across training configurations | Multiple seeds, model checkpoints, and controlled variables |
| Mechanism emergence | Formation or change of internal computational structures | Controlled interventions, substructure analysis, and alternative explanations |

These four phenomena may occur together or separately. Measurement emergence alone cannot establish mechanism emergence. Likewise, evidence of some measurement mirages does not refute every change in internal structure.

## 9. Resource ledger: procurement cannot skip the proof procedure

| Stage | What can be recognized | What still needs proof |
|---|---|---|
| A particular large model obtains a new test result | An engineering result has been observed | Whether it represents general capability or a new mechanism |
| A test curve shows a sudden transition | A transition appears under the metric used | Whether it is caused by measurement, training, mechanism, or interaction |
| Exploring larger models | A reason exists to research new capabilities | Success probability, required cost, and alternative methods |
| Building large-scale compute facilities | They may serve research, industry, and strategic goals | Same-quality cost, demand forecasts, and alternative solutions |

Scale expansion is a researchable path, not the only necessary path proven by emergence. Even if a particular new capability requires a certain scale to appear under the current architecture and training setup, that cannot be extrapolated to other architectures, training conditions, or future technologies without new evidence.

Scientific unknowns may reasonably support exploratory investment, but they are not the same as established engineering requirements. Research-exploration costs, competitive costs, and mature-service costs should be accounted for separately.

## 10. Proposed reproducible audit design

Predefine task capabilities and practical thresholds. Fix comparable data sources, tokenizer, architecture family, and evaluation prompts. Obtain result distributions across multiple model scales, training-data quantities, and random seeds. Measure cross-entropy, target probability, accuracy, appropriate partial-credit metrics, and actual task success together, reporting baselines, sample sizes, and uncertainty. Use model checkpoints and mechanistic interventions to trace where capabilities form, then compare alternative paths such as data quality, fine-tuning, and architectural changes. Build separate lifecycle-cost comparisons under equal training budgets and equal task quality, including training, inference, and additional data costs.

These are follow-up research requirements proposed by this report. They have not been executed and are not measured results.

## 11. Audit findings

| Proposition | Finding |
|---|---|
| Large models can exhibit task abilities not observed in smaller models | Established |
| Some emergence phenomena are affected by measurement methods | Established |
| All emergence is a measurement mirage | Not established as a universal conclusion |
| The first measurement of a capability must equal the moment it first formed | Not necessarily true |
| A capability threshold cannot change under any conditions | Counterexamples exist |
| Model scale is the only factor in capability formation | Counterexamples exist |
| Particular internal computational substructures can form during training | Supported by experiments |
| Emergence research is sufficient to prove the necessity of continued GPU investment | Insufficient evidence |
| Global additional compute investment caused by emergence research | HOLD |

## Conclusion

Emergent abilities are a worthwhile research phenomenon. The original research did not declare model scale to be the only factor in capability formation; instead, it explicitly left research entry points for other training and architectural methods.

**Scientific possibility under uncertainty is not an established engineering requirement.**

The scale at which a capability is first observed can guide scientific exploration, but it cannot automatically become the lower bound for future industrial resource demand. Before emergence research is used to justify major equipment decisions, its predictive reliability, resource necessity, and the cost-effectiveness of alternative solutions must be independently established.

This audit closes only within the stated proposition boundaries and preserves the right to reopen the review when new evidence appears.

## References and locations

[1] Wei, J., et al. (2022). *Emergent Abilities of Large Language Models*. Transactions on Machine Learning Research. https://arxiv.org/abs/2206.07682 (Sections 3, 5.1, 5.2; Appendix A.1, A.2, F.)

[2] Schaeffer, R., Miranda, B., & Koyejo, S. (2023). *Are Emergent Abilities of Large Language Models a Mirage?* NeurIPS. https://arxiv.org/abs/2304.15004 (Section 4; Figures 5 and 6.)

[3] Du, Z., Zeng, A., Dong, Y., & Tang, J. (2024). *Understanding Emergent Abilities of Language Models from the Loss Perspective*. NeurIPS. https://arxiv.org/abs/2403.15796 (Section 3.2; Appendix C.)

[4] Snell, C., et al. (2024). *Predicting Emergent Capabilities by Finetuning*. https://arxiv.org/abs/2411.16035

[5] Zhao, R., Qin, T., Alvarez-Melis, D., Kakade, S. M., & Saphra, N. (2026). *Random Scaling of Emergent Capabilities*. ICML, PMLR 306. https://proceedings.mlr.press/v306/zhao26al.html; preprint: https://arxiv.org/abs/2502.17356

[6] Singh, A. K., Moskovitz, T., Hill, F., Chan, S. C. Y., & Saxe, A. M. (2024). *What needs to go right for an induction head? A mechanistic study of in-context learning circuits and their formation*. ICML, PMLR 235. https://proceedings.mlr.press/v235/singh24c.html

## Research responsibility and limitations

This report was organized by DD in accordance with the research direction and core audits completed in this series. Anjou is the series initiator and human publication-responsibility holder; that role does not automatically imply academic co-authorship of this report. AI collaborators do not hold independent legal authorship responsibility. Before formal publication, a human should confirm authorship according to actual contributions and the policies of the intended publication venue.

This round rechecked Section 5.2 and Appendix A.1 of Wei's original paper and Figures 5 and 6 of Schaeffer's paper, and checked public materials for representative follow-up studies. Some later studies were checked only against abstracts or selected sections; a full-text audit was not completed. Compute multipliers in the fine-tuning study and per-task data from the randomness study are not quantified precisely here. No model training was reproduced, and complete alternative-solution and cost data for actual equipment procurement were not obtained. The four emergence categories are an analytical classification proposed in this report; the mathematical calculation is an illustrative hypothetical. A complete citation-chain audit has not been conducted. This report does not claim to have been peer-reviewed or formally published.

**LIHUO Research｜Logic · Responsibility · Honesty**

**AUDIT-003 V1.0｜END**
