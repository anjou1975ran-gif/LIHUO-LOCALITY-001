# 《AI殺很大！》V0.4.0｜Walkthrough 048
# 上海飯局：對話主張審計與矛盾處理

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** ISOLATED CANDIDATE PASS / 22 TESTS PASS / NOT DEPLOYED

## 目標

對準備輸出的對話主張做來源審計。只接受可追溯到當事人物自己記憶的主張；矛盾不得由信心分數、票數或程式自行裁定；證據不足時要求澄清。

## 實作

新增 `dialogue_claim_audit_048.py`：
- 使用結構化 proposition key/value 與 actor-owned source ID，避免假裝能從任意自然語言可靠推斷事實。
- 核驗來源必須存在於當前 DialogueContextPacket。
- 核驗證據人物與對象範圍。
- 支持主張狀態：SUPPORTED_ACCEPTED、UNSUPPORTED_REJECTED、CONTRADICTED_REJECTED、CONFLICT_REQUIRES_CLARIFICATION。
- 同一 proposition 出現多個不同 value 時，完整保留所有衝突位置，不依信心值或多數決選贏家。
- 無證據與衝突時提供澄清問題。
- 報告唯讀，不改變 Runtime、記憶或世界狀態。

## 驗證結果

- GitHub Actions：[Run 50901102756](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50901102756) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12。
- compileall：PASS。
- Unit tests：22/22 PASS。
- Clean-process walkthrough：PASS。
- Supported claim：SUPPORTED_ACCEPTED，附來源 ID。
- Unsupported claim：UNSUPPORTED_REJECTED，附澄清問題。
- 矛盾位置保留多個 value，不依 confidence 或多數決裁定。
- Cross-actor evidence 與 packet 外來源均遭拒絕。
- Runtime ledger valid；audit read-only；SAVE：NONE；MAIN modification：NONE；deployment：NONE。

## 限制

目前 proposition/value 需由可信的上游抽取器或人工結構化；本模組不負責自然語言事實抽取，也不判定客觀真相。
