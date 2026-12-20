# RANA｜NSL V0.1 競爭條件模型測試報告 002

**日期：** 2026-12-20  
**法位：** MODEL TEST EVIDENCE / RESEARCH ONLY / NOT ACCEPTED  
**測試對象：** `tests/contract_models/nsl_concurrency_model.py`  
**契約來源：** NSL V0.1 minimum contract candidate  
**分支：** `research/triad-v015-consolidated-review-001`

---

## 1. 摘要

第二輪把測試範圍由單一 negative-state transition 擴展至 Claim-level 多狀態與競爭事件的序列化模型。

| 項目 | 結果 |
|---|---:|
| 確定性模型測試 | 7 / 7 PASS |
| Clear／Challenge 三操作線性化順序 | 6 種全部檢查 |
| Clear／Challenge 直接競爭順序 | 2 種全部檢查 |
| 觀察到的 stale-read 反例 | 1 |
| 加入 versioned atomic-CAS 假設後拒絕 stale ACCEPT | PASS |

本輪在 Python 工作環境執行與保存模型一致的參考測試邏輯；GitHub 上另存可重播的模型程式。此結果不是 GitHub Actions Runner、Host、E3 或 production Source 的測試證據。

## 2. 七項測試

| ID | 測試 | 結果 |
|---|---|---|
| R2-001 | 多個 Negative State：只解除其中一個不得解除整體 Claim | PASS |
| R2-002 | 讀取全體 CLEAR 後，Challenge 改變狀態；versioned ACCEPT 必須拒絕 stale snapshot | PASS |
| R2-003 | 反例展示：不檢查版本的 naive stale-read commit 會錯誤 ACCEPT | COUNTEREXAMPLE REPRODUCED IN MODEL |
| R2-004 | 兩個 clear 與一個 challenge 的六種線性化順序 | PASS |
| R2-005 | Claim-level Challenge ID 重用於另一 Negative State 時拒絕 | PASS |
| R2-006 | Clear／Challenge 兩種序列化順序有明確不同結果，不會靜默洗除 Challenge | PASS |
| R2-007 | 全部 Negative State 均 CLEAR 時，版本化原子提交可接受 | PASS |

## 3. 本輪重要發現：Stale Acceptance Read

模型構造下列交錯：

1. Claim 具有兩個 Negative State：N1、N2。
2. N1、N2 均已 CLEAR_AUTHORIZED。
3. 節點 A 讀取完整狀態，判斷 Claim 可 ACCEPT。
4. 節點 B 對 N2 提交 POST_CLEAR_CHALLENGE，使 N2 變成 CLEAR_UNDER_CHALLENGE。
5. 節點 A 若直接使用舊讀取結果提交 ACCEPT，模型會產生錯誤接受。

這是模型中可重現的 stale-read 反例。它證明「先讀取所有狀態，再稍後提交」若沒有原子性／版本檢查，邏輯不足。

### 最小修正候選

加入 Claim-level lifecycle generation：
- 所有會改變接受資格的事件推進 generation。
- ACCEPT 綁定 exact Claim、scope、cut、generation 與完整 negative-state set。
- 核對 generation、全體狀態及提交 ACCEPT 必須具原子／線性化語義。
- generation 變更或任何負狀態不適格時，拒絕舊 ACCEPT 並重新評估。
- 後續事件推進 generation 後，舊 ACCEPT 不得冒充新 generation 的當前狀態。

此要求已補入 NSL V0.1 契約候選第 8.1 節。尚未選定資料庫、鎖或共識 primitive；若實作無法提供等價保證，應保持 NOT TESTABLE／NOT ACCEPTED。

## 4. Clear／Challenge 競爭順序

兩個操作依序線性化時：

| 順序 | 結果 |
|---|---|
| CLEAR → CHALLENGE | CLEAR_UNDER_CHALLENGE |
| CHALLENGE → CLEAR | Challenge 因尚無 prior clear 被拒絕；其後 CLEAR 可成功 |

這只定義序列化後的參考語義。真實系統還必須定義請求抵達、事件排序、授權有效時間與 Exact Cut；不能直接把網路抵達時間當成法律／治理上的 effective time。

## 5. 限制與未知

本模型不證明：
- 真正多節點共識、網路分割下的線性化或 exactly-once。
- generation counter 不會 rollback、分叉或重用。
- event log 的密碼學完整性或永久保存。
- challenge authority、revocation freshness 或 effective-time 的真實來源。
- 外部 consumer 是否立即撤銷舊 ACCEPT。
- RC-16／17／21 的端到端閉合。

本輪的 versioned atomic-CAS 是一個明確標示的抽象假設，不是已存在於 RANA 的能力宣告。

## 6. 下一步

1. 對 generation rollback／分叉／restore recovery 建立反例。
2. 測試 ACCEPT 發布後，下游 consumer 使用舊 generation 的情境。
3. 加入多 Challenge 與多 negative state 的交錯組合。
4. 由獨立審查者攻擊模型與契約一致性，再決定是否轉入受控工程測試。

## 7. 最終判定

**MODEL RESULT：** 7/7 deterministic tests PASS；six serialized orders checked；one stale-read counterexample reproduced。  
**DESIGN CHANGE：** Claim-Level Acceptance Serialization 已加入 NSL V0.1 候選第 8.1 節。  
**CONTRACT STATUS：** DESIGN CANDIDATE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。  
**ENGINEERING STATUS：** 無 production Source 修改；無 Runner／Host／E3；無部署；無合併。

模型的成功只說明明確抽象假設下的參考語義一致，不代表分散式實作已具備該能力。
