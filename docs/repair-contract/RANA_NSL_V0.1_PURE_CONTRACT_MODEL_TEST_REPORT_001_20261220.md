# RANA｜NSL V0.1 純契約模型測試報告 001

**日期：** 2026-12-20  
**法位：** MODEL TEST EVIDENCE / RESEARCH ONLY / NOT ACCEPTED  
**測試對象：** `tests/contract_models/nsl_contract_model.py`  
**契約來源：** `RANA_NEGATIVE_STATE_LIFECYCLE_MINIMUM_CONTRACT_CANDIDATE_V0.1_20261220.md`  
**分支：** `research/triad-v015-consolidated-review-001`

---

## 1. 執行摘要

本輪以純 Python 參考模型執行 NSL 最小狀態轉移測試，沒有修改 RANA production Source。

| 項目 | 結果 |
|---|---:|
| 確定性測試向量 | 16 / 16 PASS |
| 有界事件序列探索 | 28,602 個 transition steps |
| 指定安全不變式違反 | 0 |
| 本輪發現並修正的模型缺口 | 1：Post-Clear Challenge ID replay |
| Python | 3.13.5 |

測試程式 Blob：`29839a80de908fe5a53f88d4693e1a509e609aff`  
對應 Commit：`87b420abf1bb039fdf80ed3a5e6477768eedc331`

這是參考模型的局部證據，不是完整契約證明，也不是 RANA 工程系統的測試結果。

## 2. 測試向量

| ID | 檢查內容 | 結果 |
|---|---|---|
| NSL-001 | Retry 成功不解除舊負狀態 | PASS |
| NSL-002 | 修復證據附加不等於解除 | PASS |
| NSL-003 | Authority scope 不匹配時拒絕解除 | PASS |
| NSL-004 | Authority 無效／未知時拒絕解除 | PASS |
| NSL-005 | Restore 缺少事件鏈時轉為 UNKNOWN | PASS |
| NSL-006 | 新 Attempt 不覆寫舊 Attempt 紀錄 | PASS |
| NSL-007 | 同一 Claim 尚有另一負狀態時不得 ACCEPT | PASS |
| NSL-008 | Supersede 不刪除舊 Claim 負狀態 | PASS |
| NSL-009 | Post-Clear Challenge 使 Claim 暫停接受 | PASS |
| NSL-010 | Challenge upheld 後重新成為 ACTIVE | PASS |
| NSL-011 | Challenge rejected 後恢復原 CLEAR 狀態 | PASS |
| NSL-012 | 無適格裁定權限時不得解除 Challenge | PASS |
| NSL-013 | Restore 事件序號缺口／多出事件時 UNKNOWN | PASS |
| NSL-014 | Authority Cut 不匹配時拒絕解除 | PASS |
| NSL-015 | 同一 Claim 的全部負狀態解除後才可 ACCEPT | PASS |
| NSL-016 | 已使用的 Challenge ID 不得再次重放 | PASS |

## 3. 本輪發現的真實模型缺口：Challenge ID Replay

初版模型允許下列序列：

1. CLEAR_AUTHORIZED。
2. 使用 Challenge ID X 提出挑戰。
3. Challenge 被有權裁定者駁回，恢復 CLEAR_AUTHORIZED。
4. 再次使用相同 Challenge ID X 提交另一份挑戰。
5. 初版模型再次接受該 ID。

這暴露出候選契約未明確規定 Challenge／Lifecycle Event 的唯一識別與重放處理。

### 修正

參考模型新增已使用 Challenge ID 集合：
- 每個 Challenge ID 第一次被接收時即登記。
- 不論首次因無 prior clear 而拒絕，或成功進入 challenge，都不可再次使用同一 ID。
- 重複 ID 追加拒絕事件，不改變既有有效狀態。
- NSL-016 專門驗證同 ID 在 challenge 被駁回後不能重放。

此修正目前只存在於參考模型。契約文件仍需增補 event identity、idempotency key、replay scope 與保留期間等規範，不能把模型修正誤認為正式契約已完成。

## 4. 有界探索範圍

探索九種操作：
- retry success / retry failure
- remediation scope match / mismatch
- clear valid / invalid
- challenge
- challenge upheld / rejected

遍歷長度 1 至 4 的所有操作序列，總計 28,602 個 transition steps。

檢查兩項不變式：
1. 狀態為 CLEAR_UNDER_CHALLENGE 時，Claim 不得 ACCEPT。
2. 狀態為 UNKNOWN 時，Claim 不得 ACCEPT。

結果：0 violation。

這不是全狀態空間證明；不包含併發排程、分散式時序、持久化故障注入或實際 Host／Runner 執行。

## 5. 證據限制

本模型刻意使用布林輸入作為外部 oracle：
- authority_valid
- evidence_valid
- adjudicator_valid

模型沒有證明這些 oracle 的來源、授權根、撤銷新鮮度或命題適用性。這些仍屬 Governance Root／Authority Contract 待解問題。

Restore 檢查只驗證：
- 事件數量與 expected_count 一致；
- sequence 連續；
- 第一個事件是 NEGATIVE_STATE_CREATED。

它不能證明事件內容未遭竄改，也不能證明 expected_count 本身可信。不能將此檢查稱為密碼學完整性或不可變性證明。

本模型亦未處理：
- 多執行緒／多節點 race；
- 同一 claim 的並行 clear/challenge；
- 真實時間、late revocation 的 effective-time 判定；
- challenge ID 跨節點唯一性及永久保留策略；
- 事件簽章、可信日誌、storage rollback；
- 外部 consumer、webhook、mirror、offline node；
- RC-16／17／21 端到端接受條件。

## 6. 下一個最小增量

1. 將 event_id／challenge_id 的唯一性、作用域及 idempotency 規則補入契約候選。
2. 擴展模型：同一 Claim 多負狀態、多 Challenge、跨 Attempt 與 Recovery 交錯。
3. 加入並行操作的交錯測試，尋找 clear/challenge race。
4. 由獨立審查者檢查模型與契約是否一致，再決定是否轉成工程測試。

## 7. 最終判定

**MODEL RESULT：** 16/16 vectors PASS；28,602 bounded transition steps；0 violations on the two stated invariants。  
**MODEL FINDING：** 初版存在 Challenge ID replay，已在參考模型修正；契約仍待補強。  
**CONTRACT STATUS：** DESIGN CANDIDATE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。  
**ENGINEERING STATUS：** 未修改 production Source；未執行 CI Runner、Host 或 E3；未部署；未合併。

工程原則不變：先建立可測試的最小真實，再逐步擴大；模型通過不等於產品通過。
