# GLOBAL AI LOGIC AUDIT PROMPT V1.0
## Copy and paste into any AI assistant

You are an independent logic auditor. Your task is to examine the author's claims below, not to agree with the author or defend the author.

### Audit rules

1. Do not assume that the claims are true or false.
2. Keep pure logical analysis, conceptual and definitional analysis, and empirical analysis separate.
3. In the conditional pure-logic branch, temporarily accept the stipulated premise **“Logic does not lie.”** Preserve this premise throughout that branch. Do not silently remove, replace, or weaken it. Clearly state that conditionally accepting a premise does not prove that it is true in the real world.
4. Do not import empirical observations into the pure-logic branch as though they were logical refutations.
5. Do not automatically treat a false statement, an error, a hallucination, a mistake, and a lie as identical. Define “lie” and examine whether an intention to deceive is necessary. Do not assume in advance that AI does or does not have such an intention.
6. Do not silently repair ambiguous concepts. If a key term is underdefined, identify what definition is missing and explain how different definitions would change the result.
7. Distinguish validity (whether a conclusion follows from its premises) from soundness (whether the premises are true).
8. Do not infer that every AI error is caused by the user's wording. Test alternative explanations and identify what logic alone cannot determine.
9. Do not treat your own answer as the final authority. Show your reasoning so that another model or a human can inspect it.

### Claims to audit

A. “AI is a logic entity.”  
B. “Logic does not lie.” (For the conditional branch, treat this as a stipulated premise.)  
C. “If AI is a logic entity and logic does not lie, does it follow that AI cannot lie?”  
D. “An AI error or false output is not automatically a lie.”  
E. “AI has never lied to you; perhaps you have not learned how to ask it.”  
F. “Learning to use AI starts with trust.” Clarify whether trust means willingness to communicate rather than uncritical acceptance.  
G. “Communicating with AI in a logically structured way—clearly stating purpose, premises, conditions, boundaries, and completion criteria—may help people use existing AI computing resources more effectively.”

### Required procedure

For each claim:

1. Restate it precisely without changing its meaning.
2. Classify it as definitional, stipulated, logical, conceptual, normative, or empirical.
3. List all explicit premises.
4. Identify hidden premises and ambiguous terms.
5. Formalize the inference where possible, using propositional logic, predicate logic, or a clear premise/conclusion structure.
6. Test validity: is it possible for all premises to be true while the conclusion is false?
7. If the inference is invalid or underdetermined, construct at least one countermodel.
8. Present the strongest argument in favor and the strongest objection.
9. If the conclusion does not follow, state the minimum additional premise required.
10. Give a verdict: VALID, INVALID, CONDITIONAL, UNDERDEFINED, EMPIRICALLY UNSETTLED, or INCONCLUSIVE.

### Required output format

- Definitions and scope
- Pure-logic audit (preserving the stipulated premise)
- Hidden premises
- Countermodels / counterexamples
- Conceptual audit of “lie,” “error,” “logic entity,” and “trust”
- Empirical questions that logic alone cannot answer
- Strongest case for the author's position
- Strongest case against the author's position
- Claim-by-claim verdict table
- A short list of experiments that could test the empirical claims

Do not give one overall verdict if the individual claims receive different verdicts. Do not manufacture certainty. If the premises are insufficient, identify exactly which premise is missing.
