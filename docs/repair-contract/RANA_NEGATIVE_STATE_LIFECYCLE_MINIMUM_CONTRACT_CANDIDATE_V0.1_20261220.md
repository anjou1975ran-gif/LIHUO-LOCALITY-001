# RANA｜Negative State Lifecycle 最小契約候選 V0.1

**文件編號：** RANA-NSL-MIN-V0.1  
**日期：** 2026-12-20  
**來源：** Repair Contract V0.15 三席第十五輪共同整合審查 C07  
**法位：** DESIGN CANDIDATE / RESEARCH ONLY / NOT ACCEPTED  
**目的：** 定義一個可測試的最小負狀態生命週期，防止 Retry、Recovery、Replay 或局部成功洗除既有失敗事實。

---

## 1. 問題定義

當某一 Claim 因授權來源不完整、Witness 未獲命題授權、Join Cut 不可比較、Recovery lineage 未知或其他明確條件而不能成立時，系統必須保留該次判定及其證據。

後續 Retry、重新計算、取得新資料或局部修復，可能產生新的 Attempt 結果；但不能因此改寫舊 Attempt 的歷史，也不能自動解除舊 Claim 上仍有效的限制。

本契約只處理「負狀態如何建立、延續、解除與稽核」，不定義所有 Failure Universe，也不替任何外生治理根指定 owner 或政策。

## 2. 最小資料模型

每一個負狀態紀錄至少包含：

| 欄位 | 意義 |
|---|---|
| negative_state_id | 此負狀態的唯一識別 |
| claim_id | 所屬 Claim |
| subject / operation / scope | 被判定的對象、操作及適用範圍 |
| attempt_id | 產生此判定的 Attempt |
| decision_cut | 判定所依據的 Exact Cut／版本界線 |
| reason_code | 明確且可機讀的拒絕／未成立原因 |
| evidence_refs | 支持此判定的證據引用及其不可變識別 |
| created_by | 建立判定的執行者／元件識別 |
| created_at | 建立時間；時間可信度另行聲明 |
| lifecycle_events | 後續 retry、修復、clear、supersede 等事件鏈 |

欄位存在不代表欄位內容可信。每個 evidence reference、creator identity、decision cut 及時間來源仍須依其各自契約驗證。若必要欄位缺失或不可驗證，不得將該負狀態視為已解除。

## 3. 最小狀態與事件

本候選採用「事件追加、狀態由事件推導」的模型。以下狀態名稱是設計候選，不是已批准的正式列舉值。

- **ACTIVE**：負狀態已建立，仍阻止相關 Claim 被接受。
- **REMEDIATION_PROPOSED**：已有修復主張，但尚未證明修復成立。
- **CLEAR_AUTHORIZED**：有適格授權者依適用規則核准解除；不代表其他 Claim 或其他 scope 自動解除。
- **SUPERSEDED**：此負狀態被一個明確的新 Claim／新 lineage 取代；原紀錄仍保留。
- **RETAINED**：歷史事件永久保留於可稽核紀錄；這是保存屬性，不是解除狀態。

最小事件：

1. NEGATIVE_STATE_CREATED
2. RETRY_STARTED
3. RETRY_COMPLETED
4. REMEDIATION_EVIDENCE_ATTACHED
5. CLEAR_REQUESTED
6. CLEAR_AUTHORIZED
7. CLEAR_REJECTED
8. CLAIM_SUPERSEDED

事件應追加，不得以覆寫舊紀錄的方式模擬生命週期。若底層儲存不支援 append-only，必須另有可驗證的版本鏈／防竄改機制；本候選不指定其技術實作。

## 3.1 Event Identity、Idempotency 與 Replay 防護

第十五輪後續純模型測試發現：若 Challenge 被駁回後允許重用同一 Challenge ID，舊請求可被重新提交並再次改變狀態。因此本候選補入以下最低要求：

- 每一筆 lifecycle event 必須有唯一的 event_id；同一 append-only log domain 內不得重用。
- 每一個 challenge request 必須有唯一 challenge_id，並綁定 claim_id、negative_state_id、scope、decision_cut 與提出者。
- challenge_id 一經接收即消耗；無論該請求後續被接受或拒絕，都不得以同一 ID 再次觸發狀態轉移。
- 重複 event_id／challenge_id 必須記錄為 replay/duplicate rejection，不得重複執行原狀態轉移。
- 同一 ID 的重送若需取得原處理結果，只能回傳原事件的既有處理結果，不得產生第二次狀態變更。
- ID 唯一性範圍、跨節點協調方式、保留期間及儲存 rollback 後的防重放能力仍待規格化；在無法證明唯一性時，不得宣稱 replay protection 已成立。

這是契約候選補強，不代表已證明分散式 ID 唯一性或生產環境的 exactly-once semantics。

## 4. 不可互相冒充的四種結果

| 結果 | 可表示的事實 | 不可推導 |
|---|---|---|
| RETRY_SUCCEEDED | 新 Attempt 在其自身條件下成功 | 舊負狀態已解除 |
| DEFECT_REMEDIATED | 已提交修復證據，且修復主張通過指定驗證 | 有權解除者已批准 |
| AUTHORIZED_CLEAR | 適格授權已針對指定 Claim／scope／cut 解除限制 | 其他 Claim、scope 或歷史紀錄消失 |
| ACCEPT | Claim 在其完整適用契約下成立 | 其他未涵蓋的 universe 或 profile 也成立 |

**核心規則：** RETRY_SUCCEEDED != DEFECT_REMEDIATED != AUTHORIZED_CLEAR != ACCEPT。

## 5. 最小解除條件

解除必須針對精確的 negative_state_id + claim_id + scope + applicable cut，並至少具有：

1. 原始 reason_code 與 evidence_refs 可讀取。
2. 對應缺口已被明確描述，不可用籠統的「重試成功」代替。
3. 修復證據引用可核驗，且其適用範圍覆蓋原缺口。
4. 解除者的 authority、scope、有效期間及撤銷狀態可驗證。
5. 解除決定綁定 exact claim、scope、attempt lineage 及 decision cut。
6. 解除事件被追加保存，並可由獨立讀取路徑回讀。
7. 若任何條件未知、不可比較、來源不可用或授權無法驗證，解除結果必須是 NOT CLEARED／UNKNOWN，而不是預設通過。

此處的「適格授權者」仍是治理依賴；本文件不自行創造該授權者，也不宣稱授權根已被證明。

## 6. Retry 與 Recovery 規則

- Retry 必須建立新的 attempt_id，不可沿用舊 Attempt 身分。
- Retry 結果只對新 Attempt 的明確 scope/cut 有效。
- Retry 不刪除、不覆寫、不自動解除原負狀態。
- Recovery／Restore 必須保留 negative-state event lineage；若無法證明歷史完整，相關 Claim 維持 NOT CLEARED。
- 舊狀態與新狀態若因 scope、cut 或 lineage 不同而不可比較，不得將新狀態視為舊狀態的解除。
- SUPERSEDED 只表示新 Claim/lineage 取代後續判斷位置；不得刪除舊 Claim 的歷史或偽裝成舊缺口已修復。

## 7. 最小判定表

| 情境 | 必要結果 |
|---|---|
| 原 Claim 為 ACTIVE，Retry 成功但無修復證據 | 原狀態仍 ACTIVE |
| 有修復證據，但 authority 未驗證 | NOT CLEARED |
| 有授權解除，但 scope 不涵蓋原缺口 | CLEAR_REJECTED／NOT CLEARED |
| Recovery 後缺少部分歷史事件 | UNKNOWN／NOT CLEARED |
| 新 Claim 成功，但與舊 Claim scope/cut 不同 | 新 Claim 獨立判定；舊紀錄保留 |
| 完整修復證據、適格授權及精確綁定均可核驗 | 可對該指定 Claim/scope 產生 CLEAR_AUTHORIZED |
| CLEAR_AUTHORIZED 後仍有其他未解除 negative state | Claim 不得 ACCEPT |

## 8. 初始 Normative Test Vectors（候選）

這些是可供後續形式化的初始向量，不是已執行測試或工程 PASS。

| ID | 輸入／事件序列 | 預期結果 |
|---|---|---|
| NSL-001 | CREATE(ACTIVE) → RETRY_STARTED → RETRY_COMPLETED(SUCCESS) | 原負狀態仍 ACTIVE |
| NSL-002 | CREATE(ACTIVE) → REMEDIATION_EVIDENCE_ATTACHED | 只進入 REMEDIATION_PROPOSED，不自動 CLEAR |
| NSL-003 | CLEAR_REQUESTED，但 authority scope 不匹配 | CLEAR_REJECTED |
| NSL-004 | CLEAR_REQUESTED，但 authority freshness/revocation UNKNOWN | NOT CLEARED |
| NSL-005 | RESTORE 後 event chain 缺少中間事件 | UNKNOWN／NOT CLEARED |
| NSL-006 | 新 Attempt 成功，attempt_id 與 decision_cut 不同 | 不覆寫舊 Attempt／舊狀態 |
| NSL-007 | 一個 negative state 已 CLEAR_AUTHORIZED，另一個仍 ACTIVE | Claim 不得 ACCEPT |
| NSL-008 | CLAIM_SUPERSEDED | 舊紀錄保留；新 Claim 獨立評估 |

## 8.1 Claim-Level Acceptance Serialization（競爭條件補強）

第二輪研究模型顯示：若 ACCEPT 只依賴先前讀取到的「所有 negative states 已解除」結果，而讀取與提交之間沒有原子性條件，另一節點可能在兩者之間提交新的 Challenge。此時舊讀取仍可能被錯誤提交為 ACCEPT。

最低候選要求：
- 每個 Claim 維護單調遞增的 lifecycle generation／version；任何會改變該 Claim 接受資格的事件（建立負狀態、clear、challenge、challenge resolution、supersede、recovery reconciliation）均須使 generation 前進。
- ACCEPT 必須綁定 Claim ID、scope、Exact Cut、generation，以及該 Claim 當下完整的 negative-state set。
- ACCEPT 的「讀取／核對 generation 與全體狀態／提交接受決定」必須由同一原子交易、compare-and-set 或具等價線性化保證的機制完成。
- 若 generation 在提交前改變、negative-state set 改變、任何狀態為 ACTIVE／UNKNOWN／CLEAR_UNDER_CHALLENGE，或快照不可比較，該次 ACCEPT 必須拒絕並重新評估。
- ACCEPT 是特定 generation/cut 的決定。後續新事件使 generation 前進時，舊 ACCEPT 不得被當作新 generation 的當前接受狀態；下游 consumer 必須能辨識其 generation 已過期。
- 此候選只要求可證明的原子／線性化語義，不指定資料庫、鎖、共識協定或交易 primitive。若實作無法提供該語義，應回報 NOT TESTABLE／NOT ACCEPTED，不得假裝有原子性。

**重要限制：** generation counter 本身若可被 rollback、分叉或重用，並不能提供充分防護。其持久性、唯一性、authority 與 recovery lineage 仍需由上位契約處理。

## 8.2 Recovery Lineage Completeness 與 Generation Fencing

第三輪模型研究辨認出：只把 Generation 提高，不能證明舊 Snapshot 中遺失的後續事件已被恢復。舊 Snapshot 可能保留 CLEAR_AUTHORIZED，卻漏掉 Snapshot 之後提交的 Challenge／Revocation。

最低候選要求：
- Recovery 必須同時驗證 generation/fencing 與 event lineage completeness；兩者不能互相代替。
- Recovery lineage 必須綁定 snapshot event high-water mark、恢復目標 cut、可驗證的後續事件連續範圍及權威來源。
- 若無法證明 Snapshot 之後的事件完整，所有受影響的 Claim／Negative State 必須進入 UNKNOWN／NOT CLEARED；不得只因 generation 已遞增就恢復舊 CLEAR。
- 若後續事件完整且可驗證，必須依序重播／reconcile，讓任何 Challenge、Revocation、Clear、Supersede 及 recovery event 反映在恢復後狀態。
- 外生 fencing epoch／high-water mark 必須能抵抗同一 recovery domain 的 rollback、fork 與 reuse；若其本身與 Snapshot 同源回滾，不能作為獨立 fencing 證據。
- 恢復後的 generation 必須前進，但前進本身只表示新恢復世代，不表示內容已完成 reconciliation。

## 8.3 Consumer Acceptance Token 與 Freshness

接受決定不得只以可重播的 ACCEPT 布林值或舊 receipt 傳遞給 Consumer。

最低候選要求：
- ACCEPT token 至少綁定 Claim、scope、Exact Cut、Claim generation、authority epoch 與 decision lineage。
- Consumer 必須依其適用政策核對 token generation／authority epoch 是否仍為當前有效值，並確認該 Claim 在該 generation 沒有 ACTIVE、UNKNOWN 或 CLEAR_UNDER_CHALLENGE 狀態。
- 若 Consumer 無法取得當前 freshness／revocation 狀態，必須拒絕、暫停或標記 UNKNOWN；不得將舊 token 當成永久有效。
- Recovery、Challenge、Revocation 或其他會改變接受資格的事件，必須使舊 token 失效或要求重新驗證。
- Consumer 本身若離線，重新上線時必須先完成 freshness／lineage reconciliation，再恢復接受；不得先使用快取 ACCEPT 再補查。
- 此候選不指定同步協定、快取 TTL 或一致性 primitive；其政策與可用性取捨仍待明確決定。

## 8.4 Offline Consumer、Reconnect 與 Event Catch-up

第四輪純模型採用嚴格撤銷敏感 Profile：Consumer 離線時，快取 ACCEPT token 不構成當前授權；重新連線後，必須完成 freshness 與事件歷史核對才能恢復接受。

最低候選要求：
- Consumer 離線期間不得把快取 ACCEPT／舊 token 當成當前有效授權；若產品選擇允許離線操作，必須另定明確的 Offline Lease Profile，不能暗中沿用線上接受語義。
- Offline Lease 至少明確綁定 Claim、scope、Exact Cut、authority epoch、generation、有效期限、最大可接受撤銷延遲及可驗證的時間來源；若時鐘可信度或 lease freshness 不可驗證，應拒絕或標記 UNKNOWN。
- Reconnect 必須先取得當前 authority status／high-water mark，再取得 Consumer cursor 之後的事件範圍；在完整核對前，不得先使用快取 ACCEPT。
- Event catch-up 必須檢查序號連續、重複、順序、epoch 轉換及事件適用範圍。缺漏、重複、亂序、無法驗證來源或無法解釋的 epoch transition，均須 UNKNOWN／NOT CLEARED。
- 若 Consumer 的 cursor 跨越 authority epoch 變更，必須取得獨立可信的 epoch-transition proof 與完整 reconciliation snapshot；本候選不允許僅憑普通事件序列跨 epoch 推定狀態連續。
- Reconnect 後只有在 token 綁定的 Claim／scope／cut／generation／authority epoch 與當前狀態完全相符，且所有適用 Negative State 均已解除時，才能恢復 ACCEPT。
- Consumer 在離線期間若已執行具外部副作用的操作，重新連線時還必須另外處理重放、重複執行及補償；本節的接受判定不等於證明外部副作用可回滾。

**可用性取捨：** 嚴格離線拒絕能降低撤銷延遲風險，但犧牲離線可用性。若業務必須離線運作，應以獨立、明示風險上限的 Offline Lease Profile 處理；不得把 fail-open 包裝成 freshness 已驗證。

## 9. 非目標與未決事項

本候選不決定：
- Governance Root 的實際 owner、信任錨、政策來源及遞迴停止機制。
- Authority／Revocation Universe 的完整盤點方法。
- 最終一致性、時間戳可信度、跨域因果順序及 finality primitive。
- 儲存、簽章、append-only log、WORM、透明日誌或資料庫交易的具體選型。
- 全部 consumer、offline node、webhook、mirror、export 或外部副本的全球失效證明。
- RC-16／17／21 的完整端到端接受條件。

這些依賴未定，不阻止本候選作為有限範圍的研究與測試起點；但不得在依賴未成立時宣稱全域 CLEAR 或 ACCEPT。

## 10. Post-Clear Challenge 與追溯性失效

本候選初版的額外自我審查缺口：CLEAR_AUTHORIZED 之後，可能才收到延遲的撤銷事件、上位授權修正、被回滾的 authority snapshot 證據，或證明原解除者當時其實無權的材料。若系統把 CLEAR_AUTHORIZED 視為不可再質疑的終局狀態，便可能把錯誤解除永久化。

因此：
- CLEAR_AUTHORIZED 是一個有來源、有 cut、有授權依據的解除決定，不是不可撤銷的真理宣告。
- 新證據若指向解除授權在其適用時間／scope 上無效，必須追加 POST_CLEAR_CHALLENGE，不得刪改原 CLEAR_AUTHORIZED 事件。
- Challenge 在獨立核驗完成前，相關 Claim 的當前接受狀態須降為 CLEAR_UNDER_CHALLENGE／NOT CLEARED；歷史上曾發出 clear 的事實仍保留。
- Challenge 被駁回，必須記錄理由、證據及有權裁定者；Challenge 被確認，必須建立新的 ACTIVE negative state 或撤銷原 clear 的有效性，並保留完整事件鏈。
- 不得僅因收到較晚時間的撤銷訊息，就推定其對較早 cut 具有追溯效力；必須由適用的治理／時間規則判定其 effective time 與 scope。
- 若無法判斷新證據是否追溯影響原 clear，狀態保持 UNKNOWN／CLEAR_UNDER_CHALLENGE，不得默認維持 ACCEPT。

新增候選事件：
9. POST_CLEAR_CHALLENGE
10. CLEAR_CHALLENGE_UPHELD
11. CLEAR_CHALLENGE_REJECTED

此規則避免「先解除、後到的撤銷永遠無法影響」與「任何晚到事件都任意追溯」兩種相反錯誤。具體時間／finality 規則仍屬治理依賴，本文件不自行決定。

## 11. 法位與下一步

**本文件狀態：** DESIGN CANDIDATE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。

下一步只需先完成三件事：
1. 由獨立審查者檢查狀態轉移是否存在洗除、重放、跨 scope clear 或 recovery 遺失路徑。
2. 把 NSL-001 至 NSL-008 轉成可執行的純契約／模型測試；測試結果須獨立記錄。
3. 再選一個有限 claim profile，驗證負狀態事件鏈能否在其明確邊界內保存與解除。

不得將本文件直接視為 V0.16 正式規格，不得因文件新增而宣稱 Source、Runner、Host 或 E3 已通過。

---

**工程原則：** 新成功不能抹去舊失敗；只有針對原缺口、由適格權限核准、並可回讀驗證的解除事件，才能解除指定範圍的負狀態。
