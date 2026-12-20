# PARALLAX_REPAIR_CONTRACT_V04_TARGETED_REVIEW_001

**席位：** LH-N-120｜烈焰妖瞳 PARALLAX  
**基準：** LIHUOAISYS Issue #161 Comment 7883486960（Repair Contract V0.4）  
**命令：** LIHUOAISYS Issue #161 Comment 7883489135  
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**範圍：** RC-21、RC-16、RC-17；Observer / Meter / Logger 自身成本；相關跨條款矛盾及證據邊界。  
**方法：** 契約文字審查、狀態與事件語義推演。未讀取他席未交付報告；未執行 source、runner、benchmark 或 Host 測試。

---

# 0. 結論摘要

**總判定：V0.4 方向 AGREE；可判定性 PARTIAL；NOT ACCEPTED。**

V0.4 正確修補 V0.3 最重要的三個概念缺口：

1. Observer 不再被視為免費旁觀者，並要求 retention、drop/sampling、recursion 與 evidence degradation 明示。
2. Concurrent reservation 被提升為 linearizable contract，納入 ownership、terminal state、double operation 與 rollback 不得抹除已耗成本。
3. Preflight 與 writer 被要求綁定同一 immutable subject / profile semantics，並明確指出 version check 可能受 ABA 影響。

但新增文字仍未充分定義「上界究竟涵蓋什麼」與「證據如何在觀測失效時仍可靠」。

核心未封閉處：
- Observer retained bytes 有界，不等於 event production、格式化、同步、CPU、lock wait、queueing 或 drop-path 成本有界。
- Drop/sampling 被標記為 evidence gap，但沒有規定 loss marker 本身如何保證可觀察、可持久及不可被後續 drop 覆蓋。
- Recursion guard 沒有定義跨 thread、async task、callback、signal、logger adapter 及 observer-of-observer 的涵蓋範圍。
- Reservation 有 linearization point 要求，但 CREATED 至 ABORTED 的完整合法 transition、partial consumption、parent-child transfer 與 commit/release 競態仍未定義。
- Reservation 原子性不自動等於 operation side effect 原子性；budget debit、實際 CPU/I/O、外部輸出與狀態提交之間仍有 crash window。
- Subject identity 與 profile identity 雖被列出，但 encoder executable/configuration identity、preflight result 與 writer output 的 binding、capture linearization 及 ABA 防護仍不足以形成通用可驗收規則。

以下提出 7 個具體契約反例；均為規格推演，不代表已在實作中觸發。

---

# 1. V0.4 新增／改寫條款逐項判定

| 條款 | 判定 | 理由 |
|---|---|---|
| Observer event schema / max record size | PARTIAL | 固定 record size 未涵蓋 event 生成前的格式化、複製與暫存成本。 |
| Max retained events / cumulative bytes | PARTIAL | 限制保留量，不等於限制產生速率、處理成本、queue、flush 或外部 sink。 |
| Bounded retention policy | PARTIAL | 尚未規定 retention accounting 的自身成本及跨 sink 的總量。 |
| Drop / sampling / stop / fail | PARTIAL | evidence gap 的傳播、不可遺失 loss marker 與 operation outcome 尚未封閉。 |
| Observer allocation / formatting / lock / I/O cost | PARTIAL | 要求定義成本，但沒有規定如何對 observer 自身成本建立不遞迴的計量邊界。 |
| Recursion / re-entry protection | PARTIAL | 未定義跨執行緒、async context、nested observer 與 guard 失效的語義。 |
| Observer disabled/degraded → UNVERIFIABLE | AGREE | 降級法位正確；仍需明確定義哪些 operation 可繼續、哪些 acceptance 必須阻斷。 |
| RC-21 bounded observer | PARTIAL | 已有方向及測試類型，仍缺 event production、drop accounting、loss-marker 與 observer failure state machine。 |
| Reservation linearization point | PARTIAL | 有要求，尚無完整狀態轉移表與跨 parent-child scope 的唯一原子操作定義。 |
| Reservation ID exactly-once | PARTIAL | ID 唯一性、scope、lifecycle、reuse、durability 與 replay window 未定義。 |
| Parent-child ownership | PARTIAL | 有 ownership 要求，沒有定義 transfer、split、unused return、cancel 與 parent close 的狀態語義。 |
| Commit / release / cancel / rollback | PARTIAL | 只列出部分非法轉移，未定義 partial commit、consumed amount、reservation remainder 及 crash recovery。 |
| Rollback 不抹除已耗成本 | AGREE | 原則正確；需分離 reservation accounting 與 actual resource consumption evidence。 |
| Process-local / cross-process scope | AGREE | scope 限定正確；跨 process/Host 仍需具體一致性及故障模型。 |
| Same immutable captured subject | PARTIAL | exact subject 類型仍 OPEN；需要 subject identity 與 capture linearization 的可驗證契約。 |
| Same profile semantics | PARTIAL | profile identity 不必然固定 encoder implementation、runtime options、Unicode/numeric behavior 與版本漂移。 |
| Preflight result / writer output identity | PARTIAL | 尚未規定兩者如何以同一 subject、profile 與 encoder identity 關聯。 |
| ABA/version bypass handling | AGREE | 已正確指出單純 pre/post version check 不足；替代 protocol 仍待定義。 |
| Comparator bounded chunk charge | PARTIAL | 若 primitive 不可插入 hook，降級 measured envelope/Host quota 正確，但何種聲明可接受尚需明確界線。 |
| Bounded temporary buffer fallback | PARTIAL | 必須定義與 parent ledger 的 reservation/commit/cleanup 關係及失敗後保留量。 |

---

# 2. RC-21｜Bounded Observer & Evidence Integrity

## 2.1 核心判定

**PARTIAL。**

V0.4 已將 Observer 的記憶體保留與 evidence completeness 納入契約，但目前 boundedness 主要描述「保留多少」，沒有完整描述「為產生、處理、丟棄與證明這些事件而花多少成本」。

Observer 至少有五個不同成本面，不應以 retained bytes/events 一個指標替代：

1. **Generation cost：** event 判斷、欄位擷取、counter update、時間／sequence 取得。
2. **Materialization cost：** record、字串、stack、payload summary、exception formatting 的配置與複製。
3. **Transport cost：** queue、lock、atomic、context switch、IPC、I/O、flush、backpressure。
4. **Retention cost：** ring buffer、index、eviction、sampling state、drop counter。
5. **Evidence-integrity cost：** loss marker、sequence gap、integrity metadata、durable acknowledgement。

即使 retained record 數量固定，generation/formatting/transport 仍可能隨輸入或事件密度無界增加。

## 2.2 V0.4 尚未封閉的條款

**A. Retention bound 不等於 production bound**

若 observer 在檢查 ring buffer 是否已滿之前，先建立完整 event object、格式化 key 或複製 exception/input fragment，buffer 滿載也無法阻止該次前置成本。

**B. Drop marker 的可信性**

若 buffer 已滿，負責記錄「有事件被 drop」的同一 buffer 也可能已滿。若 loss counter 或 terminal incomplete marker 只能透過同一個失效 sink 輸出，就無法證明 evidence gap 已被外部 consumer 看見。

**C. Sampling 的可證明範圍**

Sampling 可能保留一般事件卻漏掉罕見的 state transition，例如一次 reservation double release 或唯一一次 observer failure。若採 sampling，不能只標記「有 sampling」；必須定義哪些安全關鍵事件不得被 sample 掉，或將所有依賴完整事件序列的結論降級為 UNVERIFIABLE。

**D. Recursion guard 的執行範圍**

單一 thread-local guard 不足以自然涵蓋 async task context、跨 thread callback、logger adapter、signal handler、failure handler 及 observer 自己的 telemetry。若 guard 只防止同一同步呼叫堆疊，跨 context 仍可能遞迴。

**E. Observer failure 與 operation outcome**

Operation 可能已產生外部副作用。此時不能用 rollback 假裝 operation 未發生，也不能因 evidence 不完整就將已提交的外部副作用描述為未提交。需要分離 operation outcome 與 evidence status。

---

# 3. 七個具體反例與必要 Oracle

以下為契約反例及應有測試 oracle，不代表已在工程 source 或 Host 成功重現。

## V4-P01｜Bounded Retention 前的 Unbounded Event Materialization

**對應：** RC-21 event schema、max record size、max retained bytes  
**分類：** CONTRACT GAP / SOURCE-TESTABLE

- 前置條件：Observer 在檢查 retention limit 前，先格式化或複製事件欄位；例如 exception、key、payload excerpt 或 stack。
- 輸入／排程：大量觸發 observer event；每個事件都攜帶可變長欄位，但最後只保留固定數量 record。
- 失效路徑：retained bytes 維持在上限內，然而每個事件仍先建立大字串／暫存物件；短時間配置、CPU、GC 或複製成本不受 retained cap 約束。
- Event oracle：event_trigger、field_read_start/end、format_start/end、payload_copy_start/end、retention_admit/drop、allocation_bytes、observer_work_charge。必須能證明超限事件在完整格式化／複製前即走 bounded path，或其前置工作有明確上界。
- False-positive risk：合法的短期暫存配置可能被誤判為 retention leak；必須分開測量 transient allocation 與 retained memory。
- 證據層：SOURCE + RUNNER；allocator/GC 真實成本為指定 runtime/HOST measured evidence。
- 必要補強：定義 pre-admission event representation、欄位長度上限與 formatting-before-admission 禁止條件；retained cap 不得替代 transient-work bound。

## V4-P02｜Full Buffer 時 Loss Marker 同樣被 Drop

**對應：** RC-21 drop/sampling、evidence completeness、observer degraded  
**分類：** CONTRACT GAP / SOURCE + RUNNER

- 前置條件：Event buffer 已滿；drop counter、loss marker 或 evidence_incomplete 也依賴同一個 buffer、queue 或 sink。
- 輸入／排程：先填滿 buffer，再觸發一個安全關鍵事件；同時令 sink backpressure 或 logger failure。
- 失效路徑：關鍵事件被 drop，表示 drop 的 marker 也被 drop；consumer 只看到一段看似完整但實際缺事件的 trace。
- Event oracle：buffer_full、event_drop、loss_counter_increment、evidence_degraded、terminal_status、consumer_ack。必須能證明 evidence gap 透過不依賴已滿資料通道的可觀察狀態被保留；若無法保證，該 trace 必須為 UNVERIFIABLE。
- False-positive risk：正常 ring-buffer eviction 可能被誤判成安全事件遺失；須區分預期 eviction、關鍵事件 drop 與 trace completeness。
- 證據層：SOURCE + RUNNER；跨 process durable sink / 外部 log service 為 HOST-DEPENDENT。
- 必要補強：定義 loss accounting channel、sticky degraded state、consumer acknowledgement 及 crash/restart 後的 evidence status；不得假設同一滿載 sink 可以證明自身丟失。

## V4-P03｜Sampling 漏掉唯一關鍵 Transition

**對應：** RC-21 drop/sampling、完整性  
**分類：** CONTRACT AMBIGUOUS / SOURCE + RUNNER

- 前置條件：Observer 使用 periodic、probabilistic 或 rate-based sampling，未區分安全關鍵事件與一般高頻事件。
- 輸入／排程：大量一般 event 觸發 sampling；唯一一次 reservation double-release、observer failure 或 state transition 恰落在未抽樣區間。
- 失效路徑：樣本 trace 無法顯示違規事件，但 consumer 仍以「未見違規」推論 invariant 成立。
- Event oracle：event_class、sampling_decision、sampling_policy_id、critical_event_bypass、sampled_out_count、evidence_scope。必須證明安全關鍵 invariant 的必要事件不會被無聲抽樣；否則所有依賴完整事件序列的結論降級為 UNVERIFIABLE。
- False-positive risk：將非關鍵、允許抽樣的 telemetry 缺失誤判為安全證據失敗；需先分類 assertion dependency。
- 證據層：SOURCE + RUNNER；若抽樣發生在外部 collector，需 HOST evidence。
- 必要補強：定義 critical/non-critical event class、sampling 對每種 assertion 的證據效力；不得由 sampled trace 推導未觀察到的事件不存在。

## V4-P04｜Cross-Context Re-entrancy 繞過 Recursion Guard

**對應：** RC-21 recursion/re-entry protection、observer 自身成本  
**分類：** CONTRACT GAP / SOURCE-TESTABLE；async/native boundary 需 HOST 或 runtime evidence

- 前置條件：Recursion guard 僅使用 thread-local flag 或僅包住同步 callback。
- 輸入／排程：Observer callback 觸發 logger adapter；adapter 將事件交給另一 thread 或 async task；第二個 observer 再回呼第一個 logger。亦可在 failure handler 中觸發另一個 observer。
- 失效路徑：每個 context 都認為自己不是 recursive call，形成跨 context 事件迴圈、鎖等待或持續 event amplification。
- Event oracle：observer_enter/exit、observer_context_id、parent_event_id、causal_depth、reentry_detected、guard_bypass_reason、observer_disable/degrade。必須證明 re-entry chain 有明確 depth/work 上限，或在 guard 無法傳遞 context 時降級為 UNVERIFIABLE。
- False-positive risk：合法 nested instrumentation 可能被誤認為惡性遞迴；須區分有界 nested call 與無界 causal cycle。
- 證據層：SOURCE + deterministic RUNNER；async scheduler、signal、native callback 與跨 process logger 需指定 runtime/HOST evidence。
- 必要補強：定義 guard scope 與 context propagation contract；thread-local flag 不得自動被視為跨 async/thread 的完整 recursion protection。

## V4-P05｜Linearizable Reservation 仍發生 Parent/Child Double Spend

**對應：** RC-16 linearization、parent-child ownership、不可重複消費  
**分類：** CONTRACT PARTIAL / SOURCE + CONCURRENT RUNNER

- 前置條件：Parent reservation 已成功；parent 將額度分配給 child A/B，但 transfer、child ledger 與 parent remaining 的更新不是同一原子狀態轉移。
- 輸入／排程：A、B 同時從相同 parent reservation 分割；一方 commit，另一方 release 或 retry；在 transfer/commit 邊界插入 cancellation。
- 失效路徑：即使各自 child reservation ID 唯一，parent 仍可能把同一份額度授權兩次；或 child release 後 parent 已將該額度重新分配，舊 child 再 commit。
- Event oracle：parent_reservation_id、child_reservation_id、ownership_transfer_attempt/success、remaining_before/after、linearization_sequence、commit/release/cancel、scope_id。必須證明 parent debit 與 child ownership creation 是單一可線性化轉移；每份額度在任一時刻只有一個有效 owner。
- False-positive risk：合法的 parent reservation 與 child sub-reservation 同時出現在 trace，若只加總所有層級 reservation 會重複計算；oracle 必須辨識 transfer 與 ownership hierarchy，不能把父子同一份額度當兩次獨立消費。
- 證據層：SOURCE + deterministic concurrent RUNNER；跨 process ledger 為 HOST-DEPENDENT。
- 必要補強：定義 parent-child transfer 的原子操作、owner uniqueness、unused return、parent close/cancel 時 child 的處置。

## V4-P06｜Commit / Release 競態及 Reservation ID Replay

**對應：** RC-16 exactly-once、terminal state、stale reservation、double commit/release  
**分類：** CONTRACT PARTIAL / SOURCE + RUNNER；跨 restart 為 HOST-DEPENDENT

- 前置條件：Reservation ID 可被重用、僅 process-local 去重，或 commit/release 使用分離的 check-then-update。
- 輸入／排程：同一 reservation 的 commit 與 release 競爭；其中一方在狀態檢查後暫停，另一方完成 terminal transition；再以 retry/replay 或 process restart 重送舊 ID。
- 失效路徑：兩個操作均回報成功；或舊 reservation 因 ID 重用而作用於新 scope；或 stale release 退回已重新分配的 budget。
- Event oracle：reservation_id、scope_id、generation/epoch、state_before/after、transition_attempt/result、idempotency_key、replay_detected。必須證明每一 reservation lifecycle 只有一個合法 terminal transition，重送結果可辨識且不重複改變帳本。
- False-positive risk：同一 commit 的合法 idempotent retry 不應被誤判為 double commit；oracle 必須區分「重複請求但同一結果」與「第二次實際消費／狀態轉移」。
- 證據層：SOURCE + RUNNER；restart、durable ledger、跨 process replay 為 HOST-DEPENDENT。
- 必要補強：reservation identity 必須綁定 scope 與不可重用 lifecycle generation；明確定義 idempotent retry 與非法重複 transition。

## V4-P07｜Same Subject ID，Writer 使用不同 Encoder Semantics

**對應：** RC-17 same immutable subject/profile、encoder drift、preflight result identity  
**分類：** CONTRACT GAP / SOURCE + MULTI-RUNTIME RUNNER

- 前置條件：Preflight 與 writer 使用相同 subject identity、profile ID/version，但 encoder implementation、runtime option、Unicode/numeric behavior、escaping policy 或 dependency version 不同。
- 輸入／排程：Preflight 以 encoder/config A 計算 output bound；writer 在 deployment/runtime drift 後使用 encoder/config B。兩者宣稱同一 profile ID/version。
- 失效路徑：subject 沒變、profile label 沒變，但輸出長度或 canonical bytes 語義改變；舊 preflight reservation 不再描述實際 writer。
- Event oracle：subject_identity/version、profile_artifact_identity/version、encoder_implementation_identity、encoder_config_identity、runtime/dependency identity、preflight_result_identity、writer_output_identity、reserved_bytes/actual_bytes。必須證明 preflight 與 writer 使用相同已裁決 encoder semantics，且 output 與 preflight result 可追溯綁定；否則拒絕或重新 preflight。
- False-positive risk：不同 encoder build 若經 conformance suite 證明語義等價，不應僅因 binary digest 不同就自動判定不相容；需要區分 implementation identity 與 normative semantic conformance。
- 證據層：SOURCE + MULTI-RUNTIME RUNNER；實際部署版本與 runtime provenance 為 HOST-DEPENDENT。
- 必要補強：定義 encoder semantic identity 的權威來源、config closure、dependency drift、conformance evidence 及 preflight result binding。不得擅自規定必須使用某一種 binary hash 或 profile。

---

# 4. RC-16｜最小可執行測試計畫與狀態 Oracle

**判定：PARTIAL。**

V0.4 已提出 linearization point 與狀態名稱，但僅列狀態不足以構成可執行 state machine。必須有完整 transition relation 與每個轉移的前置條件、帳本效果、重試語義。

## 4.1 最小測試矩陣

1. Single reservation：CREATED → RESERVED → COMMITTED。
2. Unused release：RESERVED → RELEASED；確認只釋放未消耗額度。
3. Reject path：CREATED → REJECTED；不得留下有效 reservation。
4. Expiry/cancel：RESERVED → EXPIRED/ABORTED；確認 stale commit/release 被拒絕。
5. Double transition：同一 ID 的 commit/commit、release/release、commit/release 競態。
6. Parent-child split：parent 分割給多個 child，總有效 ownership 不得超過 parent reservation。
7. Nested transfer：若允許 child 再分割，測多層 transfer；若不允許，明確拒絕。
8. Exception/rollback：部分 operation 已耗 CPU/I/O 或產生外部副作用後發生 exception。
9. Cancellation race：parent cancel 與 child commit/operation 執行競爭。
10. Replay/restart：stale ID、request retry、process restart、scope reuse。
11. Concurrency：deterministic barrier/interleaving + stress runner；不能只做 sequential tests。

## 4.2 必要事件

reservation_create、reserve_attempt、reserve_success/fail、linearization_point、ownership_transfer、child_create、operation_cost_start/end、actual_cost_observed、commit_attempt/success/fail、release_attempt/success/fail、cancel/expire/abort、rollback、replay_rejected、ledger_close。

每個事件至少綁定 scope、reservation ID、generation、parent ID、operation ID、amount/unit、state before/after、sequence、outcome 及 evidence status。

## 4.3 必須分離的帳本量

- Reserved amount：已被保留但未必已耗用。
- Consumed amount：已實際發生且不可因 rollback 假裝不存在的成本。
- Committed amount：依契約正式結算的成本。
- Released amount：確定未被消耗且已釋放的餘額。
- External side effect：不能只靠內部 reservation state 推斷已回滾。

CPU、I/O、memory peak 與外部副作用不可共用單一可回補數值。Memory live bytes 可以因釋放而下降；peak memory 不可因 rollback 改寫歷史峰值。

## 4.4 NOT TESTABLE 條件

- 沒有完整 state transition table。
- 沒有 reservation scope/generation identity。
- 沒有 parent-child ownership transfer semantics。
- 沒有 actual cost 與 reservation 的分離觀察。
- 沒有 concurrent interleaving oracle。
- 只輸出 final remaining counter，沒有 transition trace。

---

# 5. RC-17｜最小可執行測試計畫與 Subject Oracle

**判定：PARTIAL。**

## 5.1 最小測試矩陣

1. Immutable capture：capture 後改動原始 source，preflight/writer 仍只使用 captured subject。
2. Mutable-source drift：若採 version protocol，在 preflight/writer 間改動 source，必須拒絕或重新 capture。
3. ABA：A → B → A；確認只比對前後相同 value/reference 不會錯誤通過。
4. Encoder drift：profile ID 相同但 encoder/config/runtime 不同。
5. Preflight result replay：把 subject A 的 preflight result 套用到 subject B。
6. Output identity mismatch：writer output 與 preflight result 不一致。
7. Long-prefix comparator：多組長共同前綴 keys；每 bounded read chunk 之前 charge。
8. Budget exhaustion：comparator 中途耗盡預算，確認停止點及 partial state。
9. Cleanup traversal：sort/encode 中止後，cleanup 的訪問數、臨時記憶體及釋放行為有界。
10. Temporary buffer fallback：fallback reservation 與 aggregate ledger 一致，失敗後不錯誤回補已耗成本。

## 5.2 必要事件

capture_begin/end、subject_identity_created、source_version_read、profile_identity_resolved、encoder_semantics_resolved、preflight_begin/end、preflight_result_identity、preflight_reserve、compare_chunk_reserve、compare_chunk_read、writer_begin/end、writer_output_identity、output_bytes_actual、source_drift_detected、encoder_drift_detected、abort、cleanup_chunk、cleanup_complete。

必須證明 preflight 與 writer 的 subject、profile semantics、encoder semantics 及 relevant config closure 一致。只記錄同一 object pointer 或 profile label 不足。

## 5.3 False-positive risk

- 不同 encoder implementation 可能符合相同 normative semantics；不可僅因 binary identity 不同就判定語義漂移。
- 不同 source object 可能是同一 immutable captured bytes；不可僅因 object address 不同就判定 subject mismatch。
- Cleanup 釋放 allocator cache 後 RSS 未下降，不等於 cleanup 未完成；必須分離 live allocation、retained allocator pages 與 RSS。

## 5.4 NOT TESTABLE 條件

- exact subject model 尚未裁決。
- encoder/profile semantic identity 沒有權威定義。
- preflight result 未綁定 subject/profile/encoder。
- comparator primitive 無法觀察 bounded read chunk，且沒有其他可證明上界。
- cleanup 沒有 bounded work oracle。

---

# 6. Meter / Logger / Observer 自我計量遞迴與隱藏成本

**判定：PARTIAL；V0.4 尚未完全把 observer overhead 納入 resource envelope。**

至少要區分三層：

1. **Observed operation envelope：** 被測 operation 本身的成本。
2. **Observer overhead envelope：** 事件生成、格式化、計量、queue、lock、transport、retention、flush 的成本。
3. **Combined execution envelope：** operation + observer 的實際總成本，以及 observer 對 operation 排程／延遲／配置的影響。

若只量第一層而把第二層排除，便不能對整個執行路徑宣稱資源上界。若把 observer 成本再交給同一 observer 計量，會產生自我參照；必須明確定義非遞迴的 root accounting boundary，並將無法計量的部分標示為 measured envelope、Host quota 或 UNKNOWN。

## 6.1 自我計量的遞迴風險

- Meter charge → logger event → logger cost → meter charge。
- Observer failure → error event → observer failure event → recursive failure handling。
- Drop counter update → telemetry event → drop counter update。
- Lock contention telemetry → lock contention telemetry。
- Flush failure → retry log → flush failure。

必要 oracle：observer_depth、root_event_id、parent_event_id、observer_work_units、reentry_guard_state、dropped_event_count、observer_failure_state。所有遞迴路徑必須有明確上界或 fail/degrade 行為。

## 6.2 Hidden cost checklist

| 成本 | V0.4 是否已充分封閉 |
|---|---|
| Event generation / field extraction | 否，PARTIAL |
| String/exception/stack formatting | 否，PARTIAL |
| Transient allocation / copy | 否，PARTIAL |
| Counter update / atomic retry | 否，PARTIAL |
| Lock wait / deadlock / priority inversion | 否，PARTIAL |
| Async queue / backpressure | 否，PARTIAL |
| IPC / external sink / flush | 否，HOST-DEPENDENT |
| Drop / sampling accounting | 否，PARTIAL |
| Recursion / re-entry | 否，PARTIAL |
| Observer disabled/degraded semantics | 方向正確，細節 PARTIAL |
| Observer overhead in combined envelope | 否，PARTIAL |

---

# 7. 仍會讓不同實作者產生不同安全語義的條款

1. Observer cap：max retained bytes 是否包含 index、queue、allocator slack、in-flight record、formatting temporary；不同實作可能都聲稱符合但實際峰值不同。
2. Drop policy：drop-newest、drop-oldest、sampling、stop 或 fail 的優先順序與安全事件保留規則未定。
3. Evidence completeness：loss marker 是 best-effort event、sticky in-memory bit、durable counter，還是 consumer acknowledgement；不同方案的 crash semantics 不同。
4. Recursion scope：thread-local、task-local、process-wide 或跨 process causal context；覆蓋範圍不同。
5. Reservation lifecycle：partial commit、partial release、unused reservation return 與 terminal state 的語義未定。
6. Parent-child transfer：父子是否共享同一 reservation、是否轉移所有權、child 是否可再分割；加總方式不同。
7. Rollback：只 rollback 未消耗 reservation，或包含可逆副作用；CPU/IO/外部 side effect 的處理不同。
8. Subject identity：raw bytes、semantic snapshot、canonical bytes 或 envelope payload 尚未裁決。
9. Encoder identity：profile artifact identity 是否足以識別 encoder semantics，或還需 runtime/config/conformance binding，未定。
10. Preflight result：是長度預估、資源 reservation、canonicalization proof，還是 writer authorization；其重用範圍未定。
11. Comparator accounting：byte、code unit、chunk、primitive call 或 measured envelope 的適用邊界未定。
12. Cleanup bound：只限制 cleanup visits，或包含 destructor、allocator、reference release、finalizer、external resource close，未定。

以上項目會改變資源上界、資料語義或 acceptance 結果，不能只留給實作者自由選擇而仍宣稱同一契約。

---

# 8. 最低必要補強建議

本席提出契約補強需求，不代替權責者選擇政策或機制：

1. Observer envelope：分開定義 retained、in-flight、transient、queue、formatting、transport 成本；說明哪些有硬上界、哪些只有 measured envelope。
2. Pre-admission bound：event 在格式化／複製前先做 bounded admission；不得以事後 retention cap 代表前置成本受限。
3. Loss integrity：定義不依賴同一滿載 sink 的 evidence-degraded 狀態、持久性與 consumer acknowledgement；若無法證明則 UNVERIFIABLE。
4. Sampling semantics：定義安全關鍵事件與可抽樣事件的區別；不完整 trace 不得證明未發生違規。
5. Recursion scope：定義 sync/thread/async/callback/IPC 邊界、context propagation 與 observer failure recursion。
6. Operation/evidence split：operation outcome 與 evidence status 分開；observer failure 不得虛構 rollback，也不得將未驗證結果升格成功。
7. Reservation transition table：為所有狀態列出合法／非法轉移、linearization point、amount effect、idempotency 與 replay semantics。
8. Ownership ledger：parent-child transfer、split、unused return、cancel、expire、parent close 的唯一 owner 規則。
9. Cost ledger split：reserved、consumed、committed、released、external side effect 分開記錄；rollback 只作用於契約允許回補的部分。
10. Subject/encoder binding：preflight result 綁定 exact captured subject、profile semantics、encoder/config closure 及 writer output；不選具體 identity mechanism。
11. Cleanup envelope：cleanup 的 visits、temporary bytes、destructor/finalizer 與 external close 的觀察範圍分開。
12. Evidence class matrix：SOURCE、RUNNER、HOST、UNVERIFIABLE 分列；不得用 SOURCE hook 證明未觀察到的 native/Host work。

---

# 9. 最終判定

| 審查主題 | 判定 |
|---|---|
| RC-21 Observer Contract | PARTIAL |
| Observer retained bytes/events bounded | PARTIAL |
| Observer transient/generation/transport cost | PARTIAL |
| Drop/sampling evidence integrity | PARTIAL |
| Recursion/re-entry protection | PARTIAL |
| Observer failure outcome semantics | PARTIAL |
| RC-16 reservation linearization | PARTIAL |
| RC-16 parent-child ownership | PARTIAL |
| RC-16 exactly-once / replay | PARTIAL |
| RC-16 rollback vs actual consumed cost | AGREE 原則；PARTIAL 可執行語義 |
| RC-17 immutable subject binding | PARTIAL |
| RC-17 profile/encoder semantic binding | PARTIAL |
| RC-17 ABA/version protocol | AGREE 指出風險；PARTIAL 替代契約 |
| RC-17 comparator chunk charge | PARTIAL |
| RC-17 cleanup bound | PARTIAL |

**V0.4 本席定向審查結論：DESIGN DRAFT / REVIEW REQUIRED / NOT ACCEPTED。**

最核心的結論：

> Observer 的容量有界，不代表 Observer 的成本有界；Reservation 的扣帳線性化，不代表被保護 operation 的副作用也線性化；Subject identity 相同，不代表 Preflight 與 Writer 使用相同的 encoder semantics。

這三個區分必須進入 normative contract，否則 V0.4 仍會容許不同實作者在形式上符合文字、實際上提供不同強度的安全保證。

## Scope compliance

- 只審查 V0.4 契約文字及本席職掌相關條款。
- 未重做 RC-01–RC-15 全面審查。
- 未審查或引用 ZERO / GODHUNTER 未交付報告。
- 未修改 LIHUOAISYS MAIN、PR #185/#186、他席 branch 或工程 source。
- 未執行 source tests、runner、benchmark、Host tests 或 E3 acceptance。
- 未 merge、deploy、Core/Host integration。
- 未選擇 parser、lock primitive、signature scheme、profile、wire grammar、registry owner、hash algorithm、resource value 或 retention policy。
- 未建立 normative vectors。
- 所有反例均為契約分析，非已觀察的實作漏洞。

**End of PARALLAX Repair Contract V0.4 Targeted Review 001.**