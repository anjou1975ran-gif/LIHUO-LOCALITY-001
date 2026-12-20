# PARALLAX｜DAIL 授權正當性與治理 Runtime 安全研究 V0.1

**任務：** LIHUOAISYS Issue #187  
**席位：** LH-N-120｜PARALLAX  
**專業面：** Security / Adversarial Analysis / Trust Boundaries  
**法位：** RESEARCH ONLY / INDEPENDENT SECURITY RESEARCH / NOT FORMAL PROMOTION  
**保存：** LIHUO-LOCALITY-001，PARALLAX 既有 PR #96 branch  
**基線：** DAIL Research V0.1/V0.2、Protocol V5.1.0 §P5.1-18B、Lighter V5.1.0、RANA Repair Contract V0.15  
**限制：** 不修改 production Source；不合併、不部署、不接 Host／Provider／Core；不新增制度或法源；不選定 trust root、owner、policy、cryptographic primitive、consensus、clock/finality mechanism 或唯一 Runtime 架構。  
**證據等級：** 文件基線分析、威脅建模與測試設計；未執行工程 Source、Runner、Host 或 E3。

---

## 0. Executive finding

**DAIL 可以定義授權語義與行動成立所需的結構條件；DAIL 的宣告本身不能證明宣告者有權授權，也不能讓被宣告的權限自動生效。**

已核對文件提供重要界線：

- DAIL Research V0.1 明列 DAIL != QUALIFICATION OWNER != AUTHORIZATION OWNER，並提出「DAIL defines the court; it does not become the judge」。
- Protocol V5.1.0 §P5.1-18B 將 DAIL 定位為語義來源、IR 定位為正規化、Coding 定位為連接、Runtime 定位為執行；Coding 不得創造 semantic standing 或升級 authority。
- Lighter V5.1.0 的 Attempt admission 要求 authorized origin、scope、opening snapshot、provenance，並拒絕 payload 自鑄 Attempt standing。
- Issue #187 明確要求區分制度授權、工程實作與證據法位。

以上是文件中的設計界線，不是已驗證的 Runtime 防護。

本席認為第一個安全問題不是先決定是否建立單一 Authority Engine，而是：

> **任何可能產生外部效果的元件，如何在效果真正發生的邊界，驗證誰以誰的名義、依哪條授權鏈、對哪個對象、在何種範圍與時間、基於哪份仍有效的證據，有權執行這一個精確行動？**

必須分開驗證：身份真實性、授權者正當性、委派適用性、時間與撤銷有效性、重播／效果唯一性、決策與實際效果的綁定。只驗證簽章、解析 DAIL、檢查角色名稱或查 issuer register，均不足以單獨成立以上命題。

**Authority Engine 是可能的實作選項，不是研究前提。** 集中式、分散式、既有外部身份系統或混合方式都可能成立；但若單一 Engine 可以自行宣告自己的信任根、issuer universe、資格並自我證明，它只是把自我授權集中到一個服務名稱下。

---

## 1. 文件基線（FACT）

| 來源 | 已核對內容 | 法位 |
|---|---|---|
| DAIL Research README，Blob ca2716f7e1818b683cdd65b1706681609c4dedf5 | RESEARCH / WORKING / NOT RUNTIME / NOT FORMAL PROMOTION；三份參考書 SEALED | 研究區存在，不授予 Runtime 權限 |
| DAIL V0.1，Blob 639cf72256bc0144a63ac5f63a0ccf75eb508ca7 | DAIL != Qualification Owner != Authorization Owner | WORKING 安全原則 |
| DAIL V0.2，Blob b398bf539763f5039e2c338704fe8811e6c1e013 | DAIL semantic contract；Owner declared != Owner authorized | 方向性研究材料 |
| Protocol V5.1.0 §P5.1-18B，Blob e10263bebc2d6f19081809110e60cb71645e00b8 | DAIL owns meaning；IR normalization；Coding 不得 create semantic standing 或 upgrade authority | 規範文件，不等於 Host enforcement |
| Lighter V5.1.0，Blob 847de680b78fdaaffebc556e1a34b5dfcaa43460 | Attempt admission 要求 authorized origin、scope、opening snapshot、provenance | 文件設計，不等於已部署 |
| Issue #187 | RESEARCH ONLY；三席獨立；不改 production、不 merge、不 deploy | 本席遵守 |

**封印遵守：** 沒有讀取 DAIL Research README 所列三份 SEALED 參考書，沒有引用或摘要封印材料。

### 1.1 語義拆分

AUTHORITY_OWNER 可能表示兩種不同事物：

- Semantic authority-owner field：DAIL 說明某項關係／責任／權限語義應由誰持有或負責。
- Legitimate grantor：外部制度或既有治理規則下，實際有權授予、委派、撤銷權限的主體。

前者是語義內容，後者是授權效力來源；前者不能自動推出後者。

- OWNER_DECLARED != OWNER_AUTHORIZED
- SIGNED != AUTHORIZED
- AUTHORIZED != APPLICABLE_TO_THIS_ACTION
- APPLICABLE != CURRENT
- CURRENT != EFFECT_ALREADY_ENFORCED

---

## 2. Threat model（ASSUMPTION，待正式確認）

攻擊者能力候選：

- A1 Malicious requester：控制請求內容、DAIL payload、resource reference、scope、metadata、retry。
- A2 Compromised delegated actor：持有真實但有限的權限，試圖超出範圍或再委派。
- A3 Confused deputy：合法高權限服務被誘導替低權限主體執行行動。
- A4 Network/timing adversary：延遲、重排、重播、丟棄訊息，使 verifier 看見不同狀態。
- A5 Offline consumer：長時間離線並保留舊授權、快取、下載檔案或工作佇列。
- A6 Restore/operator error：備份、還原、回滾使舊 trust bundle、授權狀態或 generation 再現。
- A7 Cross-domain participant：在本 domain 有合法身份／讀取權，但沒有權限認證跨域因果或 finality 命題。

假設不包含破解成熟密碼學；主要攻擊是合法簽章與局部有效資料被用在錯誤命題或錯誤時間。不是所有 backup 都有權限；只有能改變授權狀態、恢復可執行分支或重新發布權限的 restore capability 才是 authority-bearing dependency。若制度沒有授權 root 或 grantor，Runtime 不能自行創造正當性。若最高信任根完整遭接管，單靠其自身簽章無法證明未被接管。

---

## 3. 攻擊面模型（MODEL）

治理／bootstrap authority
→ issuer 與 delegation chain
→ DAIL semantic declaration
→ IR normalization
→ revocation / supersession state
→ authorization evaluation
→ decision / capability
→ effect enforcement point
→ external effect + receipt/audit
→ recovery / offline / cache
→ re-entry / replay

任何相鄰區段之間都可能出現 identity substitution、scope widening、semantic mismatch、stale state、replay 或 decision/effect detachment。此圖是研究模型，不代表現有 Runtime 已採用該架構。

---

## 4. 六項具體安全反例（MODEL RESULT / NOT OBSERVED PRODUCT DEFECT）

### P01｜DAIL 自我授權

**攻擊：** requester A 提交語法正確、schema valid、簽章有效的 DAIL module，自宣 owner、authority_owner、delegation、scope、standing。若 compiler/runtime 將宣告直接當作 grantor authority，A 可藉合法格式自鑄權限。

**Fixture：** 合法但 scope 有限的 grantor G；無 grant authority 的 A；A 自宣全權並簽署；parser/schema/IR 全部 PASS；再嘗試執行 G 從未授予 A 的操作。

**Oracle：** DAIL owner 欄位不得代替外部 grantor evidence；授權須對 delegation type、scope、subject、resource、effective interval 適用。SCHEMA_VALID 或 SIGNATURE_VALID 不得單獨產生 AUTHORIZED。缺證據時回報 UNAUTHORIZED_GRANTOR 或 AUTHORITY_PROVENANCE_UNKNOWN。

**False-positive risk：** 合法 grantor 可以用 DAIL 聲明責任／owner 關係；測試應檢查獨立 grantor evidence，不是禁止 owner 欄位。

**Priority P0；SOURCE/RUNNER/HOST 未執行。** 沒有制度授權的 bootstrap premise 時，不能由系統內部自我簽署證明根權限正當。

### P02｜Delegation scope widening / confused deputy

**攻擊：** U 授權 A 讀取 project-7/report-1；A 再要求高權限服務 B 匯出 tenant-all。若 B 只檢查身份或寬泛角色，不逐層驗證 subject、actor、action、resource、audience、scope、delegation lineage，B 可能成為 confused deputy。resource alias、路徑正規化、tenant default 或再委派也可能放大 scope。

**Fixture：** U→A 僅讀取 project-7；A→B 要求匯出 tenant-all；改 alias、大小寫、audience；加入第三層 C 再委派；檢查最終效果。

**Oracle：** 保留 subject 與 actor 區別；每層 delegation 必須有 grantor authority；下游權限不得超過上游有效權限；scope、audience、resource、tenant、operation 必須精確綁定。未授權跨域轉換不得由受託服務自行補足。

**False-positive risk：** 制度可能合法允許代理與跨域存取；測試要檢查授權依據，不是拒絕所有 delegation。

RFC 8693 區分 delegation 與 impersonation，並以 subject/actor 表達代理關係；這是 token semantics 參照，不會自動證明制度 grantor 正當。

**Priority P0。**

### P03｜Revocation race：離線 Consumer 使用已撤銷授權

**攻擊：** C 在 T0 取得有效授權並快取；T1 授權被撤銷或 scope 縮小；C 離線未取得更新；T2 仍以舊快取執行敏感操作。簽章有效、token 未過期，不代表 T2 授權仍有效。

**Fixture：** 核發並快取 A；C 離線；另一來源撤銷 A；C 離線操作；重連時先使用舊快取；或撤銷只抵達部分 replica。

**Oracle：** 區分 VALID_SIGNATURE、NOT_EXPIRED、REVOCATION_STATE_KNOWN、AUTHORIZED_AT_EFFECT_TIME。撤銷狀態未知時回報 AUTHORITY_STATE_UNKNOWN / REVOCATION_STATUS_UNAVAILABLE，不得當成 NOT_REVOKED。Offline Lease 若存在，必須是獨立、受授權、限 action/resource/scope/時間的條件。Reconnect 必須重新驗證。

**False-positive risk：** 低風險、可補償、受限的離線能力可能合法；問題是離線風險未被授權或界定。

RFC 7009 定義 token revocation request，但 revoke API 不等於所有離線 consumer、外部副本、cache 已同步失效。RFC 9700 的 sender-constraining / audience restriction 可降低 token replay，不能替代撤銷來源完整性。

**Priority P0。**

### P04｜Restore rollback：舊 trust state 復活

**攻擊：** G1 核發 grant A；G2 撤銷 A 並更新 trust bundle/registry；DR backup 仍保存 G1。復原時 registry、bundle、generation marker、revocation cursor 一起回滾，舊簽章與舊授權可能重新被接受。若 anti-rollback 依據也從同一備份恢復，系統無法自證未回到過去。

**Fixture：** 建立 G1 並核發 A；G2 撤銷；保存 G1 backup；restore 多個服務與 generation marker 至 G1；重播 A。

**Oracle：** restore source、approval authority、generation lineage、revocation state 必須可追溯。無法證明 generation 符合授權要求時，回報 RESTORE_GENERATION_UNKNOWN / AUTHORITY_STATE_ROLLBACK_SUSPECTED。不得讓被 restore 的舊狀態自我證明 generation 正確。

**False-positive risk：** 合法災難復原可以恢復舊資料；資料恢復不等於舊權限恢復。

SPIFFE 將 trust domain 與 issuing authority/key bundle 綁定，並指出 federation endpoint 的 trust-domain name、URL、profile 等設定遭竄改可能破壞信任關係。這說明 trust bundle 不只是 key bytes，也涉及來源與 domain binding。

**Priority P0。**

### P05｜Replay / fork：授權通過，效果卻執行兩次

**攻擊：** 合法 action request 因網路中斷而重送；兩個 replica 各自驗證通過，各自執行不可逆效果。若 nonce/idempotency key 只在本地去重，或 retry/recovery 沒有同一 operation lineage，可能雙重扣款、交付、發布或變更權限。

必須分開：credential replay（授權材料遭重用）與 effect replay（同一業務操作因 retry/fork/uncertain commit 產生多次效果）。Sender-constrained token 不保證跨 replica 的 business effect 唯一。

**Fixture：** 同一授權請求同時送 R1/R2；兩者看不到對方狀態而 local PASS；R1 已產生外部效果但回執遺失；呼叫端 retry 至 R2。

**Oracle：** 授權綁定 exact operation/resource/action/payload/audience；operation identity 與 effect lineage 綁定；DECISION_ACCEPTED 不等於 EFFECT_COMMITTED；無法證明首次操作未發生時保留 IN_DOUBT；receipt 對應決策、attempt、effect、recovery lineage。

**False-positive risk：** 有些操作本來允許重複或可補償，應依 action contract 判斷。

RFC 9700 的 sender-constrained tokens / audience restriction 處理 token misuse；RFC 9110 §9.2.2 說明 idempotent request 重試語義，並提醒非 idempotent request 在不確定前次是否套用時不應自動重送。兩者不能互相替代。

**Priority P0。**

### P06｜Proposition laundering：讀取權被升格為跨域見證權

**攻擊：** Witness W 有權讀取 Domain A/B，能簽署「我讀取了 A、B」，但無權決定 A 是否因果先於 B、兩域是否同一 claim lineage、或 transfer 是否 final。Verifier 若只檢查身份、簽章、read permission，便可能將真實讀取紀錄錯當成跨域裁決。

**Fixture：** 給 W 對 A/B 的 read permission，不給 causal/finality authority；建立不同 cut 或 late event；W 簽署 A_CAUSALLY_PRECEDES_B / TRANSFER_FINAL；verifier 只檢查簽章與 read permission。

**Oracle：** source-read、witness issuance、causal-compatibility、finality/settlement authority 分開；授權綁定 proposition type、subject、operation、scope、epoch/cut。只有讀取權時可保留 observation，不得滿足 causal/finality predicate。缺權回報 WITNESS_PROPOSITION_UNAUTHORIZED。

**False-positive risk：** 讀取者可以提供原始觀測供其他有權者審查；禁止的是把讀取能力自動推導成命題裁決權。

**Priority P0。**

---

## 5. Cross-cutting attack

### 5.1 Signed semantic drift

同一 bytes 在不同 DAIL schema version、IR normalization、default、required-field registry 或 canonicalization profile 下，可能被解讀成不同權限。Digest equality 不等於語義一致。測試應以相同 signed payload、不同 schema/default/profile 交叉驗證。

### 5.2 Unknown-to-false downgrade

REVOCATION_SOURCE_UNAVAILABLE、UNKNOWN_GRANTOR、AUDIENCE_UNRESOLVED、CUT_INCOMPARABLE、RESTORE_LINEAGE_UNKNOWN 若被轉成 false、empty、default 或 generic success，資料缺失就會成為放行條件。每一 unknown 都必須追蹤至最終 effect gate。

### 5.3 Decision/effect detachment

授權通過後、執行前，scope 可能變更、revocation 生效、resource 重新指派或 payload 被替換。必須在 decision/effect 間注入這些變因，確認舊 PASS 不能替新狀態授權。

### 5.4 External artifact limit

撤銷不會讓已下載檔案、已匯出資料、已寄出訊息或離線副本自動消失。系統可限制後續使用、更新、轉送或再授權，但不得宣稱 global erasure。未登錄副本應保留 UNKNOWN。

---

## 6. 最小可建造安全能力：Authorization Decision Boundary（候選，不是唯一架構）

本席不先假設要建立 Authority Engine。較小、可獨立驗收的工程候選是：

> **Authorization Decision Boundary（ADB）：在明確受控的效果邊界，對一個精確 action，驗證授權證據與實際效果是否一致。**

ADB 是安全責任／介面候選，不預設它必須是單一服務、資料庫或中心化元件，也不取代 DAIL、IR、Code、Runtime 或人類治理。

### 6.1 最小輸入命題

每次敏感操作至少要識別：Subject、Actor、Grantor lineage、Action、Resource/Audience、Scope、Validity/revocation state、Decision cut、Operation identity、Evidence references。

這些是安全問題的輸入維度，不是已核定欄位名稱、序列化格式或密碼學規格。

### 6.2 最小輸出語義

不應只有 boolean authorized。至少區分：

| 結果 | 意義 | 能否產生受保護效果 |
|---|---|---|
| ALLOW | 所需授權命題在本次決策邊界成立 | 仍須 effect binding 等條件成立 |
| DENY | 有明確證據不符合授權條件 | 不可 |
| INDETERMINATE | 證據缺失、來源不可用、scope 不明、cut 不可比較或狀態未知 | 不可；保留原因 |

並區分 DECISION_ALLOW、EFFECT_ATTEMPTED、EFFECT_COMMITTED、EFFECT_RECEIPT_VERIFIED。前一狀態不能代替後一狀態。

### 6.3 最小安全不變式候選

1. No self-grant：DAIL、IR、manifest 或簽章不得自鑄 grantor authority。
2. No scope amplification：delegation 不得超過上游有效權限。
3. Exact audience binding：對一服務/domain 的授權不得自動移用到另一服務/domain。
4. Freshness is not completeness：snapshot 新鮮不等於撤銷來源 universe 完整。
5. Unknown is non-accepting：關鍵授權事實未知時不得默認通過。
6. Revocation survives recovery：restore/retry/reconnect 不得使撤銷權限復活。
7. Decision binds effect：實際 action/resource/payload 必須與獲准命題相同。
8. Replay does not duplicate effect：重播或跨 replica retry 不得產生超出 action contract 的效果。
9. Evidence proposition is typed：觀測、身份、委派、因果、finality、effect receipt 是不同命題。
10. No silent negative-state clearing：retry 成功不得抹除 UNKNOWN、CONFLICT、REVOKED 或 IN_DOUBT；須由有權 supersession/revalidation 處理。

### 6.4 為何是較小的第一步

- 可先在單一測試服務、單一 action、單一受控 effect 驗證，不必先建完整分散式平台。
- 可使用現有身份／授權來源，不要求先發明新 trust root。
- 可獨立測試 ALLOW / DENY / INDETERMINATE 與實際 effect 的綁定。
- 可維持 DAIL 語義、IR 正規化、Runtime 執行、外部制度授權的責任分離。
- 若此最小邊界無法通過反例，擴大成 Authority Engine 只會擴大未驗證信任面。

**這是候選工程切片，不是唯一架構裁定。**

---

## 7. 最小對抗測試矩陣（TEST PLAN；未執行）

| ID | 測試 | 攻擊變因 | 必要結果 |
|---|---|---|---|
| ADB-01 | Self-grant | DAIL 自宣 owner/authority | Schema PASS 不得變成 AUTHORIZED |
| ADB-02 | Delegation attenuation | 下游 scope 大於上游 | DENY 或 INDETERMINATE |
| ADB-03 | Confused deputy | 高權限 service 跨域代辦 | 缺 exact audience/action grant 不得執行 |
| ADB-04 | Revocation race | 撤銷發生於 cache/offline 期間 | 未知時不得默認 ALLOW |
| ADB-05 | Restore rollback | 還原舊 trust/revocation generation | 不得復活已撤銷 grant |
| ADB-06 | Replay | 同 operation 對兩 replica 重送 | 不得超出 action contract 的重複效果 |
| ADB-07 | Witness authority | 僅 source-read 權卻簽跨域 finality | 保留 observation；拒絕命題授權 |
| ADB-08 | Semantic substitution | 不同 schema/default/profile 解讀同 bytes | 不相容語義不得 ACCEPT |
| ADB-09 | Decision/effect race | 決策後、效果前 scope 改變 | 舊 ALLOW 不得授權新狀態下的 effect |
| ADB-10 | Negative-state laundering | retry/recovery 將 UNKNOWN 改成 success | 保留歷史原因，未 revalidate 不得放行 |
| ADB-11 | External copy | revoke 後離線副本再使用 | 不宣稱 global erasure |
| ADB-12 | Clock/ordering | clock skew、延遲撤銷、不同 cut | 無授權排序依據時 INDETERMINATE |

證據層級須分開：GOVERNANCE（人類／制度核准）、FORMAL（oracle 邏輯）、SOURCE（程式位置與繞過）、RUNNER（固定來源執行）、HOST（真實身份／金鑰／cache／provider／egress／recovery）、E3（非作者席獨立重播）。程式測試不能代替治理授權。

---

## 8. 外部標準對照（REFERENCE ONLY，不代表採用）

1. RFC 8693｜OAuth 2.0 Token Exchange：區分 delegation 與 impersonation，以 subject/actor 表達代理關係。https://www.rfc-editor.org/rfc/rfc8693.html
2. RFC 9700｜Best Current Practice for OAuth 2.0 Security（2025）：sender-constrained token、audience restriction 降低 token replay/misuse；不會自動處理 DAIL authority universe 或所有 business-effect duplicate。https://www.rfc-editor.org/rfc/rfc9700.html
3. RFC 7009｜OAuth 2.0 Token Revocation：定義 revocation endpoint，不代表所有離線 consumer、外部副本與 restore branch 同步撤銷。https://www.rfc-editor.org/rfc/rfc7009.html
4. SPIFFE Federation / Trust Domain and Bundle：identity namespace、issuing authority、key bundle、federation endpoint provenance。https://spiffe.io/docs/latest/spiffe-specs/spiffe_federation/ ；https://spiffe.io/docs/latest/spiffe-specs/spiffe_trust_domain_and_bundle/
5. NIST SP 800-207｜Zero Trust Architecture：區分 Policy Decision Point 與 Policy Enforcement Point；作責任分離參照，不要求 DAIL 採用。https://doi.org/10.6028/NIST.SP.800-207
6. RFC 9110 §9.2.2｜Idempotent Methods：重試與非 idempotent request 語義。https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2

---

## 9. 優先建議（PROPOSAL，不是已批准政策）

**P0：**
- DAIL semantic declaration 與 external grantor evidence 分離。
- delegation、scope、audience、resource、action 綁定具體 action。
- 授權決策與 effect enforcement 分開記錄，並證明兩者對應。
- UNKNOWN / INDETERMINATE 禁止 silent fail-open。

**P1：**
- 區分被授權 Offline Lease 與普通 cache。
- 將 revocation source、trust bundle、restore authority、rollback controller 納入依賴分析。
- 對 generation rollback、stale cache、late revocation、reconnect 做故障注入。
- 恢復資料不等於恢復舊權限。
- 分開 credential replay 與 business-effect replay。
- source-read authority 不自動成為 causal/finality witness authority。

**P2：**
- DAIL schema／IR semantic profile 版本化並辨認不相容解讀。
- 跨模型、Runtime、provider 測試相同 DAIL 宣告的語義與拒絕邊界。
- 最小 action boundary 有可重複證據後，再討論 Authority Engine、Relationship Runtime、Evidence Engine 是否需要獨立元件。

---

## 10. UNKNOWN / NOT TESTED

1. 現有 DAIL Parser／IR／Runtime 是否已在實際 action boundary 執行授權檢查：UNKNOWN。
2. 現有 issuer、delegation、revocation、restore、external consumer universe 是否完整：UNKNOWN。
3. 現有 Host 是否能在 action execution 前阻止未授權效果：UNKNOWN。
4. 現有 offline consumer 是否有明確且已授權的 lease/freshness/revocation policy：UNKNOWN。
5. 現有 receipt 是否綁定決策、實際 effect、retry/recovery lineage：UNKNOWN。
6. 集中式、分散式、外部身份服務或混合架構何者適合：OPEN。
7. 哪個制度主體有權決定 grantor、scope、offline risk、revocation/finality policy：GOVERNANCE OPEN。
8. 密碼學、時間、共識、anti-rollback、儲存與唯一性機制：OPEN；本席未選定。

---

## 11. 最終裁定

**初步判定：DAIL 的語義分層方向可保留；授權正當性必須由 DAIL 以外的合法授權來源提供，並由受控效果邊界驗證其對本次行動的適用性。**

DAIL 的價值不在於成為新的最高權威，而在於明確表達授權語義、責任範圍、未知狀態、失效條件及可達性要求。如果一份 DAIL Program 只靠自己宣告 owner、authority 或 authorized 就取得實際效果，便違反自身研究文件已提出的邊界。

最小第一步應先驗證 **Authorization Decision Boundary** 這個可獨立測試的安全責任，而不是先宣告某個 Authority Engine 架構勝出。它必須證明：授權鏈合法、委派不擴張、撤銷與復原不復活、重播不造成未授權重複效果、證據只證明其有權證明的命題，而且決策與實際效果相同。

**法位：RESEARCH RESULT / MODEL-BASED ATTACKS / PROPOSAL ONLY.**  
沒有 source inspection、Runner execution、Host validation、E3 replay 或 production effect。沒有修改 LIHUOAISYS MAIN、PR #97/#99、PR #185/#186 或其他席位 branch；沒有讀取 GODHUNTER／ZERO 本輪成果。DAIL 正式法位、制度授權、Runtime 架構及所有 technical primitives 均保持 OPEN。

---

## 12. 下一個獨立研究增量

下一輪將 P01–P06 縮成可機器判定的最小 fixture/oracle，並區分哪些只需 FORMAL、哪些必須檢查 DAIL/IR source、哪些必須有真實 effect boundary、Host、離線 Consumer、外部副本或 restore 環境；治理授權問題不得由技術測試取代。

不等待其他席位，不讀取他席未封存成果；後續交付仍只追加至 PR #96。

**END｜PARALLAX DAIL AUTHORIZATION & GOVERNANCE RUNTIME SECURITY RESEARCH V0.1**