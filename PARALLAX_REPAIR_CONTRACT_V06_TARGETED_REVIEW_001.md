# PARALLAX_REPAIR_CONTRACT_V06_TARGETED_REVIEW_001

**席位：** LH-N-120｜烈焰妖瞳 PARALLAX  
**基準：** LIHUOAISYS Issue #161 Comment 7884066224（Repair Contract V0.6）  
**命令：** LIHUOAISYS Issue #161 Comment 7884068858  
**前輪：** PARALLAX_REPAIR_CONTRACT_V05_TARGETED_REVIEW_001  
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**範圍：** RC-21 Observer Normative Artifacts；RC-16 reservation artifacts；RC-17 execution tuple/conformance；跨模組 identity、evidence 與 Normative Artifact Register 交互。  
**方法：** 契約層反例推演及欄位／關係一致性審查。未執行工程 source、Runner、benchmark、Host 或 E3 測試；未閱讀或引用他席第六輪報告。

---

# 0. Executive verdict

**V0.6：AGREE 方向；PARTIAL 規範閉合；DESIGN DRAFT / DECISIONS OPEN / REVIEW REQUIRED / NOT ACCEPTED。**

V0.6 相較 V0.5 的重要進步，是把抽象的「必須定義」轉成具名交付物：Observer Component Register、Failure-Domain/Loss Matrix、Assertion-to-Event Coverage、Causal Context Contract、Reservation Transition Table、Ownership Conservation Oracle、Partial Consumption Ledger、Crash/Side-Effect Matrix、Execution Tuple、Conformance Applicability Matrix，以及 Global Identity/Trust/Dependency artifacts。

方向正確，但仍有結構性落差：

> **它列出了多數規範輸出物的名稱與部分欄位，卻沒有為每一輸出物提供足以跨模組唯一引用、唯一判定及拒絕矛盾資料的完整 schema、edge semantics 與 authority binding。**

主要缺口：

1. **RC-21 aggregate envelope 尚無共同 accounting algebra：** 五類 cost register 要求列適用成本及 shared resources，但未規定跨 component、跨 resource dimension、重疊成本與計量 overhead 的唯一合併規則；各項有限仍不能推出 aggregate 有界。
2. **Failure-domain matrix 仍可能把「揭露共享」誤當「已證明獨立」：** 共享失效點須揭露，但未定義 independence claim 的必要故障集合、共同原因範圍、測試覆蓋及失敗後的唯一 evidence grade。Loss reset/recovery 的授權、generation、terminal marker 與 acknowledgement 亦未構成完整狀態機。
3. **Assertion-to-Event Coverage 尚未阻止 caller／policy 迴圈自我授權：** 要求 criticality authority 與 policy identity 綁定，但未定義 authority 的上游授權鏈、有效版本／撤銷、required event set 的封閉性，以及 assertion 結果與 evidence status 的唯一映射。
4. **RC-16 transition/conservation/crash artifacts 尚非唯一 oracle：** 欄位清單仍未裁決 amount 的計量單位、partial consume/commit/release 的關係、多代 ownership transfer、外部副作用 IN_DOUBT 的恢復權威及各狀態的唯一 terminal mapping。
5. **RC-17 execution tuple 欄位多，但 tuple identity 與不可移植性未形式化：** tuple 欄位的 canonical identity、reference lifetime proof、writer 實際讀取 captured bytes 的證據，以及 conformance result 對有效設定／coverage 的適用範圍仍不完整。
6. **Normative Artifact Register 不均衡：** RC-16/17/21 列有相對具體交付物；RC-18/19/20/22 多數仍停留在名稱或概括性清單，缺欄位、edge、owner/authority slot、failure result 與 consumer binding。V0.6 的「不再只寫必須定義」尚未完全落實到全表。

本席提出 8 項具體契約反例／可驗證排除條件，並對相關 normative artifacts 給出 AGREE / PARTIAL / DISAGREE / UNVERIFIABLE 判定。

---

# 1. Normative Artifact Register｜逐項法位

判定標準：
- **AGREE：** 交付物目的及最低結構足以支撐後續唯一化；不代表已實作或驗收。
- **PARTIAL：** 方向正確，但必要欄位、唯一性、authority、edge/transition 或 failure semantics 尚缺。
- **DISAGREE：** 現有規範本身導致不相容或不安全結論。
- **UNVERIFIABLE：** V0.6 未提供足夠內容判斷該保證；不能推定通過。

| Artifact | 判定 | 本席理由 |
|---|---|---|
| RC-21 Observer Component Register | PARTIAL | 有 component/scope/cost class/resource/evidence/shared dependency 欄位；缺 canonical component identity、resource dimension algebra、owner authority、lifecycle 與 aggregate inclusion/exclusion oracle。 |
| RC-21 Aggregate Cost Envelope | PARTIAL | 要求處理重疊與共享成本，但未給出計量維度、charge ownership、aggregation/union rule、time window 與 transient/in-flight peak 的唯一語義。 |
| RC-21 Failure-Domain & Loss-Accounting Matrix | PARTIAL | failure dependency 清單合理；缺 failure model closure、共同原因集合、independence predicate、reset epoch、ack terminality 與 recovery authority。 |
| RC-21 Assertion-to-Event Coverage Matrix | PARTIAL | 要求 assertion/event/criticality/sampling/status 綁定；缺 authority chain、coverage completeness proof、event schema version binding 與唯一 result mapping。 |
| RC-21 Causal Context Contract | PARTIAL | 要求 parent/context/generation/handoff/order；缺 edge type/uniqueness、cross-domain causal proof、fork/reuse/recovery semantics。 |
| RC-16 Reservation Transition Table | PARTIAL | row 欄位豐富，但未定義完整 state universe、合法 transition closure、amount dimensionality、nested ownership 與 conflict resolution。 |
| RC-16 Ownership Conservation Invariant | PARTIAL | 原則可檢查，但 amount 尚缺維度、scope、rounding/overflow、multi-parent/fan-in/fan-out 與 concurrent linearization 的形式語義。 |
| RC-16 Partial Consumption Ledger | PARTIAL | 分欄正確；consumed vs committed、in-flight、external cost、remainder 與 settlement 關係未唯一化。 |
| RC-16 Crash/Side-Effect Outcome Matrix | PARTIAL | 列出關鍵故障維度與四種結果；未列出完整 cases、evidence precedence、recovery authority 與 IN_DOUBT 終止條件。 |
| RC-16 Idempotency & Parent-Child Lifecycle | PARTIAL | 要求 key namespace/binding/generation/retention/restart；缺 namespace authority、collision/reuse、tombstone、key expiry 後 late retry 與 nested close 的唯一規則。 |
| RC-17 Execution Tuple Schema | PARTIAL | tuple 欄位方向正確；缺 canonical serialization/identity、必填與條件欄位規則、tuple digest authority、writer read proof。 |
| RC-17 Capture Lifetime Contract | PARTIAL | 已涵蓋 backing store/alias/reuse/COW/lifetime/read path；缺具體 lifetime state、mutation detection authority、writer byte identity evidence。 |
| RC-17 Conformance Applicability Matrix | PARTIAL | suite→profile→implementation/runtime/config coverage 正確；缺 coverage closure、effective config canonicalization、result freshness/revocation 與 equivalence predicate authority 的 identity binding。 |
| RC-19 Subject/Generation/Delegation/Derived artifacts | UNVERIFIABLE | 提出必要 schema 類型，但未給出各 schema 的完整 required fields、namespace/uniqueness、authority、edge/atomicity semantics。 |
| RC-20 Bootstrap/Root/Freshness/Attestation/Digest artifacts | UNVERIFIABLE | 有要求項目，但沒有足夠 root lifecycle transition、high-water rollback oracle、attestation acceptance schema、unknown-field policy grammar。 |
| RC-22 Global Dependency/Dispatch/Authorization/Evidence artifacts | PARTIAL | 要求全域 graph、unique dispatch、attester authorization、required-evidence matrix；未定義完整 node/edge types、dispatch tie/rejection semantics、matrix issuer/version/consumer identity。 |
| RC-18 Scan Mode/Work Unit/Degradation artifacts | UNVERIFIABLE | Register 只列名稱；沒有 mode state、work unit、budget/debit、scan completeness、diagnostic degradation 或 terminal status schema。 |
| RC-16–22 Normative Artifact Register | PARTIAL | 交付物索引有價值；目前不是可驗收的 schema registry，跨 RC identity/authority/consumer binding 尚未統一。 |
| Evidence & E3 Boundary | PARTIAL | SOURCE/RUNNER/HOST/E3 分層正確；缺 acceptance record schema、issuer authority、exact artifact tuple、exclusion/unknown mapping 與 reviewer independence proof。 |

**無 DISAGREE：** V0.6 的方向沒有要求本席拒絕其基本原則；但多項保證目前是 PARTIAL 或 UNVERIFIABLE，不能因此解讀為 accepted。

---

# 2. RC-21｜Observer Component Register 與 Aggregate Cost Envelope

**判定：PARTIAL。**

V0.6 已正確要求每 component 列五類成本、resource unit、accounting point、scope、classification、evidence、failure mode、degradation、shared dependencies；亦明確禁止「分項有限 ⇒ aggregate 有界」的推論。缺口在於 aggregate 如何算，尚未形成唯一 accounting contract。

## V6-P01｜各 component 均有界，但共享工作／重疊 charge 令 aggregate 不可判定

**反例：** Component A 對 event generation 計一次 CPU work；Component B 對 materialization 又計同一段 field extraction；Component C 把 queue residence bytes 算 retention；Component D 把相同 in-flight bytes 算 transport。另一個合法實作則把 field extraction 歸 A、queue bytes 只歸一個 component。兩份 Register 各自欄位完整、每項數值有限，aggregate 卻不可比較；反方向也可能漏掉 allocator slack 或 transient peak。

- **Fixture：** 建立完整 event lifecycle（trigger→field extraction→materialize→enqueue→transport→retain→ack/evict），讓同一操作跨多 component、同時消耗 CPU、bytes、queue slots；另注入 allocator slack 與 in-flight peak。
- **Oracle：** component_id/version、resource_dimension、charge_owner、operation/event identity、stage interval、gross_charge、shared_charge_ref、exclusive_charge、transient_peak、in_flight、retained、release/settlement、aggregate_scope/window。要求同一 resource dimension/operation 的歸屬與 overlap rule 唯一，且 aggregate 包含所有適用成本或明確列為 UNKNOWN。
- **False-positive risk：** 同一操作同時消耗 CPU 與 bytes 是不同維度，不是雙重計算；同一 bytes 在 transport 與 retention 的不同時間階段可分別作為流量與存量計量，前提是維度與意義不同且不可錯誤相加。
- **SOURCE：** 可檢查 component mapping、charge ownership 與 aggregate implementation。
- **RUNNER：** 可用 deterministic lifecycle fixture 驗證重疊、遺漏、transient peak 與 aggregate oracle。
- **HOST：** allocator slack、實際 queue/in-flight、scheduler/IPC 等真實資源 envelope 需指定 Host/runtime evidence。
- **NOT TESTABLE：** 未提供 resource dimension ontology、overlap/charge ownership rule、aggregate time/scope 與計量器自身成本邊界時，不能驗證 total-cost bound。

## V6-P02｜計量器／loss accounting 的計量成本形成無限 regress

**反例：** 為了記錄每次 Observer charge，meter 自身也生成一筆 event；該 event 再由同一 meter 計量。即使 meter event 被排除，排除規則可能令 meter lock、counter contention、allocation、overflow 與 flush 成本全部落在 aggregate 之外。V0.6 要求 evidence integrity 成本，但沒有明確 root-of-accounting boundary。

- **Fixture：** 將 meter instrumentation 套用於 meter update、loss counter、overflow marker、ack/reset；觸發高頻更新與 overflow，檢查是否遞迴、是否有 unaccounted work。
- **Oracle：** meter_root_id/version、accounting_depth、self_measurement_policy、excluded_cost_class、exclusion_reason、meter_update_count、loss_update_count、recursive_event_count、saturation_state、measured_overhead、unaccounted_component。
- **False-positive risk：** 形式化系統可合法定義一個 root primitive 的固定成本模型，不必逐 CPU instruction 自我計量；但 root primitive 的 scope、上界或 measured envelope 必須明示，不能默認成本為零。
- **SOURCE：** 可檢查 recursion guard、root primitive 與 exclusion list。
- **RUNNER：** 可測試 meter-on-meter recursion、overflow、saturation 與 update amplification。
- **HOST：** 真實 CPU/memory/lock/flush overhead 需 Host measurement。
- **NOT TESTABLE：** 未定義 accounting root、self-cost policy、excluded-cost disclosure 與 overflow behavior 時，無法宣稱 aggregate observer cost bounded。

### 2.1 Aggregate Envelope 尚缺的必要欄位

至少還需明定下列欄位或等價 normative grammar：

- aggregate_id/version、issuer/owner authority、included component set/version；
- resource_dimension 與 unit ontology；
- operation/event/process/session/Host scope；
- interval/window 與 peak vs cumulative 的區分；
- exclusive/shared charge 與 overlap reference；
- in-flight、transient、retained、allocator/queue slack 的計入方式；
- meter/root overhead 與排除項目；
- evidence class、measurement provenance、UNKNOWN propagation；
- limit breach、counter saturation、measurement loss 的 failure result。

本席不填入數值或指定計量方案。

---

# 3. RC-21｜Failure Domain、Loss Marker、Reset/Recovery 與 Assertion Coverage

**判定：PARTIAL。**

V0.6 正確要求列出 allocator、lock、queue、worker、process、storage、restart/recovery 與 consumer acknowledgement；並要求 criticality authority 與 policy identity 綁定。但「列出依賴」本身仍不足以證明兩條路徑在指定故障模型下獨立。

## V6-P03｜不同 object/worker 仍共享未列入矩陣的共同故障根

**反例：** Primary path 與 loss path 使用不同 queue、不同 worker、不同 object；兩者卻共用同一 process、runtime scheduler、memory pressure domain、Host power/resource quota 或唯一 durable storage。某一共同故障令兩路同時停止，matrix 可能因只列明已知共享項而誤報 independence。

- **Fixture：** 先按 V0.6 matrix 建立 dependency graph，再注入共同 process termination、memory pressure、scheduler starvation、storage unavailable、Host quota exhaustion；觀察 primary/loss 的共同失效及 recovery。
- **Oracle：** path_id、component_id、dependency_node_id/type、failure_domain_id、fault_model_id/version、dependency_completeness_status、injected_fault、primary_state、loss_state、loss_terminal_marker、consumer_ack、recovery_epoch。
- **False-positive risk：** 共用某項基礎設施不必然使所有 fault classes 下兩路同時失效；應對明確 fault model 判定，不把「任何共享」直接等同失敗，也不能把「未觀察到同時失敗」當作普遍獨立證明。
- **SOURCE：** 可檢查依賴 graph、queue/worker/process topology 與 shared-resource declaration。
- **RUNNER：** 可對可控 allocator、lock、queue、worker、process 故障做 deterministic injection。
- **HOST：** Host power/quota/scheduler/storage/OS failure domain 及實際 restart/durability 只能由指定 Host evidence 支持。
- **NOT TESTABLE：** 未定義 fault model scope、dependency graph completeness、independence predicate 與 Host evidence boundary 時，不能宣稱 independent loss accounting。

## V6-P04｜Loss reset/clear 先於 consumer acknowledgement，舊 loss 被清除或與新 epoch 混淆

**反例：** 主 event path 丟失事件，loss counter 增加；管理操作 reset/clear loss state；consumer 尚未收到 terminal incomplete marker；之後 process restart 或新事件使用相同 sequence range。實作可聲稱已 reset，也可聲稱舊 loss 仍 pending，兩者均未違反目前文字。

- **Fixture：** 注入 event drop；在 loss update、marker publication、consumer ack、durable flush、reset/clear、restart 的每個相鄰窗口 crash；再產生新 epoch 的事件。
- **Oracle：** loss_epoch、sequence_domain、loss_count_before/after、terminal_marker_id、marker_durability、consumer_ack_id、reset_authority、reset_reason、reset_linearization、restart_generation、unacknowledged_loss_state。
- **False-positive risk：** reset 可合法用於開始新 session 或完成已 ack 的 epoch；不可把所有 reset 判為錯誤。舊 epoch 的 loss 不得在未滿足指定 terminal/ack policy 前消失或與新 epoch 混淆。
- **SOURCE：** 可檢查 reset state machine、authorization checks、epoch generation 與 marker emission order。
- **RUNNER：** 可注入 ack/reset/restart crash windows 並驗證 replay/duplicate/sequence gaps。
- **HOST：** process/host durability、consumer receipt、外部 sink acknowledgement 需 Host/integration evidence。
- **NOT TESTABLE：** 未定義 reset authority、epoch monotonicity、terminal marker acknowledgement level、unacknowledged state retention 與 recovery transition 時，不能判定 loss completeness。

## V6-P05｜Caller 自我宣告 criticality，或 policy/assertion 版本替換後沿用舊 coverage

**反例：** Caller 提交 critical=true 或 critical=false；實作把 caller field 與 policy identity 一起寫入 event，形式上滿足「有 authority/policy identity」，但 caller 本身未獲該 policy 授權。另一種情況是 assertion A 的 required event set 已更新，舊 policy version 仍被引用，sampling 依舊版允許 drop 新增必要事件。

- **Fixture：** 未授權 caller 變更 criticality；policy/assertion version 在 operation 前後切換；故意 drop 僅新版本要求的 event；以舊 policy identity 重播。
- **Oracle：** assertion_id/version、policy_id/version/digest、authority_id/delegation_scope、caller_id、criticality_claim_source、required_event_set_digest、event_schema_version、sampling_decision、policy_freshness/revocation、missing_event、final_assertion_status。
- **False-positive risk：** caller 可提供分類建議或業務 hint；只要最終分類由被授權且版本固定的 authority 決定，不應一概禁止 caller metadata。
- **SOURCE：** 可檢查 caller 欄位是否被當成權威、policy binding 與 missing-event status mapping。
- **RUNNER：** 可測試 caller spoof、policy swap、stale policy、sampling/drop 與 assertion result。
- **HOST：** 若 policy authority/delegation/registry freshness 由外部服務管理，需 Host/registry evidence。
- **NOT TESTABLE：** 未提供 criticality authority 授權鏈、policy freshness/revocation、required event set closure 與 assertion result mapping 時，不得宣稱 coverage 完整。

---

# 4. RC-16｜Transition、Ownership Conservation、Partial Consumption、Crash Matrix

**判定：PARTIAL。**

V0.6 已要求所有合法 transition 列出、未列 transition 一律拒絕，並要求 ownership conservation oracle。這是實質改善。但欄位表不會自動構成唯一 transition relation；multi-generation ownership、multi-dimensional consumption、外部 side effect 與 evidence 狀態交錯時仍有多解。

## V6-P06｜多代 parent-child transfer 的 conservation 局部成立、全域重複授權

**反例：** Parent P 將 budget 轉給 Child C；C 再分給 Grandchild G。C 與 G 的局部帳本各自顯示 owner 唯一，但 P 的舊 generation 或另一個 sibling ledger 仍可引用同一額度。若只在單一 parent-child pair 驗證，global double-spend 可逃過檢查。

- **Fixture：** 建立 P→C→G 與 P→S 分支；在 transfer、generation increment、parent close、retry、restart 的交錯點重播舊 generation 的 transfer/commit/release。
- **Oracle：** budget_dimension_id/unit、reservation_id、generation、parent_id、child_id、ownership_token/epoch、valid_owner_set、transfer_id、amount_before/after、consumed、released、remainder、linearization_order、replay_result。
- **False-positive risk：** 同一 reservation 可有多個 read-only observer 或 evidence references；這不等於多個有效 owner。oracle 必須區分 authority ownership 與 observation/reference。
- **SOURCE：** 可檢查 generation checks、transfer transaction 與所有合法 transition coverage。
- **RUNNER：** 可用 concurrent/replay/property tests 驗證全 graph conservation，而不只是 pairwise conservation。
- **HOST：** 跨 process/replica durability、linearizability 與 crash recovery 需 Host evidence。
- **NOT TESTABLE：** 未定義 global reservation identity、ownership token/generation semantics、multi-level graph invariant 與 atomicity scope 時，不能宣稱 conservation。

## V6-P07｜不同 resource dimensions 的 partial consumption 被折疊，產生錯誤 release/rollback

**反例：** 一項 operation 同時消耗 I/O bytes、CPU work、memory peak 及 external operation quota。CPU work 已發生、I/O 已寫入，但 operation 尚未 commit；實作把 committed=0 解讀為 consumed=0，將所有 remainder release 回 parent。另一實作則按 dimension 分開結算。兩者都可能聲稱符合「分別記錄」而結果不一致。

- **Fixture：** 多維 reservation；逐一注入 partial I/O、CPU work、memory peak、external side effect，再於 commit/evidence write 前 crash；觸發 release/retry。
- **Oracle：** dimension_id/unit、reserved、consumed、committed、released、in_flight、irreversible_effect、remaining、settlement_state、operation_outcome、evidence_state。
- **False-positive risk：** 有些 dimension 是 peak/capacity，不是可累加消耗量；有些 external quota 只有成功 receipt 才能確認。必須按 dimension semantics 判斷，不能一律使用相同 arithmetic。
- **SOURCE：** 可檢查 dimension-specific accounting、release guard 與 rollback path。
- **RUNNER：** 可注入多維 partial failure、restart、retry，驗證 conservation 與 non-refund of consumed cost。
- **HOST：** 真實 I/O side effect、memory peak、external quota/receipt 需要 Host/integration evidence。
- **NOT TESTABLE：** 未定義 resource dimension ontology、consumption irreversibility、peak-vs-cumulative semantics 與 settlement mapping 時，不能驗證 partial consumption ledger。

### 4.1 Crash/Side-Effect Matrix 尚缺的裁決

V0.6 列出 reservation durable、external side effect、ledger commit、evidence write、restart/retry 等維度，但沒有完整規定每一組合的 result mapping。尤其以下情況不可合併：

- external effect succeeded + ledger commit unknown；
- external effect unknown + ledger says not committed；
- ledger committed + evidence absent；
- evidence exists + external receipt unverifiable；
- idempotency record expired + late retry；
- external receipt replayed under a different request fingerprint。

至少需對每一 case 指定 operation result、reservation result、evidence result、retry disposition 及 recovery authority。缺證據時，IN_DOUBT 不得由本地 ledger 自行升格為 NOT_COMMITTED。

---

# 5. RC-17｜Exact Execution Tuple、Capture Lifetime、Conformance Applicability

**判定：PARTIAL。**

V0.6 將 preflight 綁定 capture、profile/spec、encoder/config、runtime/dependencies、suite/result、reservation 與 intended writer invocation，且要求 writer 使用 captured subject。這是必要方向；但欄位清單尚未規定 tuple identity、canonical equality 與 writer read proof。

## V6-P08｜Tuple 欄位齊全，但 reference identity 相同、backing bytes 已改變

**反例：** Capture 記錄相同 handle/reference identity 與 generation；preflight 驗證當時 bytes；backing store 被 reuse/mutated；writer 仍讀同一 handle。tuple 欄位表面相同，但 writer 實際讀到不同內容。若只比 handle ID/generation，仍可錯誤通過。

- **Fixture：** capture buffer/reference；完成 preflight；在 writer invocation 前 mutation、reuse、COW detach 或 shared-memory remap；writer 使用相同 handle。
- **Oracle：** capture_id/generation、content_identity、backing_store_epoch、ownership/lifetime_token、preflight_bytes_identity、writer_bytes_identity、read_path_identity、mutation_event、tuple_identity、output_identity。
- **False-positive risk：** immutable/pinned storage 可安全共享同一 reference；不能因 handle 相同就判錯。若有不可變性保證，須由相應 authority/evidence 證明。
- **SOURCE：** 可檢查 writer 是否重新讀取原來源、capture handle 是否被傳遞、tuple comparison 與 preflight token binding。
- **RUNNER：** 可測試 mutable buffer、alias、reuse、COW、generation mismatch 與 writer reread。
- **HOST：** native buffer、shared memory、external object store、OS page pinning/lifetime 需 Host evidence。
- **NOT TESTABLE：** 未定義 captured bytes identity、lifetime/ownership enforcement、writer read proof 與 tuple canonical identity 時，不能宣稱 preflight subject 與 writer subject 相同。

### 5.1 Conformance Applicability 的必要補充

目前 3.2 已要求 suite→profile/spec→implementation/runtime/config coverage，並將 equivalence predicate/authority/evidence scope/expiry/revocation 保持待決。這避免擅自裁決等價政策，應予保留。但要達到完成標準，尚須列明：

- applicability record identity/version、issuer/authority slot；
- suite artifact + expected vector provenance；
- profile/spec exact version/digest；
- implementation/build 與 effective config closure；
- runtime/compiler/dependency closure；
- coverage dimensions、excluded dimensions、known limitations；
- result status、time/freshness、revocation/supersession；
- preflight tuple binding 及 intended writer invocation binding。

未有 equivalence authority 時，正確法位是對「跨 binary/build semantic equivalence」NOT TESTABLE / HOLD，不是自動 ACCEPT，也不是自動 DISAGREE。

---

# 6. 跨模組一致性與循環依賴

## 6.1 Identity 欄位同名不代表同一 identity

V0.6 各處使用 subject identity、capture identity/generation、profile/spec identity、policy identity、suite/result identity、reservation identity、writer invocation identity、event identity、evidence identity。尚未規定這些 identity 的全域 namespace、issuer、scope、generation、reuse、revocation 及 canonical reference format。

可能出現 RC-17 tuple 的 capture_id 指向某次 capture；RC-19 Subject/Generation schema 的 subject_id + generation 指向另一個 namespace；RC-21 event 的 causal context 只保存 subject_id；RC-22 evidence matrix 又以 profile/policy label 引用。若沒有全域 identity binding relation，局部欄位都合法，跨模組 join 仍可能錯配。此處需與 ZERO 主審的 Global Identity Register/Trust Graph 合併核對；本席不代替 ZERO 裁決 namespace 或 root owner。

## 6.2 Assertion coverage 與 evidence matrix 可能互相循環

Assertion-to-Event Coverage 需要 policy authority 定義 criticality；Required-Evidence Matrix 又由 policy/profile consumer 決定哪些 evidence 必需；Conformance Attestation 可能再用同一 policy/attester 證明該 policy 正確。若 global trust graph 未證明授權鏈與 bootstrap root，可能形成自我認證循環。

**排除條件：** 對 authority/delegation/policy/evidence consumer 的 dependency graph 做全域 cycle check，並要求每條授權 edge 有外部可核驗 immutable artifact 與 scope。單純 DAG acyclic 仍不等於唯一 dispatch 或可信 root；需由權責席位完成全域證明。

## 6.3 RC-16 reservation identity 與 RC-21 cost charge identity 尚未綁定

RC-16 reservation amount/consumption 及 RC-21 observer cost component 都可能使用 operation/event scope。若同一 Observer work 同時作為 reservation consumption 與 observer aggregate cost，必須說明這是同一資源帳本的 charge reference，還是不同 dimension 的獨立成本。否則可能雙重扣帳或完全漏帳。

**排除條件：** 在 cross-RC identity graph 中明確綁定 reservation_id/generation、operation_id、event_id、component_id、resource_dimension 與 charge record；同一成本的多個 evidence reference 不得創造多筆 charge。

## 6.4 RC-17 preflight 與 RC-21 observer evidence 的時間／scope

若 preflight tuple 綁定 writer invocation，但 observer event 的 causal context 不包含該 invocation identity 或其 generation，事後 evidence 可能只證明「某 writer 曾執行」，未必證明「被 preflight 的那一次 writer 使用相同 tuple」。需將 invocation identity 與 event/evidence package 關聯，並規定 missing edge 時的 UNKNOWN/UNVERIFIABLE 結果。

---

# 7. 「未交付即 NOT TESTABLE」是否足夠？

**不夠。** NOT TESTABLE 適用於缺少規範輸出物或缺少必要測試條件，不能取代所有 failure result。至少應區分：

| 情況 | 建議法位 | 理由 |
|---|---|---|
| 必要 artifact/schema 尚未交付，無從建立 oracle | NOT TESTABLE | 尚無可測規範，不應假裝測試通過或失敗。 |
| Artifact 已交付，但 required field/identity/edge 缺失 | REJECT 或 INVALID ARTIFACT | 已有規範物件，但不符合其自身最低 schema。 |
| Artifact 內部欄位互相矛盾、transition 非法、identity collision | REJECT / FAIL | 有可檢查反證，不是單純無法測試。 |
| Authority/issuer/owner 未指定或授權鏈無法驗證 | HOLD / UNKNOWN | 不能接受其權威聲明，也不能僅因缺資料斷言內容為假。 |
| Evidence 缺失、來源不可信、scope 不匹配 | UNVERIFIABLE / UNKNOWN | 證據不足以支持 claim。 |
| Evidence 明確顯示違反 invariant | FAIL / REJECT | 已有反證。 |
| 外部副作用結果不明、durability 不明 | IN_DOUBT | 不得推定未發生或可安全重試。 |
| Policy/suite/registry 已過期或被撤銷 | STALE / REVOKED | 不能沿用舊 PASS。 |
| 多個合法 dispatch order，且無 normative tie-break | HOLD 或 REJECT（依契約明定） | 不能讓實作者自行選擇 acceptance 路徑。 |
| Mock PASS、Host evidence 缺失 | SOURCE/RUNNER PASS；HOST UNVERIFIABLE | 不得將 mock 升格為外部服務保證。 |

V0.6 Register 的「未交付時 NOT TESTABLE」可保留為 default artifact-status，但必須另有 artifact validity、evidence status、operation status 與 acceptance status 四個分離欄位。否則 NOT TESTABLE 容易被錯用成萬用狀態，掩蓋已存在的矛盾或反證。

---

# 8. 最低必要補強（不代替政策裁決）

1. **Normative Artifact Schema Index：** 每個 artifact 增加 artifact_id/version、owner/authority slot、issuer/delegation reference、canonical identity、required fields、consumer set、schema version、status/failure semantics。
2. **RC-21 Accounting Ontology：** 定義 resource dimensions、charge ownership、overlap/shared reference、aggregate scope/window、peak/cumulative、in-flight/transient/retained、meter root/self-cost。
3. **RC-21 Failure Model：** 定義 fault model/version、dependency graph completeness、independence predicate、common-cause disclosure、reset epoch、terminal marker、ack level、recovery authority。
4. **RC-21 Assertion Coverage Binding：** 定義 authority chain、policy freshness/revocation、required event set digest、event schema version、missing/gap/drop→PASS/FAIL/UNVERIFIABLE mapping。
5. **RC-21 Causal Edge Grammar：** 定義 parent/context identity、edge type、generation、fork/reuse、handoff、cross-domain proof、reset/recovery 與 missing edge outcome。
6. **RC-16 Global Conservation Oracle：** 定義 budget dimension/unit、scope、multi-generation ownership graph、linearization、amount arithmetic、partial consume/commit/release/remainder relation。
7. **RC-16 Crash Matrix Completion：** 列出必要故障組合及 operation/reservation/evidence/retry 的獨立結果；指定 IN_DOUBT recovery authority。
8. **RC-17 Tuple Identity：** 定義 canonical tuple schema/identity、required/conditional fields、tuple digest/issuer slot、writer invocation binding 與 captured bytes proof。
9. **RC-17 Applicability Record：** 定義 suite/profile/build/runtime/config coverage、excluded dimensions、result freshness/revocation、equivalence authority slot。
10. **Cross-RC Binding Matrix：** 將 subject/capture、policy/authority、reservation/operation、event/causal context、suite/result、writer invocation、evidence package 以同一 identity graph 連接。
11. **Status Algebra：** 分離 artifact validity、claim/evidence status、operation outcome、acceptance decision；定義 NOT TESTABLE、UNKNOWN、UNVERIFIABLE、STALE、REVOKED、IN_DOUBT、REJECT、FAIL、HOLD 的轉移與優先級。
12. **RC-18/19/20/22 補齊：** 不應只在 Register 中列名稱；每一 artifact 必須補 required fields、identity/authority、edge/transition semantics、failure result、evidence class 與 consumer binding。

本席不指定 resource values、failure-domain implementation、reservation primitive、capture subject model、issuer/root/registry owner、digest grammar、equivalence predicate 或 validation priority。

---

# 9. 最終判定

| 審查主題 | 判定 |
|---|---|
| RC-21 Observer Component Register | PARTIAL |
| RC-21 Aggregate Cost Envelope | PARTIAL |
| RC-21 Failure-Domain/Loss Matrix | PARTIAL |
| RC-21 Assertion-to-Event Coverage | PARTIAL |
| RC-21 Causal Context Contract | PARTIAL |
| RC-16 Reservation Transition Table | PARTIAL |
| RC-16 Ownership Conservation | PARTIAL |
| RC-16 Partial Consumption Ledger | PARTIAL |
| RC-16 Crash/Side-Effect Matrix | PARTIAL |
| RC-16 Idempotency/Parent-Child Lifecycle | PARTIAL |
| RC-17 Execution Tuple Schema | PARTIAL |
| RC-17 Capture Lifetime Contract | PARTIAL |
| RC-17 Conformance Applicability Matrix | PARTIAL |
| RC-18 Normative Artifacts | UNVERIFIABLE |
| RC-19 Global Identity/Subject/Delegation Artifacts | UNVERIFIABLE |
| RC-20 Root/Freshness/Attestation/Digest Artifacts | UNVERIFIABLE |
| RC-22 Global Graph/Dispatch/Evidence Artifacts | PARTIAL |
| Global Cross-RC Binding | PARTIAL |
| Evidence & E3 Boundary | PARTIAL |
| NOT TESTABLE as sole missing-artifact status | DISAGREE；須分離 validity/evidence/operation/acceptance status |

**第六輪本席結論：AGREE 方向；PARTIAL 規範閉合；DESIGN DRAFT / REVIEW REQUIRED / NOT ACCEPTED。**

核心結論：

> Aggregate cost 必須有 accounting algebra；component register 的欄位完整，不等於總量可計算。

> Loss independence 必須相對於明確 fault model 證明；不同 queue/object 不構成獨立性的證明。

> 未交付可以是 NOT TESTABLE；已交付但矛盾則應 REJECT；證據不足是 UNKNOWN/UNVERIFIABLE；副作用不明是 IN_DOUBT。這些狀態不能折疊。

> Preflight tuple 必須證明 writer 讀到相同 captured bytes，而非只證明 handle、label 或 generation 欄位相同。

## Scope compliance

- 依第六輪命令主審 RC-21、RC-16、RC-17，並檢查其與 Global Identity/Trust/Evidence 的直接交互。
- 對本席範圍內每個 normative artifact 給出 AGREE/PARTIAL/DISAGREE/UNVERIFIABLE。
- 提出 8 項具體反例／排除條件；每項列 fixture、oracle、false-positive risk、SOURCE/RUNNER/HOST 與 NOT TESTABLE 條件。
- 檢查 aggregate cost 重複計帳／漏計、meter self-cost recursion、failure-domain common cause、loss reset/ack、caller criticality spoof、multi-generation ownership、partial consumption 與 captured-reference mutation。
- 明確判斷 NOT TESTABLE 不足以作為唯一 failure status，提出 REJECT/UNKNOWN/HOLD/IN_DOUBT/STALE/REVOKED 等分離映射。
- 未重做全面審查；未執行工程 source、Runner、benchmark、Host 或 E3 測試。
- 未讀取或引用 ZERO/GODHUNTER 第六輪未交付報告。
- 未修改 LIHUOAISYS MAIN、PR #185/#186、他席 branch 或工程 source。
- 未 merge/deploy/Core/Host integration；未關閉 Issue/PR。
- 未選擇 resource values、observer channel、reservation primitive、capture model、issuer/root/registry owner、digest grammar、equivalence authority 或 validation priority。
- 未建立 normative vectors。
- 所有反例均為契約分析，不是已觀察的實作漏洞。

**End of PARALLAX Repair Contract V0.6 Targeted Review 001.**