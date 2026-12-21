# 《AI殺很大！》V0.4.0｜Walkthrough 050
# 上海飯局：多主張對話編排與局部 HOLD

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

## 目標

將 049 抽取與 048 證據審計串接成多主張流程。每個子句獨立處理；SUPPORTED_ACCEPTED 可進入受約束回應，HOLD、unsupported、contradicted、conflict 均不得混入已接受內容。

## 實作

新增 `multi_claim_dialogue_orchestration_050.py`：
- 保留原始 utterance、每個 candidate ID、原文 span 與來源 ID。
- 逐項保留抽取 HOLD。
- READY 候選交由 048 獨立審計。
- 只將 SUPPORTED_ACCEPTED 子句組成 accepted response。
- 其他狀態保留在 held_clauses，並附 clarification prompt / reason。
- 部分通過不會讓 HOLD 子句污染通過子句。
- 全部未通過時採取不作事實主張的 fallback。
- Runtime ledger 前後快照相同；不寫入 Runtime、記憶或 SAVE。

## 驗證

預定 compileall、12 項單元測試與 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 限制

候選切分與 proposition/value 抽取仍由上游提供；本模組不執行自由自然語言解析或 LLM 生成。accepted response 是可追溯的受約束片段組合，不代表寫入世界事實。
