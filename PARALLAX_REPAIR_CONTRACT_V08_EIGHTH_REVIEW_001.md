# PARALLAX_REPAIR_CONTRACT_V08_EIGHTH_REVIEW_001

**席位：** LH-N-120｜烈焰妖瞳 PARALLAX  
**基準：** LIHUOAISYS Issue #161 Comment 7884286760；第八輪命令 Comment 7884289154  
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**提交位置：** 既有 LIHUO-LOCALITY-001 PR #96 branch；不建立新 branch，不修改他席 branch。  
**範圍：** RC-21 Loss ACK/Epoch/Consumer Set；RC-16/21 Canonical Charge Identity/Lineage/Dedup/Reconciliation/Resource Dimension；RC-17 Writer Read Proof 完整 bytes/read interval/ABA。  
**方法：** 契約文字分析、身份與狀態關係檢查、反例與可判定性審查。未執行工程 source tests、Runner、Host 或 E3；以下反例均為規範層反例，不代表已觀察實作漏洞。

---

# 0. Executive verdict

**V0.8：AGREE DIRECTION / SUBSTANTIAL IMPROVEMENT / PARTIAL CLOSURE / REVIEW REQUIRED / NOT ACCEPTED。**

V0.8 對 V0.7 有實質改善：

1. RC-16/21 將 operation、canonical charge、lineage、ledger entry、evidence reference 與 resource dimension 分離。
2. Charge lifecycle 加入 owner transfer、linearization、idempotency、dedup、late arrival、partial write、restore/reconciliation。
3. RC-21 將 loss ACK 綁定 trace、epoch、terminal marker/watermark、consumer-set version、ack scope 與 durability。
4. RC-17 要求 proof 覆蓋實際被消耗的完整 bytes、read interval、writer invocation、attester 與 output lineage，並點名 partial/chunked/multiple read、mutation、ABA。
5. Resource Dimension Register exact version 被提升為跨帳本一致性要求；reservation capacity 與實際消耗 charge 也被明確區分。

但新增欄位與不變量尚不等於唯一可執行 oracle。主要殘餘缺口：

- Loss ACK terminal predicate 尚未明確要求對 marker/watermark 所涵蓋的 sequence domain/range 證明完整 coverage；marker identity 與 ACK identity 不能自行證明 marker 封閉了所有應有事件。
- Consumer-set versioning 尚未說明 epoch 中途 membership change 的 cutover：新增、移除、替代 consumer 對舊 epoch 的責任承接，以及 removal 是否必須有 successor proof。
- ACK durability domain 的名稱與 generation 欄位尚不足以證明 crash/restart 後 ACK 真正持久；必須分開「聲稱 durable」與可驗證 durability evidence。
- Canonical charge identity 分離正確，但 uniqueness scope、dimension/scope tuple、split/merge、late arrival 與 ledger restore 的 reconciliation 仍缺完整狀態 oracle。
- Resource Dimension Register 雖要求 exact version，仍須規定 dimension identity 與 quantity semantics、interval、aggregation operator、capacity/debit 的型別相容條件。
- Writer Read Proof 已明示完整 bytes 與 read interval，但若多次 read、partial/chunked read、buffer reuse、ABA 或動態載入，仍須證明每個實際消耗 byte range 的集合及其順序/覆蓋範圍，並與 output lineage 綁定。
- SOURCE 能證明程式碼路徑與 enforcement logic；RUNNER 能證明指定 fixture 在測試環境的行為；HOST 才能提供實際持久化、process restart、loader/buffer 等環境證據。三者不能互相替代，任何一種都不自動等於 E3 acceptance。

本輪提出 **7 項具體契約反例**，每項包含 fixture、oracle、false-positive risk、evidence class 與 NOT TESTABLE 條件。

---

# 1. V0.8 新增／改寫模組判定

| 模組 | 判定 | 理由 |
|---|---|---|
| RC-21 Loss Identity / ACK Schema | PARTIAL | 綁定欄位改善；sequence coverage、marker completeness、ACK durability proof 尚未唯一化。 |
| RC-21 Consumer Set Versioning / Terminal Predicate | PARTIAL | partial ACK 不得折疊已明示；membership cutover、successor responsibility、reset predicate 尚需完整 transition oracle。 |
| RC-16/21 Canonical Charge Identity | AGREE DIRECTION / PARTIAL | identity separation 正確；uniqueness scope 與跨帳本 charge-entry reconciliation 尚未閉合。 |
| RC-16/21 Charge Lifecycle / Ownership Transfer | PARTIAL | linearization/idempotency 已要求；partial write、restore、forked lineage 與 recovery oracle 未完整。 |
| RC-16/21 Dedup / Replay / Late Arrival | PARTIAL | 明確禁止靜默 last-write-wins；尚缺 conflict class、arrival ordering 與 settlement freeze/reopen semantics。 |
| Resource Dimension / Cross-contract Invariant | PARTIAL | exact register version 與 capacity/debit 分離是進步；quantity semantics/interval/operator compatibility 仍待定。 |
| RC-17 Writer Read Proof | PARTIAL | 完整 bytes/read interval/output lineage 已列；multi-read byte coverage、ordering、attestation 與實際消耗關係尚待唯一化。 |
| RC-17 TOCTOU / ABA Oracle | PARTIAL | 已列情境與四種結果；尚未給可執行 oracle 的輸入欄位、byte-range coverage 與 result precedence。 |
| SOURCE/RUNNER/HOST Boundary | PARTIAL | 仍需每項 claim 明確標示可由何層直接證明、不可外推到何層。 |

---

# 2. RC-21｜Loss ACK / Epoch / Consumer Set

**整體判定：PARTIAL。**

## V8-P01｜ACK 綁定 terminal marker，但 marker 本身未證明 sequence range 完整封閉

**反例：** Trace T 的 epoch E 有 sequence domain S。Producer/observer 已輸出 terminal marker M，Consumer C 對 M 作 durable ACK。可是 M 的 watermark 僅涵蓋已觀察到的最大 sequence，中間存在尚未抵達的 delayed event，或 sequence allocation 曾在 producer restart 後分支。C 的 ACK 可以正確確認 M，卻不能證明 M 已涵蓋所有應屬於 E 的事件。若 terminal predicate 只檢查 marker identity + ACK identity + durability，可能把不完整 epoch 判為 terminal。

- **Fixture：** 建立同一 trace/epoch 的多 producer sequence；注入 delayed arrival、out-of-order event、producer restart、sequence allocation gap、duplicate marker、marker-before-late-event；讓 consumer 對已收到的 marker durable ACK。
- **Oracle：** trace_id、loss_epoch_id、sequence_domain_id/version、producer_set_digest、expected_sequence_coverage、observed_sequence_ranges、gap_set、terminal_marker_id、watermark_semantics、marker_cut_id、late_arrival_state、consumer_set_version、ack_scope、durability_proof_ref、terminal_predicate_version、terminal_result。
- **False-positive risk：** Sequence 不必一定連續；合法系統可用 partitioned ranges、sparse sequence 或明確 producer watermark。不得把「有 gap」一律判失敗；必須依已接受的 sequence-domain semantics 判斷 gap 是合法未配置、已封閉或未知。
- **SOURCE：** 可檢查 marker/ACK binding、sequence-range validation、late-event path 與 terminal predicate implementation；不能單靠 source code 證明實際 producer 已完整 flush。
- **RUNNER：** 可注入 delayed/out-of-order events、restart、gap、duplicate marker 與 ACK，驗證同一 fixture 是否得到穩定 disposition。
- **HOST：** 需驗證實際 producer flush、queue persistence、跨 process restart、durable watermark 與外部 broker ordering/retention。
- **NOT TESTABLE：** 未定義 sequence domain、producer membership/cut、watermark closure semantics、late-arrival policy 與可驗證 durability evidence 時，不得宣稱 loss epoch terminal；不得將已 ACK marker 推論成全 epoch 完整。

## V8-P02｜Consumer removal/addition 的 epoch cutover 造成責任真空或舊 ACK 被新集合繼承

**反例：** Epoch E 的 consumer set V1={A,B,C}。A、B 已 ACK，C 尚未 ACK。管理面將 C 移除並建立 V2={A,B}，或以 D 取代 C。若未指定 cutover 時點、舊 epoch obligation transfer proof 與新 consumer 是否需重讀完整 terminal evidence，兩種實作可能一個將 E 清除，另一個保持未完成。若直接把 V2 的 ACK 視為 V1 的 ACK，便可能把 C 未確認的 loss 靜默消除。

- **Fixture：** 建立 V1 consumer set，對 A/B ACK、C no-ACK；在 C offline、removal、replacement、rejoin、restart、duplicate ACK、old-set replay 等窗口切換 V2；分別測試新 consumer D 的 ACK 與舊 epoch E。
- **Oracle：** loss_epoch_id、consumer_set_version、membership_effective_cut、required_consumer_set_digest、consumer_obligation_id、consumer_id、membership_transition_id、removed_consumer_disposition、successor_consumer_id、obligation_transfer_proof、ack_record_id、ack_scope/durability、old_epoch_terminal_result。
- **False-positive risk：** 合法 policy 可以允許 consumer 被撤銷或由 successor 接管；本審查不要求所有 consumer 永遠保留。舊 obligation 必須由明確 authority/policy 及可驗證 transfer proof 結束，不能由 membership deletion 自動消失。
- **SOURCE：** 可檢查 membership version binding、removed consumer path、successor transfer validation 與 old ACK replay rejection。
- **RUNNER：** 可測試 partial ACK 後移除 consumer、替換 consumer、late join、舊版本 ACK replay、restart 及 epoch reset。
- **HOST：** 需證明 registry snapshot/consumer membership 的實際持久化與多節點一致性；mock membership 不足以證明 Host lifecycle。
- **NOT TESTABLE：** 未定義 membership cutover、舊 epoch obligation disposition、successor authority/proof 與 old-set ACK validity 時，不得將 consumer removal 視為 terminal ACK，也不得清除舊 loss。

## V8-P03｜ACK 宣告 durable，但 durability domain 並未覆蓋實際 crash/recovery failure domain

**反例：** Consumer 回報 ack_scope=durable，並填入 durability_domain_id。該 ACK 寫入本機 buffer 或單一 replica，之後 process crash、host restart、volume rollback 或 replica failover 後 ACK 消失。若 terminal predicate 只接受 ACK 欄位中的 durable label/domain ID，而沒有可驗證的 commit receipt、replication/failure-domain coverage 或 recovery read-back，可能在實際不耐久時清除 loss。

- **Fixture：** 分別在 ACK emit、local flush、replica commit、quorum confirmation、registry snapshot update 後立即注入 process crash、host restart、storage rollback、replica loss、network partition 與 recovery；比較 ACK 是否仍可 read-back 且身份一致。
- **Oracle：** ack_record_id、ack_scope、durability_domain_id/version、failure_domain_set、commit_index/receipt、replica_or_quorum_evidence、storage_generation、host/process_generation、recovery_snapshot_id、readback_digest、ack_survival_result、terminal_result。
- **False-positive risk：** 系統可依正式 policy 定義單機 durable 或特定 failure domain；不應任意要求多副本/quorum。必須由權責 policy 明示承諾的 failure model，並以對應 evidence 驗證。
- **SOURCE：** 可檢查 ACK API 是否只接受已確認 durable receipt、是否把 caller label 當證據；不能證明實際 storage controller flush 或 Host crash behavior。
- **RUNNER：** 可在模擬 store/replica 中測試 write ordering、receipt loss、duplicate ACK、restore/replay 與 terminal gate；mock 結果不得升格為 Host durability。
- **HOST：** 需實際 process/host/storage failure injection、durable read-back、replica/failure-domain evidence；本輪未執行此類測試。
- **NOT TESTABLE：** 未定義 durability claim 的 failure model、receipt authority、commit point、recovery verification 與 generation binding 時，ACK durability 屬 UNVERIFIABLE，不得僅依 durable=true 接受 terminal。

---

# 3. RC-16/21｜Canonical Charge Identity / Lineage / Reconciliation

**整體判定：AGREE DIRECTION / PARTIAL。**

V0.8 的六種身份分離是正確方向，但「唯一 charge」仍必須由 uniqueness scope、typed dimension/scope、lineage transition 與帳本 reconciliation 一起決定。

## V8-P04｜同一 canonical charge 在多帳本 partial write/restore 後分裂成兩條有效 lineage

**反例：** Charge Q 由 Owner A 轉移到 B。Reservation ledger 已寫入 TRANSFERRED，observer ledger 只寫入 TRANSFER_PENDING；之後系統從舊 snapshot restore。A 的舊 entry 與 B 的新 entry 都存在，兩者各自 signature/digest 正確，且均引用同一 canonical_charge_id，但缺少共同 settlement/lineage commit proof。若 reconciliation 以 last-write-wins、時間戳或任一帳本優先，可能把兩個不同分支合併或錯誤選擇 owner。

- **Fixture：** 對 A→B transfer 的 prepare、ledger-A commit、ledger-B commit、lineage append、settlement、snapshot/backup 各點注入 partial write、retry、crash、restore 與 out-of-order replay；同時產生兩份各自有效但彼此不相容的 lineage record。
- **Oracle：** canonical_charge_id、charge_lineage_id、lineage_parent_digest、transfer_id、from/to owner、charge_entry_id、ledger_id/epoch、idempotency_key、prepare/commit evidence、shared linearization proof、restore_snapshot_id、fork_detected、reconciliation_disposition、effective_owner、settlement_state。
- **False-positive risk：** 多帳本可合法保留同一 charge 的不同 projection/read model；不同 entry 不等於重複成本。只有當兩條分支都主張同一 charge 在同一有效時間/維度/scope 有互斥 spend owner 或重複 debit 時，才構成衝突。
- **SOURCE：** 可檢查 canonical ID uniqueness、lineage parent binding、transfer transaction、fork detection、禁止 last-write-wins 的程式路徑。
- **RUNNER：** 可注入 partial write、duplicate/retry、restore 舊 snapshot、lineage fork 與 late entry，檢查結果是否 IN_DOUBT/UNVERIFIABLE 或依已接受 policy 唯一裁決。
- **HOST：** 需驗證真實 ledger durability、backup/restore point、replica consistency、跨服務 transaction/receipt；單一 process Runner 無法證明多帳本 Host atomicity。
- **NOT TESTABLE：** 未定義 canonical charge uniqueness scope、lineage fork semantics、cross-ledger commit proof、restore reconciliation precedence 與 in-doubt disposition 時，不得推定 charge settled 或選擇任一 owner。

## V8-P05｜Late-arriving charge evidence 被當成新 charge，或被錯誤併入已 settled charge

**反例：** Operation O 已完成 settlement，之後一筆延遲 meter evidence 到達。它可能是既有 charge Q 的補充證據，也可能代表先前漏記的一筆新成本 Q2。若僅依 operation_id、時間窗或 resource dimension 相似度 dedup，可能把 Q2 合併到 Q 而漏帳；反之也可能將 Q 的補充 evidence 建成新 charge 而重複扣帳。V0.8 要求 late arrival/reconciliation，但尚未規定 charge identity 的判定依據與 settled 後的修訂狀態。

- **Fixture：** 先讓 O/Q 完成 settlement；再依序送入 duplicate evidence、late meter sample、同 operation 同 dimension 的新成本、同 charge 不同 evidence、out-of-order timestamp、replayed ledger entry 與已撤銷 meter source。
- **Oracle：** accounting_operation_id、canonical_charge_id、charge_lineage_id、charge_entry_id、evidence_reference_id、meter_source_id/version、measurement_interval、dimension_id/version、charge_scope、evidence_commitment、arrival_time、event_time、dedup_decision、settlement_revision_id、reopen_authority、final_reconciliation_state。
- **False-positive risk：** 同一 operation 可以合法產生多筆同 dimension charge（不同階段/時間/資源），而同一 charge 也可有多份不同來源 evidence。不可只以相同 operation/dimension 就 dedup，也不可只因 evidence ID 不同就新增 charge。
- **SOURCE：** 可檢查 dedup key、settlement freeze/reopen、late-evidence path 與 meter source validity；不能證明外部 meter sample 真實完整。
- **RUNNER：** 可測試 delayed/reordered evidence、duplicate/replay、same-operation distinct charges、settled-charge correction 與 revoked source。
- **HOST：** 需驗證實際 meter ingestion delay、source provenance、queue retention、late delivery 與帳本 recovery。
- **NOT TESTABLE：** 未定義 charge uniqueness scope、late evidence classification、settlement reopen authority 與 correction lineage 時，不得靜默合併或丟棄 late evidence；不得以缺測推定零成本。

---

# 4. Resource Dimension Register / Cross-ledger Accounting

**整體判定：PARTIAL。**

## V8-P06｜Exact Register Version 相同，quantity semantics/interval 不同仍可被錯誤合併

**反例：** RC-16 reservation 與 RC-21 observer 均引用相同 Resource Dimension Register artifact/version/digest。但該 register 只定義 dimension ID/unit，未將 quantity semantics、scope、interval、aggregation operator 與 capacity/debit role 綁成不可混用的 typed quantity。於是 memory peak capacity、retained memory stock、CPU cumulative work、I/O flow 可在相同或相容 dimension label 下被 scalarized，或不同 interval 的數值被直接相加。Exact artifact identity 只能證明引用同一文件，不能證明每筆 measurement 的 quantity type 正確。

- **Fixture：** 使用同一 register version，建立 peak memory capacity、memory stock、CPU cumulative debit、I/O flow/interval bytes；加入不同 interval、overlapping scopes、shared work、partial interval 與 missing sample；讓 RC-16 reservation settlement 與 RC-21 observer aggregate 同時處理。
- **Oracle：** register_artifact_id/version/digest、resource_dimension_id、quantity_type、unit、scope_id、interval_start/end、sampling_boundary、aggregation_operator_id/version、capacity_or_debit_role、conversion_rule_id/version、overlap_group_id、measurement_completeness、reservation_entry_ref、observer_charge_ref、aggregate_result。
- **False-positive risk：** 同一實體資源可同時有 capacity 與 consumption 兩種不同 measurement；例如 memory capacity 與 memory-time usage 可並存。不可因名稱相近就禁止，但必須由不同 typed quantity/aggregation semantics 分開處理。
- **SOURCE：** 可檢查 register schema 是否包含必要 type fields、RC-16/21 是否驗證 exact tuple、aggregation 是否禁止 incompatible quantity arithmetic。
- **RUNNER：** 可用固定 measurement fixture 測試 peak/stock/flow/cumulative、interval overlap、unit conversion、shared charge 與 missing sample 的 aggregation。
- **HOST：** 實際 memory/CPU/I/O meter 的量測語義、sampling jitter、counter wrap 與 scheduler accounting 需要 Host evidence。
- **NOT TESTABLE：** 若 register 只有 dimension ID/unit，或 quantity type、interval、scope、aggregation operator、capacity/debit role 未形成相容性 oracle，不能宣稱跨帳本 accounting invariant 成立。

---

# 5. RC-17｜Writer Read Proof：完整 Bytes / Read Interval / ABA

**整體判定：PARTIAL。**

## V8-P07｜Chunked/multiple read 的 byte coverage 與順序不完整，仍錯誤沿用 preflight result

**反例：** Capture C 的 bytes 為 B。Writer invocation W 先讀取 chunk [0,n)，再透過第二次 read 取得 [n,m)，中間 backing store 被 mutation/ABA 或 buffer reuse；writer 也可能重讀某個 chunk、跳過另一個 chunk，或由 late-bound plugin 讀取額外 bytes。若 proof 只提交一個 aggregate digest、read interval 起訖時間與 capture identity，卻沒有完整的 per-read byte-range coverage、實際消耗順序及 output dependency relation，可能把不完整或混合版本的 bytes 誤認為完整 capture B。

- **Fixture：** 固定 capture bytes B 與 generation；writer 執行 partial read、chunked read、overlapping read、re-read、skipped range、out-of-order read；在 chunk 間注入 backing mutation、ABA（bytes A→B→A）、buffer reuse、late-bound dependency read；最後產生 output。
- **Oracle：** capture_id/generation、capture_content_commitment、writer_invocation_id、read_event_id/order、read_source_identity、read_interval、byte_range_start/end、bytes_commitment_per_range、buffer/backing_epoch、mutation_epoch、actual_consumption_map、missing/overlap/reordered_range_set、dependency_read_set、output_digest、output_lineage、attester_ref、proof_verification_result。
- **False-positive risk：** 並非所有 writer 都必須順序讀取完整檔案；合法 writer 可只讀選定 ranges、並行讀取或重讀同一 chunk。Oracle 應依 writer operation 的 declared read contract 與 output dependency closure 判斷，不可一概要求單次完整 sequential read。
- **SOURCE：** 可檢查 writer read API、buffer alias、reread path、dependency loader 與 proof instrumentation 是否覆蓋每次實際 read；source code 本身不能證明執行時讀取 bytes 未被 Host/native path 改變。
- **RUNNER：** 可注入 chunk boundary mutation、ABA、overlap/gap、re-read、out-of-order read、buffer reuse、late-bound dependency，驗證 read coverage oracle 與 output digest 關係。
- **HOST：** 需證明實際 memory/native buffer、shared memory、filesystem/object store、DMA 或 runtime loader 的 read identity/immutability；mock buffer Runner 不足以證明 Host bytes。
- **NOT TESTABLE：** 未定義 read contract、per-read byte-range commitment、coverage/overlap/order semantics、actual consumption map、late-bound dependency closure 與 output lineage 時，不能宣稱完整 bytes/read interval 已證明，也不能把 preflight result 移植到該 writer invocation。

---

# 6. SOURCE / RUNNER / HOST / E3 證據邊界

| 證據層 | 可支持的結論 | 不可直接推論 |
|---|---|---|
| FORMAL / CONTRACT | schema、identity、state transition、oracle 是否足以唯一決定結果；反例是否成立 | 實作已存在漏洞、程式已違反契約 |
| SOURCE | 程式碼是否存在指定 validation、state gate、dedup、read instrumentation、failure mapping | 實際 Host durability、外部 broker 行為、runtime bytes、測試已通過 |
| RUNNER | 指定版本、fixture、環境下的可重現行為與測試 oracle 結果 | 真實多節點 durability、Host/native memory、外部服務一致性、E3 |
| HOST | 指定 Host/OS/storage/process/loader/runtime 實際行為及故障注入結果 | 未測試的其他 Host、完整 E3 acceptance、規範權威或 policy 正當性 |
| E3 | 依正式 E3 acceptance contract、獨立 evidence chain 與授權程序得到的 acceptance result | 不得由 SOURCE、Runner 或 Host 單項結果自行宣稱 E3 PASS |

本輪未執行上述工程證據工作；表格只界定可主張範圍，不表示已取得任何對應結果。

---

# 7. 最低必要補強（不代替政策裁決）

1. **Loss sequence closure：** 將 sequence domain、producer set/cut、range/watermark semantics、late arrival 與 marker completeness proof 加入 terminal oracle。
2. **Consumer obligation transfer：** 定義 consumer-set cutover、removed consumer 的舊 epoch obligation、successor authority/proof、late join 與 old-set ACK validity。
3. **Durability proof：** 分離 ACK scope label 與 durability evidence；定義 failure model、commit point、receipt authority、generation、recovery read-back。
4. **Charge uniqueness scope：** 定義 canonical_charge_id 的 uniqueness domain，並說明 dimension/scope/time/phase 是否屬於 charge identity 或 typed charge attributes。
5. **Lineage fork/recovery：** 定義 partial write、duplicate transfer、restore、forked lineage、conflicting signed entries、late arrival 與 IN_DOUBT 的唯一 reconciliation oracle；禁止靜默 last-write-wins。
6. **Late evidence settlement：** 定義 settled charge 的補充 evidence、新增 charge、correction/reversal/reopen 的區分及授權關係。
7. **Dimension typed quantity：** 除 register exact identity 外，要求 quantity type、unit、scope、interval、aggregation operator、capacity/debit role、conversion、overlap 與 missing-data semantics。
8. **Writer read-set closure：** 定義 per-read event、byte-range coverage、partial/chunked/multiple read、order/overlap/gap、buffer epoch、mutation/ABA 與 output dependency relation。
9. **Execution dependency binding：** 將 late-bound plugin/runtime/dependency 的實際 read bytes 納入 writer invocation 的 execution closure 與 proof graph。
10. **Evidence class labels：** 每個 acceptance claim 標示 FORMAL/SOURCE/RUNNER/HOST/E3，禁止跨層升格；缺少必要層級時回傳明確 non-accepting disposition。

本席不選擇 consumer quorum、durability level、failure model、ledger priority、charge owner、resource units/values、aggregation policy、writer proof primitive、attester、trust root、digest grammar 或任何待決權責者政策。

---

# 8. 最終判定

| 審查項目 | 判定 |
|---|---|
| RC-21 Loss Identity / ACK binding | PARTIAL |
| RC-21 Terminal marker / watermark closure | PARTIAL |
| RC-21 Consumer-set version / obligation transfer | PARTIAL |
| RC-21 ACK durability evidence | PARTIAL |
| RC-16/21 Canonical charge identity separation | AGREE DIRECTION / PARTIAL |
| RC-16/21 Charge lineage / owner transfer | PARTIAL |
| RC-16/21 Dedup / replay / restore / reconciliation | PARTIAL |
| Resource Dimension exact-version cross-ledger binding | AGREE DIRECTION / PARTIAL |
| Resource quantity semantics / interval / aggregation | PARTIAL |
| RC-17 Complete bytes / read interval proof | AGREE DIRECTION / PARTIAL |
| RC-17 Partial/chunked/multiple read coverage | PARTIAL |
| RC-17 Mutation / ABA / late-bound read closure | PARTIAL |
| SOURCE/RUNNER/HOST/E3 evidence boundary | AGREE DIRECTION / PARTIAL |
| **V0.8 overall** | **AGREE DIRECTION / SUBSTANTIAL IMPROVEMENT / PARTIAL CLOSURE / NOT ACCEPTED** |

**本席最終結論：**

> ACK 的對象必須是已證明完整封閉的 loss range，而不是只對一個 marker 做過確認。Consumer membership 變更不能自動消除舊 epoch 的責任。

> Canonical charge identity 分離是必要條件，但唯一成本仍須由 typed scope、lineage、entry、late evidence 與 restore reconciliation 共同證明。

> Writer Read Proof 必須證明實際消耗的 byte ranges、read interval 與 output dependency closure；一個 aggregate hash 或同一 handle 不足以取代完整 read-set proof。

> Exact Resource Dimension Register version 是必要的引用一致性，但不能取代每筆 quantity 的語義型別、scope、interval 與 aggregation compatibility。

## Scope compliance

- 主審 RC-21 loss ACK/epoch/marker/watermark/consumer set/durability。
- 主審 RC-16/21 canonical charge identity、lineage、owner transfer、dedup/replay/late arrival/restore/reconciliation。
- 主審 Resource Dimension Register、unit、stock/flow、peak/cumulative、interval、capacity vs debit。
- 主審 RC-17 完整實際 bytes/read interval、partial/chunked/multiple read、mutation、ABA、late-bound dependency。
- 提出 7 項具體契約反例；每項含 fixture、oracle、false-positive risk、SOURCE/RUNNER/HOST evidence class、NOT TESTABLE。
- 對新增／改寫模組標示 AGREE DIRECTION / PARTIAL / NOT ACCEPTED。
- 明確區分 FORMAL、SOURCE、RUNNER、HOST、E3，不互相升格。
- 未執行工程 source tests、Runner、Host 或 E3。
- 未修改工程 source、LIHUOAISYS MAIN、PR #185/#186 或他席 branch。
- 僅在本席既有 PR #96 branch 新增獨立報告；不修改他席 branch。
- 未 merge/deploy/Core/Host integration；未關閉任何 Issue/PR。
- 未選擇 consumer quorum、durability level、failure model、ledger priority、charge owner、resource units/values、aggregation policy、proof primitive、attester、trust root 或 digest grammar。
- 未建立 normative vectors。
- 未閱讀或引用他席第八輪未交付報告。
- 所有反例均為契約分析，不是已觀察的實作漏洞。

**End of PARALLAX Repair Contract V0.8 Eighth Review 001.**