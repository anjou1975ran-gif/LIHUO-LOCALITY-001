# 《AI殺很大！》V0.4.0｜Walkthrough 049
# 上海飯局：自然語言主張抽取邊界

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

## 目標

建立自然語言到結構化候選主張的安全邊界。上游人類／LLM 可提出候選，但候選不得直接成為事實；必須先驗證原句來源、歧義與抽取信心，再交由 048 證據審計。

## 實作

新增 `proposition_extraction_boundary_049.py`：
- 每個候選保留原句文字與精確字元 span。
- span 與原始 utterance 不一致即 HOLD。
- 一句話可拆成多個候選，逐項審查。
- 模糊、低信心、欄位不完整均 HOLD。
- READY 候選仍必須經 048 審計；有抽取信心不代表事實成立。
- 若 Runtime world version 在抽取後改變，要求重新審查。
- 不寫入 Runtime、記憶或 SAVE。

## 驗證

預定 compileall、12 項單元測試與 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 限制

本模組不自行呼叫 LLM，也不負責自然語言理解；它驗證上游抽取候選的結構、原文 span、歧義標記與信心欄位。信心分數不是事實機率。
