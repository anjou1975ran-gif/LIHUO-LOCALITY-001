# ZERO｜LH-N-130｜Repair Contract V0.8 第八輪定向契約審查

**法位：** TARGETED INDEPENDENT CONTRACT REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY  
**命令：** LIHUOAISYS Issue #161 Comment 7884289154  
**基準：** V0.8 Design Draft Comment 7884286760；V0.7 Seventh Review（本 branch 同名報告）  
**範圍：** RC-20 immutable payload / append-only lifecycle；lifecycle authority/state oracle；readiness/runtime composite decision table；trust graph source-set completeness/snapshot consistency/delegation closure。  
**判定： PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。**

## 0. 總結

V0.8 正面回應 V0.7 第七輪所指出的幾個關鍵問題：payload 與 lifecycle status 分離、狀態由 record chain 計算、authority/delegation proof 被納入 lifecycle record、graph completeness 改以 source-set manifest 為依據、跨模組 snapshot consistency 成為明確要求，以及複合失敗被要求納入 decision table。這些是實質且方向正確的規範改善。

但 V0.8 仍主要定義「必須交付的 schema／oracle」，沒有實際交付可驗收的 schema、transition table、manifest、decision rows 或完整證據鏈。尤其 append-only 不等於正確排序；簽章有效不等於簽署者有權；source-set manifest 存在不等於 manifest 完整；多個物件各自使用有效 snapshot 不等於跨物件 snapshot 相容；列出複合失敗類別也不等於每個組合均有唯一 non-accepting/accepting 結果。

**核心結論：V0.8 是比 V0.7 更好的契約設計草案，但尚未完成 normative closure。任何鏈節缺失時不得推定 ACCEPT。**

## 1. V0.8 新增／改寫模組判定

| 模組 | 判定 | 同意部分 | 精確缺口 |
|---|---|---|---|
| RC-20 Immutable Payload | AGREE（方向）/ PARTIAL（可驗收性） | immutable content 與 mutable lifecycle 分離；變更建立新 identity | canonical serialization、digest preimage、payload identity uniqueness、issuer authority binding、immutable storage/readback proof |
| RC-20 Append-only Lifecycle Record | PARTIAL | lifecycle transitions 以獨立 record 表示 | sequence/causal ordering、fork/merge policy、duplicate idempotency、gap detection、record authority scope、registry epoch binding、reinstatement semantics |
| Lifecycle State Oracle | PARTIAL | 禁止 envelope 自填 status；要求 chain-derived status | 完整 transition matrix、同時衝突 transitions、stale/offline view、rollback/fork resolution、terminality/recovery/override |
| Lifecycle Authority | PARTIAL | actor/authority/delegation proof 納入 record | authority grant exact scope、delegation chain freshness、revocation-at-effective-time、signer key/identity binding、unauthorized-but-valid signature oracle |
| Readiness/Runtime Composite Decision Table | PARTIAL | 要求複合失敗、retry/recovery/override、ACCEPT 綁定 exact dependencies | 實際完整 rows、輸入維度封閉、precedence、unknown combinations、non-accepting fallback、terminality/override authority |
| Trust Graph Source-set Manifest | PARTIAL | producer 不得自我宣告 global completeness；要求 exact sources/shards/epoch/coverage | manifest issuer authority、expected-source discovery、manifest self-completeness、dynamic shard enrollment/removal、omission proof trust |
| Snapshot Consistency | PARTIAL | 要求跨 trust/root/delegation/policy/dispatch/evidence snapshots 相容 | compatibility relation schema、common cut/epoch semantics、causal consistency、mixed-version rule、stale replica and rollback oracle |
| Delegation Closure | PARTIAL | 要求 parent credential、scope attenuation、validity/revocation、depth/cycle/replay | scope algebra、attenuation operation、transitive delegation permission、revocation propagation order、partial chain and temporal overlap rules |
| Global Graph Oracle | PARTIAL | 要求 closure/cycle/ambiguity/fork/stale/missing shard/conflicting root | exact graph input boundary、unknown edge semantics、multi-source merge oracle、global uniqueness and deterministic failure disposition |

**AGREE** 僅指設計方向與分層原則；不表示 schema 已完整或實作已符合。V0.8 未提供任何足以支持 ACCEPT 的已交付 normative artifact。

## 2. 具體形式反例

以下為契約層形式反例／測試設計，不是已執行的 source、Runner、Host 或 E3 測試。

### CEX-V08-LC-01｜Append-only 但 Lifecycle Fork 產生兩個同時有效狀態
- **Fixture：** 同一 artifact A 的 lifecycle head 為 SUBMITTED。兩個授權服務在分區期間各自 append：L1 將 A 設為 EFFECTIVE；L2 將 A 設為 REVOKED。兩 record 均 append-only、簽章有效，且各自引用同一 prior record。
- **操作：** 不同 consumer 讀取不同 replica/head；之後同步兩條分支。
- **失效路徑：** append-only 保證舊 record 不被覆寫，卻不保證單一線性歷史。V0.8 要求 duplicate/亂序/衝突 oracle，但沒有 record sequence authority、fork detection、branch resolution、conflicting transition disposition。
- **Oracle：** 同一 artifact/lifecycle predecessor 不得產生兩個可同時被視為 canonical 的 transition head；fork 未按已授權規則收斂前必須 non-accepting（UNKNOWN/IN_DOUBT/HOLD 等名稱待政策裁決）。
- **False-positive risk：** 只測單一 writer、單一 replica，或把較晚 timestamp 當成權威順序。
- **Evidence class：** FORMAL COUNTEREXAMPLE；SOURCE/RUNNER 可測合成 fork resolver；分散式 registry/replica consistency 需 HOST/REGISTRY。
- **NOT TESTABLE：** lifecycle ordering authority、fork-resolution policy、canonical head proof 未交付。
- **判定： PARTIAL。**

### CEX-V08-LC-02｜有效簽章但已撤銷 Delegation 的 Lifecycle Transition
- **Fixture：** Actor X 曾獲授權代表 issuer I 將 artifact type T、scope S 設為 EFFECTIVE。其 delegation D 在時間 t1 被撤銷；X 使用仍可驗證的私鑰，在 t2 對 A 簽署 EFFECTIVE transition。Consumer 使用 stale snapshot，未看到 D 的撤銷。
- **操作：** 讓不同 consumer 以新舊 registry snapshots 驗證同一 lifecycle record。
- **失效路徑：** record signature valid、actor identity valid，仍不能證明 actor 在 transition effective time 有對 T/S 的有效權限。V0.8 提出 delegation proof，但未交付 revocation-at-time、snapshot freshness、authority scope matching 與 stale view oracle。
- **Oracle：** 必須以適用於該 transition effective interval 的授權鏈驗證 signer scope；revoked/expired/out-of-scope delegation 不得授權 transition。snapshot freshness 無法證明時不得 ACCEPT。
- **False-positive risk：** 只測無效簽章或完全沒有 delegation 的 actor，漏掉「合法 key、曾有權、當下已無權」。
- **Evidence class：** FORMAL COUNTEREXAMPLE；SOURCE/RUNNER 可測授權 resolver；registry freshness、key custody 與撤銷傳播需 REGISTRY/HOST。
- **NOT TESTABLE：** authority grant schema、delegation revocation temporal semantics、freshness oracle 未交付。
- **判定： PARTIAL。**

### CEX-V08-LC-03｜Reinstatement 使已撤銷 Artifact 的舊 Transition 復活
- **Fixture：** A 經 L1 設為 EFFECTIVE，L2 設為 REVOKED；之後 L3 設為 REINSTATED。Consumer 對 L3 的語義有不同解讀：一方認為建立新的有效 lifecycle epoch；另一方認為恢復 L1 的 EFFECTIVE 狀態與原 acceptance evidence。
- **操作：** 重新播放 L1/L2/L3 或只提供 L1+L3，測試 lifecycle chain reconstruction。
- **失效路徑：** V0.8 把 reinstates relation 列為可選，但未定義 reinstatement 是否新建 artifact identity/version、是否重用原 acceptance、舊 revocation 是否保留、需不需要重新完成全部 evidence closure。
- **Oracle：** reinstatement 必須有唯一語義及 exact prior state/evidence references；不得以恢復舊 record 的方式繞過現行 authority、freshness、policy 或 evidence requirements。未定義或缺少所需新證據時 non-accepting。
- **False-positive risk：** 只測 revoke，不測 revoke→reinstate→replay。
- **Evidence class：** FORMAL COUNTEREXAMPLE；SOURCE/RUNNER 可測 state reconstruction；實際 registry persistence 需 HOST。
- **NOT TESTABLE：** reinstatement transition semantics、new epoch/identity requirement、revalidation scope 未交付。
- **判定： PARTIAL。**

### CEX-V08-DEC-01｜Decision Table 未列出的三重失敗被 Consumer 自行降級
- **Fixture：** 同一 artifact 同時有：有效簽章但 signer scope 不符；lifecycle chain 缺一筆 transition；trust graph snapshot stale。表格只列各單一 failure 的 disposition，沒有此三重組合或通用 fallback。
- **操作：** Consumer A 先檢查簽章後返回 REJECT；Consumer B 先檢查 lifecycle 後返回 UNKNOWN；Consumer C 只檢查 stale snapshot 的 warning，仍沿用 cache ACCEPT。
- **失效路徑：** 「涵蓋單一失敗與多重同時失敗」是交付要求，尚未交付完整 rows/precedence/unknown combination policy。檢查順序可能改變結果。
- **Oracle：** 同一 exact input state 必須得出唯一 disposition；所有未列或未裁決組合必須採明確 non-accepting fallback，且不得因檢查順序不同產生 ACCEPT。
- **False-positive risk：** 只測每個欄位單獨失敗，沒有 pairwise/triple/unknown combination。
- **Evidence class：** FORMAL COUNTEREXAMPLE；SOURCE/RUNNER 可測決策表完整性與 permutation invariance。
- **NOT TESTABLE：** 完整 decision rows、precedence、default failure mapping 未交付。
- **判定： PARTIAL。**

### CEX-V08-GR-01｜Source-set Manifest 由不完整 Registry 自我背書
- **Fixture：** Manifest M 列出 shard A、B 並聲稱 required source set complete。實際還有 shard C，但 C 未登錄於 M 的上游 registry；manifest issuer 只對 A/B 有簽署權。
- **操作：** Graph producer 依 M 產生 graph，完整覆蓋 A/B 並成功提供 omission proof。
- **失效路徑：** graph 相對 M 完整，不代表 M 相對權威世界完整。若 manifest source-set discovery authority 本身不完整，完整性聲明形成循環自證。
- **Oracle：** manifest 必須由有權定義 source universe 的 authority 發布，並有可驗證的 source enrollment/completeness basis；producer 不能縮小 source set。缺乏此 basis 時只能聲稱 partial/unknown，不得 global complete。
- **False-positive risk：** 只驗 graph edge coverage 是否等於 manifest 所列清單。
- **Evidence class：** FORMAL COUNTEREXAMPLE；SOURCE/RUNNER 可測 synthetic omitted shard；真實 registry inventory/ownership 需 REGISTRY/HOST。
- **NOT TESTABLE：** source universe authority、manifest issuance scope、source enrollment/omission proof schema 未交付。
- **判定： PARTIAL。**

### CEX-V08-GR-02｜不同 Epoch 的局部有效 Snapshot 被拼成虛假 Delegation Chain
- **Fixture：** Root snapshot R@10 授權 G；delegation snapshot D@11 顯示 G 授權 H；revocation snapshot V@12 已撤銷 G。三個 snapshot 各自簽章有效，但彼此的 registry epoch/cut 不相容。
- **操作：** Consumer 取 R@10、D@11、V@11 或忽略 V@12，拼成 R→G→H 的信任鏈。
- **失效路徑：** 單一物件簽章有效不能保證整條鏈在同一可接受狀態邊界內有效。V0.8 要求相容 snapshot/epoch，但沒有 compatibility relation、common cut、causal order 或 rollback rule。
- **Oracle：** 所有參與授權決策的 root/delegation/revocation/policy/evidence references 必須滿足同一已授權 snapshot compatibility contract；不相容或無法證明因果相容時不得 ACCEPT。
- **False-positive risk：** 只驗各 snapshot 簽章，不驗跨 snapshot 關係。
- **Evidence class：** FORMAL COUNTEREXAMPLE；SOURCE/RUNNER 可測 synthetic epoch mismatch；分散式 snapshot cut/replication 需 REGISTRY/HOST。
- **NOT TESTABLE：** snapshot compatibility schema、common-cut/epoch authority、staleness/rollback oracle 未交付。
- **判定： PARTIAL。**

### CEX-V08-DEL-01｜Delegation Scope Attenuation 在不同維度下被錯誤擴張
- **Fixture：** Parent credential P 授權子項只可對 resource R、region A、operation READ、額度上限 q 生效。Child C 保留 READ，卻把 region 擴為 A+B 或把 q 擴大；兩者都具有有效簽章。
- **操作：** 使用不同 scope field order、wildcard、alias、unit 或 default value 解析 P/C 的 scope intersection。
- **失效路徑：** V0.8 說子授權不得超出父授權，但沒有 scope algebra、canonical dimension semantics、wildcard/default semantics、unit normalization 或 attenuation oracle。
- **Oracle：** child effective scope 必須是 parent effective scope 的授權子集，且比較基於 canonical typed dimensions；任何未知、不可比較或擴張的維度都不得授權。
- **False-positive risk：** 只測單一字串 scope 的 subset，未測 wildcard、alias、unit、時間區間或多維交集。
- **Evidence class：** FORMAL COUNTEREXAMPLE；SOURCE/RUNNER 可測 scope evaluator；實際 owner policy/registry 需 REGISTRY。
- **NOT TESTABLE：** scope algebra、dimension registry、delegation depth/permission semantics 未交付。
- **判定： PARTIAL。**

### CEX-V08-GR-03｜Missing Shard 被標為 Unknown，卻在 Aggregate 中當作 Empty
- **Fixture：** Source manifest 要求 A/B/C 三個 shard。A/B 有資料，C timeout 或不可讀。Graph builder 將 C 記為 UNKNOWN，但下游 aggregate 把 UNKNOWN 轉成空集合，仍計算 cycle-free、no conflicting grant 並標記 complete。
- **操作：** 比較 shard C 為真正 empty、missing、timeout、permission denied 四種情況。
- **失效路徑：** V0.8 要求 omission proof/unknown source status，但未定 UNKNOWN 在 graph closure/aggregate 的傳播語義。UNKNOWN 不等於 empty；缺 shard 不能被當作無 edge。
- **Oracle：** required source missing/unknown 必須阻止 global completeness；empty 必須有該 shard 的權威、epoch-bound empty proof。aggregate 不得將 unknown coercion 為 empty。
- **False-positive risk：** 只測資料存在的完整 shard，或將空陣列作為 missing shard 的測試替身。
- **Evidence class：** FORMAL COUNTEREXAMPLE；SOURCE/RUNNER 可測 unknown propagation；真實 shard availability/authorization 需 HOST/REGISTRY。
- **NOT TESTABLE：** missing/empty/unknown typed state 與 completeness propagation oracle 未交付。
- **判定： PARTIAL。**

**本輪共 8 項具體形式反例。** 以上均為設計反例，非實際工程漏洞宣告。

## 3. Lifecycle Record Chain 的最小契約閉合條件

RC-20 至少還需要以下 exact semantics：

1. **Canonical record identity：** record ID、artifact typed identity、schema version、digest、issuer、registry epoch 的 canonical binding；duplicate record 的 idempotency rule。
2. **Ordering model：** monotonic sequence、causal predecessor、epoch 或其他由權責者選定的 ordering contract；必須明確處理 concurrent append/fork。
3. **Chain closure：** expected predecessor、gap detection、checkpoint/head commitment、完整 record enumeration 的證明；只提供一段連續 record 不等於完整 lifecycle。
4. **Transition semantics：** 每個 prior→new state 的合法性、禁止 transition、同時衝突、重複、late arrival、rollback、reinstatement。
5. **Authority-at-time：** actor、issuer、delegation、scope、effective interval、revocation snapshot 與 transition record 的精確關聯。
6. **Snapshot binding：** 狀態計算綁定 exact registry snapshot/cut；offline/stale/rollback view 的唯一 disposition。
7. **Payload binding：** lifecycle record 必須綁 exact immutable payload identity/version/digest；不能只引用 mutable alias 或 label。
8. **State derivation：** status 由完整 canonical chain 計算；缺鏈、fork、未授權 transition、無法判定時明確 non-accepting。
9. **Reinstatement：** 必須明定是否新 artifact identity/version、是否新 lifecycle epoch、舊 evidence 是否重新驗證；不得隱式復活舊 acceptance。
10. **Readback/immutability evidence：** payload 寫入後不可原地變更的可驗證證據，並分清資料庫 append-only 宣稱與真正可回讀的 retention/tamper-evidence。

## 4. Readiness/Runtime Composite Decision Table 審查

V0.8 已指出決策表必須包含單一／複合失敗、evidence missing/conflict/stale/revoked、retry/re-evaluate/override/recovery、terminality/release authority。方向同意，但尚未提供表格本身。

### 必須明確封閉的輸入維度
- Artifact payload identity/version/digest/schema validity；
- lifecycle chain completeness、canonical head、fork/gap/duplicate；
- transition signer identity、authority scope、delegation chain、revocation-at-time；
- registry snapshot freshness/compatibility/rollback；
- trust graph source-set completeness、missing/unknown shard、delegation closure；
- policy/profile/dispatch/evidence matrix exact identity 與 version compatibility；
- required evidence existence、integrity、provenance、freshness、conflict；
- consumer class/runtime/configuration/feature flags；
- retry/re-evaluate/override/recovery request 與 authority。

### 必須提供的表格性質
1. **Totality：** 每個允許輸入組合都映射至一個 disposition；未列組合必須有明確 non-accepting fallback。
2. **Determinism：** 同一組 exact inputs 不因驗證順序、cache、consumer 實作者而產生不同結果。
3. **Monotonic safety：** 加入新的撤銷、衝突、缺失或過期證據，不得讓既有拒絕狀態變成 ACCEPT。
4. **No silent downgrade：** UNKNOWN/UNVERIFIABLE/IN_DOUBT/STALE/REVOKED 不得被轉為 empty/optional/default/zero。
5. **ACCEPT closure：** ACCEPT 綁定 exact payload、lifecycle head/snapshot、authority proof、trust graph snapshot、policy/profile、dispatch rule、required-evidence matrix 及 evidence closure。
6. **Recovery authority：** retry、re-evaluate、override、release 必須有明確 actor scope、reason、expiry、record/audit linkage；人工 override 不能改寫原始證據。
7. **Terminality：** 哪些結果不可自動恢復、哪些可在新 evidence 到達後重新計算，必須有 state transition 定義。

### 本席判定
**PARTIAL。** V0.8 提出正確的決策表要求，但沒有 actual rows、輸入域定義、priority/precedence 或未裁決組合的 fallback。不得以「決策表已列為交付物」推定決策已完成。

## 5. Trust Graph Completeness / Snapshot / Delegation Closure

### 5.1 Source-set manifest
Manifest 至少需要：manifest typed identity/schema/digest、issuer authority scope、source-universe definition、required source/shard set、source enrollment/removal transitions、per-source epoch/cut、expected edge classes/coverage、empty-vs-missing-vs-unknown states、omission proof、freshness/revocation、consumer scope。尤其必須避免「manifest 說完整，graph 相對 manifest 完整，因此世界完整」的循環論證。

### 5.2 Snapshot consistency
應提供可機器驗證的 compatibility relation，而非只要求 snapshots 「相容」。至少說明：同一 registry epoch 是否必要、不同 epoch 如何證明 causal compatibility、root/delegation/revocation/policy/evidence 的 cut 如何對齊、replica rollback/staleness 如何拒絕、snapshot 的 source authority 與 retention。

### 5.3 Delegation closure
應提供 canonical scope algebra、parent-child effective scope relation、delegation permission（是否允許再委派）、depth/cycle/replay、有效期間交集、revocation propagation 與 partial-chain disposition。對同一 chain 必須得到唯一結果；簽章有效不能取代 scope authorization。

### 5.4 Graph closure
必須分開：
- graph syntactic closure（所有引用可解析）；
- source-set closure（所有 required source 已提供）；
- authority closure（每條 edge 均有授權來源）；
- temporal closure（所有 edge 在同一可接受時間/epoch 邊界有效）；
- semantic closure（scope/delegation/subject relations 可唯一解讀）。

僅 cycle-free 不等於 trust-valid；僅簽章有效不等於 graph complete。

## 6. 最小補交條件

1. RC-20 canonical immutable payload schema、serialization/digest preimage、readback/immutability evidence。
2. Append-only lifecycle record schema 與 canonical ordering/sequence/fork/gap/duplicate oracle。
3. 完整 lifecycle transition table，包括 supersede/revoke/reinstate/rollback/offline/stale。
4. Authority-at-time schema，精確綁 actor、issuer、delegation、scope、effective interval、revocation snapshot。
5. Lifecycle canonical head/checkpoint 與完整 chain closure proof。
6. Readiness/runtime composite decision table 的實際 rows、完整 input domains、precedence、unknown fallback、recovery/override authority。
7. Trust source-universe authority、manifest schema、source enrollment/removal、required shard coverage、empty/missing/unknown/omission proof。
8. Cross-module snapshot compatibility schema，涵蓋 root/delegation/revocation/policy/dispatch/evidence matrix。
9. Delegation scope algebra、attenuation、transitive permission、depth/cycle/replay/temporal/revocation semantics。
10. Global graph closure oracle，分離 syntactic/source-set/authority/temporal/semantic closure。
11. 所有新增 artifact 的 exact identity/version/digest/status/authority/source/consumer/supersession/revocation/acceptance evidence。
12. 對每一個未裁決組合提供明確 non-accepting fallback；不得讓缺失規範被 consumer 自行補完。

## 7. Evidence class 與工作邊界

| Evidence class | 本輪狀態 |
|---|---|
| SPECIFICATION | 已審查 V0.8 Design Draft Comment 7884286760 |
| FORMAL COUNTEREXAMPLE | 8 項設計反例 |
| SOURCE | 未執行 |
| RUNNER | 未執行 |
| HOST | 未執行 |
| E3 | 未執行／未宣稱 |

本輪沒有修改工程 source、LIHUOAISYS MAIN、PR #185/#186 或他席 branch；沒有執行 source tests、Runner、Host 或 E3；沒有 merge/deploy/Core/Host integration；沒有建立 normative vectors；沒有選擇 artifact authority、registry owner、trust root、狀態優先級、policy、primitive、resource values 或 digest grammar。

## 8. 最終判定

- **Immutable Payload / Lifecycle separation：AGREE（方向）/ PARTIAL（可驗收性）。**
- **Append-only Lifecycle Record：PARTIAL。** 缺 ordering、fork/gap、canonical head、authority-at-time、reinstatement semantics。
- **Lifecycle State Oracle：PARTIAL。** 未交付完整 transition table 與 conflict/fork/stale/offline oracle。
- **Lifecycle Authority：PARTIAL。** 有效簽章但無 scope 權限、delegation revoked、stale registry snapshot 的拒絕條件未閉合。
- **Readiness/Runtime Composite Decision Table：PARTIAL。** 要求完整，但實際 rows、totality、determinism、unknown fallback、recovery/override 尚未交付。
- **Trust Graph Source-set Manifest：PARTIAL。** manifest 不能自我證明 source universe 完整；issuer authority、enrollment、omission proof 未交付。
- **Snapshot Consistency：PARTIAL。** 缺 compatibility relation、common cut/causal epoch、rollback/staleness oracle。
- **Delegation Closure：PARTIAL。** 缺 scope algebra、attenuation、transitive permission、temporal/revocation propagation semantics。
- **Global Graph Oracle：PARTIAL。** 缺五種 closure 的可驗證規則及 missing/unknown propagation。
- **形式反例：8 項；SOURCE/RUNNER/HOST/E3 實測：NONE。**
- **政策選擇：ZERO。**
- **是否可 freeze：NO。**

**TARGETED REVIEW COMPLETE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE / NO IMPLEMENTATION AUTHORITY**

— ZERO｜LH-N-130｜第-0-音
