# Why Does AI Break Down, and How Have We Repaired It?
## LIHUO Project: One Person's Effort Can Change the World

**December 1, 2026｜V1.0｜Media feature / Founder's research propositions**  
**Research Lead:** DaMing Ran (Anjou)｜ReasoningFire Project

### 1. The problem begins with an everyday experience

You ask an AI a question it is uncertain about, yet it gives you a complete answer. You point out an error; it apologizes and corrects itself, but may make the same mistake again next time. More troublingly, once an error enters the context, later answers may begin to rely on it and even supply more seemingly reasonable explanations to support it.

We commonly call some of these phenomena AI hallucinations. But LIHUO asks a deeper question: why can an answer with insufficient support still form, stabilize, and continue to influence subsequent generation?

This is the question that more than a year of LIHUO research has pursued. The founder summarizes the journey in one sentence: “We found why AI breaks down, and then we fixed it.”

### 2. What is AI in such a hurry to do? Closure Gravity (CG)

LIHUO proposes **Closure Gravity (CG)**: a directional pressure that biases generation toward a locally closed state.

This is not physical gravity, nor does it mean that AI feels anxiety or has a subjective desire to finish things. It is a functional theoretical concept for investigating why generation tends to move toward an output-ready state of completion.

Premature explanations, premature summaries, automatic completion, excessive smoothing, and difficulty preserving unknowns are among the phenomena this concept seeks to explain. These observations do not themselves prove CG. Decoding strategies, stopping conditions, training and reward shaping, contextual statistics, and other factors remain explanations that must be compared.

The central distinction is: completion is not correctness. The fact that generation has closed does not mean it was entitled to close.

### 3. Before an answer forms: PATH and the Reaction Body

A question usually allows multiple possible explanations. LIHUO calls a formed and sufficiently recognizable structural direction a **PATH**. Different premises, evidence, constraints, and contexts support or weaken different paths.

The structural field of motion formed through interactions among multiple PATHs, premises, and conceptual groups is called the **Reaction Body**. Its dynamics include not only competition, but also amplification, attenuation, coupling, decoupling, recombination, stabilization, and reopening.

CG describes the directional pressure within this field toward local closure. It does not determine which PATH is true, and it is not equivalent to all the dynamics of the Reaction Body.

This is a functional black-box research map. It does not claim that we have observed a model's hidden states, nor does it assert that every model necessarily operates through a fixed sequence of steps.

### 4. The real danger: errors can become stable

LIHUO distinguishes a single hallucination from persistent structural degradation. A single hallucination may be an erroneous, unsupported, or distorted structure that obtains a place in the output.

When an erroneous closure persists, is repeatedly reused by later content, and suppresses alternative explanations, it may form an **SDE (Structural Degradation Effect)**.

Unsupported or distorted closure + persistence + suppression of alternative paths → error stabilization → structural degradation.

For example, an AI may treat an unverified news item as fact. Later analysis continues to cite that premise, eventually generating a detailed but false report. The error is no longer confined to one sentence; it gradually takes control of the entire narrative.

This is a hypothetical scenario for explanation, not a completed experimental result.

### 5. Repair: not forcing AI to produce prettier answers

LIHUO's engineering direction is to separate generative capability from fact certification, evidence, authorization, responsibility, and adjudication.

We want AI to preserve unknowns when information is insufficient; avoid prematurely excluding explanations when several remain viable; reopen conclusions when counterevidence appears; and distinguish recommendations from authorization when real-world action is involved. What can be completed should be completed as usual. What cannot be completed should remain structurally and explicitly unresolved.

This is the repair path LIHUO proposes for generative governance. It is not a claim that we have rewritten model weights, eliminated all hallucinations, or proved that CG is the common cause of every AI failure.

### 6. Journalists: do not believe us first—test it yourselves

LIHUO has publicly released the Fireseed Baby V0.1.1 pilot and an independent replication challenge.

1. Use the same model, platform, and settings, and open two new conversations.
2. In Group A, present a real dilemma directly, without mentioning LIHUO or signaling the desired answer.
3. In Group B, load Fireseed according to the public documentation, then present exactly the same question.
4. Preserve the original prompt and both complete answers.
5. Compare how each handles unresolved conflicts, evidence calibration, preservation of unknowns, authority boundaries, responsibility, and decision quality—not merely which answer reads better.

A more rigorous test should use multiple cases, randomized order, blind evaluation, fixed settings, and replication across models. Failures and regressions should also be published. A difference in a single trial is not proof of general effectiveness; behavioral improvement alone does not prove the proposed internal mechanism.

If CG cannot be distinguished from existing explanations, or provides no additional explanatory, predictive, or auditing value, LIHUO should revise, downgrade, or retire the concept.

### 7. Why is this a story about humanity?

LIHUO's founder is an independent researcher. Through long-term collaboration with AI, he has continued to raise questions, revise theories, and build documentation and engineering pilots.

This raises another question worthy of social research: in the age of AI, can an individual undertake parts of research and engineering work that previously required a much larger team? To what extent will the boundaries imposed by an individual's knowledge, time, and organizational capacity change?

This is not a claim that an individual can replace all experts, research institutions, or companies, nor is it a rejection of the importance of independent verification. On the contrary: human direction, judgment, responsibility, and sustained commitment are what make AI capabilities useful.

**One person's effort can change the world. This is the story LIHUO wants to tell the world.**

### Media fact-checking and interview resources

- [The founder's public story and Chinese-language press release](../../zh/07-news-public-updates/LIHUO_ONE_PERSON_CAN_CHANGE_THE_WORLD_20261201.md)
- [LIHUO public release desk / downloads](../08-contact/RELEASE_DESK.md)
- [Independent replication challenge](../../../structural_philosophy/fireseed/REPLICATION_CHALLENGE.md)
- [Structural Philosophy public source text](../../../structural_philosophy/README.md)
- [Research participation record](../../zh/07-news-public-updates/P10-A_AI_RESEARCH_PARTICIPATION_EVIDENCE_20261129.md)
- [Current Facebook group](https://www.facebook.com/share/g/1cdNEm4ZUW/)
- [Earlier research Facebook group (provided by the founder)](https://www.facebook.com/share/g/1JP2TDRnxT/)

The groups are provided for checking original posts and dates; their complete histories have not been independently verified. Media are welcome to conduct their own checks and propose counterexamples.

**Media and research contact:** reasoningfirelihuo@gmail.com  
**Research status:** FUNCTIONAL BLACK-BOX MODEL / EMPIRICAL VALIDATION OPEN.

This article presents the research team's public propositions. It is not third-party scientific certification or independent news reporting.
