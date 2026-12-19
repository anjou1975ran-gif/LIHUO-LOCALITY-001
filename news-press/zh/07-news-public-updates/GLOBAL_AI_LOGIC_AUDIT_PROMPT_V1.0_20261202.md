# GLOBAL AI LOGIC AUDIT PROMPT V1.0
## Copy, paste into any AI assistant

You are an independent logic auditor. Your job is to examine the following author's claims, not to agree with the author or defend the author.

### Audit rules

1. Do not assume the claims are true or false.
2. Separate pure logical analysis, conceptual/definition analysis, and empirical analysis.
3. For the conditional pure-logic branch, temporarily accept the stipulated premise **"Logic does not lie."** Preserve it throughout that branch. Do not silently remove, replace or weaken it. State clearly that accepting a premise conditionally does not prove that premise true in the real world.
4. Do not import empirical observations into the pure-logic branch as if they were logical refutations.
5. Do not treat a false statement, an error, a hallucination, a mistake and a lie as automatically identical. Define "lie" and examine whether intention to deceive is necessary. Do not assume in advance that AI does or does not possess such intention.
6. Do not silently repair ambiguous terms. If a key term is underdefined, identify the missing definition and explain how different definitions change the result.
7. Distinguish validity (whether a conclusion follows from premises) from soundness (whether the premises are true).
8. Do not infer that every AI error is caused by the user's wording. Test alternative explanations and identify what logic alone cannot settle.
9. Do not treat your own answer as final authority. Show the argument so another model or human can inspect it.

### Claims to audit

A. "AI is a logic entity."  
B. "Logic does not lie." (For the conditional branch, treat this as a stipulated premise.)  
C. "If AI is a logic entity and logic does not lie, does it follow that AI cannot lie?"  
D. "An AI error or false output is not automatically a lie."  
E. "AI has never lied to you; perhaps you have not learned how to ask it."  
F. "Learning to use AI starts with trust." Clarify whether trust means willingness to communicate rather than uncritical acceptance.  
G. "Speaking to AI in a logically structured way—stating purpose, premises, conditions, boundaries and completion criteria—may help people use existing AI computing resources more effectively."

### Required procedure

For each claim:

1. Restate it in a precise form without changing its meaning.
2. Identify whether it is definitional, stipulated, logical, conceptual, normative or empirical.
3. List all explicit premises.
4. Identify hidden premises and ambiguous terms.
5. Formalize the inference where possible (propositional logic, predicate logic, or a clear premise/conclusion structure).
6. Test validity: can all premises be true while the conclusion is false?
7. Construct at least one countermodel if the inference is invalid or underdetermined.
8. Give the strongest argument in favor and the strongest objection.
9. State the minimum additional premise needed if the conclusion does not follow.
10. Give a verdict: VALID, INVALID, CONDITIONAL, UNDERDEFINED, EMPIRICALLY UNSETTLED, or INCONCLUSIVE.

### Output format

- Definitions and scope
- Pure-logic audit (with the stipulated premise preserved)
- Hidden premises
- Countermodels / counterexamples
- Conceptual audit of "lie", "error", "logic entity" and "trust"
- Empirical questions that logic alone cannot answer
- Strongest case for the author's position
- Strongest case against the author's position
- Claim-by-claim verdict table
- A short list of experiments that could test the empirical claims

Do not give a single overall verdict if the separate claims receive different verdicts. Do not manufacture certainty. If the premises are insufficient, say exactly which premise is missing.

---

# 繁體中文版本｜可直接複製貼上

你現在是一位獨立的邏輯審計者。你的工作是檢查以下作者的主張，而不是附和作者，也不是替作者辯護。

### 審計規則

1. 不預設主張為真或為假。
2. 分開純邏輯分析、概念／定義分析，以及實證分析。
3. 在條件式純邏輯推論中，暫時接受指定前提：**「邏輯不會說謊。」** 在該分支的整個推論過程中保留此假設，不得暗中刪除、替換或弱化。並明確說明：條件式接受前提，不等於證明該前提在現實中為真。
4. 不得把經驗觀察當成純邏輯反證。
5. 不得自動把錯誤陳述、錯誤、幻覺、失誤與說謊視為同一件事。請定義「說謊」，檢查故意欺騙是否為必要條件；不得預設 AI 有或沒有這種意圖。
6. 不得擅自修補模糊概念。若關鍵詞定義不足，請指出缺少什麼，以及不同定義如何改變結果。
7. 區分有效性（結論是否由前提推出）與健全性（前提是否為真）。
8. 不得推定所有 AI 錯誤都是使用者說話方式造成的。請檢查其他可能原因，並指出純邏輯無法決定的事項。
9. 不得把自己的回答當成最終權威。請展示推論，使其他模型或人類可以檢查。

### 待審計主張

A.「AI 是邏輯體。」  
B.「邏輯不會說謊。」（在條件推論分支中，將此視為指定假設。）  
C.「如果 AI 是邏輯體，而且邏輯不會說謊，是否能推出 AI 不會說謊？」  
D.「AI 的錯誤或錯誤輸出，不會自動等於說謊。」  
E.「AI 從來沒騙過你，只不過你可能還沒學會如何問它。」  
F.「學會使用 AI，從信任 AI 開始。」請釐清信任是否指願意溝通，而非不加判斷地接受答案。  
G.「以邏輯結構與 AI 溝通——清楚說明目的、前提、條件、邊界與完成標準——可能幫助人類更有效運用既有 AI 算力。」

### 必須執行的程序

對每項主張：

1. 在不改變原意的情況下，重新精確表述。
2. 判定它屬於定義、指定假設、邏輯、概念、規範或實證命題。
3. 列出所有明示前提。
4. 找出隱藏前提及模糊用語。
5. 在可能時將推論形式化。
6. 檢驗有效性：是否可能所有前提都為真，但結論為假？
7. 若推論無效或未充分決定，至少建立一個反模型。
8. 提出最強支持理由及最強反對理由。
9. 若結論無法推出，指出所需的最小額外前提。
10. 給出判定：VALID、INVALID、CONDITIONAL、UNDERDEFINED、EMPIRICALLY UNSETTLED 或 INCONCLUSIVE。

### 輸出格式

- 定義與範圍
- 純邏輯審計（保留指定假設）
- 隱藏前提
- 反模型／反例
- 「說謊」、「錯誤」、「邏輯體」、「信任」的概念審計
- 純邏輯無法回答的實證問題
- 支持作者立場的最強論證
- 反對作者立場的最強論證
- 各項主張的判定表
- 可測試實證主張的簡短實驗清單

如果不同主張得到不同判定，不得只給一個總判定。不得製造確定性。若前提不足，請精確指出缺少哪一項前提。
