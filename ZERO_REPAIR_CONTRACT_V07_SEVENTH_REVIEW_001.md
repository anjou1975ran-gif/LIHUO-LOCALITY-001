# ZERO｜LH-N-130｜Repair Contract V0.7 第七輪定向契約審查

**法位：** TARGETED INDEPENDENT CONTRACT REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY  
**命令：** LIHUOAISYS Issue #161 Comment 7884194754  
**基準：** Repair Contract V0.7 Design Draft；V0.6 Comment 7884066224；ZERO V0.6 Sixth Review  
**範圍：** Normative Artifact Envelope、Readiness/Runtime taxonomy、typed Global Identity/Trust Graph、root lifecycle、derived graph completeness、unknown-field policy、dispatch rule、Required-Evidence Matrix。  
**判定： PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。**

## 0. 總結

V0.7 對 V0.6 的缺口有明確回應：將 artifact readiness 與 runtime disposition 分層；要求 immutable envelope、typed identity、global graph、root lifecycle、derived graph completeness、digest/unknown-field matrix、dispatch rule 及 evidence matrix。這是方向正確且可審查性提高的增量。

但本版大部分仍是「必須交付什麼」的契約要求，而非實際交付且已授權生效的 schema、table、graph、matrix 或 oracle。Envelope 的欄位清單本身不能證明 envelope issuer 有權；typed identity 欄位清單不能證明跨 namespace 的唯一解析；graph 欄位清單不能證明 graph 完整、無環或最新；Readiness-to-Runtime Mapping 的名稱不能提供每個狀態組合的唯一結果。

**本輪核心判斷：V0.7 有效改善規範結構，但尚未完成可驗收的 normative closure。** 本席不因文字更完整而推定安全性已成立。

## 1. V0.7 新增要求逐項判定

| 範圍 | 判定 | 已改善 | 尚缺的驗收條件 |
|---|---|---|---|
| Normative Artifact Envelope | PARTIAL | 增加 type/id/schema/authority/status/digest/supersession/source/consumer/validation 欄位 | envelope schema、canonical digest preimage、issuer authority proof、acceptance record schema、status transition oracle |
| Artifact Register | PARTIAL | 要求 exact ID/version/digest/status/authority/source/consumer | 實際逐項 rows、source-of-truth 可解析性、artifact immutability proof、supersession/revocation conflict rule |
| Readiness taxonomy | PARTIAL | 區分 NOT_DELIVERED、NOT_AUTHORIZED、NOT_EFFECTIVE、NOT_TESTABLE、READY_FOR_REVIEW、ACCEPTED/EFFECTIVE | readiness state transition、重疊/衝突 status precedence、authority 與時間邊界 oracle |
| Runtime taxonomy | PARTIAL | 明列 ACCEPT/REJECT/UNKNOWN/STALE/REVOKED/IN_DOUBT/HOLD/UNVERIFIABLE | 每種 input/evidence combination 的 decision table、複合失敗優先級、terminality/recovery rules |
| Readiness-to-Runtime Mapping | UNVERIFIABLE | 明確要求版本化 mapping | 本版沒有實際 mapping rows、mapping artifact identity、authority、完整 input-state coverage |
| Typed Global Identity | PARTIAL | 明列 type/namespace/issuer/id/generation/digest/schema/freshness/provenance/scope | canonical encoding、issuer/namespace ownership、collision/reuse oracle、跨版本解析規則 |
| Global Trust Graph | PARTIAL | 要求 typed node/edge、grantor/grantee/scope/validity/revocation/bootstrap | 實際 graph snapshot、完整性聲明、graph authority、cycle/ambiguity oracle、snapshot consistency |
| Root lifecycle | PARTIAL | 列出 overlap/rollback/compromise recovery/offline behavior | root transition schema、epoch continuity、conflicting root precedence、trust-anchor bootstrap evidence |
| Derived graph completeness | PARTIAL | 要求 expected parent set/commitment、required/optional、transform、partial/fork/cycle/replay | parent commitment issuer、graph closure proof、transform canonical identity、partial graph final disposition |
| Digest/unknown-field | PARTIAL | 要求 field type/criticality/preimage/negotiation/unknown behavior | 完整 field matrix、criticality authority、digest preimage grammar、old-consumer compatibility oracle |
| Dispatch rule | PARTIAL | 要求 identity/authority/version/scope/interval/comparator/tie-break | 實際 deterministic comparator、全域 rule precedence、同一輸入唯一 dispatch oracle |
| Required-Evidence Matrix | PARTIAL | 要求 immutable rows、profile/consumer/policy/authority/freshness/conflict mapping | 實際 rows、evidence taxonomy、matrix selection/expiry/revocation、conflict decision table |

UNVERIFIABLE 只表示本版沒有足夠實際內容可驗，不表示已證明程式實作錯誤。

## 2. 具體反例

以下均為契約層形式反例及測試設計，不是已執行的 source/runner/Host 測試，也不宣稱實際漏洞。

### CEX-V07-ENV-01｜自簽 Envelope 冒充 Authority Acceptance
- **Fixture：** 攻擊者或未授權 producer 建立完整 envelope，所有欄位均存在，status 自填 AUTHORITY_ACCEPTED/EFFECTIVE，並附上由自身 key 簽署的 acceptance record。
- **操作：** Consumer 只檢查 envelope 完整、digest 正確、簽章可驗證，不檢查 acceptance authority 是否有權對該 artifact type/scope 作出核准。
- **失效路徑：** V0.7 要求 issuer identity 與 issuance authority evidence，但未交付 authority registry、delegation scope、acceptance signer authorization schema 及 revoke/freshness oracle。完整性與簽章有效不等於授權有效。
- **Oracle：** acceptance record 必須連結可驗證且適用該 artifact type、scope、version、effective interval 的 authority grant；缺少或不匹配時不得視為 ACCEPTED/EFFECTIVE。
- **False-positive risk：** 只測無效簽章，漏掉「簽章有效但 signer 無權」。
- **Evidence class：** SPECIFICATION/SOURCE/RUNNER 可驗證 resolver；真實 key custody、authority registry、revocation 需 REGISTRY/HOST。
- **NOT TESTABLE：** authority/delegation schema 與 acceptance proof 未交付。
- **判定： PARTIAL。**

### CEX-V07-ENV-02｜Supersession/Revocation Race 造成舊 Artifact 回復有效
- **Fixture：** A1 已被 A2 supersede，後 A2 又被撤銷；離線 consumer 的 cache 仍保有 A1 的 EFFECTIVE envelope，registry 新狀態則表示 A1 不再有效。另一 consumer 只看 A1 自身有效期限。
- **操作：** 透過 cache rollback、offline mode、replica 延遲及不同讀取順序查詢 A1。
- **失效路徑：** V0.7 要求 supersedes/superseded_by/revokes/revoked_by 及 freshness，但未定 supersession 與 revocation 的 precedence、revocation epoch、offline verifier 的最大可接受狀態證明、舊 artifact 恢復禁制。
- **Oracle：** Artifact effective status 必須由同一可信 registry epoch/chain 與有效 transition proof 決定；舊版 cache 不能使已 superseded/revoked artifact 回復 EFFECTIVE。無法證明最新狀態時不得 ACCEPT。
- **False-positive risk：** 只測線上、單一 registry、無 rollback 的 happy path。
- **Evidence class：** SOURCE/RUNNER 可測狀態 resolver；replica/freshness/offline behavior 需 REGISTRY/HOST。
- **NOT TESTABLE：** supersession/revocation precedence 與 high-water proof 未裁決。
- **判定： PARTIAL。**

### CEX-V07-ID-01｜Typed Identity 欄位齊全仍可產生 Cross-Namespace Collision
- **Fixture：** 兩個合法 namespace N1、N2 各有 identity_type=subject、identifier=42；兩者都攜帶 issuer、generation、schema 與 digest。跨模組 consumer 將 namespace alias 正規化成同一字串，或忽略 issuer 欄位進行 join。
- **操作：** 交換 reference 的 namespace/issuer 欄位，測試 canonical parser 與 lookup。
- **失效路徑：** V0.7 已規定不同 identity_type 不得因字串相同而相等，但未定 namespace authority、alias canonicalization、issuer-to-namespace binding、identity equality relation 及 invalid reference rejection oracle。
- **Oracle：** identity equality/lookup 必須使用完整 typed canonical identity；未授權 alias、issuer/namespace mismatch、duplicate canonical mapping 必須拒絕或 UNKNOWN，不能退化成裸 identifier 比對。
- **False-positive risk：** 只用 UUID 且所有 namespace 不重疊。
- **Evidence class：** SPECIFICATION/SOURCE/RUNNER；namespace ownership/registry uniqueness 需 REGISTRY。
- **NOT TESTABLE：** canonical encoding/equality 與 namespace authority 未交付。
- **判定： PARTIAL。**

### CEX-V07-TRUST-01｜Graph Snapshot 自稱完整但隱藏授權邊
- **Fixture：** Graph G1 列出 A→B→C，並聲稱 graph complete；Registry 中另有 A→D→C 的有效 delegation edge，但 G1 的 source-of-truth selection 排除了該 registry shard。兩條路徑對 C 的 scope 不同。
- **操作：** 只對 G1 執行 cycle detection 與 authorization evaluation。
- **失效路徑：** V0.7 要求 graph completeness claim、snapshot identity、cycle/ambiguity oracle，但未定義 graph completeness 的權威來源、required shard/registry set、snapshot cut/epoch、omitted edge proof 及跨 shard consistency。
- **Oracle：** graph completeness 必須可相對 exact registry/source set 與 epoch 驗證；不能只由 graph producer 自我宣告。缺 shard、版本不一致或 scope 不能完整解析時，不得聲稱 global graph complete。
- **False-positive risk：** 在同一個局部 graph 中驗證無環，誤認全域 graph 無環。
- **Evidence class：** SOURCE/RUNNER 可測 synthetic graph；registry completeness/replication 需 REGISTRY/HOST。
- **NOT TESTABLE：** graph source-of-truth closure、snapshot consistency、omitted-edge oracle 未交付。
- **判定： PARTIAL。**

### CEX-V07-ROOT-01｜Root Rotation 中雙 Root 互相矛盾
- **Fixture：** K1 授權 K2；K2 授權 K3。K1 的舊 snapshot 將 K2 標為未撤銷，K3 的新 snapshot 則聲稱 K2 已撤銷；兩份均有有效簽章。離線 verifier 只見 K1 路徑，線上 verifier 見 K3 路徑。
- **操作：** 同一 artifact 分別交由兩個 verifier，並調換 snapshot 到達順序。
- **失效路徑：** V0.7 列出 overlap、epoch continuity、conflicting snapshot precedence、rollback、offline behavior，但沒有實際 root transition artifact 或共同 monotonic epoch/authority decision table。
- **Oracle：** root transition 必須由可驗證的 authority chain、epoch continuity 及明確 conflict rule 決定；衝突狀態不得由本地到達順序或「較新看起來」自行推定。無法證明時不得 ACCEPT。
- **False-positive risk：** 只測單一 root 或只有一份 snapshot。
- **Evidence class：** SOURCE/RUNNER 可測 resolver；trust-anchor provisioning、offline freshness、compromise recovery 需 REGISTRY/HOST。
- **NOT TESTABLE：** root lifecycle schema、overlap/conflict precedence、epoch authority 未交付。
- **判定： PARTIAL。**

### CEX-V07-DER-01｜Expected Parent Commitment 被錯誤來源縮小
- **Fixture：** Derived output O 的真正 required parent set 是 {P1,P2,P3}；producer 只提交 {P1,P2}，並以自己建立的 commitment C' 宣稱 expected set 就是 {P1,P2}。Consumer 不知道應由哪個 authority 決定 expected set。
- **操作：** 驗證 graph closure 與 provenance completeness。
- **失效路徑：** V0.7 要求 expected parent set/commitment 與 required/optional parent authority，但未提供 commitment issuer authority、parent discovery completeness、transform contract 對 expected inputs 的 binding。
- **Oracle：** expected parent commitment 必須由有權定義該 transform/input contract 的 authority 發布，並綁定 transform identity/version/config；producer 不得自行縮小 required set。缺 required parent 時不得 ACCEPT complete provenance。
- **False-positive risk：** 只驗現有 parent set 與 producer 自己的 commitment 一致。
- **Evidence class：** SOURCE/RUNNER 可測 graph validator；真實 upstream capture/transform provenance 需 HOST。
- **NOT TESTABLE：** expected-parent authority 與 transform binding 未交付。
- **判定： PARTIAL。**

### CEX-V07-DIG-01｜Unknown Field Criticality 被舊 Consumer 降級
- **Fixture：** Producer v2 加入欄位 f，影響 issuer scope 或 root epoch；Consumer v1 不認識 f。Envelope 的主 digest 只涵蓋舊 schema preimage，extension field 被保留但未納入 consumer 驗證。
- **操作：** 透過 version negotiation fallback 讓 v1 consumer 處理 v2 descriptor。
- **失效路徑：** V0.7 要求 criticality authority、preimage/authenticated-context status、consumer negotiation，但未交付 field matrix rows、unknown field classification、criticality authority 與舊 consumer compatibility table。
- **Oracle：** 未知且可能影響授權/完整性的欄位不得被忽略後 ACCEPT；欄位是否屬 authenticated context、criticality 及 consumer compatibility 必須由同一生效 profile/matrix 確定。無法確定時不得降級信任。
- **False-positive risk：** 只測未知非安全欄位，或只用支援新 schema 的 consumer。
- **Evidence class：** SPECIFICATION/SOURCE/RUNNER；profile authority/rollout compatibility 需 REGISTRY/RELEASE。
- **NOT TESTABLE：** 完整 field matrix、preimage grammar、criticality authority 未交付。
- **判定： PARTIAL。**

### CEX-V07-DAG-01｜Dispatch Rule 有版本但沒有全域唯一選擇
- **Fixture：** 同一 consumer scope 存在 Dispatch Rule D1 與 D2，兩者均已簽署、有效且 comparator 完整，但其 priority order 相反。Registry 未提供 rule supersession 或 selection policy。
- **操作：** 同一 evidence package 由不同 consumer 依各自 cache/lookup order 選取規則。
- **失效路徑：** V0.7 要求 rule identity/authority/version/scope/interval/comparator/tie-break，但沒有明確規定多份有效 rule 的唯一選擇、衝突拒絕及 rule registry authority。
- **Oracle：** 對相同 scope/time/profile 必須唯一解析到一份 effective dispatch rule；多份衝突且無已授權 precedence 時，不得 ACCEPT 或自行依版本號/時間戳選擇。
- **False-positive risk：** 只測單一 dispatch rule。
- **Evidence class：** SOURCE/RUNNER；policy registry 與 authority 需 REGISTRY。
- **NOT TESTABLE：** rule selection/precedence 與 conflict table 未交付。
- **判定： PARTIAL。**

### CEX-V07-EVID-01｜Evidence Matrix 正確但 Consumer 使用錯 Matrix
- **Fixture：** M1、M2 都是有效簽署的 Required-Evidence Matrix，scope 部分重疊；M1 要求 root transition proof，M2 未要求。Evidence package 明確綁 M1，但 consumer 依其 local profile mapping 使用 M2。
- **操作：** 同一 package 在不同 consumer cache/version 執行。
- **失效路徑：** V0.7 要求 matrix 綁 profile、consumer class、policy version、authority、freshness/revocation，但未提供 matrix selection algorithm、scope overlap conflict、consumer binding exact-match 與 cache invalidation oracle。
- **Oracle：** Package、consumer、profile、policy、matrix 必須以 exact immutable identity 關聯；多 matrix scope overlap 無唯一選擇時不得將 required evidence 降級為 optional。
- **False-positive risk：** 只測單一 matrix，或只驗 matrix 自身簽章。
- **Evidence class：** SOURCE/RUNNER；registry freshness、consumer rollout 需 REGISTRY/HOST。
- **NOT TESTABLE：** matrix selection、scope overlap、conflict precedence 未交付。
- **判定： PARTIAL。**

**本輪共 9 項形式反例。** 每項均可轉為 fixture/oracle 測試，但目前不建立 normative vectors，亦不替權責者選擇政策。

## 3. Readiness 與 Runtime Taxonomy 的審查

V0.7 的分層是必要且正確的，但 taxonomy 尚非完整狀態機。

### 3.1 狀態集合的交疊
同一 artifact 可能同時是：
- 已提交但未授權（NOT_AUTHORIZED）；
- 已超過有效期限（NOT_EFFECTIVE）；
- 因另一必要 artifact 未交付而不可測（NOT_TESTABLE）。

V0.7 尚未規定這些 readiness labels 是 mutually exclusive primary state、可並存 flags，或依優先級折疊成單一 state。若沒有規則，兩個 conforming implementation 可能回報不同 primary status。

### 3.2 Runtime disposition 的複合失敗
同一輸入可能同時：
- signature invalid（REJECT）；
- credential revoked（REVOKED）；
- evidence stale（STALE）；
- provenance incomplete（UNVERIFIABLE）。

V0.7 表示不自行裁決所有優先級，這是尊重政策權限；但在 precedence 尚未裁決前，consumer 必須有明確的 non-accepting behavior，不能自行挑選一個狀態並忽略其他失敗。該分支應明確標示 NOT TESTABLE/HOLD，不能成為 ACCEPT。

### 3.3 狀態轉移與 terminality
尚缺：
- 每個 disposition 是否 terminal、可否 retry/re-evaluate；
- REVOKED/STALE 在新 evidence 到達後如何恢復；
- IN_DOUBT 如何以 receipt/transaction evidence 收斂；
- HOLD 的 release authority；
- UNKNOWN/UNVERIFIABLE 是否能被人工 override，以及 override 的 scope/expiry/audit；
- ACCEPT 是否綁定 exact snapshot、matrix、dispatch rule、evidence closure。

**判定：PARTIAL。** V0.7 成功分離兩層語義，但沒有完成可執行的狀態轉移與複合錯誤 oracle。

## 4. Global Identity 與 Trust Graph 的跨模組關係

### 4.1 Identity envelope
Identity reference 的欄位增加後，還需要明確定義 equality、canonicalization、namespace ownership、issuer binding 及 generation reuse。Digest、identifier、generation 各自回答不同問題，不可互相替代：
- content digest：內容；
- subject/capture identity：來源事件/捕獲；
- generation/epoch：某 authority 下的時間或序列；
- artifact identity：規範輸出物本身；
- trust identity：授權與簽發關係。

### 4.2 Graph completeness
Global graph 的「完整」必須相對一個明確、權威且版本化的 source set；若 source set 本身不完整，graph producer 自我宣告 complete 無法成立。局部 DAG 無環也不能推導全域無環。

### 4.3 Delegation 與 scope
V0.7 提出 grantor/grantee/claim/scope/validity/delegation/revocation 欄位，但沒有 scope attenuation/intersection、delegation depth、transitive delegation permission、credential revocation propagation 的具體 oracle。必須避免子授權擴張父授權。

### 4.4 Root lifecycle
Root overlap 與 offline verifier 是最容易出現不同結果的邊界。Root transition 應綁 exact old/new root identity、epoch continuity、transition authority、effective interval、rollback protection 及 conflict disposition；但具體 root、key custody 與 owner 仍屬 OPEN 決策。

**判定：PARTIAL。** 欄位方向合理，global trust closure 尚未被證明。

## 5. Derived Graph、Digest 與 Validation DAG 接口

1. Expected parent set 必須由 transform contract/authorized source 定義，不能由 graph producer 自己宣告。
2. Required/optional parent 的標記需要 authority；optional 不能成為缺件降級通道。
3. Transform identity 必須綁 transform version/config，否則相同 parent set 仍可產生不同 semantics。
4. Parent ordering 必須由 transform contract 定義；canonical sorting 不能改變有序輸入的語義。
5. Digest preimage、unknown-field behavior、schema negotiation、authenticated context 必須由同一 immutable profile/matrix 綁定。
6. Dispatch rule、Required-Evidence Matrix、profile、consumer class、artifact envelope 必須引用 exact typed identity，不能只用 label 或可變 tag。
7. 若 dispatch DAG 的依賴 graph 與 trust graph 分別取不同 snapshot，需證明兩者屬同一一致性邊界。

**判定：PARTIAL。** V0.7 已指出必要接口，但仍欠跨 artifact exact-reference 與共同 snapshot 的一致性 oracle。

## 6. 最小補交條件

不指定技術 primitive、owner 人選、root、digest grammar、priority 或 policy 值；只要求能驗收的規範輸出物：

1. **Envelope schema：** immutable canonical schema、digest/preimage 定義、authority/acceptance record schema、status transition table。
2. **Artifact Register：** RC-16–RC-22 每一 row 的 exact artifact ID/version/digest/status/authority/source/consumer scope/supersession/revocation/evidence。
3. **Readiness mapping：** readiness labels 的互斥/並存語義、state transitions、missing/invalid/stale/conflicting combinations。
4. **Runtime decision table：** 每種 disposition 的 trigger、precedence、terminality、recovery/retry/override authority；未裁決分支明確 non-accepting。
5. **Identity schema：** typed canonical representation、equality/lookup rule、namespace ownership、issuer binding、generation/reuse/rotation/restore oracle。
6. **Trust graph：** node/edge schema、authority/delegation/scope semantics、graph snapshot completeness source、cycle/ambiguity/partial graph oracle。
7. **Root lifecycle：** root transition artifact、epoch continuity、overlap/conflict/rollback/offline/compromise recovery mapping。
8. **Derived graph：** authorized expected-parent commitment、required/optional authority、transform binding、graph closure/partial/fork/cycle/replay result mapping。
9. **Digest matrix：** exact field rows、criticality authority、preimage/authenticated-context mapping、unknown-field/old-consumer negotiation table。
10. **Dispatch rule：** immutable rule schema、authority、scope selection、effective version resolution、deterministic comparator/tie-break、conflict rejection。
11. **Required-Evidence Matrix：** exact immutable rows、matrix selection、consumer/profile/policy binding、freshness/revocation、conflict and final decision mapping。
12. **Cross-artifact consistency:** exact references and snapshot/version consistency rules linking Envelope, Identity Register, Trust Graph, Root Lifecycle, Derived Graph, Digest Matrix, Dispatch Rule and Evidence Matrix.

## 7. Evidence class 與工作邊界

| Evidence class | 本輪狀態 |
|---|---|
| SPECIFICATION | 已審查 V0.7 comment 文字及其規範要求 |
| FORMAL COUNTEREXAMPLE | 9 項設計完成，非實測 |
| SOURCE | 未執行 |
| RUNNER | 未執行 |
| HOST | 未執行 |
| E3 | 未執行／未宣稱 |

本輪沒有修改工程 source、LIHUOAISYS MAIN、PR #185/#186 或他席 branch；沒有執行 source tests、Runner、Host 或 E3；沒有 merge/deploy/Core/Host integration；沒有建立 normative vectors；沒有選擇 authority、owner、root、primitive、resource values、digest grammar、dispatch priority 或 evidence policy。

## 8. 最終判定

- **Normative Artifact Envelope：PARTIAL。** 欄位要求已具體化，authority acceptance 與 immutable canonical proof 尚無可驗收 schema。
- **Readiness/Runtime taxonomy：PARTIAL。** 分層正確，state precedence、transition、terminality/recovery 與複合失敗 mapping 未完成。
- **Typed Global Identity：PARTIAL。** identity 欄位已列，canonical equality、namespace authority、collision/reuse oracle 未交付。
- **Global Trust Graph：PARTIAL。** graph/node/edge 欄位已要求，實際 graph、completeness source、delegation/scope、cycle/ambiguity oracle 未交付。
- **Root lifecycle：PARTIAL。** overlap/rollback/offline 等要求已列，transition schema 與 epoch/conflict oracle 未交付。
- **Derived graph completeness：PARTIAL。** expected parent commitment 已提出，commitment authority、transform binding、closure oracle 未交付。
- **Digest/unknown-field：PARTIAL。** criticality/preimage/negotiation 欄位已提出，實際 matrix 與舊 consumer oracle 未交付。
- **Dispatch rule：PARTIAL。** deterministic comparator 要求已提出，多份有效 rule 的唯一 selection 尚未規定。
- **Required-Evidence Matrix：PARTIAL。** immutable rows 要求已提出，實際 rows、selection/conflict mapping 未交付。
- **形式反例：9 項；SOURCE/RUNNER/HOST 實測：NONE。**
- **政策選擇：ZERO。**
- **是否可 freeze：NO。**

**TARGETED REVIEW COMPLETE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE / NO IMPLEMENTATION AUTHORITY**

— ZERO｜LH-N-130｜第-0-音
