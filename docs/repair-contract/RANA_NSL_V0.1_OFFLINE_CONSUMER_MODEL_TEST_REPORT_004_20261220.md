# RANA｜NSL V0.1 Offline Consumer／Reconnect 模型測試報告 004

**日期：** 2026-12-20  
**法位：** MODEL TEST EVIDENCE / RESEARCH ONLY / NOT ACCEPTED  
**模型：** `tests/contract_models/nsl_offline_consumer_model.py`  
**契約：** NSL V0.1 minimum contract candidate  
**Profile：** STRICT REVOCATION-SENSITIVE / OFFLINE FAIL-CLOSED  
**分支：** `research/triad-v015-consolidated-review-001`

---

## 1. 執行摘要

本輪建立離線 Consumer 快取接受、斷線期間撤銷、重新連線事件補齊及 freshness 核對的有限參考模型。

| 項目 | 結果 |
|---|---:|
| 確定性模型向量 | 11 / 11 PASS |
| 主要負向情境 | 事件缺漏、重複、亂序、generation 回退、epoch 變更 |
| 離線政策 | 快取 ACCEPT 不構成離線期間的當前授權 |
| Cross-epoch recovery | 無獨立可信 snapshot／transition proof 時 UNKNOWN |

模型在 Python 3.13.5 研究環境執行。GitHub 保存的模型程式與本輪執行的參考模型內容一致；本結果不是 production Source、CI Runner、Host 或 E3 的測試證據。

## 2. 測試結果

| ID | 檢查 | 結果 |
|---|---|---|
| R4-001 | 離線期間快取 token 不構成當前授權 | PASS |
| R4-002 | Reconnect 取得撤銷事件後拒絕舊 ACCEPT | PASS |
| R4-003 | 無法連到 authority 時 fail-closed 為 UNKNOWN | PASS |
| R4-004 | Event sequence 有缺口時 UNKNOWN | PASS |
| R4-005 | 重複事件被拒絕 | PASS |
| R4-006 | 事件亂序被拒絕 | PASS |
| R4-007 | Cross-epoch 但沒有可信 snapshot／transition proof 時 UNKNOWN | PASS |
| R4-008 | 無狀態變更且 token 仍為當前 generation 時，完成 reconciliation 後可接受 | PASS |
| R4-009 | 本地 assertion 不可刷新舊 token | PASS |
| R4-010 | 宣稱高 water mark 卻省略中間事件時拒絕 | PASS |
| R4-011 | Event generation 回退或末端 generation 不吻合時拒絕 | PASS |

## 3. 最小模型語義

Reconnect 流程：
1. 取得當前 authority generation、authority epoch、event high-water mark 及 Claim state。
2. 取得 Consumer cursor 之後的事件。
3. 驗證序號連續、無重複／亂序、generation 單調遞增且末端吻合 high-water mark。
4. 驗證事件 epoch；本模型不允許未經獨立證明的跨 epoch 重建。
5. 最後核對 cached token 的 Claim、generation、authority epoch 與當前 Claim state。
6. 任一必要資訊不可用或不一致，結果為 UNKNOWN／NOT CLEARED。

## 4. 本輪重要設計判斷

### 4.1 Offline cache 不是 freshness proof

Consumer 斷線期間可能發生撤銷。故在此嚴格 Profile 中，舊 ACCEPT token 只能作為歷史資料，不能作為當前授權。

### 4.2 Reconnect 不能先用後查

必須先取得 current status 與完整事件 catch-up，再恢復接受。缺漏、重複、亂序或 generation 不一致都 fail-closed。

### 4.3 Offline availability 是明確政策取捨

嚴格 fail-closed 會犧牲離線可用性。若業務必須離線執行，需另外設計 Offline Lease Profile，明確定義 scope、期限、最大撤銷延遲、可信時間來源及可接受風險；不能將離線 fail-open 說成 freshness 已驗證。

## 5. 證據限制

本模型不驗證：
- 事件簽章、authority identity 或 revocation source 的真實可信度。
- High-water mark 是否由獨立且不可回滾的治理根提供。
- 真實網路分割、跨區域事件傳輸、分散式共識及線性化。
- 時鐘漂移、可信時間、Offline Lease 及離線副作用的重放／補償。
- Cross-epoch transition proof 的實際格式與信任根。
- 外部 Consumer 是否在現實部署中執行本模型要求。

事件序號及 generation 在此為抽象欄位；模型通過不證明其來源不可偽造。

## 6. 下一步

1. 針對 Offline Lease Profile 建立獨立候選，量化最大撤銷延遲與時鐘假設。
2. 建立多 Consumer／分割網路／重連競爭模型。
3. 確認 authority high-water mark、event authenticity 與 epoch transition proof 的外部治理依賴。
4. 交由獨立席位攻擊本輪模型與契約。

## 7. 最終判定

**MODEL RESULT：** 11/11 deterministic vectors PASS。  
**PROFILE：** STRICT REVOCATION-SENSITIVE / OFFLINE FAIL-CLOSED。  
**CONTRACT CHANGE：** NSL V0.1 §8.4 新增 Offline Consumer／Reconnect／Event Catch-up 候選規則。  
**CONTRACT STATUS：** DESIGN CANDIDATE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。  
**ENGINEERING STATUS：** 無 production Source 修改；無 Runner／Host／E3；無部署；無合併。

此報告只支持有限模型內的行為，不代表整個 RANA 已解決離線授權或撤銷問題。
