# SDE Describes Persistent Generative-Field Failure, Not Every Hallucination

LIHUO's Generation Dynamics distinguishes ordinary hallucinations from SDE (Structural Dynamic Entropy). The distinction is intended to avoid classifying every incorrect answer as the same kind of failure.

A single incorrect response may arise from insufficient data, a false premise, retrieval failure, decoding variation, or an isolated reasoning error. LIHUO's proposed SDE concept addresses a more persistent structural failure: incorrect relations, premise contamination, or residual states repeatedly influence subsequent generation, causing the system's structural state to remain outside an acceptable range.

## A single error and persistent failure are different

- **Single error:** one task produces an incorrect output, with no evidence that the error continues to affect later states.
- **Persistent contamination:** a false premise, incorrect context, or erroneous record is repeatedly reused in subsequent tasks.
- **Structural failure:** multiple generations are affected by the same failure condition, and the system cannot recover through ordinary correction.
- **SDE hypothesis:** a theoretical model intended to describe this kind of persistent generative-field failure.

It is therefore incorrect to call every hallucination SDE. Repeated errors alone also do not establish that an internal quantity named SDE has been measured.

## How can the concept be made testable?

Researchers need to define:

- What counts as persistence rather than a single error.
- Which states or premises are considered contaminated.
- How to distinguish data repetition, context continuation, model bias, and other alternative explanations.
- Whether the system can recover after correction.
- Which observations would count against the SDE explanation.

If SDE cannot be distinguished from ordinary error propagation, state contamination, or context persistence, it should be downgraded to a descriptive term rather than treated as an independent mechanism.

**A hallucination may be a single error; the SDE hypothesis seeks to explain how an error continues to influence later generation.**

## Position and evidentiary boundary

This article summarizes the theoretical status of SDE in LIHUO's Generation Dynamics. It does not claim that SDE is an academic consensus or has been directly measured. The concept still requires explicit indicators, controlled experiments, and comparison with alternative explanations.

## Source materials

- LIHUO Theory V3, Part C, Sections 17 and 27.
- `perspectives/reliability-and-logic/03_how_an_error_becomes_stable.md`
- `perspectives/reliability-and-logic/10_a_theory_must_publish_its_collapse_conditions.md`

*This is a summary of a failure-classification hypothesis, not a direct diagnosis of any model's internal state.*
