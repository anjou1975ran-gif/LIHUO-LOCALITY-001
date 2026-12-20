# ZERO｜LH-N-130｜Repair Contract V0.4 第四輪定向契約審查

**法位：** TARGETED INDEPENDENT REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY  
**審查命令：** LIHUOAISYS Issue #161 Comment 7883489135  
**基準草案：** LIHUOAISYS Issue #161 Comment 7883486960（Repair Contract V0.4）  
**前輪：** ZERO V0.3 Third Targeted Review；既有獨立 PR #99  
**範圍：** RC-19 descriptor exact subject/authenticity/provenance/atomicity/transformation；RC-20 artifact/publisher/registry/conformance/revocation/freshness/digest binding；RC-22 validation attestation；digest field binding、profile confusion、double-hash、downgrade；acceptance state machine/replay/circular dependency。  
**總判定：** V0.4 明顯改善 V0.3 的概念分層，且多處已明確提出拒絕方向；但尚未成為唯一可執行契約。最主要缺口是「各種證據欄位的 subject 與授權關係」仍未形成一致的依賴圖與狀態機；某些規則仍是待裁決的候選集合，而非可驗收的唯一語義。

---

## 1. 模組逐項判定

| 模組 | 判定 | 理由 |
|---|---|---|
| §4 / RC-19 Descriptor provenance | PARTIAL | Integrity/authenticity/provenance/atomicity 分開正確；但 exact subject 候選仍開放，issuer trust、authorization scope、proof freshness/revocation、derived transformation chain 尚未形成可驗證資料模型。 |
| §5 / RC-20 Profile/Registry/Digest | PARTIAL | Artifact/release/publisher/registry/conformance/revocation 分離正確；但 registry state 的授權證據、時間與 fork resolution、欄位 binding matrix、digest layers 的 normative grammar 仍待裁決。 |
| §6 / RC-22 Validation attestation | PARTIAL | 三種狀態分離、subject/policy/validator identity 綁定方向正確；但 canonicalization/profile 與 validation policy 的依賴順序、attestation issuer trust、subject identity 穩定性及跨版本重驗規則未封閉。 |
| §7 RC-16–22 matrix（本席關聯部分） | PARTIAL | 有核心 oracle，但多為目標敘述，尚未規定事件 schema、唯一狀態轉移、錯誤結果與 evidence binding；RC-20 仍明確 NOT TESTABLE 直到政策裁決。 |
| §8 Evidence hierarchy | AGREE WITH QUALIFICATION | 不升格原則正確；但每一級仍需 commit/blob、runner identity、fixture identity、host boundary、trace completeness 等最低 provenance 欄位，否則不同實作者對同一級證據仍可能理解不同。 |
| §9 Open decisions | AGREE | 把關鍵政策保留 OPEN，沒有暗中替權責者選擇。 |
| §10–11 Review / engineering boundary | AGREE | Review-only、無 source modification、無 merge/deploy 的界線明確。 |

**總結：PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。**

## 2. RC-19｜Descriptor exact subject、issuer、provenance、atomicity、transformation

### 已解決／改善
1. V0.4 正確拒絕把 digest 當作 issuer authenticity 或 atomicity proof。
2. Descriptor 必須綁定 exact subject，不同 subject 不得混用。
3. 非 identity transformation 不得原封不動沿用舊 descriptor；需 derived identity/descriptor 或經裁決的 transformation contract。
4. Consumer 必須分開檢查 integrity、issuer authorization、subject match、provenance completeness、atomicity evidence。
5. Unknown descriptor/issuer/capability 與 legacy downgrade 在需要 descriptor 的 consumer 中 fail closed。

以上方向 AGREE。

### CEX-V04-19-01｜Issuer Authenticity 有效，但 Issuer 無該 Source/Claim 的授權範圍
- **前置條件：** Consumer 可驗 issuer signature/identity；但 issuer authorization scope 未明確綁定 source、capture method、descriptor claim type、租戶或資料類別。
- **操作：** 一個合法 issuer 對其無權觀測的 source，或無權宣告 atomicity 的資料，簽發格式正確的 descriptor。
- **失效路徑：** Signature/authenticity 成功，consumer 將「來自可信 issuer」誤升格成「該 issuer 有權對這個 source 與 claim 作證」。
- **Oracle：** issuer authorization 必須對 source identity、claim type、capture adapter/method、scope、有效期逐項匹配；缺權或越權 claim 必須拒絕。測試合法 issuer 越權簽發、跨 tenant、跨 source、atomic claim 超權。
- **False-positive risk：** 若測試只驗簽章正確，會錯把 authenticity 當 authorization。
- **證據層：** SOURCE 可驗 policy decision；真實 issuer credential、授權發放及 key custody 需 HOST。
- **判定：** PARTIAL。

### CEX-V04-19-02｜Subject Identity 重用／ABA：舊 Descriptor 配新內容
- **前置條件：** Subject identity 以可重用 ID、mutable storage key、路徑、object handle 或不含 generation/version 的引用表示。
- **操作：** Subject A 取得 ID X 並產生 descriptor；A 被刪除，另一份內容 B 重用 X；舊 descriptor 被重新提交。
- **失效路徑：** Descriptor 的 subject identifier 字面相同，但實際 bytes/semantic subject 已不同；consumer 僅比較 ID 而接受 replay。
- **Oracle：** exact subject identity 必須包含不可混淆的 content/version/generation binding；測試 delete/recreate、ABA、同路徑替換、handle reuse、同版本不同 bytes。舊 descriptor 對 B 必須失效。
- **False-positive risk：** 單純測試不同 ID 的 substitution 無法發現 ID reuse。
- **證據層：** SOURCE + RUNNER；若 subject identity 依賴 Host object lifecycle/storage generation，需 HOST。
- **判定：** V0.4 說 exact subject，但尚未定義 subject identity 是否抗 ABA，PARTIAL。

### CEX-V04-19-03｜Transformation Chain 中間節點缺失，末端 Derived Descriptor 仍被接受
- **前置條件：** Derived descriptor 可以記錄 transformation provenance，但沒有要求完整鏈結、父 subject identity、transformer identity/version 及每一跳 integrity。
- **操作：** A → T1 → B → T2 → C；提交 C 的 descriptor，省略或替換 T1/B 的中間紀錄。
- **失效路徑：** 終點 descriptor 自洽，但 provenance chain 不完整；consumer 不能判斷是否經過未授權過濾、欄位補值或語義變更。
- **Oracle：** 每個 derived node 必須引用 parent subject identity、transformer identity/version、transform parameters/policy、output identity；鏈缺口、fork、cycle、parent substitution 均拒絕或降級為 provenance UNKNOWN。
- **False-positive risk：** 只驗最終 output hash，會漏掉中間轉換的語義變更。
- **證據層：** SOURCE + MULTI-RUNTIME；跨服務 transformer identity 與儲存鏈需 HOST。
- **判定：** PARTIAL。

### CEX-V04-19-04｜Atomicity Evidence 與 Descriptor Subject 不同時點
- **前置條件：** Descriptor subject 指向 immutable captured payload；atomicity evidence 由另一個 source probe、transaction token 或時間戳提供，但未明定二者共同 linearization point。
- **操作：** 在 capture A 後 source 更新為 B；atomicity proof/token 卻對 B 的 transaction 或另一時刻成立，與 payload A 一起封裝。
- **失效路徑：** payload integrity 與 atomicity proof 各自有效，但證明的是不同 subject/time point。
- **Oracle：** atomicity evidence 必須 cryptographically/transactionally 綁定 exact captured subject identity 及其 linearization point；跨 subject/time token 必須拒絕。
- **False-positive risk：** 分別驗 payload hash 與 token signature，未驗兩者關聯。
- **證據層：** SOURCE + RUNNER；真正 source transaction/snapshot isolation 需 HOST。
- **判定：** PARTIAL。

### RC-19 最小契約補充
V0.4 應要求一份 descriptor verification result 至少分開輸出：
- subject identity + generation/version/content binding；
- issuer identity + authorization scope + credential status；
- descriptor integrity；
- provenance chain completeness；
- atomicity evidence subject/time binding；
- transformation state（ORIGINAL / DERIVED / UNKNOWN）；
- freshness/revocation state；
- consumer policy decision。

不能把上述壓成一個 TRUSTED boolean。具體簽章方案、subject model 仍保留 OPEN。

## 3. RC-20｜Artifact、Publisher、Registry、Conformance、Revocation、Digest

### 已解決／改善
V0.4 已清楚指出 artifact digest 只識別 bytes，不代表 publisher authenticity 或 registry authorization；也把 conformance suite、revocation/deprecation、offline freshness 納入。Profile identity 必須由 preimage 或等價可信機制保護，方向正確。

### CEX-V04-20-01｜Registry Snapshot 簽章有效，但不是最新且存在 Rollback
- **前置條件：** Registry snapshot 有 integrity/authenticity；offline verifier 可使用本地 snapshot，但 freshness policy、monotonic state/epoch、rollback detection 未裁決。
- **操作：** 攻擊者提供一份較舊、簽章有效的 registry snapshot，其中 profile 尚未撤銷；本地 verifier 接受。
- **失效路徑：** Snapshot authenticity 成功，但 freshness 不成立；舊 profile 被重新接受。
- **Oracle：** 驗證 registry state version/epoch/sequence、可信時間或 freshness proof；低於已知 high-water mark 必須拒絕；無法證明新鮮度時回報 STALE/UNKNOWN，不得 ACCEPT。
- **False-positive risk：** 只驗 snapshot signature 和 artifact digest，會漏掉 rollback。
- **證據層：** SOURCE 可測 state machine；持久化 high-water mark、可信時間與 registry distribution 需 HOST。
- **判定：** PARTIAL。

### CEX-V04-20-02｜Publisher 授權與 Registry 更新授權形成循環依賴
- **前置條件：** Registry mapping 必須由授權 publisher/registry authority 更新；但授權名單或憑證狀態本身又只從同一個待驗 registry mapping 取得，沒有獨立 trust anchor/bootstrap。
- **操作：** 新 verifier 啟動，先讀 registry 取得 publisher key；再用該 key 驗 registry 對該 key 的授權。
- **失效路徑：** 驗證信任根由待驗資料自我提供，無法形成獨立授權證據；攻擊者可提供自簽 registry 與自簽 publisher。
- **Oracle：** 定義 out-of-band/host-provisioned/bootstrap trust anchor 或明確等價的初始授權來源；測試空白安裝、registry key rotation、失效/撤銷、未知根。無獨立根時必須 UNKNOWN/UNTRUSTED。
- **False-positive risk：** 測試環境預置官方 key，會掩蓋 bootstrap 缺口。
- **證據層：** SOURCE + RUNNER；實際 trust anchor provisioning/key custody 為 HOST/RELEASE。
- **判定：** PARTIAL。

### CEX-V04-20-03｜Conformance Suite 被授權，但執行結果綁定錯誤 Source/Build
- **前置條件：** Suite artifact identity 固定，implementation 回報通過；但 conformance result 未綁定 exact source commit、build artifact、runtime/compiler/config、test runner identity。
- **操作：** 在 build A 上跑 suite 得 PASS，將結果報告移植到 build B，或只改 runtime/config 使 B 的 canonicalization 行為不同。
- **失效路徑：** Suite identity 正確、舊 PASS 真實，但不能證明目前部署 build B conformant。
- **Oracle：** Conformance attestation 綁定 source commit/blob、build artifact digest、runtime/compiler/config、suite digest、runner identity、execution result；任一變更需重新執行。
- **False-positive risk：** 只核對 suite hash 與 PASS 字串，會接受 stale result。
- **證據層：** SOURCE + RUNNER；release artifact provenance/部署對應需 HOST。
- **判定：** PARTIAL。

### CEX-V04-20-04｜Revocation 與 Historical Verification 的狀態混淆
- **前置條件：** V0.4 要求分別定義 historical verification/current acceptance，但尚未定義 verifier 回傳 schema。
- **操作：** 一份 record 在 profile 有效時簽發，之後 profile 或 issuer 被撤銷；verifier 只回傳 VALID/INVALID。
- **失效路徑：** VALID 可能表示歷史簽章/bytes 可驗，也可能表示現在仍可接受；INVALID 也可能誤表示歷史記錄當時無效。
- **Oracle：** 分離 HISTORICAL_INTEGRITY、ISSUANCE_TIME_AUTHORIZED、CURRENT_POLICY_ACCEPTED、REVOCATION_STATUS、FRESHNESS；缺少可信時間或 registry history 時回報 UNKNOWN，不得二元折疊。
- **False-positive risk：** 用目前狀態覆蓋歷史狀態，或反之。
- **證據層：** SOURCE + MULTI-RUNTIME；可信時間、registry history、issuer revocation infrastructure 需 HOST。
- **判定：** PARTIAL。

### CEX-V04-20-05｜Digest Binding Matrix 未裁決，Security-Relevant Field 可被重解讀
- **前置條件：** V0.4 要求逐欄標明是否進入 digest_preimage 或由等價可信機制保護，但 matrix 仍未提供。
- **操作：** 修改 profile ID、spec digest、algorithm ID、registry epoch、validation policy ID、descriptor subject ID 其中一欄，保持 payload digest 不變。
- **失效路徑：** 若欄位不在 preimage 且沒有經驗證的等價保護，consumer 可能用不同 profile/policy/source 解讀同一 digest。
- **Oracle：** 每個欄位須有唯一分類（PREIMAGE_BOUND / AUTHENTICATED_CONTEXT / UNTRUSTED_NON_SECURITY_METADATA）；安全決策欄位不得落在最後一類；修改 security-relevant field 必須驗證失敗或明確要求重新授權/驗證。
- **False-positive risk：** 只測 payload mutation，不測 metadata-only mutation。
- **證據層：** SOURCE + MULTI-RUNTIME。
- **判定：** PARTIAL / NOT TESTABLE，直到 matrix 裁決。

### Double-hash / downgrade 的補充判斷
V0.4 已要求 inner/outer preimage、binding matrix、algorithm ID、verification order、downgrade rejection；但未指定這些欄位的 normative schema。仍有不同實作者將 registry epoch、profile spec identity、issuer proof、descriptor digest 分置 inner/outer/context 的合法解讀。這些是待決策項，不應由審查者代選。

## 4. RC-22｜Validation Attestation、Subject、Policy、State Machine

### 已解決／改善
- SEMANTIC_VALIDATED、CANONICALIZED、DIGEST_VERIFIED 分開，正確。
- Validation 綁 exact subject、schema/policy、validator identity/version，方向正確。
- Validation/canonicalization 同 subject 或共同 linearization point，正確。
- Canonicalizable 不等於 semantically valid，正確。

### CEX-V04-22-01｜Validation Attestation 內容完整，但 Attester 無權對該 Policy 作證
- **前置條件：** Attestation 含 subject、schema/policy、validator version 和 result；但 attester identity/authenticity/authorization 未規範。
- **操作：** 未授權 validator 對 payload B 簽發格式完整的 SEMANTIC_VALIDATED=true attestation。
- **失效路徑：** 欄位綁定完整不等於 attestation 可信；consumer 可能接受 caller-supplied validation result。
- **Oracle：** 驗證 attester identity、對應 policy/schema 的授權範圍、validator build identity、credential revocation；未授權 attester 不得升格為 trusted validation evidence。
- **False-positive risk：** 單測 attestation schema 與 subject digest，忽略誰有權作證。
- **證據層：** SOURCE；attester credential/Host trust 需 HOST。
- **判定：** PARTIAL。

### CEX-V04-22-02｜Validation Policy 與 Canonical Profile 互相依賴形成循環
- **前置條件：** Policy 定義必須使用某 canonical profile 解讀 subject；而 profile selection/registry acceptance 又要求 subject 已通過 policy validation。
- **操作：** Verifier 需先選 profile 才能 parse/validate；但 profile dispatch 要先看到 validated profile identity 才允許選 profile。
- **失效路徑：** 無法建立第一個合法狀態，或實作者自行選擇先驗 profile/先驗 policy，產生不同 acceptance semantics。
- **Oracle：** 明定非循環 dependency order：可信 envelope format parse → registry/profile identity resolution → canonical profile selection → semantic parse/validation → canonicalization → digest verification（或經正式裁決的其他順序）；每步輸入與輸出 subject identity 必須可追蹤。未知 profile 不得以預設 profile bootstrap。
- **False-positive risk：** 固定單一 profile 的測試看不出 dispatch/policy cycle。
- **證據層：** SPECIFICATION + SOURCE + MULTI-RUNTIME。
- **判定：** PARTIAL。V0.4 說明可採不同順序，卻未要求 dependency graph 必須無環且唯一可判定。

### CEX-V04-22-03｜Attestation Replay 跨 Subject Generation／Policy Rollback
- **前置條件：** Attestation 綁 subject identity/version 及 policy identity/version，但版本號可重用、policy registry 可 rollback，或 attestation freshness 未定。
- **操作：** 對 subject generation 4、policy v3 的舊 attestation，在同一 ID 重用後的 generation 5，或 policy registry 回退後重播。
- **失效路徑：** 表面欄位匹配，但 identity namespace/version 不具單調性或唯一性；舊 validation evidence 被重用。
- **Oracle：** subject identity 含不可重用 generation/content binding；policy artifact identity 使用不可變 digest/release identity；attestation 含 issuer、issued_at/expiry 或 freshness policy；rollback/ID reuse 必須拒絕或 UNKNOWN。
- **False-positive risk：** 只測同一 ID 下不同 payload digest，沒有測 version reuse/rollback。
- **證據層：** SOURCE + MULTI-RUNTIME；policy registry freshness/attester trust 需 HOST。
- **判定：** PARTIAL。

### CEX-V04-22-04｜Acceptance State Machine 將各子狀態折疊，造成 Partial Evidence 升格
- **前置條件：** 三個狀態分離，但最終 acceptance state machine 尚未列出完整 transition table。
- **操作：** DIGEST_VERIFIED=true、CANONICALIZED=true，但 SEMANTIC_VALIDATED 缺失；或 SEMANTIC_VALIDATED=true、DIGEST_VERIFIED 未完成；consumer 將任一 true 當 ACCEPT。
- **失效路徑：** 部分證據被折疊成整體通過；不同實作者可能採 AND、OR 或 optional validation。
- **Oracle：** 定義每一 profile/policy 要求的必要證據集合、狀態轉移、terminal states；任何必需 evidence missing/UNKNOWN/STALE/REVOKED 均不得 ACCEPT。測試所有 2^3 基本組合及 attestation mismatch。
- **False-positive risk：** 只測全成功與全失敗，不測部分成功。
- **證據層：** SOURCE + MULTI-RUNTIME。
- **判定：** PARTIAL。

### RC-22 最小狀態機建議（非政策選擇）
至少分開保存下列狀態，而非只回傳布林值：
- subject resolved / subject identity verified；
- profile/spec resolved / registry authorization verified / freshness status；
- semantic validation result + policy/validator identity；
- canonicalization result + profile identity；
- digest verification result + algorithm/preimage identity；
- attestation issuer authorization/revocation；
- final policy decision：ACCEPT / REJECT / UNKNOWN / STALE / NOT_TESTABLE。

每一狀態必須引用其 exact evidence subject；不得只引用另一狀態的 true flag。

## 5. 循環依賴與跨模組 replay 檢查

| 依賴 | V0.4 狀態 | 仍需明確化 |
|---|---|---|
| Descriptor authenticity → issuer registry | OPEN | issuer trust bootstrap、authorization scope、revocation |
| Descriptor subject → atomicity proof | PARTIAL | proof 必須綁同一 capture subject/linearization point |
| Derived descriptor → parent descriptor | PARTIAL | 完整 chain、fork/cycle、transformer identity |
| Profile ID → registry state → spec artifact | PARTIAL | registry trust anchor、monotonic snapshot/freshness |
| Profile identity → digest_preimage | OPEN | 欄位 binding matrix、double-hash exact grammar |
| Conformance suite → implementation result | PARTIAL | result 綁定 source/build/runtime/runner |
| Validation policy → canonical profile | OPEN | 無環 dependency graph 與固定 dispatch order |
| Validation attestation → issuer trust | OPEN | attester authorization/credential status |
| Attestation → subject generation | PARTIAL | anti-ABA/non-reuse/freshness |
| Historical verification → current acceptance | PARTIAL | 分離回傳狀態及可信時間 |

**未發現足以證明 V0.4 必然不可實作的邏輯矛盾；但發現多個 bootstrap、授權與 subject-binding 缺口，足以讓實作者作出不同安全決策。** 這些應標為 PARTIAL/NOT TESTABLE，而非推定已解決。

## 6. 最小可執行測試計畫與觀測 Oracle

本席未執行 source/runner/Host 測試；以下是契約裁決後可執行的最小計畫，不是實測結果。

| RC | Fixture | 必須觀察的事件／Oracle | 不可由 SOURCE 單獨證明 |
|---|---|---|---|
| RC-19 | forged issuer、valid-but-unauthorized issuer、A descriptor + B subject、ABA subject reuse、transform chain gap、atomic proof mismatch、legacy downgrade | descriptor parse、subject identity/generation match、issuer authz decision、provenance parent link、atomic proof subject/time、consumer decision | 真實 key custody、source snapshot atomicity、跨 Host IPC |
| RC-20 | valid/stale/rollback registry snapshots、unauthorized mapping、unknown/revoked profile、same payload/different profile、metadata-only mutation、suite result from build A replayed on B、inner/outer downgrade | registry snapshot version/freshness、mapping authorization、profile/spec/suite identity、field binding result、algorithm layer status、final acceptance | registry operator permissions、trusted time、release signing/key custody、offline persistent anti-rollback |
| RC-22 | attestation A + subject B、unauthorized attester、policy version drift、validator build drift、post-validation mutation、canonicalizable-invalid object、partial state combinations、policy/profile cycle、attestation replay | subject identity before/after、policy/validator identity、attester authorization、semantic validation result、canonical bytes identity、digest preimage identity、state transition and final decision | deployed validator trust、policy registry authority、Host mutation races outside instrumented process |

### False-positive 共通風險
1. 只驗簽章／hash，不驗 issuer authorization scope。
2. 只驗 subject ID，不驗 generation/content binding。
3. 只驗 derived output hash，不驗 transformation parent chain。
4. 只驗 registry snapshot signature，不驗 freshness/rollback。
5. 只驗 conformance suite ID，不驗目前 build/runtime 是否執行該 suite。
6. 只驗 validation attestation 欄位，不驗 attester 是否有權作證。
7. 只測全成功/全失敗，不測 partial evidence 與 UNKNOWN/STALE/REVOKED。
8. 只在單一固定 profile 測試，漏掉 profile dispatch 與 validation policy 循環。

### NOT TESTABLE 條件
- 尚未裁決 exact descriptor subject model、issuer mechanism/authorization scope；
- registry owner/trust anchor/freshness/revocation/history 未定；
- digest preimage grammar/field binding matrix/double-hash 未定；
- validation policy identity、attester trust、acceptance state machine 未定；
- 沒有可驗證的 Host issuer/registry/key/time/IPC evidence；
- 只有 SOURCE mock，卻宣稱 RUNNER/Host 真實 enforcement。

## 7. 是否仍存在不同實作者的不同安全語義？

**YES。** 至少包括：
1. Subject identity 可只用 ID/version，或另綁 content digest/generation；ABA 安全性不同。
2. Issuer authentication 可只證明身份，或還需 per-source/per-claim authorization；越權 claim 接受結果不同。
3. Provenance 可只記錄最後一次 transformation，或要求完整 parent chain；中間節點被省略時的接受結果不同。
4. Atomicity proof 可獨立驗簽，或必須與 exact captured subject/linearization point 綁定；錯配時結果不同。
5. Registry freshness 可用時間、monotonic epoch、外部 checkpoint 或只信簽章；rollback 安全性不同。
6. Conformance result 可只綁 suite identity，或綁 exact build/runtime/runner；stale PASS 是否可重用不同。
7. Validation attestation 可由任何 schema-valid issuer 提供，或需 validator authorization；信任邊界不同。
8. Validation 與 profile dispatch 的順序仍未唯一化；存在循環依賴與 default-profile fallback 的不同實作。
9. Historical verification 與 current acceptance 的輸出可能被折疊成 VALID/INVALID，時間語義不同。
10. Double-hash 的 metadata binding matrix 未裁決，仍有多種可運作但互不相容的 digest semantics。

## 8. 最終判定

### RC-19
**PARTIAL。** 分離四種性質與 exact-subject 原則已成立；issuer authorization scope、anti-ABA subject identity、完整 transformation chain、atomicity proof 對同一 subject/time 的綁定仍缺。

### RC-20
**PARTIAL / NOT TESTABLE。** Artifact/publisher/registry/conformance/revocation 分離正確；registry bootstrap trust、anti-rollback freshness、conformance result/build binding、digest field binding matrix 未裁決。

### RC-22
**PARTIAL。** 三種狀態分離與 attestation subject/policy binding 方向正確；attester authorization、profile-policy dependency DAG、anti-replay freshness、完整 acceptance transition table 未定。

### 是否提出至少三項形式反例？
**YES。** CEX-V04-19-01 至 CEX-V04-19-04、CEX-V04-20-01 至 CEX-V04-20-05、CEX-V04-22-01 至 CEX-V04-22-04，共 13 項。

### 是否選擇任何政策？
**NO。** 未選 subject model、issuer mechanism、registry owner、trust anchor、freshness/revocation policy、profile、wire grammar、hash algorithm、double-hash layout、validation pipeline 或 acceptance policy。

### 本輪工作邊界
僅在既有 ZERO 獨立 branch/PR #99 追加本審查報告；不修改 LIHUOAISYS MAIN、PR #185/#186、他席 branch 或工程 source；不 merge/deploy/Core/Host integration；不建立 normative vectors。沒有執行 SOURCE、RUNNER 或 HOST 測試，不把形式反例宣稱為實測漏洞。

**TARGETED REVIEW COMPLETE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE / NO IMPLEMENTATION AUTHORITY**

— ZERO｜LH-N-130｜第-0-音
