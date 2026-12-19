# LIHUO Theory V3｜180 Questions and Answers｜English Translation, Part 14 (Q131–Q140)

**Document type:** English translation of the official Chinese answer manuscript / first-pass research answers  
**Question baseline:** V0.2 BASELINE + controlled revisions approved in V0.2.1  
**Canonical source:** LIHUO Theory V3, official Traditional Chinese edition  
**Question status:** FIXED FOR RESEARCH  
**Research status:** FIRST-PASS DRAFT in the Chinese source; systematic external literature comparison and empirical testing remain pending  
**Translation scope:** Q131–Q140 only. This file is a partial English translation, not the complete 180-question English manuscript.  
**Semantic authority:** Traditional Chinese source.

## LIHUO 5.0｜Intelligence Black-Box Theory (continued)

### Q131｜When should a reasoning mode be switched instead of increasing compute in the same mode?

**Research status:** FIRST-PASS DRAFT

**Canonical reference:** PART G, Chapter 7, Section 7.3, and Chapter 11, H3.

**Interpreter｜Explanation of the canonical text:** When the same mode repeatedly produces the same errors, the problem requires another form of inspection, premises are unstable, or the evidence or contradiction pattern changes, switching modes may be more effective than simply increasing compute in the same mode. Conversely, simple and clear tasks should be handled directly.

**Researcher｜Derivation, external literature, and validation:** Establish a routing decision table that assigns modes according to error type and task shape. Under the same budget, compare deepening the original mode with switching modes. Record switching triggers, marginal benefits, context loss, and cost.

**Auditor｜Competing explanations, counterevidence, and failure conditions:** Mode switching does not necessarily provide complementary information and may only add repetitive reasoning. More compute may also be significantly effective for some tasks; switching must not be presumed superior to scaling up.

**Three-layer evidence record:**
- Canonical standing: H3 MODE-SWITCHING EFFECT, awaiting validation. Research assessment: a conditional strategy is appropriate rather than a universal claim. External-literature comparison: possible comparisons include adaptive computation, search-strategy selection, and test-time compute allocation.

**Research conclusion and unresolved questions:** The first-pass research draft for this question is complete. Canonical positioning and derivation have been organized; systematic external-literature review, independent experiments, and cross-model replication remain incomplete. Preserve all HOLD and candidate statuses in the canonical text; do not upgrade specifications, documents, or natural observations into runtime or empirical achievements.

### Q132｜What evidence must be preserved for an observable handoff?

**Research status:** FIRST-PASS DRAFT

**Canonical reference:** PART G, Chapter 7, Section 7.4.

**Interpreter｜Explanation of the canonical text:** An observable handoff requires the upstream material state to first become an owner / operator-consistent, citable state or structured observation before downstream dependency, followed by a trace / handoff. When necessary materials are missing, downstream work should enter HOLD, PARTIAL, or NOT_VERIFIED. The final answer or a receipt created afterward must not be used to backfill a claim that an earlier stage had already observed the material.

**Researcher｜Derivation, external literature, and validation:** Preserve at least an event identifier, upstream owner, source of input materials, time, state snapshot, method of generation, version, integrity digest, downstream recipient, scope of consumption, missing fields, and failure / retry records. Distinguish inline observation, trace, handoff, and receipt.

**Auditor｜Competing explanations, counterevidence, and failure conditions:** Complete logs do not guarantee truthful content; retrospective notes must not masquerade as real-time observations. Excessive recording may also create privacy, cost, and information-security risks. The design should follow data-minimization principles.

**Three-layer evidence record:**
- Canonical standing: OBSERVABLE STATE → TRACE / HANDOFF → CONSUMPTION. Research assessment: an auditability requirement that should be tested through fault injection and replay. External-literature comparison: possible comparisons include distributed tracing, event sourcing, and data lineage.

**Research conclusion and unresolved questions:** The first-pass research draft for this question is complete. Canonical positioning and derivation have been organized; systematic external-literature review, independent experiments, and cross-model replication remain incomplete. Preserve all HOLD and candidate statuses in the canonical text; do not upgrade specifications, documents, or natural observations into runtime or empirical achievements.

### Q133｜How does Consumption Lock maintain traceability?

**Research status:** FIRST-PASS DRAFT

**Canonical reference:** PART G, Chapter 7, Section 7.4; L8 Material Visibility / Consumption Lock.

**Interpreter｜Explanation of the canonical text:** The goal of Consumption Lock is to prevent downstream consumption of materials that lack observable qualification, have unknown sources, or have inconsistent states. It requires confirmation of the material state before handoff and consumption, and directs missing, expired, or inconsistent states to HOLD / PARTIAL / NOT_VERIFIED.

**Researcher｜Derivation, external literature, and validation:** Bind each material to its source, version, content digest, owner, time, state, and consumption record. The consumer verifies the referenced version and integrity. Test duplicate, expired, replaced, incomplete, permission-revoked, and replayed events to confirm locking and unlocking conditions.

**Auditor｜Competing explanations, counterevidence, and failure conditions:** Locking proves only that a process checked materials according to a specification; it does not guarantee that the source itself is trustworthy or the content correct. If the digest algorithm, identity management, or time source is unreliable, the lock may still be bypassed.

**Three-layer evidence record:**
- Canonical standing: MATERIAL VISIBILITY / CONSUMPTION LOCK. Research assessment: actual runtime logs and fault tests are required; a specification document is not deployment evidence. External-literature comparison: possible comparisons include provenance, content-addressed storage, and transaction validation.

**Research conclusion and unresolved questions:** The first-pass research draft for this question is complete. Canonical positioning and derivation have been organized; systematic external-literature review, independent experiments, and cross-model replication remain incomplete. Preserve all HOLD and candidate statuses in the canonical text; do not upgrade specifications, documents, or natural observations into runtime or empirical achievements.

### Q134｜What is the difference between compute production and compute organization?

**Research status:** FIRST-PASS DRAFT

**Canonical reference:** PART G, Chapter 9.

**Interpreter｜Explanation of the canonical text:** Compute production increases or improves hardware, models, training data, and basic computational resources. Compute organization changes how existing resources form usable answers through task decomposition, search, path competition, tools, mode routing, and verification procedures. The two may complement each other; they are not mutually exclusive alternatives.

**Researcher｜Derivation, external literature, and validation:** Hold model weights and resource limits fixed while manipulating organizational methods. Measure quality, robustness, cost, and latency. Use a stronger model or larger budget as an external baseline. Estimate the marginal gain and management overhead introduced by organization.

**Auditor｜Competing explanations, counterevidence, and failure conditions:** If the organizational workflow consumes more tokens or model calls, performance improvement may simply reflect more computation. Equal-budget and equal-quality cost comparisons must both be conducted. Organization may also be unable to compensate for insufficient base-model capability.

**Three-layer evidence record:**
- Canonical standing: AI INTELLIGENCE PERFORMANCE TECHNOLOGY; a research direction rather than an already academically recognized new discipline. Research assessment: incremental value requires same-model experiments under comparable budgets. External-literature comparison: test-time scaling, search, tool use, and inference-time compute allocation.

**Research conclusion and unresolved questions:** The first-pass research draft for this question is complete. Canonical positioning and derivation have been organized; systematic external-literature review, independent experiments, and cross-model replication remain incomplete. Preserve all HOLD and candidate statuses in the canonical text; do not upgrade specifications, documents, or natural observations into runtime or empirical achievements.

### Q135｜How should the incremental value of premise-family competition be tested?

**Research status:** FIRST-PASS DRAFT

**Canonical reference:** PART G, Chapter 7, and Chapter 11, H2.

**Interpreter｜Explanation of the canonical text:** The incremental value of premise-family competition is whether, beyond ordinary multi-path generation or debate, it can discover and introduce substantively different interpretations of a problem and improve the appropriateness of answer conditions, coverage of important premises, and sensitivity to counterevidence—not merely increase the number of viewpoints in the text.

**Researcher｜Derivation, external literature, and validation:** Design tasks with multiple known reasonable frameworks. Compare no premise-family audit, Post-R2 audit, and R3+ cross-family competition. Use blind evaluation for substantive premise coverage, appropriateness of answer changes, error rates, path-redundancy rates, and cost. Also include tasks with one clear framework to test excessive reframing.

**Auditor｜Competing explanations, counterevidence, and failure conditions:** If evaluators cannot reliably identify substantive alternative families, the metric is unreliable. If baseline methods discover the same alternative frameworks, LIHUO has no additional gain. Directly listing alternative frameworks in the prompt would also leak the test.

**Three-layer evidence record:**
- Canonical standing: H2 PREMISE-FAMILY PLURALITY EFFECT. Research assessment: blind evaluation, independent test sets, and strong baseline comparisons are required. External-literature comparison: possible comparisons include problem reframing, hypothesis generation, and multi-perspective reasoning.

**Research conclusion and unresolved questions:** The first-pass research draft for this question is complete. Canonical positioning and derivation have been organized; systematic external-literature review, independent experiments, and cross-model replication remain incomplete. Preserve all HOLD and candidate statuses in the canonical text; do not upgrade specifications, documents, or natural observations into runtime or empirical achievements.

### Q136｜How should the incremental value of L8 mode switching be tested?

**Research status:** FIRST-PASS DRAFT

**Canonical reference:** PART G, Chapter 7, Section 7.3, and Chapter 11, H3.

**Interpreter｜Explanation of the canonical text:** The incremental value of L8 mode switching is whether choosing direct, single, sequential, parallel, or HOLD modes according to problem shape produces better quality, cost, or latency than a fixed mode. More switching is not inherently better.

**Researcher｜Derivation, external literature, and validation:** Under the same model, task set, and observable budget, compare fixed direct mode, fixed complex mode, human selection, and dynamic L8 routing; include ablations of individual Engines. Report results by task category, mode-selection accuracy, over-activation, missed activation, cost, and latency.

**Auditor｜Competing explanations, counterevidence, and failure conditions:** The router may gain an unfair advantage by using task-type cues unavailable to the baselines. Dynamic strategies may improve average scores while harming some tasks; report distributions, not only averages.

**Three-layer evidence record:**
- Canonical standing: H3 MODE-SWITCHING EFFECT. Research assessment: net incremental value must be demonstrated, not merely increased complexity. External-literature comparison: adaptive inference, routing, mixture-of-experts, and test-time compute.

**Research conclusion and unresolved questions:** The first-pass research draft for this question is complete. Canonical positioning and derivation have been organized; systematic external-literature review, independent experiments, and cross-model replication remain incomplete. Preserve all HOLD and candidate statuses in the canonical text; do not upgrade specifications, documents, or natural observations into runtime or empirical achievements.

### Q137｜Which tasks are suitable for testing the intelligence black box?

**Research status:** FIRST-PASS DRAFT

**Canonical reference:** PART G, Chapter 11, Section 11.2.

**Interpreter｜Explanation of the canonical text:** Suitable tasks should make it possible to observe how premises, paths, counterevidence, or mode selection affect outcomes and should have assessable result criteria. Task types include clear single-answer problems, ambiguous premises, multiple reasonable answers, attractive but erroneous dominant paths, falsifiable premises, changing conditions, insufficient information, value conflicts, and high-responsibility tasks.

**Researcher｜Derivation, external literature, and validation:** Build a stratified task set and define scoring rules in advance. Separate objective-answer tasks, open-ended reasoning tasks, and decision-support tasks. Keep the test set independent; use multiple blind evaluators for open-ended tasks and report agreement and cross-model replication.

**Auditor｜Competing explanations, counterevidence, and failure conditions:** A single benchmark may favor a particular method. Open-ended scoring is subjective. High-responsibility tasks should not rely only on model-to-model evaluation when domain experts or real-world outcome data are unavailable.

**Three-layer evidence record:**
- Canonical standing: DIVERSE TASK BATTERY. Research assessment: simple, complex, unresolved, and high-risk tasks must all be covered; do not select only tasks on which LIHUO performs well. External-literature comparison: possible comparisons include benchmark design, out-of-distribution evaluation, and human evaluation.

**Research conclusion and unresolved questions:** The first-pass research draft for this question is complete. Canonical positioning and derivation have been organized; systematic external-literature review, independent experiments, and cross-model replication remain incomplete. Preserve all HOLD and candidate statuses in the canonical text; do not upgrade specifications, documents, or natural observations into runtime or empirical achievements.

### Q138｜How should resources be controlled in intelligence-black-box comparison experiments?

**Research status:** FIRST-PASS DRAFT

**Canonical reference:** PART G, Chapter 11, Section 11.1.

**Interpreter｜Explanation of the canonical text:** When comparing L8 / premise-family competition with strong baselines, “same compute budget” and “same-quality cost” must be distinguished. Record token counts, model calls, tool overhead, latency, and fees. If a provider does not disclose FLOPs or internal compute information, the result may be described only as similar observable cost, not identical actual compute.

**Researcher｜Derivation, external literature, and validation:** Freeze model versions, tool permissions, materials, and decoding settings. Record input / output tokens, call counts, tool requests, search volume, wall-clock time, latency, fees, and retries. Explicitly mark UNKNOWN for unobservable hardware utilization and FLOPs. Conduct both equal-budget and equal-quality cost comparisons.

**Auditor｜Competing explanations, counterevidence, and failure conditions:** Tokens are not FLOPs. Different models, hardware, batching, and caching make costs per token different. Comparing fees alone may also be affected by provider pricing. Evaluator blinding, randomized order, and scoring consistency are equally important.

**Three-layer evidence record:**
- Canonical standing: COMPARABLE OBSERVABLE BUDGET ≠ IDENTICAL COMPUTE. Research assessment: comparable budgets must state proxy metrics and unknowns. External-literature comparison: possible comparisons include experimental design, cost-effectiveness evaluation, and reporting standards for test-time compute.

**Research conclusion and unresolved questions:** The first-pass research draft for this question is complete. Canonical positioning and derivation have been organized; systematic external-literature review, independent experiments, and cross-model replication remain incomplete. Preserve all HOLD and candidate statuses in the canonical text; do not upgrade specifications, documents, or natural observations into runtime or empirical achievements.

### Q139｜What results would falsify or limit the core claims of LIHUO 5.0?

**Research status:** FIRST-PASS DRAFT

**Canonical reference:** PART G, Chapter 11, Section 11.4, and Appendix B.

**Interpreter｜Explanation of the canonical text:** The relevant claims should be downgraded if L8 does not outperform strong baselines under comparable budgets; additional paths are mostly repetitive or ineffective; dynamic switching has no net benefit; cross-premise review adds no value; multi-state termination makes simple tasks unnecessarily conservative; handoffs add only paperwork; or performance remains unchanged after ablation.

**Researcher｜Derivation, external literature, and validation:** Preregister primary outcomes, minimum meaningful effects, task strata, and stopping rules. Conduct strong-baseline comparisons, component ablations, cross-model replication, and failure analysis. Determine whether the result affects a core claim, an individual component, or only the scope of application rather than treating the entire theory as an all-or-nothing proposition.

**Auditor｜Competing explanations, counterevidence, and failure conditions:** A single non-significant result does not necessarily prove no effect; statistical power may be insufficient. But all negative results must not be dismissed as inadequate testing. If sufficiently powered tests repeatedly show no incremental value, revision or retirement must be accepted.

**Three-layer evidence record:**
- Canonical standing: FALSIFIABILITY CONDITIONS. Research assessment: LIHUO 5.0 must permit local disqualification and overall downgrading. External-literature comparison: possible comparisons include preregistration, ablation studies, replication, and statistical power analysis.

**Research conclusion and unresolved questions:** The first-pass research draft for this question is complete. Canonical positioning and derivation have been organized; systematic external-literature review, independent experiments, and cross-model replication remain incomplete. Preserve all HOLD and candidate statuses in the canonical text; do not upgrade specifications, documents, or natural observations into runtime or empirical achievements.

### Q140｜What does Chapter 12 say about public research and responsibility?

**Research status:** FIRST-PASS DRAFT

**Canonical reference:** PART G, Chapter 12, and Appendix B.

**Interpreter｜Explanation of the canonical text:** Ontological classification answers “what something is” under a concept definition. Functional theory proposes an explanation of how generative structures operate. Engineering specifications state how a system should be implemented. Actual deployment requires runtime / host evidence. Empirical results require reproducible testing and evaluation. Agreement rates on public question cards reflect respondents' acceptance of a particular definition or derivation; they do not equal theoretical validation.

**Researcher｜Derivation, external literature, and validation:** Public research should provide the original questions, versions, materials, methods, predefined evaluation criteria, positive and negative results, objections, and reproducible data. Label the standing of DOCUMENT, RUNTIME, DEPLOYMENT, and EVIDENCE separately to avoid conflating them.

**Auditor｜Competing explanations, counterevidence, and failure conditions:** Respondent agreement may be affected by wording, sample selection, authority, or social desirability. Public support counts do not prove mechanisms, causation, or generality. Passing an engineering specification does not prove deployment.

**Three-layer evidence record:**
- Canonical standing: CLASSIFICATION / FUNCTIONAL THEORY / ENGINEERING SPEC / RUNTIME / EMPIRICAL RESULT are separate levels. Research assessment: public question cards are research entry points, not the endpoint of validation. External-literature comparison: possible comparisons include scientific reproducibility, open science, and technology-readiness assessment.

**Research conclusion and unresolved questions:** The first-pass research draft for this question is complete. Canonical positioning and derivation have been organized; systematic external-literature review, independent experiments, and cross-model replication remain incomplete. Preserve all HOLD and candidate statuses in the canonical text; do not upgrade specifications, documents, or natural observations into runtime or empirical achievements.

---

## Translation quality and status note

This part translates Q131–Q140 from the Chinese source. It does not claim a systematic external literature review, independent experiment, cross-model replication, peer review, or validation of the underlying theoretical propositions. The Chinese source remains authoritative if a translation ambiguity is found. Later parts will continue the original numbering without renumbering or rewriting the fixed questions.

**LIHUO｜Logic · Responsibility · Honesty**

**English translation Part 14｜Q131–Q140｜END**
