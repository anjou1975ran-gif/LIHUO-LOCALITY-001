# PARALLAX_REPAIR_CONTRACT_V03_TARGETED_REVIEW_001

**席位：** LH-N-120｜烈焰妖瞳 PARALLAX  
**基準：** LIHUOAISYS Issue #161 Comment 7883368324（Repair Contract V0.3）  
**命令：** Issue #161 Comment 7883370502  
**審查範圍：** Meter Contract、Budget Ledger、Parser Admission、Non-materializing Preflight / Online Sort Work、Bounded Diagnostic Scan  
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**本文件性質：** 定向契約審查；不是工程修補、實作測試、E3 acceptance 或 Host 安全驗收。

---

# 0. 結論摘要

V0.3 已把 V0.2 的主要缺口轉成更可操作的契約語言。Meter 不再被當成免費觀察者；admission ACCEPT 與後續 costly operation 的 charge cycle 分離；aggregate ledger、parent-child reservation、rollback 與 concurrency 被納入；parser allocation 時序被拆成可觀察事件；G3 要求 non-materializing preflight 與 online sort-work charge；G6 明確列出 STOP_AT_N_PLUS_1 / BOUNDED_FULL_SCAN。

**總判定：方向 AGREE；契約完整性 PARTIAL。V0.3 尚未完全消除不同實作者可產生不同安全語義的空間。**

本輪提出 6 個仍成立的契約反例／未封閉點。這些是契約分析，不代表已在實作中成功觸發。本席沒有執行 source patch、runner、benchmark 或 Host 測試。

---

# 1. V0.3 新增模組逐項判定

## 1.1 Meter Contract
**判定：PARTIAL**

已改善：要求每個 budget 定義 unit、scope、charge event、meter cost、reservation/commit/release、overflow action、evidence hook；明確禁止全量計量製造無界前置成本；無法操作前計量時允許使用可證明輸入上界、受限增量演算法或 Host quota，否則 UNKNOWN。

未閉合：
1. Meter 的計量成本如何被計量？每次 charge 可能產生 event record、查 ledger、加鎖或更新 counter；這些動作本身可能配置記憶體、等待鎖或觸發 allocator。
2. Meter event log 是否有固定容量、ring buffer 或外部 sink？若 event 記錄可無限 append，大量小操作可把計量轉成無界記憶體與 I/O。
3. Bounded chunk 的大小、最後不足一個 chunk 的處理、charge 失敗後已讀取的資料量，必須納入規範。
4. Counter overflow、integer representation、atomicity 及 reset/reuse policy 未定義。
5. 若 meter 使用同一 allocator、lock 或 scheduler，observer effect 可能改變原始成本；V0.3 要求揭露盲點，但沒有要求可重現的 measurement model。

必要補充：把 meter implementation cost 分為可證明固定／有界管理成本、measured overhead、不可觀察部分；event evidence 必須有界。若無法證明 meter overhead 上界，對應保證只能標 WORK_PROXY_BOUNDED / MEASURED_ENVELOPE / UNKNOWN，不得標 PROVEN_UPPER_BOUND。

## 1.2 Budget Ledger
**判定：PARTIAL**

已改善：request/document aggregate ledger 不得任意重置；child 必須使用 parent reservation 或同一 ledger 原子扣帳；rollback 不得抹除已發生 CPU、peak memory、I/O 或外部副作用；未定義 concurrency 時不得宣稱全域 aggregate cap；新增 accepted path 測試。

未閉合：
1. Reservation ownership / transfer 尚未定義。Parent 將 sub-budget reserve 給 child 後，child 能否再分割給孫層？child exception 時誰釋放未使用額度？parent 取消而 child 正在執行時如何處理？
2. 「不可任意重置」仍缺 request identity lifecycle：request ID 重用、retry、replay、process restart、fork、async task context propagation，可能建立第二份 ledger。
3. Concurrent reservation 若以 lock 保證原子性，lock wait、re-entrancy、deadlock、cancellation 本身是成本；若 lock-free，必須定義 linearizable debit 與重試上界。
4. Peak memory 是峰值而非可加總消耗量。需區分 current-live bytes、cumulative allocated bytes、peak bytes、retained allocator pages。
5. Ledger event log 自身如何有界未定；多 process event sequence 如何避免重複、遺漏或 ABA/reuse 未定。

必要補充：定義 request/document identity lifecycle、reservation state machine、parent-child transfer、cancellation/exception/fork/retry semantics；區分 live/peak/cumulative/retained memory；併發保證須有 atomicity 與 progress/liveness oracle。

## 1.3 Parser Admission
**判定：PARTIAL**

已改善：token boundary、materialization、pair/container allocation、duplicate detection、map acceptance、conversion 被分開；明確區分 duplicate-before-map-acceptance 與 duplicate-before-pair-allocation；不支援第二種時須標 NOT PROVIDED；配置後才檢查 member cap 須標 POST-ALLOCATION REJECTION。

未閉合：
1. Token boundary identified 本身可能需要掃描輸入；超長 token 必須定義 bounded chunk 與 charge-before-read 範圍。
2. Object member admission 可能需先解析 key 才能判斷 duplicate/member count；key bytes、decoded key、hash state 的首次 materialization 次序仍需列入 event contract。
3. Duplicate-before-pair-allocation 的精確意義未定：不得配置 pair tuple、pair slot、key/value reference，還是不得配置任何 member 相關 container capacity？不同 parser 對 pair allocation 定義不同。
4. Native allocator、SIMD scanner、internal arena 或預先配置 capacity 可能不被 Python-level hook 看見。
5. Duplicate detection 若先建立 bounded seen-key index，該 index 的 hash/equality、key copy、collision 行為及容量如何計量仍需明確。

必要補充：定義 parser event vocabulary 的 allocation taxonomy；parser adapter 說明每個事件可觀察範圍與盲點。對每個 key/member admission，提供 key scan bytes、decoded bytes、hash/index allocation、pair/container allocation 的順序證據。未覆蓋 native/internal allocation 時，不得宣稱 parser-wide pre-allocation guarantee。

## 1.4 Non-materializing Preflight & Online Sort Work
**判定：PARTIAL**

已改善：string escape 以有界掃描／分段方式計量；integer 先驗 domain/digit budget；output append 前 reserve aggregate bytes；sort work 在線上扣帳並可中止；compared units、key materialization、index buffer、moves/swaps、partial cleanup 被列入。

未閉合：
1. Preflight 掃描本身有成本。先掃完整 string 才知道 escape-expanded length，可能造成第二次完整讀取；writer 再讀一次時，兩次掃描都須納入 work ledger。
2. 若 preflight 對 mutable source/view 執行兩次讀取，兩次可能讀到不同內容。必須將 preflight 與 write 綁定同一 immutable captured bytes，或明確定義 mutation handling。
3. Output sink 的 partial write、I/O failure、short write、cancellation、retry 如何處理 reservation 與已寫出外部 bytes 未定。
4. Comparator 讀取下一個 byte/code unit 如何先計量？若先比較完長共同前綴才扣 compared bytes，meter-before-cost 仍不成立。
5. Online sort 中止後，partial state cleanup 有界的條件未具體化；若 sort library 無法安全中止或 cleanup 需遍歷整個 partial structure，便不能宣稱有界 abort。
6. Moves/swaps 不一定是跨演算法可比較的工作單位；不同 sort implementation 的比較、移動與暫存策略仍可能不同。

必要補充：將 preflight scan、write pass、comparator read、sort mutation、cleanup 各自列為 chargeable events；定義 bounded chunk 的最大讀取／比較單位。若 comparator 無法在每個 bounded read chunk 前扣帳，需降級為可證明的 key-size × comparison 上界或 measured envelope。Preflight/write 必須使用同一 immutable byte sequence，或提供可驗證 mutation rejection。

## 1.5 Bounded Diagnostic Scan
**判定：PARTIAL**

已改善：STOP_AT_N_PLUS_1 與 BOUNDED_FULL_SCAN 分流；前者不得宣稱完整分類所有欄位；後者必須有 MAX_SCAN_MEMBERS、per-key work、aggregate scan work；禁止全量 unknown-key set、排序或 join 後截斷；診斷 deterministic/input-order semantics 必須明示。

未閉合：
1. STOP_AT_N_PLUS_1 找到 N+1 個 unknown keys，仍須對 visited member 執行 key decoding/validation、schema membership test；這些成本必須納入 scan budget。
2. 若 unknown 判斷依賴 hash set/dict membership，hash/equality 的實際工作與碰撞退化仍需限制；只計 key bytes examined 不必然限制 hash-table probe count。
3. Input order 必須定義為 raw token order、parser callback order，還是 map iteration order。若 parser 先建立 map，原始順序可能已丟失或受 runtime 影響。
4. 若 STOP_AT_N_PLUS_1 在 N+1 即停止，後續欄位可能包含 duplicate key、malformed value 或更高優先級 fatal error；需定義 first-observed error semantics 或優先級規則。
5. diagnostics incomplete 的固定表示與 consumer 行為未定義。下游不能把截斷摘要當成完整錯誤清單或有效輸入。

必要補充：定義 source order、first-observed error precedence、hash/probe work proxy、diagnostic-incomplete typed status 及 downstream semantics。若無法限制 hash probe，使用 bounded deterministic key representation 或標記 measured envelope。

---

# 2. 六個反例／未封閉情境與必要 Oracle

以下均為契約反例，不代表已在實作中成功觸發。

## V3-P01｜Meter Event Log 自身成為無界資源消耗
**對應：** §1.1 Meter Contract、§2.2 Budget Ledger  
**分類：** CONTRACT GAP / SOURCE-TESTABLE

- 前置條件：每次 charge append 一筆 event record，或同步寫入未設容量上限的 log sink。
- 輸入：大量極小、各自合法的 bounded operations；每個 operation 觸發多個 budget charge。
- 失效路徑：被測 operation 成本受限，但 meter 每次配置 event object、字串、buffer 或執行同步 I/O；累計 meter 記憶體／I/O 無界，形成 observer-amplification。
- Oracle：meter event count、retained log bytes、allocation sequence、sink queue depth、flush/write count；固定上限後必須採 bounded ring/drop/aggregate 或拒絕，且不得遺失安全必要的拒絕證據。
- 證據層：SOURCE + RUNNER；外部 logging service 為 HOST-DEPENDENT。
- 必要補強：meter evidence storage 自身須有容量與工作上界；丟棄策略及證據完整性語義需規定。

## V3-P02｜Concurrent Parent/Child Reservation Race
**對應：** §2.1、§2.2 Budget Ledger  
**分類：** CONTRACT AMBIGUOUS / SOURCE-TESTABLE IF CONCURRENCY CLAIMED

- 前置條件：兩個 concurrent child 共用同一 parent remaining budget；reservation 使用非原子 read-then-debit，或 parent/child transfer 有可重入路徑。
- 輸入：parent 剩餘額度 R；child A 與 B 幾乎同時 reserve，使總 reservation 超過 R。
- 失效路徑：兩 child 讀到相同 remaining-before，均成功 reserve；aggregate cap 被超越。變體：exception rollback 釋放已被另一 child 消耗／轉移的 reservation。
- Oracle：線性化 ledger trace，包含 reservation ID、parent-child ownership、remaining-before/after、commit/release、operation sequence；並行交錯下不得負餘額或重複釋放。
- 證據層：SOURCE + STRESS RUNNER；process-shared ledger 為 HOST-DEPENDENT。
- 必要補強：定義 linearization point、reservation ownership/transfer、idempotent release、cancellation semantics。若不支援 concurrency，須明確拒絕或序列化。

## V3-P03｜Parser Token Admission 前掃描成本與 Native Allocation 不可見
**對應：** §3.2、§3.3 Parser Admission / memory evidence  
**分類：** CONTRACT PARTIAL / PARSER SOURCE + RUNNER

- 前置條件：parser 必須掃描 token 才能識別 boundary；scanner 使用 native/SIMD buffer 或內部 arena，instrumentation 只覆蓋 Python callback。
- 輸入：在 raw input cap 內、包含超長 token 或大量 member 的 document；parser 在 token boundary callback 前已讀取／配置內部 buffer。
- 失效路徑：adapter 記錄 token boundary 後才 charge，或 Python hook 顯示未配置，但 native parser 已消耗 CPU／配置 arena；報告宣稱 pre-allocation pass，實際只證明 Python 層未見 allocation。
- Oracle：parser source event sequence、raw bytes consumed、native allocator hooks/arena capacity、token boundary、admission charge、materialization；明確標出不可觀察 allocator classes。
- 證據層：PARSER SOURCE + RUNNER；實際 allocator/RSS/container 為 HOST-DEPENDENT。
- 必要補強：定義 parser-wide guarantee 的 instrumentation coverage；未覆蓋 native allocation 時只可標部分層級 PASS 或 UNKNOWN。

## V3-P04｜Preflight 與 Write Pass 讀取不同內容
**對應：** §4.1 Non-materializing Preflight  
**分類：** CONTRACT GAP / SOURCE-TESTABLE IF MUTABLE SOURCE EXISTS

- 前置條件：preflight 與 writer 分別讀取 mutable view、shared buffer 或 callback-backed source。
- 輸入：preflight 掃描期間或完成後，另一 writer 修改 string/key bytes；修改內容具有更大 escape expansion。
- 失效路徑：preflight 對版本 A 計算長度並 reserve；write pass 對版本 B 寫出較長內容，造成 output cap 超限或截斷。
- Oracle：source version/identity、preflight read trace、write read trace、reserved bytes、actual bytes；兩階段必須使用同一 immutable capture，或 mutation 導致拒絕。
- 證據層：SOURCE + CONTROLLED RUNNER；shared memory 為 HOST-DEPENDENT。
- 必要補強：preflight/write source identity binding；不得只以相同 object reference 推定內容未變。

## V3-P05｜Online Comparator 先讀長前綴才扣帳
**對應：** §4.2 Sorting Work  
**分類：** CONTRACT AMBIGUOUS / SOURCE-TESTABLE

- 前置條件：comparator 使用一般 lexicographic compare，完成比較後才回報 compared bytes，或 meter hook 位於 comparator return 後。
- 輸入：大量共享超長前綴、差異只在末端的 keys。
- 失效路徑：每次 comparator 在扣帳前先掃描完整共同前綴；sort work counter 最終雖正確，meter-before-cost 已違反。
- Oracle：每個 bounded read chunk 前的 reservation event、compared byte count、comparator abort point、sort state/cleanup；未 charge 的比較讀取不得超過明確 chunk 上界。
- 證據層：SOURCE + INSTRUMENTED RUNNER。
- 必要補強：comparator 必須可分段計量，或採有明確 key-length 上界與 worst-case comparison bound 的演算法；只在 comparator 完成後計數不合格。

## V3-P06｜STOP_AT_N_PLUS_1 的順序與診斷不完整語義不一致
**對應：** §5 Bounded Diagnostic Scan  
**分類：** CONTRACT AMBIGUOUS / SOURCE-TESTABLE

- 前置條件：validator 採 STOP_AT_N_PLUS_1，但 parser 先將 object 轉成 map，或 schema error precedence 依欄位類型／優先級而非輸入順序。
- 輸入：前 N+1 個 unknown keys 先出現；後續欄位包含 duplicate key、malformed value 或更高優先級 fatal schema violation。
- 失效路徑：validator 在 N+1 unknown 時停止，未檢查後續 fatal error；consumer 若把摘要當完整結果，便產生不同實作者的錯誤優先序與接受語義。
- Oracle：raw token order、parser callback order、scan visited count、first-observed error、termination reason、diagnostics-incomplete marker、consumer interpretation。
- 證據層：PARSER SOURCE + VALIDATOR SOURCE + RUNNER。
- 必要補強：明確選 first-observed semantics，或規定 parser 先保證結構合法再進行 bounded diagnostics；typed incomplete status 必須由 consumer 保留與理解。

---

# 3. RC-16–RC-18 定向 Oracle

本輪依命令主攻 RC-16–RC-18；RC-19/20 非本席本輪主責，不作完整審查或驗收。

## RC-16｜Cumulative Ledger
**判定：PARTIAL / 可建立 SOURCE oracle；完整 concurrency claim 視 scope 而定。**

最小 test plan：
1. Accepted path：多 segment append 累計跨越 aggregate output cap。
2. Nested path：多層 child reservation 合計跨越 parent cap。
3. Array path：多 element 共用 document ledger。
4. Re-entrant path：helper 嘗試重置或取得新 ledger。
5. Exception path：reserve → partial operation → exception → retry。
6. Concurrency path：兩個以上 child 同時 reserve；僅在宣稱 concurrency 時必測。
7. Identity path：retry/replay/fork/process restart/request ID reuse。

事件 oracle：
- ledger_create、reserve_attempt、reserve_success/fail、child_transfer、operation_start/end、commit、release、cancel、ledger_close。
- 每事件含 request/document scope ID、operation ID、reservation ID、parent reservation ID、amount、remaining-before/after、process/task identity、monotonic sequence、outcome。
- Accepted path 中所有實際 cost 必須可對應已成功 reservation；reset、double release、negative remaining、scope duplication 均 FAIL。

Runner/Host：
- SOURCE instrumentation + deterministic interleaving runner。
- 若 ledger 宣稱跨 process，需 IPC/process-shared stress runner 與 Host evidence。
- Memory accounting 分列 live/peak/cumulative/retained，不以單一 RSS 取代。

NOT TESTABLE：
- 沒有固定 request identity lifecycle；
- 未定義 parent-child ownership/transfer；
- 未定義 concurrency support boundary；
- 只提供 final counter，沒有事件序列或 accepted path trace。

## RC-17｜Preflight & Online Work
**判定：PARTIAL / SOURCE + INSTRUMENTED RUNNER 可測；hard CPU bound 仍須另證。**

最小 test plan：
1. Integer 巨型 digit input：確認 domain/digit reject 先於 decimal materialization。
2. String escape expansion：超長連續需 escape 字元；量 preflight scan、temporary buffer、write pass。
3. Mutable source schedule：preflight/write 之間改變來源，必須拒絕或使用 immutable capture。
4. Long-prefix keys：比較大量共同前綴 keys。
5. Sort budget exhaustion：比較中途觸發 work budget，確認及時 abort。
6. Partial cleanup：abort 後量 cleanup visits、temporary bytes、remaining references。
7. Sink failure：short write/cancellation/retry，確認 reservation 與已輸出 bytes 不被錯誤回滾。

事件 oracle：
- preflight_reserve、preflight_scan_chunk、segment_length_result、output_reserve、write_chunk、compare_reserve、compare_chunk、sort_abort、cleanup_chunk、sink_failure。
- 每 chunk 先有成功 charge，再有相應 read/compare/write；actual output bytes 不得超過 aggregate reserved bytes；cleanup 必須在明確 bounded work 內完成。
- Comparator 完成後才補記 compared bytes，或 preflight 先建立完整 escaped segment，均 FAIL。

Runner/Host：
- SOURCE event instrumentation + adversarial fixtures + deterministic runner。
- Allocator/CPU/wall-clock 為指定 runner measured evidence。
- 若聲稱 hard CPU deadline，需 OS/Host quota 或可審核 worst-case proof。

NOT TESTABLE：
- comparator 無法暴露 bounded read chunks；
- encoder/preflight 使用未覆蓋 native path；
- source 可變但沒有 capture identity；
- cleanup 沒有上界或無法在 abort 後觀察。

## RC-18｜Diagnostic Scan Bound
**判定：PARTIAL / SOURCE-TESTABLE；完整 consumer semantics 需跨元件測試。**

最小 test plan：
1. STOP_AT_N_PLUS_1：N unknown + 1 unknown，確認停止位置與掃描數。
2. BOUNDED_FULL_SCAN：超過 MAX_SCAN_MEMBERS，確認 bounded reject。
3. 長 key：key bytes/work 超限，確認不先完整 decode/format。
4. Hash collision/adversarial membership：量 probe/work 或採 bounded key representation。
5. Special-method spies：hash/eq/str/repr/iter 不觸發未授權 hook。
6. Parser ordering：raw token order 與 map iteration order 差異。
7. Downstream：incomplete diagnostic 不可被當成完整 validation success 或完整 error inventory。

事件 oracle：
- member_visit、key_scan_chunk、key_validate、schema_lookup、unknown_detected、diagnostic_retain、scan_stop、scan_budget_reject、diagnostics_incomplete。
- 每次 member visit/key scan/schema lookup 先扣相應 work；visited、unknown seen、retained、key bytes、work、output bytes、termination reason 分開計數。
- STOP_AT_N_PLUS_1 不得宣稱完整分類；BOUNDED_FULL_SCAN 不得超過 scan/work caps。

Runner/Host：
- SOURCE instrumentation + deterministic parser/validator runner。
- 若 hash table 或 native parser internals 不可觀察，相關 work guarantee 標 UNKNOWN / MEASURED_ENVELOPE。
- Consumer fail-closed 需多元件測試。

NOT TESTABLE：
- input order 未定義；
- unknown detection 成本無法觀察；
- incomplete marker 沒有 typed contract；
- 無法分辨 parser reject 與 diagnostic truncation。

---

# 4. 是否仍存在不同實作者的不同安全語義？

**是。至少以下六處仍可能產生不同結果：**

1. Meter log 可否丟棄、聚合或阻塞；丟棄後何種 evidence 仍足以證明拒絕。
2. Parent-child reservation 可否再轉授、取消後如何釋放、retry/fork 是否沿用原 ledger。
3. Duplicate-before-pair-allocation 的 pair allocation 具體包含哪些 parser 內部容量與 reference。
4. Preflight scan 與 write pass 是否必須讀取同一 immutable capture；mutable source 如何處理。
5. Comparator 的 charge 粒度是每 byte、每 code unit、每 bounded chunk，或 comparator 完成後。
6. STOP_AT_N_PLUS_1 的 source order、error precedence 與 incomplete diagnostics consumer semantics。

這些會改變資源上界、錯誤結果或資料語義，不是單純實作細節，應在 normative freeze 前裁決。

---

# 5. 最低必要修訂建議

1. Meter self-budget：meter event storage、queue、lock、counter update 必須有界；定義 evidence overflow/drop policy。
2. Ledger lifecycle：request identity、reservation ownership/transfer、cancellation、retry/replay/fork、idempotent release、concurrency linearization。
3. Memory accounting：分離 live、peak、cumulative allocation、retained allocator memory。
4. Parser taxonomy：定義 pair/container allocation 精確涵蓋範圍及 native allocation observability。
5. Preflight identity：preflight 與 write 必須使用同一 immutable capture；兩次掃描都納入 work budget。
6. Comparator chunking：comparator 讀取每個 bounded chunk 前先 charge；否則降級為有證明的 worst-case bound 或 measured envelope。
7. Diagnostic order：定義 raw input order/parser order、first-observed error precedence、incomplete typed status 與 downstream handling。
8. RC evidence matrix：SOURCE、RUNNER、HOST 分開判定；meter/ledger observer effect 與 instrumentation blind spots 列入每份報告。

本席不補造資源數值、不選擇保留政策、不建立 normative vectors。

---

# 6. 最終判定

| 模組 | 判定 |
|---|---|
| Meter Contract | PARTIAL |
| Budget Ledger | PARTIAL |
| Parser Admission | PARTIAL |
| Non-materializing Preflight | PARTIAL |
| Online Sort Work | PARTIAL |
| Bounded Diagnostic Scan | PARTIAL |
| RC-16 | PARTIAL；可建立最小 SOURCE oracle |
| RC-17 | PARTIAL；需 bounded comparator/preflight instrumentation |
| RC-18 | PARTIAL；需定義 scan order / incomplete semantics |

**V0.3 定向審查結論：DESIGN DRAFT / REVIEW REQUIRED / NOT ACCEPTED。**

V0.3 已顯著縮小 V0.2 的語義缺口，但 Meter、Ledger、Parser、Preflight、Sort、Diagnostics 的計量邊界仍有未封閉處。尤其「計量本身的成本」與「每個 primitive/chunk 之前 charge」必須落到可觀察事件與有界 evidence，否則 meter-before-cost 仍只是規格文字。

## Scope compliance
- 只追加本席獨立報告至既有 LIHUO-LOCALITY-001 PR #96 branch。
- 未修改 LIHUOAISYS MAIN、PR #185/#186、他席 branch 或工程 source。
- 未 merge、deploy、Core/Host integration。
- 未執行工程 runner、benchmark 或 Host test。
- 未選擇待裁決政策、未補造資源數值、未建立 normative vectors。
- 未閱讀 ZERO / GODHUNTER 未交付報告。

**End of PARALLAX Repair Contract V0.3 Targeted Review 001.**