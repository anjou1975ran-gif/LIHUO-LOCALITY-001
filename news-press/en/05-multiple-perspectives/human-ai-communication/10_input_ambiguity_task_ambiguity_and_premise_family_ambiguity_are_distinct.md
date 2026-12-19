# Input Ambiguity, Task Ambiguity, and Premise-Family Ambiguity Are Three Different Problems

When an AI system fails to produce the desired answer, a common remedy is to ask it to “think more” or “list more answers.” But failure can occur at different levels: the input itself may be unclear, the system may not know which task to perform, or the initial problem framework may have excluded an entire family of explanations. These problems cannot be handled by the same clarification method.

## 1. Input ambiguity: the task is known, but the content has multiple interpretations

Input ambiguity occurs when the task itself is established but the reference, semantics, or context in the question is insufficient to determine a unique answer. For example, “When did he land on the Moon?” does not identify who “he” refers to.

CLAM, by Kuhn, Gal, and Farquhar, proposes a selective clarification process: first classify whether a question is ambiguous, then ask a clarifying question, obtain additional information, and answer. It addresses ambiguity within a single question-answer task; it does not amount to choosing the task itself.

## 2. Task ambiguity: instructions and examples permit different tasks

Task ambiguity is one level deeper than input ambiguity. The same data may support two different tasks. For example, a sentence may contain both an animal and an outdoor location, while the instruction does not clearly state which feature should be identified.

Tamkin and colleagues' AmbiBench study defines task ambiguity as a situation in which the provided instructions or examples are consistent with more than one task, requiring the system to infer which task is actually intended. The study compared humans and models on six simplified classification tasks and varied instruction clarity and the number of examples.

This situation cannot be resolved merely by adding a missing noun to the original question. What needs clarification is “which task should be performed?”

## 3. Underspecified requirements: explicit conditions do not yet narrow the acceptable solution set

Another situation occurs when the task type is known and some requirements are explicit, but the set of solutions satisfying those requirements remains much larger than the set the questioner would actually accept.

Kobalczyk and colleagues' Active Task Disambiguation study uses Bayesian Experimental Design to select clarifying questions and estimate their expected information gain over the feasible solution space. It studies how more informative questions can fill gaps in requirements; it does not prove that a hidden family of paths exists inside the model.

## 4. Premise-family ambiguity: the wrong kind of question may have been asked from the start

LIHUO's PATH FAMILY concept advances a higher-level research hypothesis: different premises or problem frameworks may generate different families of paths. If the initial framework excludes an important condition, the system may not merely fail to select one candidate path; an entire family of explanatory directions may never form.

This is related to, but not identical with, the first three problems. CLAM, AmbiBench, and Active Task Disambiguation provide prior methods for ambiguity detection, task identification, and active clarification. They do not directly prove the existence of PATH FAMILY inside a model, nor do they measure generation, suppression, or recruitment across premise families.

## 5. Diagnose the level of failure before deciding what to clarify

- **Is the task known but a reference unclear?** Use input clarification rather than guessing a pronoun, entity, or context.
- **Can the instruction and examples support multiple tasks?** Clarify the intended task and check whether examples match the instruction.
- **Is the task known but the requirement underspecified?** Ask questions that distinguish acceptable solutions; use external tests or verifiable conditions where necessary.
- **Might the current problem framework itself be too narrow?** Compare alternative premise families and examine whether the problem type, responsibility position, applicable conditions, and evidence entry points change with the framework.

Evaluation should not look only at whether the final answer is correct. It should also record the number of clarification turns, user burden, coverage of candidate tasks, whether alternative premises were examined, and whether results can be reproduced with the same model and comparable budget.

## Position and evidentiary boundary

The first three kinds of ambiguity have external research methods available for comparison. The fourth, premise-family ambiguity, is an extension proposed by LIHUO and remains a research hypothesis requiring operationalization and falsification. The fact that a model can ask clarifying questions does not prove that it can explore across premise families.

**Unclear input, unclear task, and an incomplete problem framework are failures at different levels. Distinguish the level first, then decide what needs clarification.**

## Source materials

- Kuhn, L., Gal, Y., & Farquhar, S. (2022; revised 2023). [*CLAM: Selective Clarification for Ambiguous Questions with Generative Language Models*](https://arxiv.org/abs/2212.07769).
- Tamkin, A., Handa, K., Shrestha, A., & Goodman, N. (2023). [*Task Ambiguity in Humans and Language Models*](https://arxiv.org/abs/2212.10711). ICLR 2023.
- Kobalczyk, K., Astorga, N., Liu, T., & van der Schaar, M. (2025). [*Active Task Disambiguation with LLMs*](https://arxiv.org/abs/2502.04485).
- LIHUO Theory V3, Part C, PATH FAMILY, and Part G, Question Premise Diversity.
- `perspectives/human-ai-communication/06_a_narrow_problem_frame_can_suppress_entire_path_families.md`

*This article distinguishes methods tested in external research from LIHUO's premise-family hypothesis, which remains to be validated.*
