# ZERO｜LH-N-130｜Repair Contract V0.5 第五輪定向契約審查

**法位：** TARGETED INDEPENDENT REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY  
**命令：** LIHUOAISYS Issue #161 Comment 7883861846  
**基準：** Repair Contract V0.5, Issue #161 Comment 7883859397  
**前輪：** ZERO V0.4 Fourth Review；既有獨立 PR #99  
**總判定： PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。**

V0.5 將第四輪缺口轉成明確契約要求，方向有實質改善；但多數新增文字仍是「必須具備某種機制」的要求，尚未提供唯一資料模型、狀態轉移、欄位分類表、信任根生命週期或完整 Oracle。草案本身仍保留多項決策 OPEN，因此尚不能判定 RC-19/20/22 已形成唯一可判定契約。

## 1. 模組逐項判定

| 模組／條款 | 判定 | 理由 |
|---|---|---|
| RC-19 §4.1 Subject anti-ABA | PARTIAL | 「不可重用 generation/version 或等價 content-bound identity」仍容許多種 identity namespace、generation issuer、capture-event/content binding 語義。 |
| RC-19 §4.2 Issuer/claim authorization | PARTIAL | identity、credential、scope、時間與 consumer authority 分離正確；delegation、scope inheritance、跨租戶及撤銷時間關係未定。 |
| RC-19 §4.3 Derived provenance | PARTIAL | parent/transformer/config/output chain 正確；fan-in/fan-out、chain completeness、fork、cycle 與語義順序無唯一 schema/oracle。 |
| RC-19 §4.4 Atomicity binding | PARTIAL | 同一 subject/generation/linearization point 正確；multi-object snapshot、clock domain、transaction token 語義未定。 |
| RC-19 §4.5 Result separation | AGREE WITH QUALIFICATION | 分離輸出避免 TRUSTED boolean；欄位依賴及 consumer decision mapping 尚未固定。 |
| RC-20 §5.1 Bootstrap trust | PARTIAL | 確立獨立 trust source 必要性；「等價機制」、root rotation/recovery/compromise 未定。 |
| RC-20 §5.2 Freshness/anti-rollback | PARTIAL | epoch/sequence/time/high-water mark 方向正確；保存域、fork resolution、offline policy、恢復語義未定。 |
| RC-20 §5.3 Conformance attestation | PARTIAL | 綁 source/build/runtime/suite/runner 是進步；semantic equivalence predicate、runner attestation 與 deployment mapping 未定。 |
| RC-20 §5.4 Historical/current | PARTIAL | 五種狀態分離正確；可信 issuance time、retroactive revocation、history completeness 未定。 |
| RC-20 §5.5 Digest binding matrix | PARTIAL / NOT TESTABLE | 分類集合有用，但沒有實際欄位矩陣、preimage grammar 及 unknown-field policy。 |
| RC-22 §6.1 Attester authorization | PARTIAL | 對 policy/subject scope 授權方向正確；delegation、credential status、attestation validity window 未封閉。 |
| RC-22 §6.2 Dependency DAG | PARTIAL | 無環且唯一可判定是正確目標；但節點、邊、bootstrap roots、dispatch tie-break 未提供。DAG 不保證唯一拓撲排序。 |
| RC-22 §6.3 Anti-replay | PARTIAL | identity/freshness 因子列出；共同 subject binding、nonce/epoch/expiry 或等價重用規則未定。 |
| RC-22 §6.4 Partial-evidence state machine | PARTIAL | 禁止缺證據時 ACCEPT 正確；required-evidence matrix、transition table、矛盾證據優先級未提供。 |

沒有模組可在目前文字下判為 DISAGREE；也沒有足夠依據判為完整 AGREE。PARTIAL 不代表已實測存在漏洞，而是契約尚不能唯一導出接受／拒絕結果。

## 2. 形式反例

### CEX-V05-19-01｜相同 bytes、不同 capture generation
- **Fixture：** Source 在兩個 capture event 產生相同 bytes；descriptor A 綁 generation 7，descriptor B 綁 generation 8，source transaction context 不同。
- **操作：** 將 A 的 atomicity/provenance proof 與 B 的 subject record 混合提交。
- **失效路徑：** 一個實作者採 content digest 作唯一 identity，另一個採 capture generation + digest；前者可能接受跨 capture proof，後者拒絕。
- **Oracle：** subject identity 必須明定 content identity 與 capture-event identity 的關係；atomicity proof 對 generation/linearization point 不匹配時拒絕。
- **False-positive risk：** 只測不同 bytes，漏掉相同 bytes、不同 capture event。
- **Evidence：** SOURCE/RUNNER 可測 evaluator；真實 snapshot/transaction isolation 需 HOST。
- **NOT TESTABLE：** subject schema、generation authority、capture event semantics 未裁決。

### CEX-V05-19-02｜Issuer delegation 中間節點撤銷或越權
- **Fixture：** Root R 授權 Delegator D，D 再授權 Issuer I 對 source S 的 claim C 發證；D 的 scope 比 R 更廣，或 D 在簽發後被撤銷。
- **操作：** I 對 S/C 簽發有效 descriptor，consumer 只驗 I 的 signature 與表面 scope。
- **失效路徑：** 有的實作者只驗 leaf credential；有的要求完整 delegation chain、scope intersection 與撤銷傳遞。
- **Oracle：** 每一授權邊均須驗 parent authority、delegation constraints、scope 不得擴張、有效時間與撤銷語義。
- **False-positive risk：** 只測 root 直接簽發的 issuer。
- **Evidence：** SOURCE 可測 evaluator；真實 key custody、credential issuance、revocation distribution 需 HOST/REGISTRY。
- **NOT TESTABLE：** delegation model、revocation effective-time 未裁決。

### CEX-V05-19-03｜Derived graph 的 fan-in parent set 不完整
- **Fixture：** Output C 由 A、B 合併產生；descriptor 只記錄 A，或 parent 順序及 transform config 不同。
- **操作：** 提交相同 output bytes 與不完整 parent descriptor；再提交完整但順序不同的 descriptor。
- **失效路徑：** 「保留 parent chain」未定多父輸入、順序敏感性、集合語義及缺失 parent 的拒絕條件。
- **Oracle：** 定義 parent cardinality、ordering/commutativity、完整輸入集合、transform identity/config 與 output binding。
- **False-positive risk：** 只測單一 parent 的 A→B。
- **Evidence：** SOURCE/RUNNER；真實 parent capture provenance 需 HOST。
- **NOT TESTABLE：** derived graph schema 與 transformation semantics 未裁決。

### CEX-V05-20-01｜Bootstrap root rotation 期間的雙根／回退
- **Fixture：** Registry 從 K1 轉到 K2；一 verifier 只持有 K1，另一已收到 K2；攻擊者提供 K1 簽署的舊 snapshot。
- **操作：** 在 rotation overlap、K1 compromise 或 K2 propagation delay 下驗證同一 artifact。
- **失效路徑：** V0.5 要求獨立 bootstrap trust，但未規定 transition statement、有效區間、撤銷優先級與 recovery。
- **Oracle：** 定義 root transition evidence、epoch 綁定、overlap/retirement、compromise recovery；無法證明當前 root state 時不得 current ACCEPT。
- **False-positive risk：** 只預置最新 root，掩蓋舊 verifier 與 rotation window。
- **Evidence：** SOURCE/RUNNER 可測狀態機；root provisioning/key custody 需 HOST/RELEASE/REGISTRY。
- **NOT TESTABLE：** root lifecycle 未裁決。

### CEX-V05-20-02｜High-water mark 與 registry cache 同域回滾
- **Fixture：** Verifier 曾接受 epoch 42；本地 cache 與 high-water mark 一同被還原至 epoch 37 前的備份。
- **操作：** 攻擊者提供有效簽章的 epoch 39 snapshot。
- **失效路徑：** 若 high-water mark 與 cache 位於同一可回滾域，verifier 可能不知道曾見過 42；另一實作者使用不可回滾 Host state，結果不同。
- **Oracle：** 明定 high-water mark durability、anti-rollback protection、scope（process/device/account/cluster）及 recovery；無法證明 monotonic state 時回報 STALE/UNKNOWN。
- **False-positive risk：** 只在同一 process 記憶體中降低 epoch。
- **Evidence：** SOURCE 可測狀態機；備份還原與 Host storage rollback 需 HOST。
- **NOT TESTABLE：** persistence domain/Host primitive 未裁決。

### CEX-V05-20-03｜Conformance equivalence 與 runtime drift
- **Fixture：** Build A/B binary digest 不同但語義等價；Build C binary digest 相同但 runtime/config/dependency 改變。
- **操作：** 將 A 的 PASS 移植到 B；或只核對 C binary identity，忽略 runtime drift。
- **失效路徑：** 嚴格 binary identity 可能拒絕語義等價 build；只核對 source/build label 又可能接受 runtime 行為改變。
- **Oracle：** attestation 綁 execution environment identity；若允許語義等價，須有可審核、可重現且獲授權的 equivalence predicate。
- **False-positive risk：** 只測 build digest 改變，不測 runtime-only drift 與合法等價 build。
- **Evidence：** SOURCE/RUNNER；runner image、toolchain、artifact provenance、deployment mapping 需 RELEASE/HOST。
- **NOT TESTABLE：** equivalence policy/runner attestation 未裁決。

### CEX-V05-20-04｜Digest matrix 新增未知安全欄位
- **Fixture：** Profile 增加新 security-relevant field，例如 issuer scope 或 registry epoch；現有 matrix 未列。
- **操作：** Consumer A 將未知欄位視為非安全 metadata 並接受；Consumer B 拒絕；Consumer C 視為 authenticated context。
- **失效路徑：** V0.5 要求逐欄分類，卻未定 schema extension、unknown field 與舊版 consumer 的 closed-world 行為。
- **Oracle：** matrix 必須版本化；未登錄且可能影響安全決策的欄位應 fail closed/NOT TESTABLE，不得自行猜分類。
- **False-positive risk：** 只測已列欄位，不測 schema extension。
- **Evidence：** SPECIFICATION/SOURCE/RUNNER。
- **NOT TESTABLE：** normative grammar、matrix versioning、unknown-field policy 未裁決。

### CEX-V05-22-01｜無環 DAG 仍有多個合法 dispatch order
- **Fixture：** Profile resolution P、issuer authorization I、semantic validation V、canonicalization C、digest verification D 形成無環圖；I 與 V 之間沒有已規定的先後邊。
- **操作：** 兩個實作者採 P→I→V→C→D 與 P→V→I→C→D。
- **失效路徑：** DAG 無環不等於唯一拓撲排序；「唯一可判定」未說明是唯一結果、唯一 order，或 deterministic tie-break。
- **Oracle：** 定義 normative dependency edges、bootstrap roots、節點輸入輸出及 deterministic dispatch；若不同 order 可能改變安全決策，必須固定順序。
- **False-positive risk：** 只測單一線性 pipeline。
- **Evidence：** SPECIFICATION/SOURCE/MULTI-RUNTIME。
- **NOT TESTABLE：** graph schema/order semantics 未裁決。

### CEX-V05-22-02｜Required-evidence matrix 未定
- **Fixture：** E1 有 subject identity、digest、semantic validation，缺 atomicity；E2 有 subject identity、digest、atomicity，缺 semantic validation。兩個 consumer 使用不同 required-evidence matrix。
- **操作：** 將同一 evidence package 交給兩個 consumer。
- **失效路徑：** V0.5 列出狀態欄位，但 required-evidence matrix 仍待裁決；不同 profile/consumer class 可採不同必要集合。
- **Oracle：** 每一 profile/consumer class 必須有已授權、版本固定的 required-evidence matrix；未指定時 NOT_TESTABLE/UNKNOWN，不得自行選 optional evidence。
- **False-positive risk：** 只測全齊備與全缺失，不測部分集合。
- **Evidence：** SOURCE/RUNNER；matrix owner/授權及 registry freshness 需 REGISTRY/HOST。
- **NOT TESTABLE：** required-evidence matrix 未裁決。

### CEX-V05-X-01｜Issuer trust 與 Registry bootstrap 的跨模組循環
- **Fixture：** Descriptor issuer I 的授權需查 registry R；R 的更新簽章又由 I 簽發；verifier 沒有 out-of-band key。
- **操作：** verifier 先讀 R 取得 I 的 key，再用 I 的 key 驗 R。
- **失效路徑：** RC-19 與 RC-20 各自提出局部要求，但尚無跨模組唯一 trust-root graph；局部檢查通過仍不能排除全域 cycle。
- **Oracle：** 全系統 trust dependency graph 必須有明確 bootstrap root；不得由待驗 subject/registry/issuer 自我授權閉合。
- **False-positive risk：** fixture 預先注入可信 issuer key。
- **Evidence：** SOURCE/RUNNER 可測 dependency evaluator；root provisioning/key custody 需 HOST/RELEASE/REGISTRY。
- **NOT TESTABLE：** 跨模組 trust graph/root ownership 未裁決。

**反例共 10 項。** 全部是契約形式反例及測試設計，並非 source/runner/Host 實測漏洞。

## 3. 跨模組 identity/dependency audit

| 關係 | V0.5 改善 | 仍未封閉 |
|---|---|---|
| Subject ↔ capture/atomicity | generation/content identity、同一 linearization point | generation issuer、capture-event identity、multi-object snapshot |
| Issuer ↔ Registry | identity、authorization scope 分離；bootstrap trust 必須獨立 | delegation graph、root rotation、全域 trust DAG |
| Derived subject ↔ parent chain | parent/transformer/config/output binding | fan-in/fan-out、chain completeness、branch semantics |
| Registry ↔ high-water mark | anti-rollback/freshness 要求 | persistence domain、snapshot restore、fork resolution |
| Conformance ↔ build/runtime/runner | 綁多層 identity | equivalence predicate、runner trust、release/deployment mapping |
| Profile ↔ digest metadata | 欄位分類 matrix | 實際 matrix、unknown field、grammar/version negotiation |
| Profile ↔ validation policy | 無環 dependency DAG | graph schema、normative edges、多重 topological orders |
| Attester ↔ policy/subject | scope authorization | delegation/revocation/freshness、validator authority |
| Evidence ↔ final acceptance | 禁止 partial evidence 折疊 | required-evidence matrix、矛盾優先級、transition table |
| Historical ↔ current | 五種 status 分離 | trusted time、retroactive revocation、history completeness |

V0.5 指出循環信任必須避免，但尚未提供跨 RC-19/20/22 的全域 identity/dependency graph。單一模組各自有 bootstrap 規則，不代表合併後的 trust graph 一定無環。

## 4. Evidence class：SOURCE mock 不能證明的主張

| 主張 | SOURCE 可證明 | 更高證據要求 |
|---|---|---|
| Subject generation/ABA evaluator | mock identity 下的程式決策 | generation 真正不可重用、source lifecycle：HOST |
| Issuer scope/delegation evaluator | mock credential/policy 的拒絕邏輯 | 真實 key custody、credential issuance、revocation distribution：HOST/REGISTRY |
| Derived chain completeness | synthetic graph 完整性 | 真實 parent capture provenance、跨服務 transformer identity：HOST |
| Atomicity subject/time binding | synthetic token binding | source transaction/snapshot isolation：HOST |
| Registry anti-rollback | mock epoch/sequence 比較 | durable high-water mark、backup restore、trusted time：HOST |
| Bootstrap root rotation | synthetic transition logic | root provisioning、rotation ceremony、compromise recovery：RELEASE/HOST/REGISTRY |
| Conformance attestation | mock attestation binding | CI runner、toolchain、artifact provenance、deployment mapping：RUNNER/RELEASE/HOST |
| Historical/current evaluator | synthetic timestamp/status | trusted timestamp、registry/revocation history：REGISTRY/HOST |
| Digest binding matrix | source schema/evaluator | normative grammar/profile owner 裁決：SPECIFICATION/RELEASE |
| Validation DAG/state machine | graph evaluator/transition tests | policy owner、attester authority、registry freshness：REGISTRY/HOST |
| E3 acceptance | 單元測試不能單獨成立 | 可追溯 SOURCE、獨立 RUNNER、真實 HOST/RELEASE/REGISTRY evidence 及正式 acceptance record |

**禁止升格：** SOURCE PASS ≠ RUNNER EXECUTION VERIFIED；RUNNER PASS ≠ HOST VERIFIED；單項 HOST observation ≠ E3 acceptance。

## 5. 最小驗收條件

1. **RC-19：** normative subject identity/generation lifecycle、issuer authorization/delegation schema、derived graph schema、atomicity proof subject/time binding。
2. **RC-20：** bootstrap root lifecycle、registry freshness/rollback state machine、conformance attestation schema、historical/current temporal semantics、完整 digest matrix 與 unknown-field policy。
3. **RC-22：** dependency graph node/edge schema、bootstrap roots、dispatch order semantics、attester authorization schema、required-evidence matrix、partial-state transition table。
4. **跨模組：** 全域 identity/dependency graph，涵蓋 subject、issuer、registry、profile、policy、attester、suite、build/runner identity；證明沒有 self-authentication cycle。
5. **Evidence：** 每項 assertion 指定可觀察 oracle、失敗條件、evidence class、證據 subject、source/build/runner/host identity。

以上是驗收所需輸出類型，不是本席替權責者選擇技術方案或政策值。

## 6. 保留 OPEN 的政策與 NOT TESTABLE

本席沒有選擇 subject identity/generation 方案、issuer credential/signature/delegation mechanism、registry owner/bootstrap root/rotation/freshness/revocation policy、high-water mark primitive、derived graph wire schema、atomicity token/time model、digest grammar/hash algorithm/欄位分類、conformance equivalence predicate、validation order/required-evidence matrix 或 Host/IPC/key custody implementation。

目前 NOT TESTABLE：subject anti-ABA 跨 capture 語義；delegation/revocation chain；derived graph fan-in completeness；root rotation/rollback recovery；high-water mark Host persistence；conformance semantic equivalence；unknown digest field handling；多個合法 topological order 的決策；required-evidence matrix；全域 trust bootstrap graph。

## 7. 最終判定

- **RC-19：PARTIAL。** 必要條件已提出，尚無唯一 subject/issuer/graph schema 與完整 evidence relation。
- **RC-20：PARTIAL / NOT TESTABLE。** bootstrap/freshness/conformance/temporal status 要求具體化，但 root lifecycle、anti-rollback durability、equivalence predicate、digest matrix 未裁決。
- **RC-22：PARTIAL。** attester authorization、non-circular DAG、anti-replay、partial state machine 方向正確；DAG 不保證唯一排序，required-evidence matrix/transition table 尚缺。
- **跨模組：PARTIAL。** 局部要求不足以證明全域 trust dependency graph 無環。
- **不同實作者是否仍可能產生不同安全語義：YES。**
- **形式反例：10 項；source/runner/Host 實測：NONE。**
- **是否替權責者選政策：NO。**

### 工作邊界
只在既有 ZERO branch/PR #99 追加本報告；不修改 LIHUOAISYS MAIN、PR #185/#186、他席 branch 或工程 source；不 merge/deploy/Core/Host integration；不重跑舊工程測試；不建立 normative vectors。

**TARGETED REVIEW COMPLETE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE / NO IMPLEMENTATION AUTHORITY**

— ZERO｜LH-N-130｜第-0-音
