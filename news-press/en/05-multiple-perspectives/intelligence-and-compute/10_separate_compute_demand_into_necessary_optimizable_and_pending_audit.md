# Compute Demand Should Be Tracked in Three Ledgers: Necessary, Optimizable, and Pending Audit

Discussions of AI compute demand often put all computing resources into one total, then use model scale, benchmark scores, or industry investment figures to infer necessity. But different computing activities answer different questions. They should not be treated as the same kind of demand merely because they all consume GPUs, memory, or energy.

LIHUO's compute-audit research proposes three categories as a starting point for analyzing compute demand:

1. **Necessary compute:** computation required to obtain a qualified result under a clearly defined task, quality standard, and risk condition.
2. **Optimizable compute:** computation currently being used that may still become more efficient through improvements to algorithms, workflows, hardware, scheduling, or stopping criteria.
3. **Additional compute pending audit:** computation for which there is not yet sufficient evidence of a necessary contribution to task outcomes, or for which more information is needed.

These are not three globally quantified totals. They are an analytical framework requiring researchers to keep separate accounts.

## Why the categories must remain separate

Additional computation may improve model capability, shorten research time, support longer contexts, or improve verification quality. It may also produce redundancy, repeated searches, excessive generation, or inefficient resource allocation. Costs and benefits from different tasks are not directly interchangeable.

To determine whether a computation is necessary, researchers must at least hold constant the task objective, quality standard, risk requirement, and available information, then compare alternative methods. Without a comparable baseline, current resource usage cannot be treated directly as the minimum necessary requirement.

Likewise, the fact that a computation has not yet been shown to be necessary does not prove that it is wasteful. When evidence is insufficient, it belongs in the pending-audit ledger rather than being assigned a value of zero.

## Do not infer global waste from local results

A test of a particular model or workflow can support, at most, a cost-and-quality comparison under those conditions. It cannot directly establish what proportion of global GPU investment could have been avoided, or how much companies or countries actually overspent.

Global quantification would also require data on corporate procurement, utilization, service demand, separation of training and inference, energy, and alternative solutions. Without those data, the total must remain UNKNOWN or HOLD.

**Compute demand is not a binary question of more or less. Distinguishing what is necessary, optimizable, and pending audit is a prerequisite for responsible discussion of efficiency.**

## Position and evidentiary boundary

This article summarizes the classification method proposed by LIHUO's compute-audit series. It does not claim to have quantified globally avoidable compute, energy, or capital losses. Classification must be updated according to the specific task, baseline, and available data.

## Source materials

- `research/audits/zh/AUDIT-000_人心審計_V1.0_20261204.md`
- `research/audits/zh/AUDIT-002_CoT因果合法性審計_V1.0_20261204.md`
- `research/audits/zh/AUDIT-003_智能湧現測量邊界審計_V1.0_20261204.md`
- `research/technical-audits/AUDIT-011_Final_Human_Audit_V0.1.md`

*This is a compute-demand classification framework, not a global financial audit or estimate of total waste.*
