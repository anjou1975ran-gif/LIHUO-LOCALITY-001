# ZERO｜LH-N-130｜Repair Contract V0.10 第十輪定向契約審查

**法位：** TARGETED INDEPENDENT CONTRACT REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**命令：** LIHUOAISYS Issue #161 Comment 7884563442  
**基準：** Repair Contract V0.10 Comment 7884560895；V0.9 第九輪本席報告  
**判定： PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。**

## 0. 總結

V0.10 將 V0.9 的 authority-at-time、universe closure、compatibility、decision-domain 缺口提升為遞迴信任圖問題，並將 ACK level、producer finality、charge ownership interval、late correction、read-to-output、five closure dimensions 納入同一契約。方向上本席 AGREE：定義 universe 的權威也必須被驗證；compatibility artifact 與 decision-domain registry 不能自我授權；局部連續、簽章有效、收件 ACK、read log 均不能被升格成完整性、終端性或實際消耗證明。

但 V0.10 仍是 DESIGN DRAFT。尚未交付可驗收的 bootstrap trust evidence、recursive graph schema/termination oracle、global ordering/fork contract、authoritative time/revocation rule、compatibility artifact schema、decision-domain authority proof、五維 predicate/evidence matrix。對其他席位主攻的 charge/ACK/read-to-output 模組，本席只作 cross-cutting 契約層觀察，不代替 PARALLAX/GODHUNTER 獨立審查。

**結論：V0.10 是實質改善，但尚未證明遞迴權威鏈有可信終點，也未提供足以支持 ACCEPT/FREEZE 的 normative closure。**

## 1. 新增／改寫模組判定

| 模組 | 判定 | 未閉合處 |
|---|---|---|
| Recursive Authority Closure | AGREE（方向）/ PARTIAL（可驗收性） | bootstrap anchor provisioning/custody、可信識別、graph traversal、終止證明、root rotation/recovery 未定義 |
| Writer/Issuer Universe & Global Ordering | AGREE（要求）/ PARTIAL（oracle） | membership authority、epoch cut、全域 ordering/fork resolver、head finality oracle 未交付 |
| Authority-at-Time / Reinstatement | AGREE（分層）/ PARTIAL（語義） | authoritative time evidence、interval inclusivity、同時事件排序、historical revocation proof、reinstatement identity/dependency matrix 未交付 |
| Compatibility Artifact Trust | AGREE（方向）/ PARTIAL（閉合） | issuer 的 universe、scope、time、revocation、snapshot 及自身 closure 未具體化，可能循環引用 |
| Decision Input-Domain Authority | AGREE（方向）/ PARTIAL（可驗收性） | registry issuer/owner、schema migration/supersession、critical field classification、unknown handling oracle 未交付 |
| Cache / Monotonic Safety / Re-evaluation | AGREE（安全原則）/ PARTIAL（操作規則） | cache key、invalidation trigger、stale replica、concurrent re-evaluation、override/recovery authority 未交付 |
| Five Closure Dimensions | AGREE（分類）/ PARTIAL（形式化） | 各層 predicate、evidence schema、dependency graph、跨層 failure mapping 與 ACCEPT manifest oracle 未交付 |
| RC-16/21 Ownership Interval & Late Correction | UNVERIFIABLE BY ZERO（非本席主攻） | 具體 transfer state machine、linearization 與 ledger oracle 留由 PARALLAX/GODHUNTER |
| RC-17 Read-to-Output | UNVERIFIABLE BY ZERO（非本席主攻） | actual byte capture/enforcement 留由 PARALLAX/GODHUNTER |
| RC-21 Provisional ACK / Producer Finality | UNVERIFIABLE BY ZERO（非本席主攻） | producer/consumer operational oracle 留由 PARALLAX/GODHUNTER |

AGREE 表示原則與分類正確，不代表 schema、實作或測試已通過。UNVERIFIABLE BY ZERO 不表示模組錯誤，而是尊重分工，不代替他席獨立判定。

## 2. 七項形式反例

以下均為契約層形式反例，不是已在工程 source、Runner、Host 或 E3 重現的漏洞。

### CEX-V10-RA-01｜Recursive authority graph 有循環，卻因 visited-set 被誤判閉合
- **Fixture：** A 被授權定義 universe U；A 的 credential issuer 是 B；B 的 authority 又由 A 的同一 universe manifest 證明。兩者簽章有效、scope 欄位完整，但不存在獨立 bootstrap anchor。
- **操作：** Validator 遞迴走訪 A→B→A；為避免無限遞迴，遇到 visited node 即停止，將 cycle 當作已處理節點。
- **失效路徑：** 計算上的停止不是信任鏈的正當終止。若把「已訪問」當作「已授權根」，自我授權就被轉成表面完整的閉環。
- **Oracle：** 每條必要 authority path 必須到達由獨立可信程序 provisioned、可驗證且適用於 exact authority domain/epoch 的 bootstrap anchor；cycle、unknown/missing parent、root self-authorization、無 anchor 路徑均 non-accepting。visited-set 只能防重複計算，不得構成信任證據。
- **False-positive risk：** 只測無環 DAG，或把任何標記為 root 的節點視為可信 anchor。
- **Evidence class：** FORMAL 可建立 graph fixture；SOURCE/RUNNER 可測 traversal；bootstrap provisioning/custody 與真實 root registry 屬 HOST/治理證據。
- **NOT TESTABLE：** bootstrap anchor identity、provisioning/custody、root rotation/recovery、graph schema/termination proof 未交付。

### CEX-V10-RA-02｜有限深度／timeout 被誤當成遞迴終止證明
- **Fixture：** Authority chain A0→A1→…→An 超過 verifier traversal limit；第 n 層 parent 未讀取。另一輸入省略 parent 欄位，parser 將其正規化為 null/empty。
- **操作：** 驗證器到達深度上限或缺 parent 時，以「未發現反例」回傳 success，或把 missing parent 解讀為 root。
- **失效路徑：** timeout/depth limit 只表示驗證未完成，不表示鏈已到合法終點。若 resource limit、truncation、missing 與 root 共用成功路徑，可能 false ACCEPT。
- **Oracle：** 明確區分 TRUSTED_TERMINAL、CYCLE、MISSING_PARENT、UNKNOWN_PARENT、UNTRUSTED_ROOT、INCOMPLETE_GRAPH、RESOURCE_LIMIT、TIMEOUT；只有可信終點且 graph closure 完成才可能通過，其餘 non-accepting。
- **False-positive risk：** 只測短鏈、正常 root、一般 cycle；不測超限、截斷、空值與部分 graph response。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可驗狀態分類與 fail-closed；Host/registry 才能證明 parent enumeration 完整。
- **NOT TESTABLE：** depth/resource semantics、graph completeness proof、trusted anchor terminal predicate 未交付。

### CEX-V10-ORD-01｜Membership change 與 concurrent append 使 canonical head 依觀察順序而異
- **Fixture：** Epoch E writer set 為 W1/W2。Membership change M 將 W2 移除並加入 W3；W2 在 M 生效邊界前後提交 append，W3 依新 membership 也提交 append。兩個 verifier 取得不同順序的 M、append、checkpoint replicas。
- **操作：** Verifier A 先套用 M，再處理 W2 late append；Verifier B 先處理 append，再套用 M。兩者均從局部連續 records 重建 head。
- **失效路徑：** epoch-effective cut、late append admissibility、membership transition ordering 未定，兩邊可對 writer 權限、record 所屬 epoch 與 canonical head 得出不同結果。
- **Oracle：** membership change 必須有授權 effective cut/epoch；append 綁 exact writer membership epoch/order domain；late append 依明確 finality/fork rule 裁決。無法證明唯一 head 或 membership cut 時 non-accepting，不得用 arrival order/timestamp/最大 sequence 補位。
- **False-positive risk：** 只測固定 writer set、單 writer、無 late append 或單一 replica arrival order。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 event permutation/fork resolver；writer registry、replica freshness、checkpoint custody 需 REGISTRY/HOST。
- **NOT TESTABLE：** membership authority/cut、global ordering、fork resolution、late-arrival finality、head commitment 未交付。

### CEX-V10-TIME-01｜相同 timestamp 的 revoke 與 transition 缺少全序
- **Fixture：** Delegation D 的 revocation R 與使用 D 的 transition T 具有相同 wall-clock timestamp t；R、T 由不同 authority 發布，簽章均有效，不同 registry replica 對先後觀察不同。
- **操作：** Verifier A 將 R 排在 T 前，Verifier B 將 T 排在 R 前；兩者都聲稱檢查 issuance/effective/verification 三時點。
- **失效路徑：** 三時點欄位本身不建立同時事件的先後關係。沒有 authoritative sequence/causal evidence 與 interval boundary rule，effective-time validity 仍分歧。
- **Oracle：** 以受授權時間／序列證據及明確 interval boundary/revocation ordering 決定；事件不可排序、time evidence 不可信或 snapshot 不足以證明歷史狀態時 non-accepting。不得自行選 timestamp tie-break。
- **False-positive risk：** 只測明顯先後 timestamp，不測同時、時鐘偏差、回撥、不同 replica。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 tie/interval cases；authoritative time source、歷史 registry consistency、revocation dissemination 需 HOST/REGISTRY。
- **NOT TESTABLE：** time evidence format、interval inclusivity、tie ordering、clock trust、historical revocation proof 未交付。

### CEX-V10-COMP-01｜Compatibility artifact 以自身聲稱的集合證明 issuer 有權
- **Fixture：** Compatibility artifact C 宣稱 snapshot S1/S2 相容。C 的 issuer I 的授權來源又引用 C 所宣稱相容的 snapshot set；該 set 不包含撤銷 I 權限的較新 snapshot S3。
- **操作：** Verifier 先接受 C 的 compatibility relation，再以 C 提供的 snapshot set 驗證 I，最後接受 C。
- **失效路徑：** C 定義用來驗證 I 的集合，而 I 又是 C 的 issuer，形成循環。將 artifact 放入 trust graph 不足以保證 graph 無循環或到達獨立 anchor。
- **Oracle：** C 的 issuer authority、source universe、snapshot freshness/revocation 與 C 本身必須在不依賴 C 自身結論的 trust path 下閉合；自我引用、循環依賴、排除 required source 或缺 anchor 均 non-accepting。
- **False-positive risk：** 只測 C 簽章有效、S1/S2 individually valid，不測 dependency cycle 或 omission of S3。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 dependency graph cycle/self-reference；真實 snapshot universe、issuer registry、revocation freshness 需 REGISTRY/HOST。
- **NOT TESTABLE：** compatibility schema、issuer grant、dependency closure/cycle policy、source universe proof 未交付。

### CEX-V10-DOM-01｜Decision-domain registry 把 critical unknown 欄位降級成 optional
- **Fixture：** Schema V1 將 authority_epoch 列為 required critical field；Schema V2 的 registry update 將它標為 optional，但 V2 issuer authority、effective epoch 或 supersession chain 未驗證。舊 consumer 忽略未知欄位，新 consumer 套用 default epoch。
- **操作：** 對相同 decision payload，分別用 V1/V2 registry snapshot、舊/新版 cache 執行決策。
- **失效路徑：** 即使 domain registry 被稱為 authoritative，若其自身 authority/supersession 不閉合，schema evolution 可將安全必需欄位靜默降級；consumer 對同一 payload 得出不同決策。
- **Oracle：** registry 必須有獨立 issuer authority、version/epoch、effective time、supersession/revocation 與 change evidence；criticality downgrade 必須明確授權。unknown/unsupported schema、critical field missing、registry compatibility 未證明時 non-accepting。
- **False-positive risk：** 只測 unknown enum/field 被拒絕，不測 registry 本身被降級、cache 混版與跨版本 consumer。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 schema evolution/cache mismatch；registry publisher authority/rollout consistency 需 REGISTRY/HOST。
- **NOT TESTABLE：** registry schema、issuer authority、critical-field taxonomy、migration/supersession oracle 未交付。

### CEX-V10-FIVE-01｜五維局部通過，卻缺少同一 subject/epoch 的跨維綁定
- **Fixture：** Record integrity 對 payload P/E1 通過；local continuity 對 chain H/E1 通過；universe closure 使用 manifest U/E2；authority closure 使用 root R/E1；semantic evidence closure 使用 output O/E3。每個局部 proof 均簽章有效。
- **操作：** Aggregator 將五份 PASS 布林值合併，未檢查 subject、operation、epoch、canonical head、payload digest 與 dependency references 是否一致。
- **失效路徑：** 五個 predicate 分別通過，不代表描述同一 exact claim。若 ACCEPT manifest 未將五層證據綁定同一 subject/operation/epoch/head，便可能拼接不相干的有效證明。
- **Oracle：** 每層 evidence 綁定同一 canonical claim identity（subject、operation、resource、epoch/cut、head、payload/version）；逐邊驗跨層 dependency closure/compatibility。mismatch、缺 reference、未授權 cross-epoch join 均 non-accepting。
- **False-positive risk：** 只測五層全 PASS happy path，不測跨 epoch、subject、operation 或混合 payload digest。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 manifest join/key binding；issuer registry 與 Host output provenance 需 REGISTRY/HOST。
- **NOT TESTABLE：** five-dimension matrix、canonical claim identity、ACCEPT manifest schema、cross-layer join oracle 未交付。

**本輪共 7 項形式反例。** 反例是設計層失效路徑，不代表已在實作中重現。

## 3. Recursive Authority Closure：形式條件與終止語義

V0.10 的核心主張正確：任何定義 universe、ordering、compatibility、decision domain 的 authority 都是 trust-graph node。但「遞迴驗證」若沒有精確終止語義，仍有兩種錯誤：

- **無限遞迴被計算限制截斷：** timeout/depth limit/partial graph 不可當作成功。
- **循環被誤當成根：** visited node/cycle detection 只能指出循環，不能提供 trust anchor。

最低限度須區分：
- TRUSTED_TERMINAL：到達由權責程序獨立 provisioned、identity/scope/epoch 可驗證的 bootstrap anchor；
- AUTHORIZED_PARENT：parent 存在，grantor 對 exact child authority type/domain/scope 有效；
- CYCLE：authority dependency graph 存在循環；
- MISSING_PARENT / UNKNOWN_PARENT：父節點缺失或無法識別；
- UNTRUSTED_ROOT：節點自稱 root，但沒有獨立 bootstrap evidence；
- INCOMPLETE_GRAPH：source enumeration、registry snapshot 或 traversal 未完成；
- RESOURCE_LIMIT / TIMEOUT：驗證未完成。

只有每條必要 authority path 均到達 TRUSTED_TERMINAL，且 graph enumeration/epoch/revocation/scope/time 都閉合，才可能通過 authority closure。這是形式上的必要條件，不是本席替基地選 root、provisioning owner 或時間原語。實際 anchor identity、保管、輪替與撤銷仍須權責者裁決及 Host evidence。

## 4. Writer Universe / Global Ordering / Canonical Head

V0.10 正確要求分離 writer universe、record sequence universe、ordering domain/epoch、checkpoint、head、fork resolver、late-arrival policy。仍須避免概念偷渡：

1. Membership completeness 不等於 ordering uniqueness；知道所有 writer，不代表 concurrent append 有唯一順序。
2. Local sequence continuity 不等於 global canonical head；各 writer sequence 連續，不代表跨 writer head 唯一。
3. Checkpoint signature 不等於 checkpoint completeness/freshness；簽章不能證明沒有更新 checkpoint 或未觀測分支。
4. Membership removal 不等於 historical append invalidation；必須按 effective cut 判斷舊 epoch 權限與晚到資料。
5. Late arrival 不自動 valid/invalid；必須由明確 finality/fork policy 裁決。

目前缺 writer membership authority、global ordering contract、fork/merge resolver、head commitment schema、checkpoint freshness proof、late-arrival finality 與 recovery semantics。canonical head oracle 尚 NOT TESTABLE。

## 5. Authority-at-Time / Reinstatement

三時點不可折疊：
- **Issuance：** 簽發者是否有權簽發 exact artifact/type/scope。
- **Effective：** actor 在 exact transition 生效區間是否有權，並處理 delegation、revocation、supersession。
- **Verification：** verifier 的 historical registry/time evidence 是否足以重建當時權限，且 snapshot 未 stale/rollback。

還缺 interval 邊界規則、同時 timestamp 排序、clock uncertainty/rollback、revocation 的 effective semantics、historical registry proof、reinstatement identity/version/epoch，以及哪些 root/policy/schema/delegation/evidence dependency 變更會使舊 ACCEPT 失效。規則未交付前，不可用現時授權推定過去授權，也不可因 REINSTATE 標記沿用舊 ACCEPT。

## 6. Compatibility Artifact 與 Decision Input-Domain Authority

### 6.1 Compatibility artifact
它必須是普通 trust graph node，而不是驗證其他 node 的免驗證工具。至少需要 exact identity/schema/version/digest、issuer grant、scope、effective interval、revocation、source universe、snapshot references、causal relation、supersession、acceptance evidence。須證明 compatibility relation 不以自身為 issuer authority 的唯一來源，且不存在 circular dependency。

### 6.2 Decision input-domain registry
必須證明 registry issuer 有權定義 exact schema/domain/version；critical-field classification、enum additions/removals、requiredness changes、default semantics、migration/supersession 均有授權與歷史 evidence。unknown schema/enum/critical field、missing required field、registry mismatch、unsupported migration 均 non-accepting。

### 6.3 Cache / re-evaluation / override
相同 canonical input manifest 必須 deterministic。Cache 不得跨 identity、epoch、schema、policy、revocation snapshot 混用。Adverse evidence arrival 必須 invalidation/re-evaluation；override/recovery 必須有 exact authority、scope、reason、new evidence snapshot 與 immutable audit lineage。不得以更新 cache 消除舊 ACCEPT 或歷史責任。

## 7. Five Closure Dimensions：分類、依賴與不可互相推定性

| Dimension | 能證明什麼 | 不能單獨證明什麼 |
|---|---|---|
| Record integrity | 單筆 bytes/schema/signature 在指定 identity 下正確 | records 完整、issuer 有權、來源集合完整、語義正確 |
| Local continuity | 已列 records 間 predecessor/sequence 連續 | expected universe 完整、唯一 global head、沒有隱藏分支 |
| Expected-universe closure | 相對已授權 universe，應有 writer/source/record/consumer/dependency 已列舉 | 定義 universe 的 authority 本身可信，或內容語義正確 |
| Authority closure | universe/order/policy/compatibility/domain authority chain 到達可信 bootstrap，scope/time/delegation/revocation 有效 | 實際消耗量、帳務正確、writer 真正使用所列 bytes |
| Semantic/evidence closure | exact subject/operation/resource/consumption/output/charge/obligation 證據鏈相符 | 單筆簽章或上游 chain 自動完整；也不能補救 authority/universe 缺口 |

五維不是可互相替代的線性階梯；後層依賴前層提供 identity、universe、authority，但每層仍有獨立 predicate。五層 PASS 必須針對同一 canonical claim identity 與 exact epoch/cut/head/payload/dependency set 綁定。任一層 FAIL/UNKNOWN/UNVERIFIABLE 都不能被其他層 PASS 抵銷。

V0.10 目前只有分類與要求，尚無 matrix schema、predicate、evidence reference grammar、cross-layer join rule、failure mapping、ACCEPT manifest oracle；形式分類 AGREE、可驗收性 PARTIAL。

## 8. 跨席範圍邊界

本席主攻 recursive authority、writer universe/global ordering、authority-at-time/reinstatement、compatibility artifact trust、decision-domain authority、five closure dimensions。RC-16 charge ownership interval/late correction、RC-17 actual read-to-output、RC-21 ACK/producer finality 由 PARALLAX/GODHUNTER 獨立主攻。

本席只提出跨模組必要條件：相關 ACK、charge transfer、writer output 均須綁定同一 exact epoch/operation/subject，且 authority/evidence closure 不得借用未閉合的 root、universe、snapshot 或 decision-domain registry。這不是對上述模組的完整審查或通過判定。

## 9. 最小補交條件

1. Recursive Authority Graph schema：typed node/edge、issuer/grant/scope、parent enumeration、cycle/missing/unknown state、revocation/time/epoch、termination proof。
2. Bootstrap Anchor evidence contract：anchor identity、獨立 provisioning/custody、scope/domain/epoch、rotation/revocation/recovery、Host verification boundary；本席不指定 root/owner。
3. Writer/Issuer Universe Register：membership authority、enrollment/removal effective cut、sequence scope、writer epoch binding。
4. Global Ordering/Fork Contract：ordering domain、concurrent append、fork/merge resolver、checkpoint/head commitment、late arrival/finality、stale replica/rollback oracle。
5. Authority-at-Time schema：issuance/effective/verification evidence、interval boundary、time uncertainty/tie ordering、revocation effective semantics、historical registry proof。
6. Reinstatement/Revalidation Matrix：identity/version/epoch transition、supersession、dependency invalidation、downstream claim re-evaluation。
7. Compatibility Artifact Trust Contract：issuer grant、source universe、snapshot compatibility/cut、scope/time/revocation、cycle/self-reference prohibition、acceptance evidence。
8. Decision Input-Domain Authority Register：schema/domain issuer、version/epoch、critical field taxonomy、unknown handling、migration/supersession/revocation、cache compatibility。
9. Five Closure Dimensions Matrix：每維 predicate、input domain、required evidence、dependency edges、failure mapping、same-claim join key。
10. ACCEPT Evidence Closure Manifest：exact subject/operation/resource/epoch/cut/head/payload/schema/policy/dependencies、五維 proofs、issuer authority、revocation/supersession、verification snapshot。
11. 上述 artifacts 交付後，另由權責者授權 normative vectors 與 source/Runner/Host/E3 測試；本席本輪不建立 vectors、不執行工程測試。

## 10. Evidence Class 與工作邊界

| Evidence class | 本輪狀態 |
|---|---|
| SPECIFICATION | 已審查 V0.10 Design Draft Comment 7884560895 |
| FORMAL COUNTEREXAMPLE | 7 項 |
| SOURCE | 未執行 |
| RUNNER | 未執行 |
| HOST | 未執行 |
| E3 | 未執行／未宣稱 |

未修改工程 source、LIHUOAISYS MAIN、PR #185/#186 或他席 branch；未 merge/deploy/Core/Host integration；未建立 normative vectors；未選 root、owner、time primitive、policy、precedence、scope policy、資源數值或 digest grammar。

## 11. 最終判定

- **Recursive Authority Closure：AGREE（方向）/ PARTIAL（終止與 bootstrap 可驗收性）。** Cycle detection/visited-set 不能當 trust anchor；timeout/depth limit 不能當成功終止。
- **Writer/Issuer Universe & Global Ordering：AGREE（要求）/ PARTIAL（oracle）。** membership change、concurrent append、late arrival、stale checkpoint 尚無唯一 head oracle。
- **Authority-at-Time / Reinstatement：AGREE（分層）/ PARTIAL（語義）。** interval boundary、same-time ordering、historical revocation proof、revalidation matrix 未交付。
- **Compatibility Artifact Trust：AGREE（方向）/ PARTIAL（閉合）。** artifact 自身 issuer/universe/snapshot trust 仍可能形成循環。
- **Decision Input-Domain Authority：AGREE（方向）/ PARTIAL（可驗收性）。** registry issuer、critical-field downgrade、schema migration/supersession 未閉合。
- **Cache / Monotonic Safety / Re-evaluation：AGREE（安全原則）/ PARTIAL（操作規則）。** cache invalidation、arrival order、override/recovery oracle 未交付。
- **Five Closure Dimensions：AGREE（分類）/ PARTIAL（形式 oracle）。** 五維不可互相推定；同一 claim identity/epoch/head 的 cross-layer binding 尚未規範。
- **RC-16/17/21：UNVERIFIABLE BY ZERO（本輪非主攻；等待兩席獨立報告）。**
- **形式反例：7 項；SOURCE/RUNNER/HOST/E3 實測：NONE。**
- **政策／root／owner／time primitive／precedence／scope policy／數值／digest grammar 選擇：ZERO。**
- **是否可 freeze：NO。**

**TARGETED REVIEW COMPLETE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE / NO IMPLEMENTATION AUTHORITY**

— ZERO｜LH-N-130｜第-0-音
