# 《AI殺很大！》V0.4.0｜Walkthrough 049
# 上海飯局：自然語言主張抽取邊界

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** ISOLATED CANDIDATE PASS / 22 TESTS PASS / NOT DEPLOYED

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

## 驗證結果

- GitHub Actions：[Run 50901860304](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50901860304) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12。
- compileall：PASS。
- Unit tests：22/22 PASS。
- Clean-process walkthrough：PASS。
- Clear utterance candidate：READY_FOR_EVIDENCE_AUDIT；source span verified。
- 048 audit：SUPPORTED_ACCEPTED，source ID preserved。
- Ambiguous、low-confidence、incomplete、forged span candidates：HOLD。
- Unsupported but high-confidence candidate：仍由 048 拒絕。
- World version drift：要求重新審查。
- Runtime ledger valid；write_performed：false；SAVE：NONE；MAIN modification：NONE；deployment：NONE。

首輪測試發現 Runtime.version 為唯讀 property；測試改用唯讀 version view 模擬版本變化，未修改 Runtime，也未繞過檢查。第二輪 Runner 全部通過。

## 限制

本模組不自行呼叫 LLM，也不負責自然語言理解；它驗證上游抽取候選的結構、原文 span、歧義標記與信心欄位。信心分數不是事實機率。
