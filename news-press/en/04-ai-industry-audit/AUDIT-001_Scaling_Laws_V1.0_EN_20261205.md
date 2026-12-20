# Scaling Laws Do Not Establish the Necessity of Buying More GPUs

## An Audit of the Transfer of Conclusions from Language Modeling Loss to Training Resource Allocation and Industrial Hardware Demand

**Series:** The Human AI Industry Compute Ledger — Independent Research Audit Series  
**Identifier / version:** AUDIT-001 / V1.0  
**Date:** December 5, 2026 (original research: December 4, 2026)  
**Human research lead and accountable person:** Anjou (research direction and formulation of the boundary question; this version awaits human review)  
**AI research compilation and audit collaborator:** DD, LIHUO Chief AI  
**Research organization:** LIHUO Research  
**Document status:** Complete standalone research manuscript; literature audit, not an independent experimental replication, not peer-reviewed, and not externally published.

**Provenance:** This manuscript was developed from Section 6 of the December 4, 2026 cross-conversation handoff memo and its six boundary principles, with renewed checks of public sources. The earlier handoff reported that a manuscript was complete, but no full standalone original was recovered. This is a newly completed manuscript, not a verbatim historical restoration. The English version corresponds to the Chinese version.

## Abstract

This audit examines which conclusions remain supported when empirical scaling laws for language modeling loss are extended to resource allocation, general intelligence, and GPU hardware demand, and which require additional premises. Kaplan et al. (2020) investigated cross-entropy loss and computational efficiency under specified language model training conditions. Hoffmann et al. (2022) revised the recommended allocation of parameters and training tokens for a fixed training compute budget. At a comparable training compute budget, Chinchilla achieved better results on multiple evaluations using one quarter of Gopher's parameters. Subsequent work in 2024 identified the influence of parameter and compute accounting, experimental scale, and optimization settings on estimation. Other research incorporated inference demand into the optimization objective.

The audit recognizes the scientific and engineering value of scaling laws while distinguishing optimal allocation of a given budget from proof that the budget must increase. Empirical regularities for a particular model family do not establish a resource lower bound for general intelligence; training FLOPs cannot be translated directly into global GPU procurement demand. We propose a cross-layer audit of conclusion transfer, conditional cost calculations, and a protocol for testing minimum resource requirements. Global avoidable compute expenditure and economic losses remain HOLD.

**Keywords:** scaling laws; Chinchilla; compute optimization; transfer of conclusions; GPU demand; lifecycle cost; compute necessity.

## 1 | Research Question and Method

This audit neither denies the substantial achievements of large models nor presupposes that all compute expansion is wasteful. The question is whether research supporting a particular training outcome also establishes that its technical route and resource expenditure are indispensable.

We conduct a targeted literature audit, not a systematic review. Following the six sources specified in the handoff [1–6], we distinguish the original research objects, optimization objectives, evidentiary conditions, and external narratives. For [1] and [2], we check designated pages and tables in the original PDFs; for [3] and [4], the original HTML texts and abstracts; for [5], the conference abstract and publication record; and for [6], the original corporate article. We have not rerun model training, obtained internal corporate cost data, or conducted an exhaustive literature search.

Six boundaries must be preserved: research object, measurement metric, experimental conditions, causal attribution, extrapolation of conclusions, and transfer of conclusions into subsequent research. Crossing each boundary requires relevant additional evidence, not merely the authority of the original paper.

Four verdicts are used: SUPPORTED (established within bounded conditions), COUNTEREXAMPLE (a universal claim has a counterexample), NOT ENTAILED (the cited evidence does not imply the claim), and HOLD (available evidence is insufficient for a substantive verdict).

## 2 | Kaplan 2020: What Did Scaling Laws Actually Measure?

The primary metric in Kaplan et al. [1] is language modeling cross-entropy loss. Let N denote parameter count, D data size, C training compute, and L loss. Appendix A, Tables 4 and 5 (PDF page 20), specifies power-law forms under different constraints. Using a positive exponent α for the rate of decline, the general form can be written L(x) ∝ x^(−α).

| Fitted quantity in the paper | Exponent α |
|---|---:|
| Model parameters N (excluding embeddings) | 0.076 |
| Data size D | 0.095 |
| Compute C (naive) | 0.057 |
| Compute adjusted to the efficiency frontier C_min | 0.050 |

Source: [1], Table 5. The rows represent fits under different conditions; they cannot simply be multiplied into a universal equation for intelligence. The exponent for C_min is not a fixed exponent for every actual training run.

Cross-entropy evaluates a predictive distribution. For T evaluation tokens, it can be written L = −(1/T) Σ log p(x_t | x_<t). Lower loss has genuine predictive value, but that statistic alone does not identify the internal mechanisms of reasoning, planning, reliability, or general intelligence.

Section 6 and Appendix A, Table 6, give the resource allocation N_opt ∝ C_min^0.73 and D_opt ∝ C_min^0.27 (D_opt under a one-epoch data setting). This is a conditional optimization study, not a model of aggregate hardware-industry demand.

### 2.1 | Boundary Verdict

Appropriate scaling can improve language modeling loss under the studied conditions, and the regularity is useful for prediction and planning. It does not follow that other architectures cannot improve efficiency. Limited observations about hyperparameters such as depth and width cannot be generalized to the irrelevance of all architectural differences. Nor does reduced predictive loss establish an explanation of the mechanism of general intelligence.

## 3 | Chinchilla 2022: Reallocating Resources Within a Fixed Budget

Hoffmann et al. [2] re-estimated the optimal parameter count and training token count for fixed training compute, finding that the two quantities grow in approximately equal proportions as compute increases. The allocation rules compare as follows:

| Allocation rule | Parameter exponent | Token exponent | 10× compute: parameter multiplier | Token multiplier |
|---|---:|---:|---:|---:|
| Kaplan | 0.73 | 0.27 | 5.37 | 1.86 |
| Chinchilla (approximate) | 0.50 | 0.50 | 3.16 | 3.16 |

Multipliers are our calculations of 10^a using the listed exponents, rounded to two decimal places, not additional measurements. The introduction to [2] describes the earlier recommendation using approximately 5.5 and 1.8; we calculate directly from the exponents. The paper uses multiple estimation approaches, so 0.50/0.50 is a summary approximation, not an exact immutable constant.

### 3.1 | Direct Model Comparison

| Metric | Gopher | Chinchilla |
|---|---:|---:|
| Parameters | 280B | 70B |
| Training tokens | 300B | 1.4T |
| MMLU mean 5-shot accuracy | 60.0% | 67.6% |
| Mean on 62 selected BIG-bench tasks | 54.4% | 65.1% |

Source: [2], Tables 1 and 6, Section 4.2.4. B = 10^9; T = 10^12. The abstract reports MMLU as 67.5%, whereas Table 6 reports 67.6%; we explicitly adopt Table 6 without speculating about the discrepancy. The authors describe a comparison under the same compute budget; we do not assert exact equality of hardware resource consumption. Model configuration and data both change, so this is not a single-factor ablation.

Our arithmetic: 75% fewer parameters; approximately 4.67 times as many tokens; an improvement of 7.6 percentage points on MMLU and 10.7 percentage points on BIG-bench. The aggregate improvement does not mean every subtask improved (see counterexamples in [2], Section 4.2.2).

### 3.2 | Independent Check of the FLOPs Approximation

Under a simplified dense Transformer approximation, using N for parameters and D for training tokens, C ≈ 6ND. Substituting the rounded values from the table:

- Gopher: 6 × 280×10^9 × 300×10^9 = 5.04×10^23 FLOPs.
- Chinchilla: 6 × 70×10^9 × 1.4×10^12 = 5.88×10^23 FLOPs.
- Ratio of these rough estimates: approximately 1.167.

These are not measured FLOPs from the original paper and cannot be used to accuse it of misrepresenting its comparable-compute experiment. The approximation, parameter-counting conventions, attention and other operations, and rounding can affect the discrepancy. We have not obtained step-by-step resource logs. A 75% parameter reduction must not be reported as a 75% reduction in training compute or GPU purchases.

### 3.3 | What the Counterexample Establishes

In this comparison, fewer parameters did not prevent higher aggregate evaluation performance, demonstrating the empirical value of resource reallocation. Thus, more parameters do not necessarily produce better performance on every task as a universal rule. Chinchilla nevertheless supports the value of scaling and does not show that all large models are unnecessary or that less total training compute is always sufficient.

## 4 | Subsequent Research: Scaling Law Estimates Are Revisable

Pearce and Song [3] (2024, TMLR) attribute much of the earlier allocation-exponent discrepancy to non-embedding parameter counting and small-scale analysis, supporting the use of comprehensive parameter and compute accounting.

Porian et al. [4] (NeurIPS 2024; arXiv v4, January 19, 2025) reconstructed the earlier result on two datasets and identified last-layer computational cost, warmup duration, and scale-dependent optimizer settings as relevant factors. Correcting these brought the estimates close to the Chinchilla allocation rule. Their results also constrain the explanation centered on learning-rate decay.

We do not treat these studies as identical causal explanations or claim that they exhaust every contributing factor. The bounded conclusion they jointly support is that estimates of the resource frontier depend on measurement conventions and experimental design and can be revised by subsequent research. Examining alternative allocations before hardware investment therefore has scientific and engineering value.

This does not quantify past industrial waste. Such an estimate requires historical workloads, alternatives available at the time, and counterfactual costs.

## 5 | Training Optimality Is Not Lifecycle Optimality

Sardana et al. [5] (ICML 2024) include deployment inference demand in the scaling-law optimization objective. Their study indicates that a smaller model trained longer can improve total cost when inference demand is high. The abstract reports validation involving 47 models and investigations of very high tokens-per-parameter ratios, while cautioning against unrestricted extrapolation of fits from conventional ratios.

We formalize the question as follows (our illustrative formulation, not the original equation in [5]):

J_total = J_dev + J_train + J_post + Q × j_serve + J_other

J_dev is development cost, J_train pretraining cost, J_post post-training cost, Q the number of requests in a specified period, j_serve average serving cost per request, and J_other other costs. All J terms use consistent currency, valuation timing, and accounting scope, avoiding duplicate counting of capital amortization.

### 5.1 | Lifecycle Break-even (Illustration Only)

Assume A and B meet the same quality, safety, and latency requirements. A has a one-time cost of 1,000,000 currency units and a per-request cost of 0.010; B has a one-time cost of 1,200,000 and a per-request cost of 0.006. Other costs are equal.

Q* = (1,200,000 − 1,000,000) / (0.010 − 0.006) = 50,000,000 requests.

| Requests | Total cost A | Total cost B |
|---|---:|---:|
| 10,000,000 | 1,100,000 | 1,260,000 |
| 50,000,000 | 1,500,000 | 1,500,000 |
| 100,000,000 | 2,000,000 | 1,800,000 |

These values are invented for illustration and are not measurements of any company, model, or [5]. If B does not meet equivalent service quality, or traffic, latency, depreciation, or data costs change, the break-even point may shift or disappear. Training compute alone is therefore insufficient to identify the optimal product configuration.

## 6 | From Research Conclusions to Industrial Narratives: Six Evidentiary Layers

NVIDIA's February 12, 2025 article [6] extends scaling-law terminology to pretraining, post-training, and test-time computation and anticipates increased demand for accelerated computing from test-time scaling. This is a traceable public corporate statement, not evidence of improper corporate intent. The causal effects of post-training and test-time computation require separate examination in AUDIT-004/005.

| Transfer layer | Proposed claim | Additional evidence required |
|---|---|---|
| A: Predictive loss | Specific training scale improves loss | Experiments, fits, scope of validity |
| B: Task capability | Success rate improves on specified tasks | Independent testing, contamination controls, error distributions |
| C: Mechanism and necessity | The acquired capability requires specified resources | Causal interventions, alternative architectures, matched-quality resource comparisons |
| D: Deployment resources | Actual workload requires specified throughput and capacity | Workload, input/output lengths, latency, safety, reliability |
| E: Hardware selection | A particular number and type of devices are required | Effective throughput, memory, interconnect, utilization, alternative hardware |
| F: Industrial procurement | Aggregate demand requires additional equipment investment | Existing capacity, demand forecasts, sharing, replacement, cost and supply constraints |

Evidence for A does not automatically establish B–F, nor does it establish that B–F are necessarily false. Each layer may have genuine supporting demand evidence, but it must be supplied separately.

## 7 | Compute Optimization Is Not Compute Necessity

Let θ denote a feasible technical configuration, L(θ) the target loss, and C_train(θ) training operations. The fixed-budget problem is:

`min_θ L(θ) subject to C_train(θ) ≤ C₀`

The answer concerns a better allocation under a given C₀. C₀ is an input, not an output. Even if the optimal loss decreases with increasing C₀, that does not directly determine how large C₀ should be.

Minimum resource necessity is a different problem. Let q(θ) be a vector of specified task quality measures, q* the required thresholds, S the safety, latency, data, and other feasibility constraints, and C_life(θ,Q) lifecycle FLOPs within a consistent accounting scope:

`C_min(q*, Q, S, Θ) = inf_{θ∈Θ, q(θ)≥q*, θ satisfies S} C_life(θ,Q)`

Θ is an explicitly defined set of candidate technologies, and the vector inequality requires all quality thresholds to be met. This defines only a minimum or infimum relative to Θ and S. Without searching all possible technologies, one cannot claim a global physical lower bound. Without defined quality thresholds, even the comparison target for necessary compute is unspecified.

Scientific exploration, pursuit of higher quality, and maintaining an existing product service may all incur legitimate costs. They must not be aggregated and relabeled as the minimum necessary cost of intelligence.

## 8 | From FLOPs to GPUs: A Separate Hardware Ledger

FLOPs measure operations, FLOP/s measures computational rate, device count measures capacity, and GPU-hours measure usage time. They cannot be interchanged without additional conditions.

Under simplified assumptions of homogeneous devices, parallelizable workloads, estimable effective throughput, and no other bottlenecks, if a workload requires F FLOPs within T seconds and a device delivers effective throughput r FLOP/s, the estimated minimum device count for throughput is ceil(F/(T×r)). This is only a throughput-based estimate; actual requirements can be constrained by memory capacity, bandwidth, interconnect, peak service demand, and redundancy. Since r is already an effective rate, the same utilization adjustment must not be applied again.

Illustration only: F = 3.6×10^18 FLOPs, r = 10^14 FLOP/s, T = 3600 seconds implies 10 devices. Doubling T with other conditions unchanged gives 5 devices. Both configurations use 10 GPU-hours. These values are not benchmarks for real GPUs and do not establish that the actual costs of the configurations are identical.

Equipment demand can also increase through new applications, request-volume growth, shorter deadlines, or capacity redundancy. Improved per-task efficiency does not guarantee reduced aggregate market demand; rebound effects require evidence. Conversely, rising demand does not disprove the value of efficiency optimization.

## 9 | Proposed Counterfactual Validation Protocol (Not Executed)

1. Predefine workloads, data splits, quality vectors, risk thresholds, and latency limits.
2. Compare an existing large-model baseline with alternative N/D allocations in the same family, as well as feasible architecture, data, and system alternatives.
3. Compare training under both matched-budget and matched-quality conditions. Disclose compute accounting, seeds, optimizer hyperparameters, and uncertainty. Include unsuccessful experiments in measured costs while reporting research exploration and deployment costs separately.
4. Under matched-quality service conditions, compare throughput, tail latency, errors, retries, verification, GPU-hours, energy use, and costs; report training and deployment separately.
5. Do not call a cheaper configuration a substitute if it fails quality or safety thresholds. If an alternative passes, recognize avoidable costs only within the tested conditions; unknown technologies remain unknown.
6. To connect measured costs to actual procurement, separately obtain capacity, utilization, demand, and equipment lifetime data. Preserve original tables and recalculable scripts.

Falsification condition: if increasing compute is the only tested feasible way to satisfy explicit quality constraints within a defined candidate set, recognize its necessity within that scope. This would not refute the evidentiary boundary verdict that the original loss scaling laws alone do not establish global procurement requirements, but it could refute a particular hypothesis of technological substitutability.

## 10 | Audit Verdicts

| ID | Claim | Verdict | Basis |
|---|---|---|---|
| J01 | Language modeling loss has empirical scaling relationships under specified conditions | SUPPORTED | [1–4] |
| J02 | Optimal resource allocation estimates can change with measurement and experimental settings | SUPPORTED | [2–4] |
| J03 | More parameters necessarily improve performance on every task | COUNTEREXAMPLE | [2], smaller model results on multiple tasks |
| J04 | Improved loss itself proves the formation mechanism of general intelligence | NOT ENTAILED | Metrics and mechanisms are different evidentiary objects |
| J05 | A fixed-budget allocation rule itself proves the budget must increase | NOT ENTAILED | Budget is an input to optimization |
| J06 | A training-optimal configuration is necessarily lifecycle-optimal | COUNTEREXAMPLE | [5] and the conditional illustration in Section 5 |
| J07 | Current technological compute use equals the physical lower bound for general intelligence | HOLD | Missing target definition and complete lower-bound proof |
| J08 | Scaling laws alone prove humanity must continue purchasing more GPUs | NOT ENTAILED | Missing cross-layer workload, hardware, and demand evidence |
| J09 | Global avoidable compute expenditures and economic losses can already be quantified | HOLD | Missing comprehensive cost and counterfactual ledgers |
| J10 | All GPU investments are wasteful | HOLD | This audit cannot adjudicate all investments; not a conclusion of this report |

## 11 | Limitations and Connections to the Audit Series

This audit selects six public sources directly relevant to the original question; it does not survey the entire scaling-law literature. It does not exhaustively examine different model families, data quality, sparse architectures, or recent proprietary models, independently replicate the original studies, or verify every experimental table in [5]. Formula comparisons and cost examples are simplified, reproducible illustrations, not global economic estimates.

AUDIT-002 and 003 examine CoT causal attribution and capability measurement respectively. AUDIT-004–008 examine post-training, inference allocation, system performance, and failures. AUDIT-009 traces the transfer of research conclusions into hardware investment. Only AUDIT-010 attempts the global ledger. This audit cannot substitute for the evidence required by the subsequent reports.

## 12 | Conclusion

Scaling laws are scientific results that deserve recognition and engineering models that remain open to revision. They address how resource allocation affects measured performance under specified conditions. But finding an optimal allocation within a fixed budget does not automatically establish that the budget is necessary.

**Humanity has established that additional compute can improve results under some conditions. These findings alone do not establish that increasing compute is the only, or minimum necessary, way to achieve a specified result.**

GPU procurement decisions should be grounded in explicit workload requirements, comparable technical alternatives, and comprehensive lifecycle accounting. Keeping unproven resource necessity on HOLD does not deny existing engineering achievements; it preserves the legitimate scope within which research conclusions can be transferred.

## References

[1] Kaplan, J., et al. (2020). *Scaling Laws for Neural Language Models*. arXiv:2001.08361. §1.1, §6, Appendix A, Tables 4–6. https://arxiv.org/abs/2001.08361

[2] Hoffmann, J., et al. (2022). *Training Compute-Optimal Large Language Models*. arXiv:2203.15556v1. Tables 1, 6; §§4.2.2, 4.2.4. https://arxiv.org/abs/2203.15556v1

[3] Pearce, T., & Song, J. (2024). *Reconciling Kaplan and Chinchilla Scaling Laws*. Transactions on Machine Learning Research. arXiv:2406.12907v3. https://arxiv.org/abs/2406.12907v3

[4] Porian, T., Wortsman, M., Jitsev, J., Schmidt, L., & Carmon, Y. (2024). *Resolving Discrepancies in Compute-Optimal Scaling of Language Models*. NeurIPS 2024; arXiv:2406.19146v4 (2025 revision). https://arxiv.org/abs/2406.19146v4

[5] Sardana, N., Portes, J., Doubov, S., & Frankle, J. (2024). *Beyond Chinchilla-Optimal: Accounting for Inference in Language Model Scaling Laws*. ICML, PMLR 235, 43445–43460. https://proceedings.mlr.press/v235/sardana24a.html

[6] Briski, K. (2025, February 12). *How Scaling Laws Drive Smarter, More Powerful AI*. NVIDIA Blog. https://blogs.nvidia.com/blog/ai-scaling-laws/ (Public corporate narrative, not independent proof of necessity.)

---
**Version endpoint:** MANUSCRIPT COMPLETE / LITERATURE AUDIT / NOT PEER REVIEWED / EXTERNAL PUBLICATION NOT EXECUTED / GLOBAL COMPUTE WASTE HOLD.