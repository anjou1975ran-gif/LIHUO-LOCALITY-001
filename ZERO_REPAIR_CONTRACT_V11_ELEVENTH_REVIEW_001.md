# ZERO｜LH-N-130｜Repair Contract V0.11 第十一輪獨立定向契約審查

**法位：** INDEPENDENT TARGETED REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**命令：** LIHUOAISYS Issue #161 Comment 7884656246  
**基準：** Repair Contract V0.11 Comment 7884653604；V0.10 本席第十輪報告  
**判定：PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。**

## 0. 總結

V0.11 相較 V0.10 有實質進步：明確區分 ROOT label、無 parent node、independently provisioned bootstrap anchor 與具 custody/provenance 的 bootstrap evidence；並將 writer membership epoch、global ordering/head finality、authority-at-time、reinstatement dependency closure、attempt-scoped read proof、failure-model-bound DURABLE ACK、五維獨立 predicate/same-claim join 寫入同一設計稿。這些方向本席 AGREE。

但 V0.11 仍為 DESIGN DRAFT。多數條款只規定「必須有某種 evidence」，尚未提供 evidence schema、authority/custody verification protocol、完整 universe enumeration oracle、epoch/fork/head finality oracle、time/causal ordering oracle、dependency invalidation matrix、claim join grammar、failure mapping 與可接受 terminal manifest。尤其「independently provisioned」仍是主張，未說明驗證者如何獨立取得並核驗 provisioning/custody evidence，避免 anchor 自我聲明或經同一不可信來源餵入。

本席主攻五個指定範圍；不代替 PARALLAX 審 charge transfer / actual consumption / durability 的完整操作語義，也不代替 GODHUNTER 執行 executable/Runner/Host 測試。

**結論：V0.11 概念邊界更清楚，但可信 bootstrap 外部證據、canonical universe/head、authority time、reinstatement invalidation 與五維 join 仍欠可獨立驗收的 normative oracle。**

## 1. 模組判定

| 模組 | 判定 | 本席判斷 |
|---|---|---|
| Independent Bootstrap Evidence | AGREE（原則）/ PARTIAL（獨立驗證） | 不接受 self-labelled root 正確；provisioning/custody 的 evidence source、independence、freshness、revocation 與 recovery oracle 未交付 |
| Recursive Termination | AGREE（狀態區分）/ PARTIAL（完備性） | cycle/missing/unknown/timeout/resource limit 不得成功正確；graph enumeration completeness 與 terminal acceptance proof 未規範 |
| Writer Membership Epoch / Global Ordering / Head Finality | AGREE（要求）/ PARTIAL（唯一 oracle） | event permutation 應同結果或 non-accepting 正確；membership cut、fork rule、late arrival、checkpoint freshness、head finality 未定 |
| Authority-at-Time / Reinstatement | AGREE（分層）/ PARTIAL（時間與依賴閉合） | 三時點與舊 ACCEPT 不可直接沿用正確；time evidence、同時事件順序、依賴閉合集合及重評完成條件未定 |
| Compatibility / Domain Registry Trust | AGREE（遞迴納入）/ PARTIAL（issuer與schema演進） | 不得自我授權正確；issuer grant、source universe、criticality migration、supersession/cache invalidation oracle 未交付 |
| Five Independent Predicates / Same-Claim Join | AGREE（獨立性）/ PARTIAL（join充分性） | 禁止把五個 PASS 布林值拼接正確；canonical claim identity 欄位、evidence provenance、跨維 dependency edge、failure mapping 未定 |
| RC-16 Charge Ownership Transfer | UNVERIFIABLE BY ZERO（非本席主攻） | transfer state/linearization/IN_DOUBT/late correction 完整審查留由 PARALLAX |
| RC-17 Attempt-scoped Read-to-Output | PARTIAL（只限 claim-binding 原則） | I1 proof 不得授權 I2 正確；實際 consumed bytes 與 causal publication 是否可觀測、等價 retry contract 是否充分，留由 PARALLAX/GODHUNTER |
| RC-21 DURABLE ACK | UNVERIFIABLE BY ZERO（非本席主攻） | failure model、durability domain、commit/recovery/read-back 操作 oracle 留由 PARALLAX/GODHUNTER |

AGREE 僅代表設計原則成立，不代表 artifact/schema/implementation/test 已通過。PARTIAL 表示方向正確但尚不足驗收。UNVERIFIABLE BY ZERO 表示尊重席位分工，不是判定錯誤。

## 2. 六項形式反例

以下均為設計層形式反例，非工程 source、Runner、Host 或 E3 已重現漏洞。

### CEX-V11-BS-01｜Bootstrap custody evidence 與 anchor identity 同源，形成假獨立
- **Fixture：** Anchor A 自稱由 Provisioner P provision；P 的身份/授權證明、A 的 custody receipt、A 的 root registry entry 全由同一來源 S 提供。S 同時控制可讀取的 registry snapshot，沒有第二條獨立可核驗的 provisioning/custody provenance。
- **操作：** Verifier 依 A 附帶的 P certificate 驗 P，再依 P certificate 驗 A，最後把 A 當獨立 bootstrap terminal。
- **失效路徑：** 文件上有「provisioner」與「anchor」兩個角色，但信任根仍是同一未驗證來源 S。角色分離/多份簽章不等於 evidence independence；bootstrap 可能只是把 self-assertion 包裝成 custody chain。
- **Oracle：** Bootstrap acceptance 必須驗 anchor identity、provisioning authority、custody lineage 與 verifier trust basis；不得只接受 anchor 自帶 root flag/certificate/receipt。獨立性需有明確 trust dependency definition；若必要證據最終回到同一未閉合 source，non-accepting。
- **False-positive risk：** 以不同文件、不同 signer name 或多重簽章當成獨立 provenance；只驗簽章有效，不驗 signer authority 的來源閉合。
- **Evidence class：** FORMAL 可建立同源依賴圖；SOURCE/RUNNER 可測 dependency closure；實際 provisioning/custody independence 必須 HOST/治理證據。
- **NOT TESTABLE：** bootstrap evidence schema、independence definition、provisioning authority registry、custody proof、verifier trust bootstrap 未交付。

### CEX-V11-BS-02｜Root rotation/revocation 發生於離線 verifier，舊 anchor snapshot 被 replay
- **Fixture：** Anchor A1 在 epoch E1 有效；權責程序已輪替至 A2/E2，並撤銷 A1。離線 verifier 只取得簽章有效但過期的 E1 bootstrap snapshot，未取得 rotation/revocation checkpoint。
- **操作：** 驗證器成功驗 A1 的歷史簽章與舊 custody receipt，未能證明 snapshot freshness，卻把舊 anchor 當現行 trust terminal。
- **失效路徑：** 歷史上曾可信，不代表目前或指定 verification epoch 仍可信。簽章正確與 custody lineage 完整不能抵銷 rotation/revocation freshness 缺口。
- **Oracle：** 每次 trust termination 必須綁 exact verification epoch/snapshot 與可驗證 freshness/revocation state；無法證明 rotation/revocation completeness 時 non-accepting，或明確標示僅歷史驗證，不可作現行 terminal。
- **False-positive risk：** 只測 revoked key 新簽章被拒絕，不測舊有效簽章、舊 snapshot replay、離線/延遲 replica。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 stale snapshot fail-closed；真實 rotation/revocation dissemination、offline freshness policy 屬 HOST/治理。
- **NOT TESTABLE：** root epoch/snapshot schema、freshness evidence、revocation checkpoint、offline verifier policy 未交付。

### CEX-V11-ORD-01｜Membership cut 與 fork checkpoint 各自有效，但不存在同一 canonical head
- **Fixture：** Membership epoch E 的有效 writer set 已簽章；兩個 replica 分別持有 checkpoint H1、H2，均由當時合法 signer 簽章，卻包含不同 concurrent append。Membership change M 的有效 cut 落在兩筆 append 之間，late append 由被移除 writer 提交。
- **操作：** Verifier A 以 replica A 的 arrival order 接受 H1；Verifier B 以 replica B 的 arrival order 接受 H2。兩份 checkpoint 與 membership artifact 各自簽章有效。
- **失效路徑：** Membership validity 與 checkpoint signature 不能單獨決定 fork canonicality。若無共同 ordering domain、fork resolver、head commitment 與 late-arrival rule，兩個 verifier 都可能局部通過卻得出不同 head。
- **Oracle：** 對 exact membership epoch/cut、append event set、ordering domain 與 checkpoint ancestry，必須得出唯一 canonical head，或明確 non-accepting。不得用 arrival order、較新 wall clock、最大 sequence 或 replica preference 補位。
- **False-positive risk：** 只用單 writer/單 replica/無 membership change；只驗 checkpoint signature 與 per-writer sequence。
- **Evidence class：** FORMAL 可列舉 event permutation/fork fixture；SOURCE/RUNNER 可測 deterministic oracle；membership authority、replica freshness、checkpoint custody/consensus 屬 HOST/registry。
- **NOT TESTABLE：** membership effective cut、global ordering/fork resolver、head finality commitment、late append policy 未交付。

### CEX-V11-TIME-01｜Authority-at-time 以 wall-clock tie-break，造成 revoke/transition 分歧
- **Fixture：** Delegation D 的 revoke R 與 transition T 在同一時間區間發生；不同 authority 使用不同 clock uncertainty，wall-clock timestamp 相同或誤差區間重疊。歷史 registry snapshots 對 R/T 的觀測順序不同。
- **操作：** Verifier A 以 log arrival order 判 R 在先；Verifier B 以 source timestamp 或本地排序判 T 在先；兩者都能填滿 issuance/effective/verification 欄位。
- **失效路徑：** 三個時點欄位不是排序原語。若缺可信 causal/sequence evidence、interval boundary 與 uncertainty semantics，三時點檢查仍無法唯一回答 T 發生時 D 是否有效。
- **Oracle：** exact authority interval 判定須依已授權且可驗證的時間/因果證據；若證據不能排序或 uncertainty overlap 使結論不確定，non-accepting。不得由 verifier 自行選 tie-break。
- **False-positive risk：** 只測 timestamp 明顯不同的 revoke-before-use/use-before-revoke；不測 clock skew、相同時間、回撥、replica divergence。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 interval/tie fail-closed；時間來源與歷史 registry 完整性需 HOST/registry。
- **NOT TESTABLE：** time evidence schema、uncertainty model、causal ordering、interval boundary、historical revocation proof 未交付。

### CEX-V11-REIN-01｜Reinstatement 只重評直接依賴，漏掉 transitive cached ACCEPT
- **Fixture：** Root/policy/schema R1 被撤銷，導致 registry D1 與 compatibility C1 失效；claim X 直接依賴 C1，claim Y 依賴 X 的 ACCEPT cache，claim Z 依賴 Y。Reinstatement 建立 R2/D2/C2，但 invalidation list 只列 D1/C1/X，未列 Y/Z。
- **操作：** 系統重新評估 X 並產生新 ACCEPT；Y/Z 仍命中舊 cache，繼續被下游視為有效。
- **失效路徑：** 直接依賴重評不等於 transitive dependency closure。若沒有 dependency graph completeness 與 invalidation propagation proof，舊 epoch downstream ACCEPT 可在新 epoch 復活。
- **Oracle：** Reinstatement 必須以完整、版本化 dependency graph 計算受影響 claims/cache keys；所有 transitive dependents 均須 invalidated/re-evaluated，或有可驗證證據證明不受影響。依賴圖不完整、cache lineage 不明、re-evaluation 未完成時 non-accepting；保留舊決策歷史，不覆寫。
- **False-positive risk：** 只測直接依賴；只檢查新 root/new schema 版本，不檢查舊 cache 命中與多層 downstream。
- **Evidence class：** FORMAL 可建立 dependency DAG；SOURCE/RUNNER 可測 transitive invalidation/cache key；真實 registry dependency enumeration、distributed cache purge/replica state 需 HOST。
- **NOT TESTABLE：** dependency graph schema/completeness、cache lineage、reinstatement matrix、transitive invalidation/re-evaluation oracle 未交付。

### CEX-V11-JOIN-01｜五維 evidence 各自綁同一 claim ID，但 claim manifest 被替換或欄位省略
- **Fixture：** 五份 evidence 均含 claim_id=C；Integrity proof 綁 payload digest P1，Continuity proof 綁 head H1，Universe proof 綁 epoch E1，Authority proof 綁 policy S1，Semantic proof 綁 output O2。Claim manifest C 在不同 verifier/replica 間有兩個版本，其中一版省略 payload/head/output reference，或其 digest 未被五份 proof 共同簽入。
- **操作：** Joiner 只比較 claim_id=C，忽略 canonical manifest digest 與每份 proof 對 operation/epoch/head/payload/output attempt 的具體綁定，將五份 PASS 合併。
- **失效路徑：** 相同 claim label 不是 same claim。若 manifest 可變、欄位可省略或 proof 沒有共同綁定 manifest digest，攻擊者可將不同版本／attempt／head 的證據拼接。
- **Oracle：** 每份 predicate evidence 必須綁 exact canonical claim manifest digest 及 required fields；joiner 驗 schema completeness、欄位一致性、proof-to-manifest binding、dependency references、attempt/output identity。僅 claim_id 相同、欄位缺省、manifest digest 不一致或 cross-epoch join 均 non-accepting。
- **False-positive risk：** 只比較 claim_id 或 subject/operation 字串；只測五份 proof 都指向同一 manifest 的 happy path。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 canonical manifest immutability/schema/joins；簽發者 authority、manifest publication lineage 與 output provenance 需 HOST/registry。
- **NOT TESTABLE：** canonical claim schema、manifest digest binding、required-field policy、cross-dimension join grammar、failure mapping 未交付。

**本輪共 6 項形式反例。** 皆為契約層反例，未宣稱實作中已重現。

## 3. Independent Bootstrap：從「獨立 provisioned」到可獨立驗證

V0.11 正確排除 ROOT label、無 parent node、empty parent、visited node、depth limit、timeout 作為信任終點。但 independently provisioned 仍需可驗收定義：
1. **Identity binding：** anchor identity、key/material、domain/scope/epoch 是否被不可混淆地綁定？
2. **Provisioning authority：** 誰有權 provision exact anchor class？該 authority trust path 是否獨立於 anchor 自己？
3. **Custody lineage：** provisioning、交付、啟用、保管到 rotation 的事件是否有完整 lineage？能否由同一來源自行編造？
4. **Verification basis：** verifier 如何取得可信 provisioning/custody evidence？是否獨立於待驗 artifact？
5. **Freshness/revocation：** 指定 verification epoch 的 rotation/revocation 狀態如何證明完整，尤其離線 verifier？
6. **Recovery/compromise：** anchor compromise、custody gap、來源不可用時如何 fail closed，且不讓舊 root 靜默復活？
7. **Domain/scope：** anchor 是否只在明確 authority domain、scope、epoch 有效，不可跨域或跨 epoch 泛用？

本席不選 root、provisioner、custodian、quorum、硬體或治理方案。以上是 evidence contract 必要問題，不是方案選擇。V0.11 尚未交付獨立驗證 schema 與 custody/freshness oracle，因此 AGREE 原則、PARTIAL 可驗收性。

## 4. Recursive Termination：計算終止與信任終止

須明確區分：
- TRUSTED_TERMINAL：exact domain/scope/epoch 的 bootstrap evidence 已由 verifier 的獨立 trust basis 驗證；
- AUTHORIZED_PARENT：每條 delegation/grant edge 的 issuer authority、scope、interval、revocation、snapshot 均成立；
- CYCLE：依賴圖有循環；
- MISSING_PARENT / UNKNOWN_PARENT：parent 缺失或未知；
- UNTRUSTED_ROOT：self-labelled root，無獨立 bootstrap proof；
- INCOMPLETE_GRAPH：expected authority nodes/edges 尚未完整枚舉；
- STALE_OR_REVOKED：歷史簽章可驗，但指定 verification epoch 不再有效；
- RESOURCE_LIMIT / TIMEOUT：計算未完成。

只有 graph enumeration completeness 成立，且每條必要 authority path 到達 TRUSTED_TERMINAL，所有 edge 的 scope/time/revocation/epoch 有效，才可能接受。visited-set 只處理 traversal，不作 trust evidence；timeout/resource limit 不能轉成成功；舊 anchor 的歷史有效性不可冒充現行有效性。

## 5. Writer Membership / Global Ordering / Head Finality

最低 oracle 應把下列證據綁在同一 canonical head claim：writer identity + membership epoch；membership change authority/effective cut/historical snapshot；append identity/sequence/causal metadata/ordering domain；concurrent append 的可重播排序或明確拒絕條件；fork/merge resolver 與 checkpoint ancestry；head commitment 與 freshness/rollback proof；late arrival 對已宣告 final head 的處理；replicas 的 expected universe 與 observation completeness。

只證明每個 writer sequence 連續，不能證明跨 writer canonical order；只驗 checkpoint signature，不能證明唯一 head 或 checkpoint 最新；membership completeness 也不能證明 ordering uniqueness。V0.11 目前列出 artifact 名稱，但缺 schema、authority、ordering oracle 與 failure mapping，故 PARTIAL。

## 6. Authority-at-Time / Reinstatement Dependency Closure

三時點分離應保留：issuance（簽發者是否有權簽發 exact artifact/type/scope）；effective（transition 生效時 actor 是否在有效 interval，且 revoke/supersession 尚未生效）；verification（verifier 的 historical registry/time snapshot 是否完整、新鮮、未 rollback）。

V0.11 未定義 interval boundary、同時事件/causal order、clock uncertainty、revocation effective point、historical registry completeness。不可由各席自行補出 tie-break。

Reinstatement 不能只列直接依賴。最低 evidence 應證明：新 identity/version/epoch 與舊撤銷 lineage 的關係；dependency graph completeness/version；受影響 claims 的 transitive closure；cache key/replica/derived artifact lineage；每一 affected claim 的 invalidation 或不受影響證明；re-evaluation 使用的新 authority/time/schema/policy snapshot；舊 ACCEPT 歷史保留與新 ACCEPT 獨立產生。未證明 dependency graph 完整時，不能宣稱已完成全面 re-evaluation。

## 7. Compatibility Artifact / Decision-Domain Registry Trust

二者作為普通 trust graph node 正確，但仍有四個缺口：
- **Issuer closure：** issuer authority path 不得依賴該 artifact/registry 自己的 compatibility/schema claim。
- **Source-universe closure：** required snapshots、supersession、revocation 與 source membership 必須完整，不能只選有利子集。
- **Schema evolution：** criticality downgrade、required→optional、default semantics、unknown field/enum、migration 都需明確 authority 與 historical evidence。
- **Cache closure：** schema/issuer/snapshot/revocation/epoch 變更必須可追蹤地 invalidate/re-evaluate，不能讓舊 registry/cache 靜默復活。

V0.11 提出方向，但未交付 artifact schema、registry authority proof、migration oracle、cache lineage 與 supersession matrix，故 PARTIAL。

## 8. Five Independent Predicates / Same-Claim Join

| Predicate | 最低獨立主張 | 不可替代的其他主張 |
|---|---|---|
| Record Integrity | exact record bytes/schema/signature/identity 正確 | 不證明 record universe 完整、issuer authority 或語義 |
| Local Continuity | exact lineage 中 predecessor/sequence 關係成立 | 不證明 expected universe 完整或唯一 global head |
| Expected-Universe Closure | 相對已授權 universe，required writer/source/record/dependency 已完整枚舉 | 不證明 universe authority 自身可信 |
| Authority Closure | issuer/delegation/root/scope/time/revocation chain 有效並到達可信 bootstrap | 不證明實際消耗、輸出或帳務 |
| Semantic/Evidence Closure | exact operation/subject/output/consumption/obligation 因果證據成立 | 不補救 record/universe/authority 缺口 |

Same-claim join 不可只靠 claim_id 字串。至少須有不可變 canonical claim manifest，綁 exact subject、operation、resource、payload/version/digest、epoch/cut、canonical head、policy/schema version、attempt/output publication identity、dependency manifest。每一維 evidence 必須引用同一 manifest identity/digest，並驗證自身 predicate-specific evidence、authority、provenance 與 failure disposition。

若 artifact register 仍只有名稱而無 schema/field binding/authority/acceptance oracle，不能宣稱五維已可驗收。

## 9. 非本席主攻模組的跨界觀察

- **RC-16 Charge Ownership Transfer：** 本席不判 RELEASED/ACCEPTED/COMMITTED/IN_DOUBT 操作語義，也不判 owner cardinality 或 late correction 實作。跨界必要條件是每筆 transfer proof 引用有效 membership/authority epoch、canonical operation identity 與同一 claim manifest；未閉合的 root/order 不可支撐 owner 結論。
- **RC-17 Attempt-scoped Read-to-Output：** proof 必須綁 invocation/attempt/output publication；僅相同 input claim 不足以推定 I1/I2 等價。actual consumption mechanism、buffer/cache/native/plugin 路徑由 PARALLAX/GODHUNTER 主審。
- **RC-21 DURABLE ACK：** 本席不判 failure model 或 storage durability。跨界必要條件是 ACK 的 consumer identity/membership cut/epoch/claim manifest authority 必須閉合；ACK 不能因簽章有效自動取得 terminal status。

## 10. 最小補交條件

1. Independent Bootstrap Evidence Schema：anchor identity、provisioning authority、custody lineage、verifier trust basis、domain/scope/epoch、freshness、rotation/revocation/recovery。
2. Bootstrap Independence Oracle：evidence dependency graph、同源/循環判定、independent verification boundary、缺證據與來源不可用的 failure mapping。
3. Recursive Authority Graph Schema/Termination Oracle：typed nodes/edges、parent enumeration completeness、scope attenuation、time/revocation/epoch、cycle/missing/unknown/stale/resource/timeout state。
4. Writer Membership Epoch Register：membership issuer authority、enrollment/removal effective cut、historical snapshot、writer epoch binding。
5. Global Ordering/Fork/Head Finality Contract：ordering domain、concurrent append、fork/merge、checkpoint ancestry、head commitment/freshness、late-arrival、replica rollback。
6. Authority-at-Time Boundary/Concurrency Oracle：interval semantics、same-time/causal ordering、clock uncertainty、revocation effective semantics、historical snapshot completeness。
7. Reinstatement Dependency/Revalidation Matrix：完整 transitive dependency graph、affected claim/cache closure、invalidation proof、re-evaluation evidence、old lineage retention。
8. Compatibility Artifact Trust Contract：issuer authority、source universe、snapshot/supersession/revocation、scope/time、dependency-cycle/self-reference、acceptance evidence。
9. Decision-Domain Registry Authority Contract：registry issuer、schema/version/epoch、critical-field taxonomy、requiredness/default migration、unknown handling、cache compatibility。
10. Five Independent Predicate/Evidence Matrix：每維 predicate、獨立 evidence schema、authority/provenance、failure disposition、不可替代關係。
11. Canonical Claim Manifest/Join Oracle：manifest identity/digest、required fields、same-claim binding、attempt/output identity、cross-dimension dependency edge、mismatch rejection。
12. 上述交付後，另由權責者授權 normative vectors 與 source/Runner/Host/E3；本席本輪不建立 vectors、不執行工程測試。

## 11. Evidence Class 與工作邊界

| Evidence class | 本輪狀態 |
|---|---|
| SPECIFICATION | 已審查 V0.11 Design Draft Comment 7884653604 |
| FORMAL COUNTEREXAMPLE | 6 項 |
| SOURCE | 未執行 |
| RUNNER | 未執行 |
| HOST | 未執行 |
| E3 | 未執行／未宣稱 |

本席未修改工程 source、LIHUOAISYS MAIN、PR #185/#186 或他席 branch；未執行 source tests/Runner/Host/E3；未建立 normative vectors；未 merge/deploy/Core/Host integration；未選 root、owner、time primitive、policy、precedence、scope policy、數值、durability model 或 digest grammar。

## 12. 最終判定

- **Independent Bootstrap Evidence：AGREE（原則）/ PARTIAL（獨立可驗證性）。** Self-labelled root 不可接受；provisioning/custody 的獨立 trust basis、freshness、rotation/revocation 未規範。
- **Recursive Termination：AGREE（狀態區分）/ PARTIAL（graph completeness）。** 計算終止不等於可信終止；缺完整 authority graph enumeration 與 terminal acceptance oracle。
- **Writer Membership Epoch / Global Ordering / Head Finality：AGREE（要求）/ PARTIAL（唯一 oracle）。** membership cut、fork、late arrival、checkpoint freshness 尚不能導出唯一 canonical head。
- **Authority-at-Time：AGREE（分層）/ PARTIAL（時間語義）。** interval boundary、同時事件/causal order、clock uncertainty、historical revocation proof 未交付。
- **Reinstatement Dependency Closure：AGREE（原則）/ PARTIAL（transitive closure）。** 直接依賴重評不足；舊 downstream cache/ACCEPT 可能殘留。
- **Compatibility/Domain Registry Trust：AGREE（遞迴納入）/ PARTIAL（authority/schema/cache）。** issuer/source universe/critical-field migration/supersession/cache oracle 未閉合。
- **Five Independent Predicates / Same-Claim Join：AGREE（獨立性）/ PARTIAL（join oracle）。** claim_id 不足；canonical manifest digest、required fields、attempt/output identity 與 evidence binding 未規範。
- **RC-16/RC-21：UNVERIFIABLE BY ZERO（本席非主攻）。RC-17：PARTIAL（僅 claim-binding 原則，操作驗證由他席）。**
- **形式反例：6 項；SOURCE/RUNNER/HOST/E3 實測：NONE。**
- **政策／root／owner／time primitive／precedence／scope policy／數值／durability model／digest grammar 選擇：ZERO。**
- **是否可 ACCEPT/FREEZE：NO。**

**TARGETED INDEPENDENT REVIEW COMPLETE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE / NO IMPLEMENTATION AUTHORITY**

— ZERO｜LH-N-130｜第-0-音
