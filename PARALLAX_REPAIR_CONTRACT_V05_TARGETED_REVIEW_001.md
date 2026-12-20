# PARALLAX_REPAIR_CONTRACT_V05_TARGETED_REVIEW_001

**席位：** LH-N-120｜烈焰妖瞳 PARALLAX  
**基準：** LIHUOAISYS Issue #161 Comment 7883859397（Repair Contract V0.5）  
**命令：** LIHUOAISYS Issue #161 Comment 7883861846  
**前輪：** PARALLAX_REPAIR_CONTRACT_V04_TARGETED_REVIEW_001  
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**範圍：** RC-21、RC-16、RC-17；Observer/Meter/Logger 自身成本與 causal evidence。  
**方法：** 契約層反例推演。未讀取或引用 ZERO/GODHUNTER 本輪報告；未執行 source、Runner、benchmark、Host 或 E3 測試。

---

# 0. Executive verdict

**V0.5：AGREE 方向；PARTIAL 可判定性；DESIGN DRAFT / REVIEW REQUIRED / NOT ACCEPTED。**

V0.5 明顯比 V0.4 完整，且已吸收本席前輪 V4-P01 至 V4-P07 的主要缺口：

- RC-21 拆分 generation、materialization、transport、retention、evidence-integrity 五類成本，否定 retained cap 等於 total-cost bound。
- Loss accounting 必須能在主要 event channel 失效時獨立表達；sampling、critical event、causal context 與 operation/evidence outcome 被納入。
- RC-16 要求完整 transition relation、parent-child ownership transfer、idempotent retry、crash/restart scope，並分離 reservation 與 operation side effect。
- RC-17 要求 captured immutable input、capture generation/content identity、encoder semantic closure、conformance evidence 與 preflight/writer binding。

但「已寫成契約義務」不等於「已形成唯一可判定契約」。目前四個關鍵缺口仍在：

1. **有限成本封閉不足：** 五類成本雖已列出，卻沒有每類 finite bound / measured envelope / UNKNOWN 的一致分類、計量責任與計量自身成本的 root boundary。Loss accounting 的獨立性與故障域仍未定義。
2. **Causal evidence 未閉合：** causal parent/context、sequence gap、sampling、consumer acknowledgement 被列為觀察項，但因果關係權威來源、跨 context propagation failure、ordering 與 terminal evidence state 尚未統一。
3. **RC-16 仍缺實際 transition relation：** V0.5 規定 transition table 應包含哪些欄位，卻沒有提供 normative table；partial consumption、cancel/in-flight side effect、crash recovery 仍有多種合理實作。
4. **RC-17 conformance 判準仍開放：** identity 清單有進步，但「足以證明語義等價」未裁決；capture reference 的穩定性、capture-to-writer lifecycle 與 conformance result applicability 尚未形成唯一 oracle。

V0.5 目前主要是 normative obligations checklist，尚非完整可執行的狀態／成本／證據契約。

---

# 1. V0.5 新增／改寫模組逐項判定

| 模組 | 判定 | 判斷 |
|---|---|---|
| RC-21 五類 Observer cost 分解 | AGREE | 分類完整；各類仍缺 finite bound/evidence class 判定規則。 |
| RC-21 pre-admission materialization | AGREE | 前置 transient cost 有上界或降級的方向正確；bounded admission oracle 未定。 |
| RC-21 independent loss accounting | PARTIAL | 獨立 bounded channel/state 正確；故障域、容量、遞迴成本、durability、consumer observability 未定。 |
| RC-21 sampling / critical events | PARTIAL | 禁止必要 safety events 無聲抽樣正確；criticality authority 與 assertion dependency 未定。 |
| RC-21 causal context / re-entry | PARTIAL | 涵蓋範圍擴大正確；跨 thread/async/IPC propagation、失敗降級及 ordering 未定。 |
| RC-21 operation/evidence separation | AGREE | 防止 observer failure 虛構 rollback；兩者組合 outcome 尚需狀態表。 |
| RC-16 complete transition relation | PARTIAL | 要求完整欄位，但沒有實際 normative transition table。 |
| RC-16 idempotent retry | PARTIAL | 區分 retry 與重複副作用正確；key scope、result retention、restart retry 未定。 |
| RC-16 parent-child transfer | PARTIAL | 單一 owner 原則正確；partial consumption、nested transfer、return/cancel race、parent close 未唯一化。 |
| RC-16 side-effect boundary | AGREE | 正確分離帳本、消耗、副作用、state commit、evidence；crash outcome mapping 未定。 |
| RC-16 restart/cross-process scope | AGREE | process-local 宣稱邊界正確；durable identity/recovery 契約未完成。 |
| RC-17 captured immutable subject | PARTIAL | generation/content identity、ABA、mutable alias 已納入；reference lifetime 與 writer reread prevention 未完整。 |
| RC-17 encoder semantic closure | PARTIAL | identity closure 清單合理；semantic equivalence normative rule 未定。 |
| RC-17 preflight/result/output binding | AGREE | 綁定方向正確；不可替換性與 mismatch oracle 未完整規範。 |
| RC-17 comparator charge | AGREE | bounded chunk 前扣帳／否則 measured envelope 方向正確；chunk boundary 仍需唯一化。 |

---

# 2. RC-21｜五類 Observer Cost 是否可量測且不遞迴

**判定：PARTIAL。**

「分別記錄」不等於「每一類已被 bounded、可測量且可獨立驗證」。至少應為每個 cost component 區分：

- **HARD_BOUNDED：** 有 finite bound、scope、unit、計量點及超限行為。
- **MEASURED_ENVELOPE：** 只能在指定 runtime/Host/Runner 測量，不得冒充所有環境的硬上界。
- **UNKNOWN / UNVERIFIABLE：** 無法觀察或證明時不得提升為 PASS。
- **NOT_APPLICABLE：** 必須有可審核理由，不得用來隱藏未測成本。

V0.5 承認 MEASURED_ENVELOPE/UNKNOWN，但未要求每個 cost component 標示上述 evidence class，也未定義五類合併成 total observer envelope 的規則。

| 成本 | V0.5 已要求 | 尚未封閉 |
|---|---|---|
| Generation | event decision、field extraction、sequence/counter | 每事件最大檢查量、counter contention、sequence source 成本及未產生事件的掃描成本。 |
| Materialization | record、format、stack/exception/payload copy | 欄位長度上界、lazy formatting、截斷前複製、transient peak、exception stack traversal。 |
| Transport | queue、lock、context switch、IPC、I/O、flush、backpressure | queue capacity、in-flight work、retry、timeout、flush amplification、external sink failure domain。 |
| Retention | buffer、index、eviction、sampling state | index/slack/in-flight accounting、allocator retention、eviction work、multi-sink aggregate。 |
| Evidence integrity | loss accounting、sequence gap、terminal marker、durable acknowledgement | loss channel 自身成本、故障域獨立性、ack semantics、restart persistence、ack loss/replay。 |

## V5-P01｜Loss channel 與主 channel 共用隱藏故障域

**反例：** 主事件 ring buffer 與「獨立」loss accounting channel 使用不同 queue object，但共用 allocator、lock、worker thread 或 sink。共同資源耗盡／死鎖／停止排程時，兩個通道同時失效。

- **Fixture：** 主 channel 滿載；注入共享 allocator exhaustion、共享 lock contention 或共同 worker stall；同時觸發關鍵 event drop。
- **Event oracle：** main_channel_state、loss_channel_state、shared_resource_id、loss_increment、loss_publish、consumer_ack、observer_degraded、causal_sequence。必須證明 loss 狀態可在主通道失效時抵達 consumer，且不依賴已耗盡的共同資源。
- **False-positive risk：** 兩通道共用唯讀 metadata 或底層 OS facility 不必然構成同一故障域；需測實際 failure dependency，不能只按物件數判定。
- **Evidence class：** SOURCE 可檢查依賴；RUNNER 可注入 allocator/lock/worker failure；Host 才能證明實際 scheduler、allocator、IPC/sink failure domain。
- **NOT TESTABLE：** 未定義 independent 的故障模型、共用資源範圍及 consumer acknowledgement 語義。

## V5-P02｜Loss accounting 自己產生無界成本或遞迴

**反例：** 每次 event drop 都建立 loss event；loss event 又觸發 observer generation、formatting、transport 與 drop；即使 loss channel 獨立，事件風暴仍可能使成本無界。

- **Fixture：** 主 channel 固定 full，連續觸發大量 drop；令 loss channel 接近容量上限，觀察是否逐筆 materialize/flush 或產生 recursive event。
- **Event oracle：** dropped_event_count、loss_update_count、loss_record_count、loss_channel_bytes、loss_work_units、recursion_depth、coalescing_state、terminal_incomplete、consumer_ack。必須證明 loss accounting 的每次更新成本及總工作量有界，或降級 UNKNOWN。
- **False-positive risk：** 合法 counter coalescing 可能令 loss record 少於 drop 數；應驗證計數完整性及飽和語義，而非要求一個 drop 對應一筆記錄。
- **Evidence class：** SOURCE + deterministic RUNNER；真實 memory/CPU/flush cost 為指定 Host/runtime evidence。
- **NOT TESTABLE：** 沒有 loss accounting bounded update rule、overflow/saturation semantics 及遞迴排除規則。

## V5-P03｜五類成本分開計量，合計仍有雙重計數或漏計

**反例：** 一筆 event 同時被計入 generation、materialization、transport，或 queue/in-flight bytes 未被任何 retention/transport budget 計入；各分類數字都有限，但 aggregate observer envelope 無法解讀。

- **Fixture：** 對同一 event 建立 trigger 至 consumer ack 的完整生命週期；注入 queue、formatting、copy、flush 與 drop；核對 per-category charge 與 aggregate。
- **Event oracle：** event_id、lifecycle_stage、cost_component、resource_unit、charge_owner、in_flight_bytes、retained_bytes、transient_peak、aggregate_charge、release/settlement。每個成本項須有唯一歸屬，或明確說明不同維度可重疊。
- **False-positive risk：** 同一操作同時消耗 CPU 與 bytes 是合法多維計量，不應誤判雙重計數；按 resource dimension 分帳。
- **Evidence class：** SOURCE + RUNNER；allocator/CPU/OS queue 真實總成本需 Host evidence。
- **NOT TESTABLE：** 未定義 resource dimensions、aggregate envelope、in-flight scope 與成本歸屬規則。

## V5-P04｜Critical event classification 依賴未驗證 assertion metadata

**反例：** 未驗證或錯誤 policy/assertion ID 將某 reservation transition 標成 non-critical；唯一違規事件因此落入 sampling window。

- **Fixture：** 以未驗證 assertion metadata 改變 event class；觸發唯一安全關鍵 transition，啟動 sampling。
- **Event oracle：** assertion_id、policy_artifact_identity、event_class_source、classification_authority、sampling_decision、required_event_set、evidence_status。
- **False-positive risk：** 合法低風險 telemetry sampling 不應自動判為證據失敗；必須對應具體 assertion 的必要事件集。
- **Evidence class：** SOURCE + RUNNER；policy/config provenance 若來自 Host/registry，需相應 evidence。
- **NOT TESTABLE：** critical event 分類來源、assertion dependency 與 policy identity 未裁決。

## V5-P05｜跨 async/thread context 的 causal parent 遺失或錯綁

**反例：** parent event 建立 async task，task 移交另一 thread；同時存在另一 parent；context token 遺失或重用，child event 沿用錯誤 parent。

- **Fixture：** 強制 async handoff、thread migration、context loss/token reuse，並交錯兩個 parent。
- **Event oracle：** event_id、parent_event_id、causal_context_id、context_generation、task/thread identity、handoff、propagation_success/failure、sequence_domain、evidence_status。
- **False-positive risk：** 不同 thread 事件可合法並行，不能以 timestamp 先後當因果；須區分 causal edge 與 wall-clock order。
- **Evidence class：** SOURCE + deterministic async/concurrent RUNNER；runtime scheduler/context propagation 與跨 process IPC 為 Host evidence。
- **NOT TESTABLE：** 未定義 causal context 唯一來源、generation、handoff failure 與 cross-domain ordering。

---

# 3. RC-16｜Lifecycle、Ownership Transfer、Partial Consumption 與 Crash Window

**判定：PARTIAL。**

V0.5 對完整 transition relation 的要求明確，但實際 transition relation 仍未寫出。不同實作者仍可對相同故障採取不同且看似符合條款的狀態處理。

## V5-P06｜Partial consumption 後 cancel/release 對 reservation remainder 的不同解讀

- **Fixture：** Parent reservation 100 units，child ownership 轉移 60；operation 實際消耗 20 後取消；同時 parent close 或另一 child request 發生。
- **Event oracle：** parent_id、child_id、generation、owned_before/after、consumed、committed、released、remaining、cancel_reason、linearization_sequence、operation_outcome。
- **False-positive risk：** 不同 resource units 的 consumed/committed 不可混為同一數字；CPU、I/O、bytes 的部分消耗不能簡化成單一 amount。
- **Evidence class：** SOURCE + concurrent RUNNER；process restart/durable ledger 為 Host evidence。
- **NOT TESTABLE：** 未定義 partial consumption accounting、child terminal state 及 unused remainder 歸屬規則。

## V5-P07｜帳本 transfer 成功，外部 side effect 先發生但尚未 durable commit

- **Fixture：** child reservation 已取得；operation 向外部 sink 寫入 side effect；在 external acknowledgement、ledger commit、evidence persistence 三者之間逐一 crash。
- **Event oracle：** reservation_transition_id、operation_id、external_request_id、external_effect_status、external_ack_id、ledger_commit_status、evidence_durable_status、recovery_decision。
- **False-positive risk：** 外部系統提供 idempotency key 時 retry 可能安全，但必須證明其 scope、retention 與 replay semantics。
- **Evidence class：** SOURCE 只能證明呼叫順序；RUNNER 可模擬 crash points；真實 external side effect、durability、ack 與 recovery 必須 Host/integration evidence。
- **NOT TESTABLE：** 未指定 external side-effect model、ack durability、recovery authority 及 IN_DOUBT resolution contract。

## V5-P08｜Idempotent retry 的既有結果在 restart 後消失或被錯誤重用

- **Fixture：** commit 成功，回覆抵達 caller 前遺失；process restart；caller 以同一 idempotency key retry；再以相同 key 但不同 payload/scope retry。
- **Event oracle：** idempotency_key、scope、reservation_generation、request_fingerprint、original_result_identity、durable_record_state、retry_result、side_effect_count。
- **False-positive risk：** 同一請求重送應回傳既有結果，不應再次執行；不同 payload 的 key collision 才是拒絕條件。
- **Evidence class：** SOURCE + RUNNER；durable storage/restart/replication 為 Host evidence。
- **NOT TESTABLE：** key namespace、fingerprint binding、retention period、restart durability 與 key reuse policy 未定。

## V5-P09｜Parent close 與 child in-flight side effect 競態

- **Fixture：** child operation 已通過 reservation check，但 side effect 尚未完成；parent close/cancel 同時執行；child 在 close 之後回報 commit。
- **Event oracle：** parent_state、child_state、ownership_generation、operation_started、side_effect_started/completed、parent_close_linearization、child_commit_linearization、final_outcome。
- **False-positive risk：** parent close 若定義為禁止新 child operation，不一定取消已開始 operation；不能混為同一 policy。
- **Evidence class：** SOURCE + deterministic concurrent RUNNER；跨 process ledger 需 Host evidence。
- **NOT TESTABLE：** parent close 對 in-flight child 語義、cancellation boundary、side-effect completion authority 未裁決。

## 3.1 RC-16 必須保留的結果分離

至少存在下列不同結果，不能折疊為單一 ABORTED/ROLLBACK：

- operation committed + evidence complete；
- operation committed + evidence incomplete；
- operation not committed + no external side effect；
- operation not committed + external side effect may have occurred；
- operation outcome unknown/in-doubt；
- ledger state unknown/in-doubt。

沒有 outcome mapping table，就不能把 rollback 當作副作用未發生的證明。

---

# 4. RC-17｜Encoder Semantic Closure 與 Preflight/Writer Binding

**判定：PARTIAL。**

V0.5 已正確區分 binary identity 與 normative semantic equivalence，並列出 profile artifact、encoder implementation/config、runtime/dependencies、Unicode/numeric/escaping、conformance suite/result。剩餘問題是定義何種證據足以讓不同實作在本次 operation 中視為語義等價。

## V5-P10｜Conformance PASS 不涵蓋實際 writer 的有效設定

- **Fixture：** Encoder build A 通過 suite；部署時以 runtime option、locale、feature flag 或 dependency override 啟動，實際有效配置 B；preflight 使用 A 的結果，writer 使用 B。
- **Event oracle：** spec_artifact_identity、encoder_build_identity、effective_config_identity、runtime/dependency_identity、suite_identity、conformance_result_identity、preflight_binding、writer_binding、output_digest/length。
- **False-positive risk：** 無關 build metadata 改變不應自動推翻語義等價；應驗 security-relevant effective config closure。
- **Evidence class：** SOURCE + multi-runtime RUNNER；部署有效設定與 runtime provenance 為 Host evidence。
- **NOT TESTABLE：** 未定義 effective configuration closure 與 conformance result applicability。

## V5-P11｜Conformance suite 與被驗證 profile 存在循環或錯配

- **Fixture：** suite 宣稱測試 profile P，但 expected vectors/normalization 由不同 profile 或未驗證 default profile 產生；或 suite 只驗 encoder A，preflight/writer 使用 B。
- **Event oracle：** profile_spec_identity、suite_artifact_identity、suite_profile_binding、expected_vector_provenance、encoder_under_test_identity、conformance_result_identity。
- **False-positive risk：** suite 可合法涵蓋多個 profile versions；應驗證明確 coverage mapping 與版本範圍，而非要求一對一。
- **Evidence class：** SOURCE 可檢查引用；RUNNER 可重播 suite；suite provenance/發布來源需 registry/release evidence。
- **NOT TESTABLE：** suite/profile coverage grammar、suite provenance 與版本適用範圍未裁決。

## V5-P12｜Captured reference 穩定，但 writer 在 preflight 後重新讀取 mutable backing store

- **Fixture：** capture 建立 reference/handle 與 generation；preflight 讀取 generation G；source/backing store 在 writer 前被替換或重用；writer 重新解參照同一 handle。
- **Event oracle：** capture_id、generation、content_identity、backing_store_epoch、preflight_read_identity、writer_read_identity、source_mutation、reference_reuse、output_identity。
- **False-positive risk：** immutable object 可安全共享 backing store；不能僅因 alias/reference 共用就判 mutable，須驗 mutation/reuse 是否能影響 captured bytes。
- **Evidence class：** SOURCE + RUNNER；native buffer、shared memory、external object store 等需 Host evidence。
- **NOT TESTABLE：** captured immutable bytes/reference 的 lifetime、ownership、pinning/copy-on-write 與 writer read contract 未定。

---

# 5. 不同實作者仍可能產生的安全語義分歧

1. Observer generation 成本上界是每事件、每 operation 還是全 session；transport 是否含 external sink；in-flight 是否計入 retention。
2. Loss independence 是不同 object、queue、worker、allocator、process 中哪一層的故障域獨立。
3. Loss acknowledgement 是 enqueue、write、flush、durable commit 還是 consumer receipt。
4. Causal ordering 是 per-thread sequence、global sequence 或 explicit parent edges；跨 process 失敗如何表達。
5. Critical event class 由 assertion、policy、observer schema 或 caller 標記；誰有權定義及變更。
6. Reservation partial commit 是否允許；remaining 回 parent、release、expire 還是保持 RESERVED。
7. Crash recovery 是否可查詢外部 sink；何時保留 IN_DOUBT。
8. Idempotency record 保留多久、何時回收、跨 restart/replica 是否同一 namespace。
9. Parent close 對已開始但未完成 child operation 是等待、取消、拒絕 commit 還是 IN_DOUBT。
10. Encoder semantic equivalence 的 suite coverage、簽發權與失效條件。
11. Capture identity 優先採 reference、copied bytes、content digest 或 generation tuple。
12. Preflight result 是一次性 token、可重用證明，還是特定 writer invocation 的授權。

本席不替權責者選擇機制或政策；上述未裁決時，相關保證不能宣稱唯一可判定。

---

# 6. 前輪反例追蹤（V0.4 → V0.5）

| 前輪反例 | V0.5 處理 | 本輪狀態 |
|---|---|---|
| V4-P01 pre-admission materialization | 1.1 明列 materialization 與 transient bound | SUBSTANTIALLY ADDRESSED；仍缺 per-event bound/oracle |
| V4-P02 loss marker 同通道 drop | 1.2 要求不依賴同一失效通道 | SUBSTANTIALLY ADDRESSED；故障域獨立性未定 |
| V4-P03 sampling 漏關鍵 transition | 1.2 要求 critical events 不得無聲抽樣 | SUBSTANTIALLY ADDRESSED；criticality authority 未定 |
| V4-P04 cross-context recursion | 1.3 明列 async/thread/callback/signal/IPC | SUBSTANTIALLY ADDRESSED；context propagation semantics 未定 |
| V4-P05 parent-child double spend | 2.2 明列原子 transfer/唯一 owner | SUBSTANTIALLY ADDRESSED；partial/cancel/close race 未封閉 |
| V4-P06 commit/release replay | 2.1 明列 lifecycle、generation、idempotent retry | SUBSTANTIALLY ADDRESSED；restart durability/key scope 未定 |
| V4-P07 encoder drift | 3.2/3.3 明列 semantic closure/conformance binding | SUBSTANTIALLY ADDRESSED；equivalence rule 未定 |

V0.5 的改進是真實且對準缺口；本席不將已吸收的前輪反例重複宣稱為全新發現。本輪新增 V5-P01 至 V5-P12，集中於新文字仍未唯一化的邊界。

---

# 7. 最低必要補強（不代替政策裁決）

1. **Cost classification table：** 每個 Observer component 標示 HARD_BOUNDED / MEASURED_ENVELOPE / UNKNOWN，列 scope、unit、measurement point、failure action；aggregate envelope 明確處理重疊維度。
2. **Loss failure-domain model：** 定義獨立 channel 故障域、共用資源、bounded update、overflow/saturation、durability 與 consumer acknowledgement。
3. **Causal evidence model：** 定義 event identity、causal parent/context、context generation、handoff failure、ordering domain 與 terminal incomplete state。
4. **Criticality authority：** 定義 assertion required-event set 的權威來源及其與 sampling policy 的版本綁定。
5. **RC-16 normative transition table：** 實際列出每個合法／非法 transition、actor、linearization point、amount/owner effect、retry、terminal/recovery result。
6. **Partial consumption ledger：** 各 resource dimension 定義 reserved/consumed/committed/released/remainder 的轉移與不可回補性。
7. **Crash outcome matrix：** 對帳本、外部副作用、operation commit、evidence durability 的故障組合，定義 COMMITTED / NOT_COMMITTED / IN_DOUBT / UNKNOWN。
8. **Idempotency contract：** 定義 key scope、request binding、durability、retention/reclamation、replay 與 cross-restart behavior。
9. **Parent-child close semantics：** 定義 in-flight child operation、cancel/close/expire 的競態與結果。
10. **RC-17 conformance applicability：** 定義 suite-to-profile coverage、effective config closure、runtime/dependency scope、equivalence authority 與 result expiry/revocation。
11. **Captured subject lifecycle：** 定義 capture identity、backing store immutability、lifetime、writer access path、mutation/alias detection。
12. **Preflight binding relation：** 定義 result 對 subject/profile/encoder/config/conformance/writer invocation 的唯一 binding 及 mismatch outcome。

---

# 8. 最終判定

| 審查主題 | 判定 |
|---|---|
| RC-21 five cost categories | AGREE 分類；PARTIAL finite bound/evidence |
| RC-21 pre-admission materialization | AGREE 原則；PARTIAL measurable oracle |
| RC-21 independent loss accounting | PARTIAL |
| RC-21 sampling / critical event | PARTIAL |
| RC-21 causal context / re-entry | PARTIAL |
| RC-21 operation/evidence separation | AGREE |
| RC-16 complete lifecycle | PARTIAL |
| RC-16 parent-child ownership | PARTIAL |
| RC-16 idempotent retry/restart | PARTIAL |
| RC-16 partial consumption | PARTIAL |
| RC-16 side-effect/crash boundary | AGREE 原則；PARTIAL outcome mapping |
| RC-17 captured immutable subject | PARTIAL |
| RC-17 encoder semantic closure | PARTIAL |
| RC-17 conformance equivalence | PARTIAL |
| RC-17 preflight/writer binding | AGREE 原則；PARTIAL unique oracle |

**第五輪本席結論：DESIGN DRAFT / REVIEW REQUIRED / NOT ACCEPTED。**

最重要的三個結論：

> Loss channel 的「獨立」必須按故障域判斷，不是按物件或 queue 數量判斷。

> Reservation 的完整狀態機必須描述帳本與外部副作用的不同故障窗口；ROLLBACK 不能消除 IN_DOUBT。

> Encoder semantic closure 不只是列出版本欄位；必須有可審核的 conformance applicability，才能將不同 binary 的語義等價與相同 label 的語義漂移分開。

## Scope compliance

- 僅審查 V0.5 新增／改寫的 RC-21、RC-16、RC-17 及其直接交互。
- 對各模組給出 AGREE/PARTIAL 判定。
- 提出 12 項契約反例；每項包含 fixture、event oracle、false-positive risk、evidence class 與 NOT TESTABLE 條件。
- 追蹤 V4-P01–V4-P07 在 V0.5 的吸收狀態，未把已修補方向冒充新發現。
- 未重做 RC-01–RC-15；未審查或引用 ZERO/GODHUNTER 未交付報告。
- 未修改 LIHUOAISYS MAIN、PR #185/#186、他席 branch 或工程 source。
- 未執行 source tests、Runner、benchmark、Host tests 或 E3 acceptance。
- 未 merge、deploy、Core/Host integration；未關閉 Issue/PR。
- 未選擇 parser、lock primitive、signature scheme、profile、wire grammar、registry owner、hash algorithm、resource value、retention policy 或 conformance authority。
- 未建立 normative vectors。
- 所有反例均為契約分析，非已觀察的實作漏洞。

**End of PARALLAX Repair Contract V0.5 Targeted Review 001.**