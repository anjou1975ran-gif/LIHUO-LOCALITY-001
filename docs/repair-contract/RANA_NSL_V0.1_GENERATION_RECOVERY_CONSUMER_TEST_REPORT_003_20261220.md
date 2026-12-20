# RANA｜NSL V0.1 Generation／Recovery／Consumer 模型測試報告 003

**日期：** 2026-12-20  
**法位：** MODEL TEST EVIDENCE / RESEARCH ONLY / NOT ACCEPTED  
**模型：** `tests/contract_models/nsl_generation_recovery_model.py`  
**契約：** NSL V0.1 minimum contract candidate  
**分支：** `research/triad-v015-consolidated-review-001`

---

## 1. 執行摘要

| 項目 | 結果 |
|---|---:|
| 確定性模型測試 | 10 / 10 PASS |
| Challenge／Clear 事件排列 | 24 種順序全部檢查 |
| 已重現的失效路徑 | Naive restore rollback、stale consumer token |
| 已補入候選契約 | Recovery Lineage Completeness、Consumer Acceptance Token Freshness |

本輪模型在 Python 3.13.5 研究環境執行。測試為純參考模型，不是 production Source、GitHub Actions Runner、Host 或 E3 測試。

## 2. 測試結果

| ID | 檢查 | 結果 |
|---|---|---|
| R3-001 | Naive Restore 將狀態及 Generation 回滾，舊 CLEAR 復活 | COUNTEREXAMPLE REPRODUCED |
| R3-002 | 有 Fencing 但無可驗證後續事件鏈，恢復狀態必須 UNKNOWN | PASS |
| R3-003 | Challenge 後 Consumer 拒絕舊 Generation／Authority Epoch token | PASS |
| R3-004 | Naive Consumer 仍接受舊 token | COUNTEREXAMPLE REPRODUCED |
| R3-005 | Authority Epoch 不匹配時拒絕 token | PASS |
| R3-006 | 同一 Negative State 的競爭 Challenge 不得雙重轉移 | PASS |
| R3-007 | Clear／Challenge 四操作共 24 種事件排列 | PASS |
| R3-008 | 外部 Fencing 不高於已觀察 Generation 時拒絕 Restore | PASS |
| R3-009 | 完整且可驗證的後續 Challenge replay，恢復後仍為 CLEAR_UNDER_CHALLENGE | PASS |
| R3-010 | 後續事件 replay 缺漏時恢復為 UNKNOWN | PASS |

## 3. 關鍵發現

### 3.1 Generation Fencing 不等於歷史完整

若 Snapshot 的狀態是 CLEAR_AUTHORIZED，而 Snapshot 後曾提交 Challenge，僅將 Generation 提高並恢復舊狀態，仍可能洗掉 Challenge。

因此 Recovery 至少需要兩個互不替代的證據：
1. 新的 fencing generation／authority epoch。
2. Snapshot high-water mark 之後的完整、可驗證事件 lineage。

缺少第二項時，受影響狀態必須 UNKNOWN／NOT CLEARED。

### 3.2 Consumer 不能永久信任舊 ACCEPT

若 Consumer 只保存 ACCEPT=true，沒有核對 Claim generation 與 authority epoch，後續 Challenge 不能阻止它繼續接受舊結果。

因此 ACCEPT token 必須綁定 generation、authority epoch、scope、Exact Cut 與 decision lineage；Consumer 在使用前須核對 freshness。離線後重新上線也必須先 reconcile。

### 3.3 事件排序仍是治理／分散式系統依賴

24 種排列測試只檢查模型中的序列化結果，不證明真實多節點能取得共同順序。事件排序 authority、partition 行為、跨節點 ID 唯一性與有效時間仍未知。

## 4. 已更新契約候選

NSL V0.1 新增：
- §8.2 Recovery Lineage Completeness 與 Generation Fencing。
- §8.3 Consumer Acceptance Token 與 Freshness。

此為研究候選更新，尚未選定 consensus、storage、transaction 或 cache primitive。

## 5. 證據限制

本模型的 external_fence、lineage_verified、expected_event_seq 及 Consumer current generation/authority epoch 均為抽象輸入。模型沒有證明這些輸入在實際部署中由獨立、不可回滾、具授權的來源提供。

本輪不證明：
- 真實分散式共識或線性化。
- event log 密碼學完整性、不可刪除性或永久保存。
- 跨區域災難復原的完整 universe。
- Consumer 離線期間的即時撤銷。
- RC-16／17／21 全域端到端 closure。

## 6. 下一步

1. 對 Recovery authority 與 external high-water mark 的共同依賴作獨立審查。
2. 檢查 Consumer offline／cache／reconnect 的有限狀態模型。
3. 檢查多個 Negative State 的 Claim-level atomicity 與 partial recovery。
4. 把有限模型向量交由獨立席位盲審；未經獨立審查不得升格為 ACCEPTED。

## 7. 最終判定

**MODEL RESULT：** 10/10 deterministic vectors PASS；24 event orders checked；two naive-path counterexamples reproduced.  
**DESIGN CHANGE：** Recovery lineage completeness 與 Consumer token freshness 已加入 NSL V0.1 候選。  
**CONTRACT STATUS：** DESIGN CANDIDATE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。  
**ENGINEERING STATUS：** 無 production Source 修改；無 Runner／Host／E3；無部署；無合併。

先建立可用且誠實標示範圍的模型，再逐步擴大；模型通過不等於分散式產品通過。
