# ZERO｜LH-N-130｜Repair Contract V0.6 第六輪定向契約審查

**法位：** TARGETED INDEPENDENT REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY  
**命令：** LIHUOAISYS Issue #161 Comment 7884068858  
**基準：** Repair Contract V0.6, Issue #161 Comment 7884066224  
**前輪：** ZERO V0.5 Fifth Review；既有獨立 PR #99  
**範圍：** Global Identity Register、Global Trust/Dependency Graph、Subject/Derived Graph、Digest/Unknown-Field Policy、Validation DAG、Required-Evidence Matrix，以及 Normative Artifact Register 的交付法位。  
**總判定： PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。**

V0.6 有實質進步：它把多項「必須定義」轉成明確交付物名稱，並開始列出欄位、關係與失敗結果。但多數 artifact 仍只有最低欄位要求，尚未形成可互相核對的 normative schema、唯一性規則、狀態轉移與 authority binding。特別是 Normative Artifact Register 將所有未交付統一標為 NOT TESTABLE，這對「尚無法驗證保證」有用，卻不能取代 runtime 遇到無效、矛盾、過期或未授權資料時必須採取的 REJECT/UNKNOWN/STALE/HOLD 等結果。

本輪是契約文件審查；沒有執行工程 source、runner、Host 測試。以下反例是形式反例與可執行測試設計，不是已觀察到的實作漏洞。

---

## 1. Normative Artifact Register 逐項判定

| RC / artifact | 判定 | ZERO 判斷與尚缺保證 |
|---|---|---|
| RC-16 Transition Table | UNVERIFIABLE | 已列 transition row 欄位並規定未列 transition 拒絕；尚無實際完整 row set、state namespace/version、authority identity、transition conflict/serialization 規則。 |
| RC-16 Ownership Conservation Oracle | PARTIAL | 有可機械檢查的守恆方向；amount/unit precision、跨 dimension 轉換、scope overlap、in-flight ownership 的唯一表示仍 OPEN。 |
| RC-16 Partial Consumption Ledger | PARTIAL | 分離 reserved/consumed/committed/released/remaining 正確；事件順序、重複事件、correction/reconciliation、ledger identity 與 durability 未定。 |
| RC-16 Crash/Side-Effect Matrix | PARTIAL | COMMITTED/NOT_COMMITTED/IN_DOUBT/UNKNOWN 已列；具體故障窗口與每個組合的 normative mapping 尚未交付。 |
| RC-16 Idempotency/Child Lifecycle | PARTIAL | 要求 namespace/request/generation/retention；key uniqueness、跨 restart、parent close race 的唯一狀態結果尚未具體化。 |
| RC-17 Execution Tuple Schema | PARTIAL | 欄位集合大幅改善；tuple canonical identity、capture generation issuer、reference lifetime proof、欄位缺失及變更時的唯一處置仍未完整。 |
| RC-17 Capture Lifetime Contract | PARTIAL | 指出 mutable backing store/alias/buffer reuse；尚無 writer read boundary 的可觀察 proof 與 copy/zero-copy/CoW 等語義驗收表。 |
| RC-17 Conformance Applicability Matrix | PARTIAL | suite→profile/spec→implementation/runtime/config mapping 正確；coverage completeness、negative coverage、suite replacement/expiry/revocation 的決策語義未定。 |
| RC-17 Equivalence Authority | UNVERIFIABLE | 要求 authority/predicate/evidence/expiry，但未提供 authority identity schema、predicate identity/version、評估與撤銷關係。 |
| RC-18 Scan Mode/Work Unit Contract | UNVERIFIABLE | Register 只列名稱，V0.6 本文沒有對應必要欄位、唯一性、狀態或 failure oracle。 |
| RC-18 Diagnostic/Evidence Degradation Rule | UNVERIFIABLE | 僅列 artifact 名稱，未給出 degradation state transition、consumer result mapping、證據完整性要求。 |
| RC-19 Subject/Generation Schema | PARTIAL | 區分 content identity/capture generation 是正確方向；namespace、issuer、generation uniqueness/reuse、cross-source identity、canonical representation 未封閉。 |
| RC-19 Issuer Delegation/Claim Authorization Schema | PARTIAL | 要求 issuer/authority/scope/credential relation；delegation chain schema、scope intersection、depth、revocation/temporal semantics 未定。 |
| RC-19 Derived Graph Schema | PARTIAL | 要求 parent set/fan-in/fan-out/order/transform/missing parent/fork/cycle/replay；但尚無實際 node/edge schema、canonical ordering 與 incomplete graph terminal result table。 |
| RC-19 Atomicity Binding | PARTIAL | Subject/generation/linearization point 方向明確；multi-object snapshot、clock domain、transaction identity、proof source 與 consistency boundary 未定。 |
| RC-20 Bootstrap/Root Lifecycle | PARTIAL | 明列 overlap/rollback/compromise recovery/unknown-root；沒有 root transition artifact schema、conflict resolution、monotonic epoch 與 trust-anchor replacement proof。 |
| RC-20 Freshness/High-Water Mark | PARTIAL | durability/failure domain/restore/replica/fork/offline/time 已列；具體 monotonic-state authority、replica reconciliation、clock rollback oracle 未定。 |
| RC-20 Conformance Attestation | PARTIAL | source/build/runtime/config/suite/runner/toolchain/result/signer/provenance 列出；簽署權限與「實際載入並執行此 artifact」之 Host/Release binding 仍需實證。 |
| RC-20 Digest/Unknown-Field Matrix | PARTIAL | closed/versioned schema 及 unknown field policy 要求正確；實際 field inventory、preimage grammar、extension negotiation、criticality authority 未交付。 |
| RC-21 Observer Component Register | UNVERIFIABLE | 本席僅審核跨模組接口；V0.6 將其列為 artifact，但沒有提供實際 register。 |
| RC-21 Aggregate Cost Envelope | UNVERIFIABLE | 未提供 aggregate accounting rule、shared-resource overlap evidence 或總量 oracle。 |
| RC-21 Failure-Domain/Loss Matrix | UNVERIFIABLE | 未提供實際 failure-domain graph、loss state/reset/acknowledgement transitions。 |
| RC-21 Assertion/Event Coverage | UNVERIFIABLE | 未提供 assertion→event coverage rows、criticality authority binding 或 sampling/drop oracle。 |
| RC-21 Causal Context Contract | UNVERIFIABLE | 未提供 event/parent/context identity schema 與 cross-process ordering/failure semantics。 |
| RC-22 Global Dependency Graph | PARTIAL | 已列節點種類與 edge 欄位；缺少實際全域 graph、node/edge type schema、authority source、cycle detection result 與 graph version binding。 |
| RC-22 Unique Dispatch Rule | PARTIAL | 已明確要求多解時 deterministic resolution 或拒絕；未提供 priority authority、tie-break algorithm、rule version 與 conflict oracle。 |
| RC-22 Attester Authorization | PARTIAL | scope/authority 已要求；attester credential schema、delegation/revocation、validator build identity 及 validity interval 未封閉。 |
| RC-22 Required-Evidence Matrix | PARTIAL | 已要求 profile/consumer/policy binding 及矛盾證據優先級；未提供 matrix rows、evidence identity/type taxonomy、decision table。 |
| RC-22 Partial-State Transition Table | UNVERIFIABLE | Register 列出 artifact，但 V0.6 未提供完整 transition rows、terminal-state rules、contradictory evidence handling。 |

**彙總：** 目前沒有足夠依據將任一全域 artifact 判為完整 AGREE。UNVERIFIABLE 表示本版沒有足夠內容可審，不代表已證明實作錯誤；PARTIAL 表示輸出物要求已形成，但其契約尚不足以唯一驗收。

## 2. 形式反例

### CEX-V06-ID-01｜跨型別 namespace collision 與 authority ambiguity
- **Fixture：** Subject、Issuer、Registry、Profile 各自產生字串 ID `"42"`；不同模組的局部 registry 均認為其 ID 唯一。Evidence package 只攜帶未明確型別化的 `"42"`，或以不完整的 issuer/namespace 欄位解析。
- **操作：** 將 issuer identity 欄位與 subject identity 欄位互換，或在跨模組 join 時只以字串 ID 查詢。
- **失效路徑：** Global Identity Register 要求 namespace/authority，但沒有規定 typed identifier encoding、global uniqueness scope、canonical serialization、cross-register resolution 及 type-confusion rejection oracle。不同實作者可採局部唯一或全域型別唯一兩種解讀。
- **Oracle：** identity 必須可唯一解析為 type + namespace + authority + identifier + generation/version；型別/authority 不符、重複映射或 ambiguous resolution 必須拒絕，不得 fallback 到另一類 identity。
- **False-positive risk：** 測試只使用全域不重複 UUID，掩蓋跨型別相同字串與局部 registry collision。
- **Evidence：** SPECIFICATION/SOURCE 可測 typed resolution；真實 authority ownership、registry uniqueness/replication 需 REGISTRY/HOST。
- **NOT TESTABLE：** canonical identity encoding、namespace ownership、global uniqueness scope 未裁決。
- **判定： PARTIAL。**

### CEX-V06-ID-02｜Generation reuse 與 issuer rotation 的歷史身份混淆
- **Fixture：** Source S 在 issuer I1 下使用 generation 9；I1 撤銷並輪替為 I2。新 capture 在 I2 下重新使用 generation 9，content digest 恰與舊 capture 相同。
- **操作：** 將舊 I1 的 atomicity/provenance/attestation proof 與新 I2 的 subject descriptor 組合；或在 registry restore 後重新指派舊 generation。
- **失效路徑：** V0.6 列出 generation、rotation、revocation、freshness 欄位，但未定 generation namespace 是否包含 issuer epoch、generation allocator authority、永久不可重用範圍，以及 rotation 前後的 identity continuity。
- **Oracle：** generation 必須在明確 authority/namespace/scope 內唯一；rotation 不得使舊 proof 自動適用新 capture；無法證明 generation lineage 時 UNKNOWN/REJECT，不得以 digest 相同補足。
- **False-positive risk：** 只測同一 issuer 內 generation 遞增，未測 issuer rotation、restore 與跨期重用。
- **Evidence：** SOURCE/RUNNER 可測 identity evaluator；真實 generation allocator、registry restore/rotation 需 HOST/REGISTRY。
- **NOT TESTABLE：** generation lifecycle、issuer epoch binding、reuse/reclamation policy 未裁決。
- **判定： PARTIAL。**

### CEX-V06-TRUST-01｜Root overlap 下的 split-brain trust graph
- **Fixture：** Root K1→K2 過渡期間兩者均被 verifier 視為有效；Registry snapshot R1 由 K1 簽署、R2 由 K2 簽署，但其 issuer revocation/epoch 內容互相矛盾。Verifier A 只看到 R1，Verifier B 同時看到 R1/R2。
- **操作：** 以不同到達順序、離線時間及 rollback history 驗證相同 evidence package。
- **失效路徑：** V0.6 要求 root overlap/rollback/recovery，但未規定衝突 snapshot 的 precedence、共同 monotonic epoch、root transition statement 的 authority 及多 root 同時有效時的唯一結果。
- **Oracle：** root transition 與 registry snapshot 必須有可驗證的共同 epoch/sequence/authority chain；衝突或無法證明最新狀態時不得 ACCEPT，須依已裁決狀態回報 STALE/UNKNOWN/HOLD。
- **False-positive risk：** 測試只用單一 root、單一 snapshot 或固定到達順序。
- **Evidence：** SOURCE/RUNNER 可測 resolver；實際 root provisioning、replica convergence、revocation distribution 需 HOST/REGISTRY/RELEASE。
- **NOT TESTABLE：** root lifecycle schema、overlap precedence、fork resolution 未裁決。
- **判定： PARTIAL。**

### CEX-V06-DER-01｜Fan-in partial graph 被誤認完整 derivation
- **Fixture：** Output O 由 P1、P2、P3 合併；descriptor 只附 P1、P2。P3 因 capture failure 缺失，或被標成 optional。另一份 graph 具有三個 parent，但 P2/P3 順序及 transform configuration 不同。
- **操作：** 對兩個 graph 使用相同 output digest，執行 provenance validation。
- **失效路徑：** V0.6 列出 parent set、fan-in/fan-out、ordered/unordered、missing parent、fork/cycle/replay，但未給出 schema 如何聲明 expected parent cardinality、必需/可選 parent、graph completeness commitment、canonical parent order 與 partial graph terminal state。
- **Oracle：** graph 必須對 expected parent set 有可驗證完整性承諾；缺少 required parent、重複/衝突 edge 或 transform binding 不符不得回報 complete provenance。不得只憑 output digest 或現存 parent set 推定完整。
- **False-positive risk：** 只測一父一子的線性 graph，或只比較 output digest。
- **Evidence：** SOURCE/RUNNER 可測 synthetic graph oracle；真實 capture completeness、跨服務 transform provenance 需 HOST。
- **NOT TESTABLE：** derived graph wire schema、parent completeness authority、partial graph state 未裁決。
- **判定： PARTIAL。**

### CEX-V06-DIG-01｜Unknown critical field 在版本協商中被降級忽略
- **Fixture：** 新版 producer 加入 security-relevant field `issuer_scope_epoch`，並將其納入授權語義；舊 consumer 不認識該欄位。舊 consumer 收到一個保留該欄位但未將它納入 digest/preimage 的 descriptor。
- **操作：** 透過舊版 schema negotiation 或 extension fallback 驗證該 descriptor。
- **失效路徑：** V0.6 允許 unknown field 的政策由「拒絕、保留但不信任、版本協商」三種方向擇定，但沒有給出 criticality 標記 authority、舊版 consumer 最低行為或 downgrade negotiation binding。若 producer/consumer 對該欄位分類不同，可得到不同結果。
- **Oracle：** 未知且可能影響安全決策的欄位不得被忽略後 ACCEPT；schema version、criticality、digest/authenticated-context coverage 及 negotiation result 必須綁定同一 immutable profile/policy identity。無法判定 criticality 時不得降級信任。
- **False-positive risk：** 只測未知非安全欄位或只測新 consumer，未測舊 consumer/協商降級。
- **Evidence：** SPECIFICATION/SOURCE/RUNNER；profile authority 與 release compatibility policy 需 RELEASE/REGISTRY。
- **NOT TESTABLE：** field criticality authority、closed-world/extension rule、preimage grammar 未裁決。
- **判定： PARTIAL。**

### CEX-V06-DAG-01｜Priority rule 有名無權，兩個合法 dispatch result
- **Fixture：** Dependency graph 同時允許 issuer authorization I 與 semantic validation V 在另一節點之後執行；兩者對同一 profile 的結果存在衝突。實作者 A 依 I→V，實作者 B 依 V→I。
- **操作：** 使用相同 graph、evidence 與 policy snapshot，分別依不同 priority/tie-break 執行。
- **失效路徑：** V0.6 要求 normative priority/dispatch rule，但沒有規定 priority rule 本身的 authority、version、完整排序 key、tie-break 或多版本同時存在時的選擇規則。
- **Oracle：** dispatch rule 必須有獨立 identity、issuer/authority、version、scope、完整 deterministic comparator 與 effective interval；缺失或衝突時拒絕唯一 ACCEPT，回報 NOT TESTABLE/UNKNOWN。
- **False-positive risk：** 只測固定線性 DAG，或在測試中 hard-code 一個未授權順序。
- **Evidence：** SPECIFICATION/SOURCE/MULTI-RUNTIME；實際 policy registry/authority 需 REGISTRY。
- **NOT TESTABLE：** priority authority、rule versioning、tie-break semantics 未裁決。
- **判定： PARTIAL。**

### CEX-V06-EVID-01｜Required-Evidence Matrix 版本錯配與矛盾證據
- **Fixture：** 同一 profile 同時存在 matrix M1 與 M2；M1 將 evidence A 視為必要，M2 將 A 視為 optional。Evidence package 綁 M1，但 consumer 因 cache/rollback 使用 M2。另有兩份有效簽署、內容相反的 attestation。
- **操作：** 以不同 registry freshness、policy version 及 evidence arrival order 評估 package。
- **失效路徑：** V0.6 要求 matrix 綁 profile/consumer/policy version，但未規定 matrix identity 的唯一選擇、有效區間、revocation、cache rollback、矛盾 evidence precedence 的完整可執行 mapping。
- **Oracle：** evidence package、consumer decision、matrix 必須綁定同一 exact immutable matrix identity；matrix 缺失/過期/撤銷或無法唯一選擇時不得 ACCEPT。矛盾 evidence 必須依已授權規則處理，無規則時 UNKNOWN/HOLD，不得由 arrival order 決定。
- **False-positive risk：** 只測單一 matrix 與單一 attestation，未測多版本、過期 cache、矛盾有效簽章。
- **Evidence：** SOURCE/RUNNER 可測 decision mapping；matrix authority、revocation/freshness 與 registry consistency 需 REGISTRY/HOST。
- **NOT TESTABLE：** matrix version selection、conflict precedence、consumer binding 未裁決。
- **判定： PARTIAL。**

### CEX-V06-REG-01｜Normative Artifact Register 的「未交付即 NOT TESTABLE」與 runtime disposition 混淆
- **Fixture：** RC-20 Digest/Unknown-Field Matrix 尚未交付；runtime 收到一個帶未知 security-relevant field 的 descriptor。另一情況是 matrix 已交付，但收到 signature-invalid 或明確不符合 schema 的 descriptor。
- **操作：** 將「artifact 未交付」與「artifact 已交付但輸入違反規範」兩種情況交給同一 consumer。
- **失效路徑：** Register 的 NOT TESTABLE 適用於保證尚無規範可驗；它不是 runtime input rejection result。若實作者將 NOT TESTABLE 當成一般處理結果，可能把無法驗證輸入留在可繼續處理的狀態；另一實作者則直接拒絕明確無效輸入。
- **Oracle：** 必須分離 specification/artifact readiness status 與 per-input runtime decision。缺少規範依據時，該保證 NOT TESTABLE 並阻止依賴它的 acceptance；明確違反已生效規範的輸入應 REJECT；證據不足/狀態不明應 UNKNOWN；過期應 STALE；外部副作用結果不明應 IN_DOUBT；需要權責決策時 HOLD。
- **False-positive risk：** 只測 Register 缺檔，不測規範已存在但輸入無效、簽章錯誤、證據矛盾或過期。
- **Evidence：** SPECIFICATION/SOURCE/RUNNER；真實 registry freshness/issuer status 需 HOST/REGISTRY。
- **NOT TESTABLE：** artifact readiness 與 runtime result taxonomy 的 normative mapping 未明確規定。
- **判定： PARTIAL。**

**反例共 8 項。** 它們指出 V0.6 的輸出物要求仍可能允許不同實作者作出不同安全決策；不構成實測漏洞宣告。

## 3. Global Identity Register 與 Trust Graph 一致性

### 3.1 Identity Register：目前已要求、仍未交付的關係

| Identity 類型 | V0.6 要求 | 跨模組尚缺 |
|---|---|---|
| Subject / capture generation | authority、namespace、uniqueness/reuse、generation | capture-event identity 與 content identity 的 typed canonical binding；generation issuer/epoch |
| Descriptor / derived subject | parent/transform provenance | descriptor ID 與 derived graph node ID 的關係、graph version/canonical identity |
| Issuer / delegation credential | issuer、scope、rotation、revocation | delegation edge identity、parent authority chain、scope attenuation、credential lineage |
| Registry root/snapshot/epoch | freshness、root lifecycle | root transition artifact identity、snapshot fork/merge、monotonic epoch authority |
| Profile/spec/digest algorithm | profile/spec/digest identity | schema compatibility、field criticality authority、digest preimage version binding |
| Suite/result | suite/result identity | suite version/coverage mapping、result expiry、replacement/revocation |
| Validator/attester/policy | policy/attester authority | validator build identity、delegation、policy effective interval、decision authority |
| Source/build/runtime/runner/Host | execution/conformance binding | typed identity namespace、loaded artifact proof、runner/Host attestation trust |
| Evidence/acceptance | package/decision identity | acceptance scope、reviewer authority、evidence closure、supersession/revocation |

**判斷： PARTIAL。** V0.6 列出身份種類及欄位需求，但尚未提供一份可供跨模組實際解析、比對及驗證的 register schema。不能僅憑所有模組都有 ID 欄位，就推定不存在 namespace collision 或 authority ambiguity。

### 3.2 Global Trust/Dependency Graph

V0.6 的 edge 欄位已包含授權關係、immutable artifact、freshness/revocation、evidence class、bootstrap dependency；但仍缺：
- 全域 node/edge type definitions 與 canonical identity references；
- 每條授權 edge 的 grantor、grantee、claim type、scope attenuation、validity interval、revocation object；
- bootstrap root 的 trust establishment evidence 與 root transition precedence；
- graph snapshot/version identity 及完整性證明；
- cycle detection 的 scope、algorithm、結果及 UNKNOWN handling；
- 多個有效 trust path 對同一 claim 相互矛盾時的唯一結果。

**判斷： PARTIAL。** 要求交付 graph 不等於已交付 graph，更不等於已證明 graph 無環。Root lifecycle 仍是要求清單，尚未成為可重驗狀態機。

## 4. Subject / Derived Graph 與 Digest Policy 的接口

1. Subject content digest 不能替代 capture-event identity；相同 bytes 可能來自不同 generation、不同 source transaction。
2. Derived graph completeness 必須以 expected parent set/commitment 為基礎，否則「目前看到的 parent 全部存在」不代表「所有必要 parent 都存在」。
3. Parent ordering 是否有語義，必須由 transform schema 決定；不能一概排序後 hash，也不能一概保留輸入順序。
4. Graph node/edge identity、transform identity/config、output digest 必須有共同 canonicalization/version binding。
5. Digest matrix 必須與 profile/spec identity、field criticality authority、unknown-field rule 及 consumer version negotiation 綁定。否則同一 descriptor 可能被不同 consumer 以不同 preimage/extension semantics 解讀。

**判斷： PARTIAL。** V0.6 把必要概念放入同一章，但沒有交付可證明這些 identity 與 digest semantics 一致的完整 schema。

## 5. Validation DAG / Required-Evidence Matrix 的接口

| 項目 | 已要求 | 尚缺 |
|---|---|---|
| Dependency graph | 跨模組 node/edge | 完整實際 graph、node/edge schema、graph version |
| Dispatch | deterministic priority 或多解拒絕 | priority authority、comparator、tie-break、有效區間 |
| Required evidence | profile/consumer/policy binding | matrix rows、matrix ID/version、issuer、expiry/revocation |
| Conflict handling | 矛盾證據優先級 | 完整 precedence table；無規則時的唯一 disposition |
| Unknown/stale/revoked | 要求列入 matrix | 各狀態到 final decision 的完整 mapping |
| Final decision | consumer decision node | decision authority、evidence closure、reviewer scope |

**判斷： PARTIAL。** V0.6 正確指出 DAG acyclic 非充分條件，但尚未給出唯一 dispatch rule 的具體規範輸出物；Required-Evidence Matrix 也仍是交付物要求而非可執行 matrix。

## 6. NOT TESTABLE 與 REJECT / UNKNOWN / STALE / HOLD 的法位區分

**結論：未交付即 NOT TESTABLE 是必要標記，但不足以作為全部失敗情況的唯一結果。**

必須分成至少兩層：

### A. Artifact/readiness 層
- 規範輸出物未交付、未授權、無法取得或版本不明：該保證 NOT TESTABLE。
- 依賴該保證的 acceptance 不得因此自動通過；應阻止 acceptance 或進入 HOLD/UNKNOWN，依權責者已裁決的流程處理。
- artifact 已交付但未經 authority acceptance，不等於 normative/frozen。

### B. Runtime/input/evidence 層
- **REJECT：** 已有生效規範且輸入明確違反，例如 signature invalid、schema violation、未授權 claim、明確不允許的 transition。
- **UNKNOWN：** 證據不足、身份無法唯一解析、狀態無法確定。
- **STALE：** freshness/epoch/expiry 不符合已生效規範，或無法證明當前狀態。
- **REVOKED：** 已證明 credential/root/policy/evidence 被撤銷。
- **IN_DOUBT：** 外部 side effect 已發生或可能發生，但結果無法核實。
- **HOLD：** 需等待權責者決策、人工覆核或依賴項恢復；不得被解讀成 ACCEPT。
- **UNVERIFIABLE：** 存在聲稱的證據，但無法驗證其來源、完整性或適用範圍。

這些名稱是本席對語義分層的審查要求，不是替權責者新增一套已核定政策。具體狀態轉移與優先級仍須由有權責者明確裁決。

## 7. 最小補交條件（不替權責者選政策）

1. **Identity Register：** 提供實際 schema/欄位表；每類 identity 的 type、namespace、authority、uniqueness/reuse、generation/rotation/revocation、canonical encoding 及 cross-reference 規則。
2. **Trust Graph：** 提供實際 node/edge schema 與 graph snapshot；每條 edge 的 grantor/grantee/claim/scope/validity/revocation/evidence/bootstrap；提供 cycle/ambiguity oracle。
3. **Root Lifecycle：** 提供 root transition artifact schema、overlap/rollback/recovery state transitions、conflicting root/snapshot disposition。
4. **Derived Graph：** 提供 node/edge schema、expected parent completeness、fan-in/fan-out、ordering semantics、transform binding、partial/fork/cycle/replay disposition。
5. **Digest Policy：** 提供完整 versioned field matrix、criticality authority、preimage/authenticated-context mapping、unknown/extension negotiation rule。
6. **Validation DAG：** 提供 graph schema、priority authority/version、完整 deterministic comparator 或 multi-solution rejection oracle。
7. **Required-Evidence Matrix：** 提供實際 matrix rows、matrix identity/authority/version/effective interval、consumer binding、conflict precedence、final decision mapping。
8. **Artifact Register：** 每項 artifact 增列 artifact ID/version、owner/authority slot、acceptance status、source of truth、immutable digest、supersedes/revokes、required evidence class、failure disposition；未交付與 runtime rejection 分開記錄。

以上只規定可審核輸出物與必要欄位，不指定具體技術 primitive、owner 人選、root、演算法、優先級或政策值。

## 8. Evidence class 與本席工作邊界

| 證據層 | 本輪可支持的主張 | 本輪沒有支持的主張 |
|---|---|---|
| SPECIFICATION | 對 V0.6 文字、欄位及契約缺口的分析 | 規範已被權責者接受或 freeze |
| FORMAL COUNTEREXAMPLE | 在列明 fixture 假設下，不同合理解讀可導出不同結果 | 真實工程已發生該漏洞 |
| SOURCE | 本輪未執行 | source behavior/conformance PASS |
| RUNNER | 本輪未執行 | exact source/build 在 runner 實際通過 |
| HOST | 本輪未執行 | OS/IPC/registry/issuer/external side-effect boundary verified |
| E3 | 本輪未執行 | E3 acceptance |

**禁止升格：** 文件存在 ≠ artifact 已被接受；artifact 欄位齊全 ≠ trust relation 正確；SOURCE PASS ≠ RUNNER VERIFIED；RUNNER PASS ≠ HOST VERIFIED；任何單項證據均不等於 E3 acceptance。

本輪沒有修改 LIHUOAISYS MAIN、PR #185/#186、他席 branch 或工程 source；沒有 merge/deploy/Core/Host integration；沒有建立 normative vectors；沒有選擇 subject model、trust root、registry owner、digest grammar、dispatch priority 或 evidence policy。

## 9. 最終判定

- **Normative Artifact Register：PARTIAL。** 交付物名稱與最低欄位已具體化，但 Register 本身尚未提供每項 artifact 的實際 identity、authority acceptance、source of truth、immutable version/digest、supersession/revocation 與完整 failure disposition。
- **Global Identity Register：PARTIAL。** 身份種類與欄位需求明確，尚無可驗證的 typed canonical identity schema 及跨模組唯一性 oracle。
- **Global Trust/Dependency Graph：PARTIAL。** edge 欄位方向正確，尚無實際全域 graph、root transition state machine、cycle/ambiguity oracle。
- **Subject/Derived Graph：PARTIAL。** fan-in/fan-out 等語義已列，expected parent completeness、graph schema 與 partial graph decision 未封閉。
- **Digest/Unknown-Field Policy：PARTIAL。** fail-closed 方向存在，criticality authority、preimage grammar、extension negotiation 尚未定。
- **Validation DAG：PARTIAL。** 多解拒絕或 deterministic resolution 已提出，priority authority/comparator/version 未交付。
- **Required-Evidence Matrix：PARTIAL。** 綁定要求存在，實際 matrix、authority/version、矛盾證據 mapping 未交付。
- **NOT TESTABLE 是否足夠：NO。** 它適用於規範保證無法驗收；不能取代 runtime REJECT/UNKNOWN/STALE/REVOKED/IN_DOUBT/HOLD 等明確結果。
- **形式反例：8 項；SOURCE/RUNNER/HOST 實測：NONE。**
- **是否替權責者選政策：NO。**

**TARGETED REVIEW COMPLETE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE / NO IMPLEMENTATION AUTHORITY**

— ZERO｜LH-N-130｜第-0-音
