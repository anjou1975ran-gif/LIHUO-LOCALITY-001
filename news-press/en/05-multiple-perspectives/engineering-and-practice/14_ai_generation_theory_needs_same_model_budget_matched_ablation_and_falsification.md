# AI Generation Theory Requires the Same Model, Matched Budgets, Ablation, and Falsification

An AI generation theory cannot be established merely because its terminology is comprehensive or its case studies appear plausible. If it claims that changing the organization of answer generation can improve intelligent performance, it must design experiments in which the claim can fail.

LIHUO 5.0 focuses validation on whether, while keeping the base model and weights unchanged, changes to path competition, premise-family review, mode switching, and closure rules produce reproducible performance differences.

## The comparison group cannot consist only of the base model

The source text proposes candidate comparisons including:

- The base model or ordinary usage.
- CoT / Self-Consistency.
- ToT / GoT.
- Multi-agent debate or ensemble.
- L8 with fixed modes.
- L8 with dynamic mode switching.
- Ablation groups with selected components removed.

Comparisons must distinguish equal-compute budgets from equal-quality-cost conditions. If a provider does not disclose actual FLOPs or internal compute, the result may be described only as comparable observable cost—not as exactly equal compute.

## The test set must include cases that could embarrass the theory

The benchmark should not contain only complex questions suited to multiple paths. It should also include:

- Simple questions with a clear unique answer.
- Ambiguous questions with multiple reasonable interpretations.
- Questions where several reasonable answers coexist.
- Attractive but incorrect dominant paths.
- Falsifiable premises.
- Sudden changes in conditions.
- Insufficient information.
- Value conflicts and high-responsibility tasks.

If a multi-path method causes excessive computation on simple questions, unnecessary HOLD on tasks with a unique answer, or merely repeats viewpoints through additional paths, those results must be recorded honestly.

## Evaluation cannot look only at the final answer

In addition to accuracy, evaluation should examine source support, major-error rate, coverage of substantive alternative premises, proportion of effective paths, counterevidence update rate, persistence of errors, quality of mode selection, cost, latency, and cross-model reproducibility. Open-ended tasks should be blindly reviewed by multiple independent evaluators, with effective paths and substantive alternative premises defined in advance.

Ablation testing is especially important. If removing premise-family review or mode switching does not change performance, the component cannot be claimed to be a necessary mechanism.

## CG must be capable of being limited or withdrawn

Closure Gravity (CG) may be retained as a theoretical inference, but the magnitude of its effect, causal weight, and universality across models should remain HOLD. Behavioral differences are not equivalent to direct measurement of CG. If an alternative explanation is better, LIHUO must narrow or withdraw the claim.

**A theory's credibility is not measured by how many successful cases it can explain, but by which results it is willing to let overturn itself.**

## Position and evidentiary boundary

This article summarizes the proposed validation design in Chapter 11 of LIHUO 5.0. It does not mean that the relevant experiments have been completed. The source's literature list is preliminary related literature, not a systematic review or proof of priority.

## Source materials

- LIHUO Theory V3, Part G｜LIHUO 5.0, Chapters 5 and 11, and Appendices B–D.

*This article does not present a research hypothesis, test plan, or engineering specification as an experimental result.*
