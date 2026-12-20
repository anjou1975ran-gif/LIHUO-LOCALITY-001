# PARALLAX_REPAIR_CONTRACT_V07_TARGETED_REVIEW_001

**席位：** LH-N-120｜烈焰妖瞳 PARALLAX  
**基準：** LIHUOAISYS Issue #161 Comment 7884194754（Repair Contract V0.7）  
**前輪：** PARALLAX_REPAIR_CONTRACT_V06_TARGETED_REVIEW_001  
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**範圍：** RC-21 Resource Dimension / Aggregate Accounting / Loss Epoch / Criticality Binding；RC-16 Multi-generation Ownership / Multi-dimensional Consumption / Cross-contract Charge；RC-17 Writer Read Proof / Conformance Applicability。  
**方法：** 契約層反例推演、身份關係檢查與 oracle 可判定性審查。未執行工程 source tests、Runner、benchmark、Host 或 E3；未閱讀或引用他席第七輪報告。

---

# 0. Executive verdict

**V0.7：AGREE 方向；SUBSTANTIAL IMPROVEMENT；PARTIAL CLOSURE；DESIGN DRAFT / DECISIONS OPEN / REVIEW REQUIRED / NOT ACCEPTED。**

V0.7 對第六輪多項發現作出直接回應，尤其：
- 以 immutable Normative Artifact Envelope 分離文件存在、提交、授權接受、生效與撤銷；
- 將 readiness status 與 runtime/input/evidence disposition 分層；
- 引入 typed global identity reference；
- 要求 Resource Dimension Register、charge ownership、overlap rule、meter root/self-cost；
- 要求 loss epoch lifecycle 與 fault model；
- 將 RC-16 ownership conservation 擴至任意深度 parent-child graph；
- 明確規定 committed=0 不代表 consumed=0；
- 要求 RC-16/RC-21 共用 operation/accounting identity；
- 要求 RC-17 writer read proof、capture lifecycle 與 loaded artifact identity；
- 對 RC-19/20/22 補入 trust graph、root lifecycle、derived graph completeness、unknown-field handling、dispatch 與 evidence matrix。

這些是實質進步，不只是文字重述第六輪意見。

但本輪仍判定 PARTIAL，原因是 V0.7 多處使用「必須定義」「必須交付」「唯一行為」作為要求，尚未把要求本身展開成足以拒絕相互矛盾實例的 schema、transition relation、typed edge、measurement proof 與 result oracle。主要缺口：

1. **Resource Dimension Register 尚未定義維度之間可否轉換、同一維度的計量範圍與 charge ownership 變更的原子性。** Peak/stock/flow/cumulative 被列為語義類型，但同一操作跨 interval、dimension 與 component 的唯一 aggregation 仍有歧義。
2. **Cross-contract accounting identity 只要求引用同一 operation/accounting identity，尚未規定一筆實際成本如何在 reservation ledger 與 observer envelope 之間唯一入帳、移轉、對帳及結清。** 相同 operation identity 不等於相同 charge identity。
3. **Loss epoch acknowledgement 尚未定義多 consumer、部分 ack、ack durability、ack scope 與 terminal marker completion predicate。**
4. **Criticality binding 已限制 caller 不能授權 criticality，但未定義 authority delegation chain 的有效時間點、policy revocation race、event schema migration 與缺失事件的完整 runtime disposition。**
5. **RC-16 任意深度 conservation 仍缺全圖 concurrent linearization、parent close 與 child in-flight operation 的裁決，以及跨維度 rounding/overflow/settlement 的規範語義。**
6. **RC-17 writer read proof 尚未定義 proof producer、attester trust、read-time byte identity、TOCTOU window 與 writer 真正使用該 bytes 的證據關係。** Writer 自述或相同 handle 不足以構成獨立證明。
7. **Conformance applicability 雖要求 loaded artifact identity，仍未定義 runtime late binding、effective config closure、dependency mutation、result freshness 與 preflight-to-invocation 的原子綁定。**

本席提出 11 項具體反例／可驗證排除條件。全部是契約分析，不是已觀察的實作漏洞。

---

# 1. V0.7 對 V0.6 Findings 的處理狀態

| V0.6 finding | V0.7 回應 | 本輪判定 |
|---|---|---|
| Aggregate accounting algebra 缺失 | Resource Dimension Register、charge ownership、overlap/union、meter root/self-cost | PARTIAL：仍缺 dimension conversion/interval semantics 與 charge settlement transaction。 |
| Loss path independence 無 fault model | fault_model_id/version、dependency graph、covered/excluded fault set | PARTIAL：fault set completeness、evidence sufficiency 與多 consumer ack predicate 未定。 |
| Loss reset/ack lifecycle 不完整 | loss epoch transition table、terminal marker、durability、ack/reset/recovery | PARTIAL：ack scope、consumer set、durable receipt 與 reset eligibility 未定。 |
| Caller criticality spoof / stale policy | caller hint only、immutable policy identity、authority delegation、freshness/revocation | PARTIAL：delegation validity point、revocation race 與 missing-event mapping 未閉合。 |
| Multi-generation ownership | 任意深度 graph、single spend authority、nested split、concurrent transfer 等要求 | PARTIAL：未給 global linearization 與 parent-close/in-flight transition oracle。 |
| Multi-dimensional consumption | reserved/consumed/committed/released/in-flight/remainder 分維度記錄 | PARTIAL：dimension-specific arithmetic、rounding/overflow、peak vs cumulative settlement 未定。 |
| Cross-RC double/missed accounting | shared operation/accounting identity、typed relationship | PARTIAL：operation identity 不足以唯一識別 charge record 與 ledger transfer。 |
| Capture handle vs bytes | writer read proof、capture lifecycle、禁止 mutable source re-dereference | PARTIAL：proof construction/attestation、read-time identity 與 TOCTOU closure 未定。 |
| Conformance label / build mismatch | suite/profile/runtime/config、loaded artifact identity、freshness/revocation | PARTIAL：effective runtime closure 與 late-binding dependencies 尚無唯一 oracle。 |

---

# 2. RC-21｜Resource Dimension / Aggregate Accounting

**整體判定：PARTIAL。**

V0.7 已將 dimension ID、unit、scope、peak/cumulative/stock/flow、interval、conversion rule、charge owner、overlap rule、shared work、settlement、counter saturation 與 missing measurement 提升為明確要求。仍須將「必須定義」轉成一致可執行的欄位與狀態關係。

## V7-P01｜同一 dimension 的 unit conversion 與 interval 不一致，造成 aggregate 假等價

**反例：** Component A 以 bytes/second 記錄 flow；Component B 以 interval bytes 記錄 cumulative transfer；Component C 以 retained bytes 記錄 stock。三者均使用同一 dimension ID 或可轉換單位，但 accounting interval 不同。若 conversion rule 未綁 interval、sampling boundary 與 missing interval semantics，兩份合法 envelope 可能得出不同 aggregate；若把 flow、stock、cumulative 混為同一總量，更可能形成量綱正確但語義錯誤的加總。

- **Fixture：** 同一 workload 跨兩個 accounting intervals；同時注入 burst、retained backlog、queue drain、sampling gap 與 unit conversion；產生 per-stage flow、cumulative 與 stock readings。
- **Oracle：** dimension_id/version、unit、quantity_semantics、interval_start/end、sampling_boundary、conversion_rule_id/version、source_measurement_id、missing_interval_state、aggregation_operator、aggregate_result。
- **False-positive risk：** 同一 dimension 可有合法單位換算；不同語義的 flow/stock 也可同時被監測。錯誤在於未明示換算和 aggregation operator，而非單純使用不同單位。
- **SOURCE：** 檢查 dimension registry reference、conversion rule binding、interval normalization 與 aggregation code。
- **RUNNER：** 固定 trace 測試單位轉換、時間窗錯位、burst/retention/drain 與缺測 interval。
- **HOST：** 實際計量器 sampling jitter、counter wrap、scheduler delay 與 Host resource telemetry 需 Host evidence。
- **NOT TESTABLE：** 未交付 quantity semantics、interval alignment、conversion rule authority 與 missing interval behavior 時，不得宣稱 aggregate 可比較或有界。

## V7-P02｜同一 accounting operation 的 charge owner 移轉非原子，導致 double charge 或 gap

**反例：** RC-21 observer charge 最初歸 component A；工作交接後改由 component B 負責；RC-16 reservation 同時對同一 operation 記錄消耗。若 charge ownership transfer 與 ledger settlement 不是可驗證的原子關係，可能短暫同時存在 A/B 兩筆有效 charge，也可能在 A 已釋出、B 尚未接手時出現無 owner 窗口。V0.7 要求 charge transfer 與 settlement，但尚未定義 transfer state machine 與唯一線性化點。

- **Fixture：** 在 A→B charge transfer 的 prepare/commit/ack 各窗口 crash；同時觸發 RC-16 reservation settlement、retry、duplicate observer event 與 process restart。
- **Oracle：** accounting_operation_id、charge_id、resource_dimension、charge_owner_before/after、transfer_id、transfer_generation、transfer_state、reservation_ledger_ref、observer_envelope_ref、settlement_id、linearization_point、duplicate_or_gap_result。
- **False-positive risk：** 同一 charge 可有多個 read-only evidence reference；不能把多個 references 當成多筆 charge。跨維度的不同 charge 也可同屬一個 operation。
- **SOURCE：** 檢查 charge identity uniqueness、transfer transaction、retry idempotency 與兩套帳本的引用關係。
- **RUNNER：** 注入 transfer crash、重複事件、並發 settlement、舊 generation replay，檢查恰有一個有效 owner。
- **HOST：** 若帳本跨 process/replica 或外部 durable store，transfer atomicity 與 restart persistence 需 Host evidence。
- **NOT TESTABLE：** 未定義 charge_id、ownership transfer state、linearization point、settlement authority 與跨帳本 reconciliation oracle 時，不能宣稱避免重複或漏帳。

## V7-P03｜Meter root 已聲明，但根成本與 missing/saturated measurement 的結果仍可被隱藏

**反例：** Meter root 自身成本有硬上界或 measured envelope，但量測本身在 counter saturation、sampling loss 或 telemetry channel failure 時停止更新。若 aggregate 只接受最後一筆有效值，或把缺測當作零，表面仍可能落在 envelope 內。V0.7 要求明示 root cost、counter saturation、missing measurement 的唯一行為，但沒有直接規定任何缺測都必須使受影響 aggregate 變成 UNKNOWN/UNVERIFIABLE 或其他非 ACCEPT 狀態。

- **Fixture：** 使 meter counter 到達 saturation；切斷 telemetry channel；製造 sampling gap；同時維持真實 resource consumption 增長；檢查 aggregate output 與 acceptance disposition。
- **Oracle：** meter_root_id/version、counter_epoch、saturation_flag、last_valid_sample、sample_sequence_gap、measurement_loss_count、root_cost_bound/evidence、aggregate_completeness、missing_measurement_disposition。
- **False-positive risk：** 有明確硬上界的 counter 可合法飽和；只要飽和被顯式表示且仍可證明 envelope，不應一概拒絕所有 saturation。
- **SOURCE：** 檢查 overflow/saturation handling、gap propagation 與 aggregate completeness gate。
- **RUNNER：** 模擬 counter wrap/saturation、sampling loss、meter disabled 與 delayed flush。
- **HOST：** 實際 meter overhead、telemetry pipeline loss、hardware counter semantics 需 Host evidence。
- **NOT TESTABLE：** 未定義 saturation/loss 的 completeness semantics、root cost evidence 與 missing measurement mapping 時，不能宣稱 total observer cost bounded。

---

# 3. RC-21｜Loss Epoch Lifecycle / Criticality Binding

**整體判定：PARTIAL。**

## V7-P04｜多 consumer 的部分 ACK 被誤當成 epoch terminal acknowledgement

**反例：** 同一 loss terminal marker 被送到 Consumer A、B、C。A 與 B 已 ack，C 暫時離線；某實作按「已收到 acknowledgement」清除 epoch，另一實作要求所有 required consumers 均 ack。兩者都可能符合 V0.7「consumer acknowledgement」文字，卻產生不同 loss completeness 結果。若 consumer set 本身可在 epoch 中途變更，還會產生舊 epoch 未完成但被新配置視為已完成的情況。

- **Fixture：** 固定 epoch marker；對多 consumer 注入 ack、duplicate ack、late join、consumer removal、offline/restart、ack receipt loss 與 reset。
- **Oracle：** loss_epoch_id、terminal_marker_id、required_consumer_set_digest、consumer_id、ack_scope、ack_receipt_id、ack_durability、ack_generation、consumer_set_version、epoch_terminal_predicate、reset_eligibility。
- **False-positive risk：** 某些系統可合法定義單一 authoritative consumer 或明確 quorum；不應預設必須所有消費者 ACK，但 quorum/唯一 consumer 必須由有效 policy 明示。
- **SOURCE：** 檢查 required consumer set binding、ack aggregation 與 reset guard。
- **RUNNER：** 測試部分 ack、重複 ack、離線 consumer、epoch reset/restart 及 consumer set 版本切換。
- **HOST：** 外部 consumer receipt、durable queue、跨 process restart 的 ack persistence 需 Host evidence。
- **NOT TESTABLE：** 未交付 consumer set authority/version、ack level、terminal predicate 與 reset eligibility oracle 時，不能宣稱 loss epoch 已完整結束。

## V7-P05｜Policy revocation 與 event emission 競態，criticality 使用舊 policy 卻被新 policy 驗證

**反例：** Operation 開始時 policy P1 有效，criticality authority 依 P1 判定 required event set；operation 尚未完成時 P1 被撤銷並由 P2 取代。Event producer、observer、assertion evaluator 可能分別使用 P1/P2；若只要求綁定同一 immutable policy identity，卻未定義 operation 的 policy snapshot point 與 revocation 生效邊界，可能在同一 assertion 中混合兩個 policy version。

- **Fixture：** operation start、criticality decision、event emission、assertion evaluation 之間插入 policy supersession/revocation；重播舊 event 並以 P2 評估。
- **Oracle：** operation_id、policy_id/version/digest、authority/delegation identity、policy_effective_interval、revocation_event_id/time、policy_snapshot_point、event_policy_ref、assertion_policy_ref、mixed_version_flag、final_disposition。
- **False-positive risk：** 已開始的 operation 可依明確 grandfathering policy 繼續使用舊版；不能把所有 revocation 後的舊版引用都判錯。必須由生效時間及適用範圍決定。
- **SOURCE：** 檢查 policy snapshot binding、revocation lookup、event/assertion policy equality 與 fallback path。
- **RUNNER：** 測試 revocation timing、stale policy replay、event schema migration 與跨版本混用。
- **HOST：** 若 policy registry/freshness 由外部服務提供，需 Host evidence 證明取得的是有效快照。
- **NOT TESTABLE：** 未定義 policy snapshot point、revocation effective semantics、operation grandfathering 與混版結果時，不得宣稱 criticality/event coverage 完整。

## V7-P06｜「缺失必要事件不得 PASS」仍未唯一決定 UNKNOWN、UNVERIFIABLE 或 REJECT

**反例：** Required event 缺失，原因可能是 producer 明確拒絕 emit、transport loss 已有 terminal marker、evidence store 尚未同步、或 consumer 無法讀取。V0.7 已禁止依賴該事件的 assertion PASS，但仍允許不同 runtime disposition：明確違規應 REJECT；證據缺失可能 UNVERIFIABLE；狀態不明可能 UNKNOWN；loss 尚未 ack 可能 HOLD。若 Readiness-to-Runtime Mapping 未具體化，consumer 仍可能各自選擇。

- **Fixture：** 對同一 required event 分別注入 producer omission、sequence gap、loss marker pending、evidence store unavailable、event schema mismatch、explicit policy violation。
- **Oracle：** assertion_id/version、required_event_set_digest、event_presence、producer_outcome、loss_epoch_ref、causal_parent_ref、evidence_integrity、policy_violation_flag、runtime_disposition、mapping_version。
- **False-positive risk：** 非關鍵或不適用事件不應被當成 required event；需使用有效 required-event set，不可僅憑 event name 判定。
- **SOURCE：** 檢查缺失事件到 disposition 的 mapping 是否依已接受 policy 執行。
- **RUNNER：** 測試各種 omission/loss/schema/evidence failure 是否得到不同且穩定的結果。
- **HOST：** 外部 event broker、evidence store 與 consumer outage 需要 Host/integration evidence。
- **NOT TESTABLE：** Readiness-to-Runtime Mapping 未交付或沒有 required event-specific result row 時，該 assertion path 不可 ACCEPT。

---

# 4. RC-16｜Multi-generation Ownership / Multi-dimensional Consumption / Cross-contract Charge

**整體判定：PARTIAL。**

V0.7 的三項核心原則值得肯定：任意深度 conservation、每份額度同時只有一個有效 spend authority、committed=0 不代表 consumed=0。尚缺的是可在並發與 crash 下唯一判定的狀態轉移。

## V7-P07｜Parent close 與 child in-flight operation 競態，產生無 owner 或雙 spend authority

**反例：** Parent P 將額度分給 Child C；C 已發起 operation O，但 O 尚未完成 commit/settlement。P 同時執行 close，並嘗試回收 C 的 remainder。若 C 的 in-flight amount 尚未從 remainder 分離，可能發生 P 回收後 O 仍使用舊 token；另一實作則等待 O 結束。V0.7 要求定義 parent close 與 child in-flight operation，但尚未指定唯一 transition ordering 與 recovery outcome。

- **Fixture：** P→C→G 任意深度；在 child operation reserve/consume/commit/release 的各窗口並發 parent close、child close、transfer、restart 與 stale token replay。
- **Oracle：** reservation_id、ownership_token/epoch、parent_id、child_id、generation、in_flight_operation_set、reserved/consumed/remainder、close_request_id、close_linearization_point、valid_spend_authority、stale_replay_result。
- **False-positive risk：** parent close 可以合法等待 child drain，或將未使用額度轉移至明確 successor；不應預設 close 必須立即拒絕。
- **SOURCE：** 檢查 parent/child lifecycle state machine、token invalidation、in-flight tracking 與 close guard。
- **RUNNER：** 以並發排程、crash/restart 與 stale generation replay 測試 global single-owner invariant。
- **HOST：** 多 process/replica 的 ownership serialization、durable close state 與 failover 需 Host evidence。
- **NOT TESTABLE：** 未定義 close/in-flight ordering、transfer linearization、token invalidation 與 crash recovery mapping 時，不能宣稱任意深度 conservation。

## V7-P08｜多維度 consumption 的 peak capacity 與 cumulative debit 被錯誤共用 remainder 算式

**反例：** 一個 reservation 同時含 CPU work（累積量）、memory peak（容量上限）、I/O bytes（累積流量）及 concurrency slots（瞬時佔用）。operation 完成後 memory peak 可以釋放，CPU work/I/O bytes 卻不可回補；若以同一 scalar 算式套用所有 dimensions，可能錯誤釋放已消耗成本，或永久扣住可釋放容量。V0.7 要求各 dimension 分別記錄，但尚未規定每類 quantity 的 settlement operator。

- **Fixture：** 混合 cumulative/peak/stock/flow dimensions；注入 memory peak 上升後下降、CPU work 已完成、I/O 部分成功、concurrency slot release，再於 settlement/restart 時重播。
- **Oracle：** dimension_id/version、quantity_semantics、unit、reservation_amount、observed_peak、cumulative_consumed、committed、released_capacity、irreversible_debit、remaining_capacity、settlement_operator_id/version。
- **False-positive risk：** 部分 dimension 可同時有 capacity limit 與 cumulative usage；應允許多欄位描述不同語義，不能將其壓成單一值。
- **SOURCE：** 檢查 dimension-specific arithmetic、release/refund 分支與 overflow/rounding handling。
- **RUNNER：** 測試 peak drop、cumulative debit、partial I/O、slot release、retry 與 crash。
- **HOST：** 實際 memory peak、CPU accounting、I/O completion 及 scheduler concurrency evidence 需 Host。
- **NOT TESTABLE：** RC-16 ledger 未引用 Resource Dimension Register 的精確 version/semantics，或 settlement operator 未定義時，不能驗證 multi-dimensional conservation。

## V7-P09｜共用 operation/accounting identity 仍不足以阻止跨帳本重複扣帳

**反例：** 同一 operation O 產生一筆 CPU cost 與一筆 observer instrumentation cost；RC-16 reservation ledger 將 O 的整體 resource usage 扣一次，RC-21 observer envelope 又把 component charge 記一次。兩者共享 accounting_operation_id，卻可能是同一成本的兩個 view，也可能是兩個不同 dimension 的真實成本。若只以 operation identity 關聯而沒有 canonical charge identity/lineage，既不能判斷重複，也不能證明各自有獨立成本。

- **Fixture：** 一個 operation 產生多 component、多 dimension、shared work、meter overhead 與 reservation settlement；在兩帳本分別寫入、重試、轉移 owner、reconcile、rollback。
- **Oracle：** accounting_operation_id、canonical_charge_id、charge_lineage_id、dimension_id/unit、charge_owner、source_component、reservation_debit_ref、observer_charge_ref、shared_charge_ref、settlement_state、duplicate_charge_flag、unattributed_cost_flag。
- **False-positive risk：** 同一 operation 內多個真實成本應允許多筆 charge；相同 operation ID 不代表成本相同。相同 charge 的多份 evidence reference 則不應重複計價。
- **SOURCE：** 檢查 canonical charge identity、ledger adapters、cross-contract mapping 與 dedup/reconciliation rules。
- **RUNNER：** 測試 duplicate delivery、multi-component charge、owner transfer、ledger retry、partial settlement 與 orphan charge。
- **HOST：** 外部 billing/allocator/telemetry 來源的實際 cost attribution 需 Host/integration evidence。
- **NOT TESTABLE：** 未定義 canonical_charge_id、charge lineage、cross-ledger reconciliation 與 settlement authority 時，不能宣稱 RC-16/RC-21 無 double count 或 omission。

---

# 5. RC-17｜Writer Read Proof / Conformance Applicability

**整體判定：PARTIAL。**

V0.7 已將「相同 handle 不等於相同 bytes」提升為 writer read proof 要求，並要求 capture lifecycle 與 loaded artifact identity。這是必要進展；但 proof 如何取得、由誰信任，以及 preflight 與實際 writer read 之間如何原子綁定，仍待定義。

## V7-P10｜Writer 自述 read proof，但實際讀取路徑在 proof 後改變

**反例：** Writer 在 preflight 後回報 captured bytes identity 正確；隨後透過 mutable alias、COW detach、shared-memory remap 或 lazy re-open 讀取另一份 backing bytes。若 read proof 只是 writer 自行提交的 metadata，或在讀取前而非實際 read point 取得，仍不能證明輸出由 preflight capture 產生。

- **Fixture：** capture/freeze/preflight 後，在 writer invocation、actual read、encode/write 之間插入 alias mutation、COW、remap、lazy source re-open 與 concurrent mutation。
- **Oracle：** capture_id/generation、content_identity、backing_store_epoch、writer_invocation_id、actual_read_timestamp/sequence、read_path_identity、read_bytes_identity、attester_id/authority、proof_binding、output_digest、mutation_window、proof_verification_result。
- **False-positive risk：** immutable/pinned storage、copy-on-write snapshot 或可信 content-addressed object 可合法共用 reference；必須證明其不可變性及 read-path binding，不能僅因 reference 相同就判定安全。
- **SOURCE：** 檢查 writer 是否只讀 captured handle、是否存在 lazy re-open、proof 是否與實際 read call 綁定。
- **RUNNER：** 測試 mutable alias、COW、shared-memory remap、writer reread、read/proof 時序及 output digest 關聯。
- **HOST：** native buffer pinning、DMA、shared memory、filesystem/object store consistency 與可信 attestation 需 Host evidence。
- **NOT TESTABLE：** 未定義 proof producer/attester authority、actual read point、read bytes identity 與 output lineage 時，不能宣稱 writer 使用 preflight captured bytes。

## V7-P11｜Loaded artifact identity 固定，但 runtime late binding/config mutation 使實際 conformance subject 改變

**反例：** Preflight 綁定 implementation/build/runtime/config 與 loaded artifact digest；writer invocation 時，plugin、dynamic library、model/config include、environment variable、runtime feature flag 或 dependency resolver 在啟動後載入另一版本。頂層 artifact digest 沒變，但實際 execution closure 已改變。若 applicability record 沒有定義 transitive loaded dependency closure 與 effective configuration snapshot，仍可能錯誤沿用舊 PASS。

- **Fixture：** preflight 後改變 dynamic dependency、late-bound plugin、environment/config include、runtime feature flag、loader path 或 dependency registry；再執行同一 writer invocation。
- **Oracle：** applicability_record_id/version、suite_id/digest、profile/spec_id/digest、implementation/build_id、loaded_artifact_set_digest、runtime_id/version、effective_config_digest、dependency_closure_digest、late_binding_event、preflight_snapshot_id、invocation_snapshot_id、freshness/revocation_status。
- **False-positive risk：** 有些 runtime dynamic loading 是規範允許且可安全納入 applicability closure；不應一概禁止動態依賴。關鍵是實際載入集合與有效設定必須被納入同一 conformance claim。
- **SOURCE：** 檢查 preflight tuple 是否綁定 effective config 與 dependency closure、writer invocation 是否重新解析依賴。
- **RUNNER：** 測試 dependency mutation、late binding、config include change、feature flag change 與 stale conformance result。
- **HOST：** OS loader、package store、runtime plugin registry、外部 config service 的實際載入狀態需 Host evidence。
- **NOT TESTABLE：** 未定義 loaded dependency closure、effective config snapshot、invocation binding 與 result freshness/revocation 時，不能宣稱 conformance result 適用於該次 writer invocation。

---

# 6. 跨模組關係審查

## 6.1 Dimension identity 必須被 RC-16 與 RC-21 同時引用

V0.7 已要求 RC-16/RC-21 共用 accounting identity，但還應要求兩邊引用同一 Resource Dimension Register 的 exact artifact identity/version/digest。否則 RC-16 可用 memory_bytes 的一種語義，RC-21 使用同名但不同 scope/interval 的語義，字串相同仍不相等。

## 6.2 Operation identity 與 charge identity 必須分開

一個 operation 可以產生多個 charge；同一 charge 也可以被多個帳本、報告與 evidence references 引用。應區分：
- accounting_operation_id：事件／工作單位；
- canonical_charge_id：唯一成本項；
- charge_lineage_id：ownership transfer、split/merge 或 settlement 的追溯鏈；
- evidence_reference_id：證據引用，不創造新成本。

若只要求同一 operation/accounting identity，仍無法區分多個真實成本與同一成本重複入帳。

## 6.3 Loss epoch 與 causal context 必須相互綁定

Loss marker 若只綁 epoch/sequence，卻不綁 event causal parent、assertion identity、consumer set version，則 assertion evaluator 可能把新 epoch 的 ack 當成舊 epoch 的完成證據。需明確 typed reference 與 generation boundary。

## 6.4 Writer read proof 必須進入 evidence graph

Writer read proof 不能只是 RC-17 tuple 中的一個欄位。它必須成為具 issuer/attester、scope、invocation、capture identity、read identity、output lineage 的 evidence artifact，並由 RC-22 Required-Evidence Matrix 明確要求相應 consumer。否則 proof 可能存在但不被 acceptance path 使用，或被錯誤 scope 的 evidence 替代。

---

# 7. 最低必要補強（不代替政策裁決）

1. **Resource Dimension Semantics：** 對每個 dimension 定義 quantity type、unit、scope、interval、peak/stock/flow/cumulative、conversion、aggregation operator、missing measurement 與 saturation semantics。
2. **Canonical Charge Identity：** 分離 operation_id、charge_id、charge_lineage_id、evidence_reference_id；定義唯一性、dedup、transfer、split/merge、settlement 與 cross-ledger reconciliation。
3. **Charge Transfer State Machine：** 定義 owner transfer prepare/commit/ack、generation、linearization、crash recovery、retry 與無 owner/雙 owner 的拒絕條件。
4. **Loss Consumer/Ack Contract：** 定義 required consumer set/version、ack scope、durability、terminal predicate、quorum/sole consumer authority、late consumer 與 reset eligibility。
5. **Policy Snapshot/Revocation Contract：** 定義 operation policy snapshot point、effective interval、revocation race、grandfathering、event schema version migration 與混版 disposition。
6. **Assertion Missing-Event Mapping：** 對 producer omission、sequence gap、loss pending、store unavailable、schema mismatch、explicit violation 分別定義 runtime disposition。
7. **Global Ownership Linearization：** 定義 parent close/child in-flight、nested split、concurrent transfer、stale token、restart 與 generation invalidation 的唯一 transition relation。
8. **Dimension-specific Reservation Settlement：** RC-16 必須引用 Resource Dimension Register exact version，為每類 quantity 定義 debit/release/refund/peak/cumulative arithmetic、rounding/overflow。
9. **Writer Read Proof Contract：** 定義 proof producer、attester authority、actual read point、read bytes identity、backing store epoch、output lineage、mutation window 與 verification procedure。
10. **Loaded Execution Closure：** 定義 dynamic dependencies、effective config、runtime features、plugin/loader state、preflight-to-invocation snapshot 與 freshness/revocation。
11. **Cross-RC Evidence Binding：** 將 loss epoch、assertion、operation、charge、reservation、capture、writer invocation、read proof、output digest 連入同一 typed evidence graph。
12. **Status Mapping Closure：** 對各項明確違規、缺證據、缺測、過期、撤銷、外部副作用不明及 policy race，提供版本化且有權接受的 Readiness-to-Runtime Mapping。

本席不指定 dimension values/units、fault model、ack quorum、reservation primitive、owner 人選、proof mechanism、attester/root authority、dynamic loading policy 或 validation priority。

---

# 8. 最終判定

| 審查主題 | 判定 |
|---|---|
| RC-21 Resource Dimension Register | PARTIAL |
| RC-21 Aggregate Accounting / Charge Ownership | PARTIAL |
| RC-21 Meter Root / Missing Measurement | PARTIAL |
| RC-21 Loss Epoch / Multi-consumer ACK | PARTIAL |
| RC-21 Criticality / Policy Snapshot / Revocation | PARTIAL |
| RC-16 Multi-generation Ownership | PARTIAL |
| RC-16 Parent Close / Child In-flight | PARTIAL |
| RC-16 Multi-dimensional Consumption | PARTIAL |
| RC-16 Cross-contract Charge Identity | PARTIAL |
| RC-17 Writer Read Proof | PARTIAL |
| RC-17 Capture Lifecycle / TOCTOU Closure | PARTIAL |
| RC-17 Conformance Applicability / Loaded Closure | PARTIAL |
| Cross-RC Dimension and Charge Identity | PARTIAL |
| Cross-RC Evidence Graph Binding | PARTIAL |
| V0.7 overall | **AGREE DIRECTION / SUBSTANTIAL IMPROVEMENT / PARTIAL CLOSURE / NOT ACCEPTED** |

**第七輪本席結論：V0.7 已把第六輪反例提升為具名規範要求；但尚未把所有要求轉成唯一可驗證的 schema、state transition 與 acceptance oracle。**

核心結論：

> 同一 operation identity 不等於同一 charge identity。必須分開工作單位、成本項、成本移轉鏈與證據引用，才能避免重複扣帳或漏帳。

> Loss epoch 的終止不是「曾收到 ACK」；必須由固定 consumer set、ack scope/durability 與 terminal predicate 判定。

> Writer read proof 必須證明實際 read point 的 bytes 與輸出 lineage，而非只證明 writer 宣稱使用某個 capture handle。

> Conformance applicability 必須涵蓋實際載入的 dependency closure 與 effective config；頂層 build label 或 digest 不足以證明執行主體未變。

## Scope compliance

- 依第七輪命令主審 RC-21 resource dimension/aggregate accounting/loss epoch/criticality binding；RC-16 multi-generation ownership/multi-dimensional consumption/cross-contract charge；RC-17 writer read proof/conformance applicability。
- 提出 11 項具體反例／可驗證排除條件；每項列 fixture、oracle、false-positive risk、SOURCE/RUNNER/HOST evidence class 與 NOT TESTABLE 條件。
- 檢查 resource unit/interval conversion、charge ownership transfer、meter saturation/missing measurement、多 consumer ACK、policy revocation race、missing-event disposition、parent close/in-flight、dimension-specific settlement、cross-ledger double charge、writer TOCTOU 與 runtime late binding。
- 檢查 cross-RC dimension identity、operation vs charge identity、loss epoch causal binding、writer proof evidence graph binding。
- 未執行工程 source tests、Runner、benchmark、Host 或 E3。
- 未修改工程 source、MAIN、PR #185/#186 或他席 branch。
- 未 merge/deploy/Core/Host integration；未關閉任何 Issue/PR。
- 未選擇 resource values/units、fault model、ack quorum、reservation primitive、owner 人選、proof mechanism、attester/root authority、dynamic loading policy 或 validation priority。
- 未建立 normative vectors。
- 未閱讀或引用 ZERO/GODHUNTER 第七輪未交付報告。
- 所有反例均為契約分析，不是已觀察的實作漏洞。

**End of PARALLAX Repair Contract V0.7 Targeted Review 001.**