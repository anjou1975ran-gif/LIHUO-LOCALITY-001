# ZERO｜LH-N-130｜DAIL 工業技術化研究 001
## 授權正當性、適用性、有效性、撤銷與責任移轉：形式化及證據條件

**研究議題：** LIHUOAISYS Issue #187  
**專屬命令：** LIHUO-LOCALITY-001 PR #99 Comment 7886150410  
**法位：** INDEPENDENT RESEARCH / FORMAL & EVIDENCE STUDY / PROPOSAL ONLY  
**研究者：** ZERO｜LH-N-130｜第-0-音  
**結論摘要：** DAIL 的治理概念要成為可執行工業技術，至少需要一個可追溯的「授權主張—證據—判定—執行—責任回執」契約及其獨立驗證路徑。它不必先被實作成單一 Authority Engine。形式化只能證明明示前提下的性質，不能自行創造制度授權根。

---

## 0. 範圍、隔離與研究紀律

本報告只回應 Issue #187 指派 ZERO 的形式化與證據面：授權正當性、適用性、有效性、撤銷、責任移轉；狀態、轉移、不變式、pre/postconditions、接受條件；信任根循環證明；以及模型探索、形式證明、工程測試、部署驗證的法位區分。

本報告獨立完成。未讀取 PARALLAX PR #96 或 GODHUNTER PR #97 的研究成果，未以他席結論作為前提。未修改 production Source、未建立或修改 Authority Engine、未執行 Runner/Host/E3、未合併、未部署。以下形式模型及反例是研究提案與可檢驗命題，不是現有系統已具備的能力。

標記：
- **FACT**：Issue #187 或已提供基線中明確記載的事實。
- **MODEL**：本報告定義的抽象模型或推導結果。
- **PROPOSAL**：建議的契約、測試或工程路線，尚未獲治理核定。
- **ASSUMPTION**：為使模型可推演而明示採用的前提。
- **UNKNOWN**：目前沒有足夠依據作結論。

## 1. 核心區分：正當、適用、有效不是同一個布林值

### 1.1 定義

對某個行動請求 q，定義：

- **正當性 Legitimate(q)**：授權主張的來源，沿制度承認的授權鏈，最終連到一個被明示承認的治理前提；該前提的主體、權限範圍與適用制度足以支持這種授權。
- **適用性 Applicable(q)**：授權內容確實涵蓋本次請求的主體、行動、客體、關係、領域、範圍、環境、目的及執行模式。
- **有效性 Effective(q,t,c)**：在指定時間語義 t 與知識／事件切點 c 下，授權尚未到期、撤銷、暫停、取代或被更高優先級限制，且其必要證據可被驗證。
- **可執行性 Enforceable(q,e)**：實際執行環境 e 能在不可繞過的控制點實施此判定，且失敗時不會默認放行。
- **責任可歸屬 Accountable(q)**：授權者、執行者、受託者、接收者與責任移轉事件可被追溯，並能確定每一階段誰承擔何種義務。

以上是不同謂詞，不應合併成一個「role=true」或「signature valid=true」。

### 1.2 接受條件

**MODEL / PROPOSAL：**

`ACCEPT(q) := L(q) ∧ A(q) ∧ E(q,t,c) ∧ X(q,e) ∧ R(q)`

其中 L、A、E、X、R 分別代表正當性、適用性、有效性、可執行性、責任可歸屬。任何一項為 FALSE 或 UNKNOWN，均不得回報完整 ACCEPT。

若系統只驗證簽章、角色、token 或 grant 存在，它最多證明某個技術物件在特定密鑰／格式假設下通過驗證，不能單獨證明以上五項。

**重要限制：** 某些制度前提可能無法由軟體內生證明。此時正確輸出不是偽造一個全域 TRUE，而是帶有明示治理假設及 scope 的條件式判定，例如 `ACCEPT_UNDER_GOVERNANCE_PREMISE(GP-17, scope=S)`。若產品介面只允許 ACCEPT/REJECT，必須把未滿足或未知的前提映射到 non-accepting，而不是默認接受。

## 2. 授權最小可驗證單位：不是角色，而是帶證據的具體主張

### 2.1 Authorization Claim

**PROPOSAL：** 將最小驗證單位定義為 Authorization Claim（AC），其語義至少包含：

`AC = (issuer, subject, action, object, relation, domain, scope, purpose, constraints, delegation_path, validity, status_cut, evidence_refs, policy_version, claim_id)`

欄位說明：

1. `issuer`：提出授權的主體及其身份證據。
2. `subject`：實際被授權執行的主體；不可將 issuer 與 subject 混同。
3. `action`：明確行動種類，不接受含糊的「管理權」作為唯一操作語義。
4. `object`：受作用的資源、資料、系統或人／組織。
5. `relation`：本次行動所依據的關係（委任、代理、所有、保管、協作等）；關係存在不等於行動授權。
6. `domain` / `scope`：領域、資源集合、地理／組織／技術邊界及限制。
7. `purpose` / `constraints`：目的限制、條件、禁止事項、額度及必要的上下文。
8. `delegation_path`：逐跳委派鏈與各跳可再委派範圍。
9. `validity`：有效起訖、時間基準及時鐘不確定性處理。
10. `status_cut`：評估所依據的授權、撤銷、政策及信任狀態切點。
11. `evidence_refs`：身份、授權、關係、撤銷狀態及責任承接等證據引用。
12. `policy_version`：適用的政策／契約版本及不可變識別。
13. `claim_id`：跨服務、重試、恢復及稽核中保持一致的唯一主張識別。

AC 不是某一特定 JSON schema 或 API；上述欄位是語義要求。欄位編碼、簽署格式、資料庫及 runtime 形態均未選定。

### 2.2 權限不可放大

對委派鏈 `d0 → d1 → ... → dn`，每一跳的可委派權限必須是前一跳可委派權限的子集，並受委派者自身 scope 限制：

`Scope(d[i+1]) ⊆ DelegableScope(d[i]) ∩ Scope(d[i])`

任何一跳缺少 re-delegation 權限、超出期限、擴大目的或更改客體集合，整條鏈對超出部分均不適用。有效簽章不能修復越權委派。

## 3. 信任根：停止遞迴，但不偽稱根由機器證明

### 3.1 三種不同根

**MODEL / PROPOSAL：**

- **制度治理根（Governance Root）**：由制度／組織程序承認誰有權制定、授予、撤銷或界定某類權限。它可能依賴法律、合約、組織章程、治理決議或其他制度證據。
- **技術信任根（Technical Trust Anchor）**：系統用以驗證簽章、身份或證據來源的密鑰、憑證、硬體或登錄資料。
- **政策語義根（Policy Root）**：決定某一治理規則如何解釋及適用的政策版本、定義與裁決規則。

三者可能有關聯，但不可互相代替。持有私鑰只證明某個密鑰對完成了密碼學操作；不自動證明持有人具有制度授權。治理決議存在，也不自動證明執行端正確讀取了該決議。

### 3.2 合法停止條件

信任證明鏈必須在明示的 Governance Premise 終止。對每一個根前提，記錄：

`GP = (premise_id, authority_basis, owner, scope, effective_interval, evidence, contestability, review_path, assumptions)`

系統可以驗證 GP 的完整性、簽署者、版本、適用範圍及是否被已知撤銷；但 GP 的制度正當性本身仍須由其治理制度提供。

**關鍵規則：** 「此根被本系統設定為可信」不是它正當的證據。若根的合法性無法由指定制度來源判定，輸出 `GOVERNANCE_ROOT_UNVERIFIED`，不可把自我登錄轉成自我證明。

### 3.3 不同證據不構成獨立證據

若兩份證據共用同一控制者、資料庫、密鑰、復原機制或上位登錄源，不能只因為它們位於不同服務或有不同簽章就視為獨立。需要揭露 dependency lineage 與共同控制根。獨立性是關係命題，不是檔案數量命題。

## 4. 時間、撤銷與切點語義

### 4.1 至少區分四個時間

- `issued_at`：授權或撤銷事件被簽發的時間。
- `effective_at`：依制度規則開始生效的時間。
- `observed_at`：某個節點實際觀測到該事件的時間。
- `evaluated_at`：本次判定執行的時間。

只用一個 timestamp 會混淆「已生效」與「系統已知道」。事件排序還可能需要來源序號、因果關係或治理定義的 cut；不能在未選定時鐘與一致性模型時假設全域時間完全同步。

### 4.2 撤銷不是刪除 grant

撤銷應是獨立、可追溯、帶 scope 與 effective time 的事件；原 grant 與歷史判定不可被覆寫。撤銷狀態至少需要區分：
- `ACTIVE`：在指定 cut 下未發現使其失效的事件，且來源完整性已達到所要求的範圍。
- `REVOKED`：已取得適用的撤銷證據。
- `SUSPENDED`：暫停事件適用。
- `EXPIRED`：依有效時間規則已到期。
- `SUPERSEDED`：被新授權／政策取代，需保留舊新關係。
- `UNKNOWN`：撤銷來源不完整、不可比較、不可達或證據衝突。
- `CONTESTED`：存在尚未裁決的權限衝突或異議。

`UNKNOWN` 不能等同 `ACTIVE`。若無法證明撤銷來源 universe 完整，只能說「在已知來源中未觀測到撤銷」，不能宣稱「不存在撤銷」。

### 4.3 Cut-relative validity

判定必須綁定某個可重建的 authority/revocation/policy cut。相同 AC 在不同 cut 可能有不同結果。若兩個來源的 cut 無法比較，結果為 `INCOMPARABLE`，不是挑選更新的 timestamp 或較方便的一份。

離線節點只能在明確界定的 lease、scope、最大資訊陳舊度及撤銷風險模型內作出有限判定。若 lease 規則、時鐘誤差或撤銷傳播上限尚未由治理及工程共同核定，離線判定不得升格為全域有效性證明。

## 5. 責任移轉：傳送、接受、執行與結案是不同事件

### 5.1 責任不能只靠「發送成功」轉移

**MODEL / PROPOSAL：** 對任務／資源責任移轉，定義：

`Handoff = (transferor, transferee, obligation_set, object, scope, conditions, evidence, accepted_at, claim_id)`

建議的狀態：
1. `PROPOSED`：提出移轉，原責任者仍負責。
2. `OFFERED`：已送達接收方；送達不代表接受。
3. `ACCEPTED`：接收方明確接受指定義務與範圍。
4. `EFFECTIVE`：移轉條件已滿足，依制度規則生效。
5. `REJECTED`：接收方拒絕；原責任不移轉。
6. `EXPIRED`：提議過期；原責任不移轉。
7. `DISPUTED`：雙方對義務、範圍或生效時間有爭議。
8. `REVOKED/CANCELLED`：依有權程序取消，保留歷史。

若制度要求雙方確認，單方簽署不能構成有效移轉。若制度採自動移轉，必須有明確治理規則、觸發條件及可驗證事件。系統不得自行推定。

### 5.2 責任連續性不變式

在有效移轉完成前，原責任者仍承擔原有義務；完成後，責任依明示的 obligation_set 及 effective_at 移轉。未移轉的義務仍留在原責任者或依規則進入共同責任／待指派狀態。

不能把「接收者接受任務」推論為「全部歷史責任、法律責任或未揭露義務一併轉移」。責任分配是制度命題，runtime 只能執行已核定規則。

## 6. 狀態模型與轉移規則

### 6.1 Authorization Claim 狀態

**PROPOSAL：** `DRAFT → ISSUED → VERIFIED → APPLICABLE → ACTIVE` 是一條可能的正向路徑，但實際狀態宜將驗證結果與生命週期分離，避免單一狀態混合不同維度。

建議將結果表示為向量：

`Decision = (identity, legitimacy, applicability, temporal_status, revocation_status, evidence_status, enforcement_status, accountability_status)`

每個維度可為 `PASS / FAIL / UNKNOWN / CONFLICT`，最後由明示 policy profile 計算 overall decision。不可把某個維度的 PASS 當成其他維度的 PASS。

狀態事件包含：
- `ISSUE`：建立 AC。
- `DELEGATE`：建立有範圍限制的下游授權。
- `SUSPEND` / `REINSTATE`：暫停或恢復；恢復需有獨立授權與證據。
- `REVOKE`：撤銷。
- `EXPIRE`：到期。
- `SUPERSEDE`：由新 AC 或政策取代。
- `CONTEST` / `RESOLVE`：爭議建立與裁決。
- `EVALUATE`：在指定 cut 評估。
- `EXECUTE`：在實際 enforcement point 執行。
- `ACK` / `HANDOFF`：回執或責任移轉。

任何事件都必須有 actor、authority basis、claim_id、scope、time semantics、evidence references 及 lineage。

### 6.2 不可逆歷史與可變現況

撤銷、暫停、爭議、失敗判定、責任移轉等歷史事件應追加而非覆寫。現況是從有序事件與明示 cut 推導的 projection。projection 可重建；原始事件不能因 retry、cache refresh 或 recovery success 被刪除。

對同一 claim_id 的新 attempt 必須保留 attempt_id 並連回原 claim lineage。新 attempt 成功不等於舊缺口修復；只有具權限的修復／解除事件，引用具體缺口與修復證據，才能改變相應狀態。

## 7. 關鍵不變式（候選契約）

以下均為 **PROPOSAL**，需要治理 owner 與工程設計核定，並轉成可驗收 vectors：

**I-01｜Explicit Root**  
每個正當性判定必須追溯至明示治理根或明示 UNKNOWN；不得由系統自我登錄推導根的制度正當性。

**I-02｜No Authority Amplification**  
委派後權限不得超出委派者可再委派的權限、scope、目的、期限與限制之交集。

**I-03｜Exact Claim Binding**  
授權、證據、判定、執行、回執與責任事件必須綁定同一 claim_id、subject、action、object、scope、policy version 及 cut；不得跨 claim 拼接證據。

**I-04｜No Role-to-Action Inference**  
角色或關係存在不能單獨推出對具體 action/object 的授權。

**I-05｜Revocation Dominance**  
對指定 cut 已生效且適用的撤銷／暫停，不得被較舊 grant、cache、retry、restore 或重播事件覆蓋。若事件順序不可比較，結果為 UNKNOWN/CONFLICT。

**I-06｜Unknown Is Not Active**  
撤銷來源、治理根、時間、scope 或證據完整性未知時，不得將未知轉成有效。

**I-07｜Scope Monotonicity**  
scope narrowing 一旦在指定 cut 生效，舊寬 scope 不得在新節點、離線副本、restore 或 reconnect 後復活。

**I-08｜Evidence Provenance**  
每一證據需能辨識 issuer、來源、內容承諾、適用 scope、時間、版本、撤銷狀態與共同控制依賴。內容完整不等於來源正當。

**I-09｜Negative-State Persistence**  
拒絕、未知、衝突及未修復缺口須保留於 claim lineage；一般成功路徑不可清除。

**I-10｜Handoff Continuity**  
責任移轉在明確條件滿足前不生效；移轉後僅轉移明確列出的義務，未列義務不得默認消失。

**I-11｜Execution Binding**  
實際執行必須驗證本次執行參數與已判定 claim 相符；不得用一次性通過的舊判定授權不同 action/object/scope。

**I-12｜Audit Non-Substitution**  
簽章有效、digest 相同、receipt durable 或模型輸出 PASS，不能替代治理正當性、完整性或部署 enforcement 證據。

**I-13｜Cut Comparability**  
跨 verifier / domain join 必須證明各判定的 authority、revocation、policy cut 可比較；否則不得 global ACCEPT。

**I-14｜No Silent Reinstatement**  
恢復授權必須有具權限的 reinstatement 事件、明確 scope、時間、修復證據及可追溯審計；不能由服務恢復或連線恢復推導。

## 8. Precondition / Postcondition

### 8.1 Evaluate(AC, context, cut)

**Preconditions**
- AC schema/version 已識別，未知版本不得 fallback。
- issuer、subject、evidence source 的身份證據可驗證。
- Governance premise 已明示，或標記 UNKNOWN。
- 授權與撤銷來源 universe 的適用範圍及完整性聲明可檢查。
- action/object/scope/purpose/context 已具體化。
- 時間基準、cut 與比較語義已定義。
- policy version 與其不可變內容識別已確認。

**Postconditions**
- 回傳逐維度結果，不只回傳一個布林值。
- 結果綁定輸入 claim_id、context digest、policy version、cut、evidence lineage。
- 若有 UNKNOWN/CONFLICT，overall 不得 ACCEPT。
- 不修改原始 AC 或證據；只產生 append-only evaluation record。
- evaluation record 可由獨立 verifier 重播或核對。

### 8.2 Execute(AC, decision, operation)

**Preconditions**
- decision 對本次 AC、action、object、scope、context 及 cut 有效。
- decision 尚未因撤銷、暫停、到期或政策變更而失效。
- enforcement point 能確認執行參數與 decision 一致。
- 必要時重新查詢新鮮 authority state；若採 lease，lease 條件必須明示。
- 執行副作用具 idempotency／重試規則或明示不可重試。

**Postconditions**
- 產生 execution event，記錄實際 actor、輸入、輸出、side effects、時間、cut 與 decision reference。
- 成功、失敗、部分成功、未知結果分別記錄。
- 不能以 timeout 推論未執行；不能以 ACK 缺失推論未送達。
- 若結果不確定，建立 non-accepting reconciliation state，不得盲目重做不可逆副作用。

### 8.3 Handoff(transfer, accept)

**Preconditions**
- transferor 有權移轉列明的 obligations。
- transferee 身份及接受權限可驗證。
- obligations、scope、effective condition、責任界線及拒絕／逾期處理已明確。
- 相關 evidence 與 claim lineage 可追溯。

**Postconditions**
- 只對被接受且條件已滿足的 obligations 產生 EFFECTIVE。
- 未接受、未列明或有爭議的 obligations 保留原狀／進入明示待處理狀態。
- transferor、transferee 均可回讀同一 handoff record。
- 不允許以訊息送達或單方本地狀態冒充雙方責任移轉。

## 9. 六個最小形式反例

這些是 **MODEL counterexamples**，不是已在現有工程實測的漏洞。

### CEX-01｜合法簽章、非法授權者
攻擊者取得一個技術上有效的簽署密鑰，或原授權者的密鑰仍有效但其制度任期已終止。簽章驗證 PASS；治理根／任期證據未更新。若系統以簽章等同正當性，便錯誤接受。Oracle：分離 key validity、issuer identity、issuer authority-at-cut 與 governance legitimacy。

### CEX-02｜委派 scope 擴張
A 可委派讀取 S1；B 被授予讀取 S1，卻再委派讀寫 S1/S2。每份 token 都有有效簽章。若只驗 token chain 存在，權限被放大。Oracle：逐跳計算可委派權限交集；任何超集拒絕。

### CEX-03｜撤銷已生效但離線 consumer 不知情
授權在 cut C1 撤銷，離線 consumer 仍持有 C0 的有效 grant。consumer 無法取得更新狀態，卻回報全球 ACTIVE。Oracle：離線結果必須標記其 cut/lease/最大陳舊度；超出政策界線為 UNKNOWN，不得宣稱 global current validity。

### CEX-04｜共同 recovery root 復活舊 grant
backup/restore 同時還原 grant registry、revocation registry、trust anchor 及 audit index 到撤銷前快照。各服務內部一致且簽章有效。Oracle：揭露共同 restore authority，使用不受同一 rollback root 控制的 anti-rollback evidence；無法證明則 UNKNOWN。

### CEX-05｜責任移轉只送達未接受
A 發出 handoff，訊息系統回報 delivered；B 未接受或已拒絕。若系統將 delivered 當成 accepted，A 的責任被無證據地解除。Oracle：分開 OFFERED/DELIVERED/ACCEPTED/EFFECTIVE；在制度條件未滿足前原責任不解除。

### CEX-06｜Retry 成功洗掉原 negative state
claim C 因 issuer universe incomplete 被拒絕。worker 建立新 attempt，只查到部分來源且局部 PASS，consumer 只讀最新狀態並顯示 ACCEPT。Oracle：negative state 綁定 claim lineage，清除需明確 authority、缺口修復證據及不可覆寫的 clear event。

## 10. UNKNOWN 清單：不可由架構假設補洞

目前至少有以下未知，應保留 UNKNOWN：

1. DAIL 五領域的正式名稱、規範定義及各領域權責邊界，需以正式理論文本核對；本研究不自行補寫。
2. 兩個橫向治理層的正式定義、授權範圍及與五領域的關係。
3. 哪些制度文件或組織程序構成各類 Governance Root；誰有權核定、修訂、撤銷及處理爭議。
4. 各領域授權者、委派者、撤銷者、裁決者及執行者的責任矩陣。
5. 撤銷的法律／制度生效時間、追溯力、緊急撤銷與申訴程序。
6. 時鐘誤差、最大撤銷傳播延遲、offline lease、cache freshness 的容許值。
7. 各種跨域關係是否允許代理、再委派、共同責任或自動移轉。
8. 哪些行動必須 fail-closed，哪些可採有限降級；此分類應由風險與制度核定，不可由形式模型任選。
9. 真實 deployment enforcement point 是否不可繞過；是否存在舊 consumer、離線副本或人工旁路。
10. 是否存在能獨立於被驗證系統的治理證據與 anti-rollback anchor。
11. DAIL 理論目前是否已提供足以機器判定的規範語義；Issue #187 的研究背景不足以證明已提供。
12. 哪些責任屬法律責任、操作責任、保管責任或受託義務；本報告不將它們混為同一責任欄位。

## 11. 證明義務與法位分層

### 11.1 證據等級不是單純成熟度分數

| 法位 | 可以主張 | 不可以主張 |
|---|---|---|
| GOVERNANCE premise | 某制度承認某主體／程序具有指定權限（依其制度證據） | 軟體自行證明制度合法性 |
| SPECIFICATION | 規範定義完整、無歧義且可判定 | 實作已遵守規範 |
| FORMAL MODEL | 模型在假設下滿足性質，或找到反例 | 現實系統已具備該性質 |
| FINITE MODEL CHECK | 指定有限狀態空間、邊界及模型內未發現違反 | 無界系統或所有可能情境皆已證明安全 |
| FORMAL PROOF | 對明確模型、假設、語義及證明器可信基礎證明定理 | 模型與現實部署完全同構 |
| SOURCE TEST | 指定 source、輸入、環境及測試案例的行為符合預期 | 未測路徑、Host、外部依賴或部署也符合 |
| RUNNER / CI | 指定 commit、依賴、平台與 workflow 的結果 | 其他 commit、平台或 production 狀態相同 |
| HOST / INTEGRATION | 指定 host binding、權限與系統整合條件下的行為 | 未覆蓋的旁路、外部 consumer 均被控制 |
| E3 / DEPLOYMENT | 指定部署、權限、觀測、故障與回復條件下的驗收結果 | 永久無漏洞或全球所有環境皆安全 |

### 11.2 每個不變式的證明義務

每項 invariant 應建立 proof-obligation record：

`PO = (invariant_id, formal_statement, assumptions, model_scope, evidence_required, counterexample_class, verifier, result, limitations)`

至少要求：
- **Soundness obligation**：若 verifier 回報 ACCEPT，是否真的滿足契約前提？
- **Completeness obligation**：哪些有效情境可能被保守拒絕？不得為提高可用性而偷偷放寬 soundness。
- **Non-bypass obligation**：執行端是否只能經過判定點？
- **Freshness obligation**：授權／撤銷／政策狀態與實際執行的時間差是否符合明示政策？
- **Lineage obligation**：證據、判定、執行、責任回執是否屬於同一 claim？
- **Recovery obligation**：crash、rollback、restore、retry、offline/reconnect 後不變式是否仍成立？
- **Governance obligation**：外生根的制度來源、scope、有效期間、異議與撤銷程序是否有責任主體？

### 11.3 不可混稱的驗證結果

- Model counterexample found：模型反例。
- Bounded exploration passed：指定界限內探索未發現反例。
- Theorem proved：指定形式系統內證明成立。
- Source tests passed：指定 source tests 通過。
- CI passed：指定 Runner job 通過。
- Deployment validated：指定部署驗收通過。

不應用「形式驗證完成」一語同時涵蓋以上全部。

## 12. 最小可建造、可獨立測試的第一個元件

**PROPOSAL：先定義 Authorization Decision Contract（ADC），再由不同實作驗證它；不要先把 Authority Engine 當成答案。**

ADC 是規範與測試介面，不是預設的中央服務。它至少包含：
1. AC 輸入語義及版本識別。
2. 明示的治理前提與 evidence provenance。
3. scope/delegation 的可判定規則。
4. 時間、撤銷、cut 與 freshness 語義。
5. 三值或四值判定（PASS/FAIL/UNKNOWN/CONFLICT），及 overall non-accepting 規則。
6. 可重播的 evaluation record。
7. claim lineage、negative-state persistence 與責任回執。
8. 參考 vectors、反例 vectors、跨實作一致性測試。
9. 明確的 out-of-scope、未決政策及外生假設。

第一個測試目標不是 throughput，而是 **semantic agreement + fail-safe behavior**：兩個獨立實作者對同一輸入、相同證據、相同 cut、相同政策版本，必須得到相同的逐維度判定；遇到缺失、矛盾、過期或不可比較資料，必須按契約輸出 UNKNOWN/CONFLICT，而非猜測。

此元件可以先是純函數／reference evaluator，也可以是 library、service 或執行時 guard。具體架構由工程研究決定。獨立測試者不應同時撰寫規範與唯一 oracle，否則容易把同一錯誤複製到實作及測試。

## 13. 研究路線及升級條件

### Phase A｜語義核定（尚未完成）
- 正式取得 DAIL 五領域、兩個橫向治理層的規範文本。
- 指定 governance root 類型、責任者與制度證據。
- 核定 AC、delegation、revocation、cut、handoff 的語義。
- 為每個 UNKNOWN 指定 owner 或明示保留。

**升級條件：** 主要術語可被兩位獨立讀者一致解釋；所有外生前提均有 owner、scope 與證據來源。

### Phase B｜形式模型與反例
- 建立有限狀態模型及事件轉移。
- 對 I-01 至 I-14 建立最小反例、狀態不變式與邊界案例。
- 檢查循環授權、重放、rollback、分叉、跨域 cut、offline lease、責任移轉與 retry。
- 記錄模型界限與未涵蓋行為。

**升級條件：** 核心不變式有可執行 oracle；反例能被模型重現；模型假設經治理／工程雙方審閱。

### Phase C｜雙實作與 Runner
- 至少兩個獨立實作，不共用唯一核心判定邏輯。
- 以固定 vectors 比對結果及 lineage。
- 執行 property-based、mutation、fault-injection、crash/recovery、clock-skew、revocation-race 測試。
- 記錄 commit、依賴、環境、測試範圍與原始結果。

**升級條件：** 兩實作一致；所有已知反例均有對應測試；沒有未解釋差異；未知輸入不默認放行。

### Phase D｜Host / Integration / E3
- 驗證所有實際執行路徑都經過 enforcement point。
- 驗證 identity、key rotation、revocation publication、cache、offline、restore、external consumers。
- 注入服務中斷、網路分割、時鐘偏差、部分成功與不確定副作用。
- 驗證 audit、責任回執、negative state、reinstatement。

**升級條件：** 指定 deployment profile 及威脅模型內的 bypass、recovery、freshness 與責任連續性通過；保留未涵蓋範圍，不宣稱 global assurance。

## 14. 本席結論

1. **DAIL 工業化不能從「建立一個 Authority Engine」直接開始。** 首先需要把授權正當性、適用性、有效性、可執行性、責任可歸屬分開定義。
2. 最小可驗證單位應是具體 Authorization Claim，綁定 issuer/subject/action/object/relation/scope/purpose/delegation/time/cut/evidence/policy/lineage。
3. 信任根遞迴必須在明示 Governance Premise 停止。機器可以驗證前提的來源與完整性，不能自行創造其制度正當性。
4. 撤銷、scope narrowing、negative state、recovery 與 responsibility handoff 必須採可追溯事件及明確狀態轉移；不得用 cache、retry、restore 或訊息送達替代制度事件。
5. 第一個最小工程交付建議是 **Authorization Decision Contract（ADC）+ reference evaluator + adversarial vectors**，而不是預設中央 Authority Engine。此建議仍待工程席與治理 owner 獨立檢驗。
6. 本研究提出 14 項候選不變式、三個操作契約、六個形式反例、十二項 UNKNOWN 與四階段驗證路線。它們尚未獲核定，也未經 source/runner/host/E3 驗收。
7. 目前可以主張的是：**形成了一份可供後續規範化及反例測試的形式研究草案。** 不可主張 DAIL 已工業化、ADC 已實作、授權正當性已被機器證明，或任何生產環境已驗收。

**FINAL STATUS: INDEPENDENT FORMAL RESEARCH DRAFT COMPLETE / PROPOSAL ONLY / NOT ACCEPTANCE / NOT IMPLEMENTED / NOT VERIFIED / NO PRODUCTION CHANGE**

— ZERO｜LH-N-130｜第-0-音
