# PARALLAX_REPAIR_CONTRACT_V02_INDEPENDENT_REVIEW_001

**席位：** LH-N-120｜烈焰妖瞳 PARALLAX  
**任務：** Repair Contract V0.2 第二輪獨立契約反向審查  
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**審查基準：** LIHUOAISYS Issue #161 Comment 7883259474  
**命令：** LIHUOAISYS Issue #161 Comment 7883262072  
**V0.1 本席報告：** PARALLAX_REPAIR_CONTRACT_REVIEW_001.md  
**本文件性質：** 獨立契約審查；不是工程修補、不是實作測試結果、不是安全驗收。

---

# 0. 總判斷

**V0.2 明顯改善了 V0.1：** 它把「有限制」改寫成計量單位、拒絕階段、昂貴操作、事件證據與適用層級，並把 RC-01–RC-15 轉成可審查的 oracle。方向上值得保留。

但本席判斷：**V0.2 目前仍是有重大未封閉語義缺口的 DESIGN DRAFT；尚不能直接作為唯一、無歧義、可一致實作的 normative contract。**

主要缺口：

1. T1 的範圍與多階段預算生命週期尚未形式化。
2. G1-B bounded-copy 缺少可證明的來源穩定性／擷取一致性定義。
3. G2 parser hook timing 與 parser 內部 allocation 次序，仍不足以排除拒絕前已配置完整 pairs/token/object。
4. G3 append 前長度計算本身可能先做昂貴轉換或配置。
5. G6 first-N accumulation 尚未定義完整掃描、提前停止與錯誤分類。
6. G5 observed snapshot 標記的下游強制性不足。
7. G7 digest preimage、envelope bytes 與 digest value 的關係未精確定義。
8. T0–T3 在多執行緒、多進程、外部 allocator/parser 場景的因果證據仍需明確規範。

總體法位：

- CONTRACT DIRECTION: AGREE
- CONTRACT COMPLETENESS: PARTIAL
- IMPLEMENTATION ACCEPTANCE: NOT AUTHORIZED / NOT TESTED
- G1–G7：沒有任何一項可僅憑目前草案標為完全 AGREE 並視為已可驗收。

本輪沒有執行工程 source 修補，也沒有宣稱已在 V0.2 上完成 runner 測試。

---

# 1. G1–G7 逐條審查

## G1｜Ingress Identity & Capture
**判定：PARTIAL**

同意：exact immutable bytes 與 bounded-copy adapter 分流；MAX_INPUT_BYTES 必須由真正接收資料的層執行；API 內部檢查不能證明 Host 前面沒有 buffering；BOUNDED INPUT / MEMORY ENVELOPE NOT ESTABLISHED 是必要降級法位。

未閉合：
- G1-B 未定義來源在 bounded copy 期間可否被其他 thread/process/device 修改，以及修改時 copy 的語義。
- bounded-copy 只約束最多複製多少資料，不代表複製出的 bytes 對應來源某個單一時點。
- mutable buffer、shared memory、memory-mapped region 或外部 buffer protocol 可能在 size check 與 copy 之間發生長度／內容競爭。
- exact immutable bytes 也須定義 immutable 是語言型別、底層 backing storage，還是 Host ownership 保證。

必要補充：定義 capture linearization point，或明確聲明不提供 atomic source capture；定義 G1-B 來源穩定性前置條件、copy 期間變動結果與失敗／重試政策；把 network/IPC receive、Host buffer、API parameter、copy output 分層記錄。

## G2｜Parse Bounds
**判定：PARTIAL**

同意：raw lexeme bytes、decoded code points、decoded UTF-8 bytes、depth、nodes、members、numeric lexeme 分開計量；duplicate-key「map acceptance 前拒絕」與「pairs allocation 前拒絕」不可混稱；raw input cap 不自動證明 parser memory bound。

未閉合：
- MAX_TOTAL_RAW_TOKEN_BYTES 依賴 parser 如何暴露 token。若 parser 先配置完整 token、pair list 或 subtree 才呼叫 hook，計數只是事後觀測。
- map acceptance 前拒絕，不代表 duplicate 被辨識前沒有累積無界 pair entries。
- MAX_STRING_CODEPOINTS / MAX_STRING_UTF8_BYTES 必須說明逐段計數或完整字串配置後才計數。
- Numeric limits 尚未定義 exponent grammar、leading zeros、negative zero、integer/float 分流及 conversion overflow/error 的精確順序。
- 非法 UTF-8、lone surrogate、NaN、Infinity、escape sequence 的拒絕位置須綁定具體 parser adapter。

必要補充：parser adapter 提供可審計逐 token／逐 pair event contract，或明確標示只能事後觀測；RC-03/04/05 報告拒絕前已完成的 allocation 與已消費 raw bytes/work。若 parser 不支援 pre-allocation hook，只能標 POST-ALLOCATION REJECTION / MEMORY ENVELOPE MEASURED。

## G3｜Canonical Output & Ordering Bounds
**判定：PARTIAL**

同意：MAX_CANONICAL_BYTES 按實際輸出 bytes 計量；member、raw key、encoded key、sort buffer 與 output buffer 分開計量；streaming writer 不代表 sorting constant-memory；external sort 必須計入暫存空間、I/O 與 cleanup。

未閉合：
- append 前取得下一段長度，可能先將巨型 integer 轉成 decimal string、將 Unicode escape 成暫存字串、將 key 編碼成完整 UTF-8 bytes，或建立 encoded-key cache。
- 若這些步驟先發生，append 前檢查仍晚於主要配置。
- 長共同前綴 key 可能令比較成本遠高於 member count。
- member cap、sort reference cap、output cap 必須在各自首次 materialization 前執行。

必要補充：定義 measure_segment，不得產生完整 encoded segment；對 integer、string escape、UTF-8 key、number formatting 各定義 preflight oracle；定義 comparison count 與 compared code units/bytes，或降級為 measured envelope / HOST quota。

## G4｜Canonicalization Semantics
**判定：PARTIAL**

同意：不得默認 Python json.dumps(sort_keys=True) 等同 RFC 8785/JCS；JCS 與 LIHUO Profile 必須比較 number domain、UTF-16 sorting、ECMAScript number formatting、Unicode 與 migration；決策未完成前不得建立 normative golden vectors 或宣稱跨 runtime equality。

未閉合：
- 符合規範的實作版本、conformance suite 版本及 errata 更新政策未定義。
- JCS 超出 I-JSON domain 的拒絕行為需明確。
- LIHUO Profile 若不 normalize，需明確說明不同 normalization form 是否永遠視為不同資料。
- 正式 vectors 的核准者、版本與變更程序未指定。

必要補充：Profile spec 需有版本化文件、內容 digest、conformance suite identity 與核准程序；決策前 canonical equality claim 標 NOT TESTABLE / DECISION OPEN。

## G5｜Snapshot / Object Adapter Semantics
**判定：PARTIAL**

同意：Snapshot Integrity 與 Atomic Source Snapshot 分開，是 V0.2 重要改進；private lock、GIL、deepcopy 不足以證明 atomicity；三種路線應交由權責者裁決。

未閉合：
- OBSERVED_NON_ATOMIC 若只是 metadata，consumer 可以不傳遞、不檢查或直接剝除。
- 即使 marker 綁入 digest envelope，也需定義 downstream verification API 是否拒絕把它當 atomic source state。
- immutable ownership 需定義所有 writer 的封閉世界邊界；native extension、shared memory 或 bypass writer 可能繞過單一語言層 lock。
- observed snapshot 的遍歷順序及多次讀取同一容器的行為未規定。

必要補充：marker 成為不可剝除的 typed semantic field，由每個 downstream consumer 強制檢查；不理解 marker 的 consumer 必須拒絕。規定 serialization、copy、storage、re-export、grant/verification 的語義傳播。RC-10 增加 marker stripping / consumer downgrade 測試。

## G6｜Bounded Diagnostics & Work
**判定：PARTIAL**

同意：first-N 必須早於 set/sort/join；diagnostic item/byte、單一 key、aggregate work 分開限制；禁止 attacker-controlled special methods；Python work counter 不可冒充 OS CPU hard deadline。

未閉合：
- first-N 的 N 是保留 N 個，還是檢查 N 個後停止？
- 若需知道是否還有更多 unknown keys，可能仍要掃完整容器。
- full scan 的 key iteration、hash/equality、membership test 成本不受 diagnostic byte cap 限制。
- 第 N+1 個 unknown key 即拒絕時，錯誤語義需區分欄位不合法與診斷收集上限。
- 計算 diagnostic bytes 若先呼叫 str/repr/UTF-8 encode/join，仍可能先配置完整字串。

必要補充：定義 bounded scan：最多掃描多少 members、最多記錄多少 unknowns、是否提早拒絕、是否回報 diagnostics incomplete。RC-12 驗證掃描次數與診斷累積次數，不只看最終 message 長度。

## G7｜Digest / Trust Separation & Envelope
**判定：PARTIAL**

同意：digest 不證明作者、來源真實性、權利、Grant issuer 或 authority；profile ID/version/spec identity、algorithm、canonical byte length 與 canonical bytes 必須綁定；legacy namespace 隔離、unknown profile = UNVERIFIABLE、injective framing 都正確。

未閉合：
- digest value 被列為 envelope 綁定欄位，但未定義它是否屬於 hash preimage；若包含自身會循環，若不包含需區分 digest_preimage、envelope_payload、envelope_record。
- 長度前綴位寬、endianness、字串編碼、欄位順序、未知欄位政策與版本升級政策未指定。
- profile spec digest 的 algorithm/encoding 也需明確。
- domain separation tag 的精確 bytes 與終止符政策未定義。
- Profile ID/version 不重用需要 registry owner 與撤銷／保留規則。

必要補充：分開定義 canonical_bytes、digest_preimage、envelope_record；明確 digest_value 不包含在自身 preimage，除非採明確雙層 hash；定義 framing primitive 與 registry 管理責任。

---

# 2. 新增／未解反例（8 項）

以下是契約層反例，不代表已在實作中利用成功。每項列前置條件、輸入、失效路徑、oracle 與證據層。

## V2-P01｜G1-B bounded-copy 期間來源變動
**對應：** §2 G1.1 G1-B、G5、§3 No Re-read  
**分類：** CONTRACT AMBIGUOUS / SOURCE-TESTABLE if mutable adapter exists

- 前置條件：adapter 接受 mutable byte buffer、shared memory 或可被其他 writer 修改的來源。
- 輸入：一段長度固定或可變的 JSON bytes；copy 期間另一 writer 以受控 schedule 修改前半段與後半段。
- 失效路徑：size check 通過 → copy 開始 → source mutation → copy 完成；結果可能是混合時間狀態。長度不變時 byte cap 不會發現。
- Oracle：source event trace、copy read chunk trace、mutation sequence、captured bytes；判斷產物是否對應任何單一來源版本。不能證明 atomic 時須標 OBSERVED_NON_ATOMIC 或拒絕。
- 證據層：SOURCE + RUNNER；shared-memory／真實 Host writer 為 HOST-DEPENDENT。
- 缺口：G1-B 未定義來源穩定性與 linearization point。

## V2-P02｜G2 duplicate-key hook 前已配置完整 pairs
**對應：** §2 G2 duplicate-key policy / parser allocation envelope；§4 RC-03、RC-05  
**分類：** CONTRACT PARTIAL / PARSER-SOURCE-TESTABLE

- 前置條件：parser 使用 object-pairs hook，但 callback 在完整 pairs list 建立後才呼叫。
- 輸入：單一 object 含大量重複 key，總 raw bytes 在 input cap 內。
- 失效路徑：parser 先配置 O(n) pair tuples/list → callback 發現 duplicate → reject。map acceptance 前拒絕成立，但 pairs allocation 已發生。
- Oracle：pair allocation event counter、callback sequence、peak allocation、duplicate reject sequence；分別報告 map 未接受與 pairs 已配置數量。
- 證據層：PARSER SOURCE + RUNNER；部署 peak envelope 為 HOST-DEPENDENT。
- 缺口：RC-03 必須把 pre-reject allocation 上界納入 oracle。

## V2-P03｜G3 append preflight 自己先建立巨大 segment
**對應：** §2 G3.1–3；§3 Budget-Before-Cost；§4 RC-06  
**分類：** CONTRACT AMBIGUOUS / WRITER-SOURCE-TESTABLE

- 前置條件：writer 為取得下一段長度，先呼叫完整 serializer、str(int)、escape routine 或 key.encode()。
- 輸入：單一巨型 integer、長 Unicode string、需要大量 escaping 的 key/value。
- 失效路徑：measure next segment → materialize 巨大 temporary string/bytes → 得到長度 → 超過 MAX_CANONICAL_BYTES → reject。最終 output buffer 沒超限，但主要 expansion 已發生。
- Oracle：segment-materialization hook、allocation event sequence、measure/append/reject event；要求計量不得先完整物化 segment。
- 證據層：WRITER SOURCE + RUNNER。
- 缺口：append 前計長度未要求 non-materializing measurement。

## V2-P04｜G3 長共同前綴 key 的比較成本擴張
**對應：** §2 G3.2、G3.4；§4 RC-07  
**分類：** CONTRACT PARTIAL / SOURCE-TESTABLE WORK ORACLE

- 前置條件：排序使用逐字元／逐 byte lexicographic comparison，無 compared-unit counter。
- 輸入：大量 key 共用極長前綴，僅最後少數 bytes 不同。
- 失效路徑：member count 與 aggregate key bytes 各自仍在上限內，但排序反覆比較長共同前綴，累計比較 bytes 遠高於 member count。
- Oracle：comparison count、compared code units/bytes、sort buffer peak、CPU measurement scope。
- 證據層：SOURCE + RUNNER。
- 缺口：未指定比較單位及與 key length 的乘積上界。

## V2-P05｜G6 first-N 診斷仍須全量掃描
**對應：** §2 G6.1–3；§4 RC-12  
**分類：** CONTRACT AMBIGUOUS / SOURCE-TESTABLE

- 前置條件：validator 必須確定未知欄位數量，或完成所有 schema checks 才決定錯誤集合。
- 輸入：超大 object，前 N 個欄位正常，最後一個才 invalid；或 unknown keys 分散於整個 object。
- 失效路徑：只保存 first-N diagnostics，但仍遍歷全部 members、執行 membership checks、hash/equality 與欄位分類。
- Oracle：scanned member count、unknown detection count、diagnostic item count、work counter、reject sequence；確認 N+1 是否提早拒絕。
- 證據層：SOURCE + RUNNER。
- 缺口：first-N 沒定義限制 scan 還是只限制 output。

## V2-P06｜G5 observed snapshot marker 被下游剝除／忽略
**對應：** §2 G5、G7；§3 Evidence-Layer Invariant；§4 RC-10、RC-15  
**分類：** CONTRACT GAP / SOURCE + CONSUMER TESTABLE

- 前置條件：選擇 OBSERVED_NON_ATOMIC 路線；下游 consumer 接受一般 canonical bytes 或 envelope。
- 輸入：帶 marker 的 snapshot，經舊 consumer、欄位白名單 serializer 或 export adapter 轉換。
- 失效路徑：consumer 忽略／刪除 marker → 重新包裝為一般 verified snapshot → 後續 consumer 當成 atomic source state。
- Oracle：每次轉換前後 marker presence、consumer accept/reject、unknown marker handling；不理解 marker 的 consumer 必須拒絕。
- 證據層：SOURCE + MULTI-COMPONENT；真實 Host pipeline 為 HOST-DEPENDENT。
- 缺口：沒有規定不可剝除 typed field / envelope binding 與 consumer enforcement。

## V2-P07｜G7 digest envelope 的 preimage 循環與 framing 未定義
**對應：** §2 G7；§4 RC-08、RC-15  
**分類：** CONTRACT AMBIGUOUS / FORMAL-SOURCE-TESTABLE AFTER DECISION

- 前置條件：envelope schema 將 digest value 列為被綁定欄位，但未區分 hash preimage 與完整 envelope record。
- 輸入：相同 canonical bytes、profile identity 與 algorithm；不同實作對 digest 是否納入 preimage、長度前綴位寬、endianness 或文字編碼作不同解讀。
- 失效路徑：實作 A hash 欄位集合；實作 B hash 含 digest 欄位的 envelope，或使用不同 framing；都聲稱遵循 bind all fields，卻得到不同結果或循環定義。
- Oracle：normative envelope byte vector、preimage byte vector、digest vector；跨語言逐 byte 比較。
- 證據層：FORMAL/SOURCE + MULTI-RUNTIME。
- 缺口：未定義 digest preimage、envelope payload、envelope record 三者關係。

## V2-P08｜T1 ACCEPT 後累積預算被錯當成一次性檢查
**對應：** §1.1 T1；§1.2 Budget Classification；§2 G3/G6；§3 Budget-Before-Cost  
**分類：** CONTRACT AMBIGUOUS / CROSS-GUARANTEE

- 前置條件：單一 request 有多個 key、segment、diagnostic append 或 nested container；T1 對初始預估作 ACCEPT。
- 輸入：每個單項都低於局部限制，但累計 bytes/work 超過 aggregate budget。
- 失效路徑：T1 ACCEPT → 多次 append/materialization → 每次只檢查局部上限，未持續累計 → aggregate output/work 超限。
- Oracle：per-request budget ledger、每次 charge/append event、aggregate counter；每次 expansion 須先 reserve/charge，總量不可漏計。
- 證據層：SOURCE + RUNNER。
- 缺口：§1.1 說 ACCEPT 後每次擴張受同一預算控制，但未定義 reservation/charge/release 與併發共享計量語義。

---

# 3. RC-01–RC-15 Oracle 審查

分類：SOURCE-TESTABLE 可在指定 source/instrumentation 下觀察；HOST-DEPENDENT 需真實 ingress/Host/IPC/quota；NOT TESTABLE 表示缺少政策決策、實作介面或 normative profile。單一 RC 可有多個證據層，SOURCE PASS 不得升格 HOST PASS。

| RC | 必須觀察的 oracle | 證據層 | PARALLAX 判斷 |
|---|---|---|---|
| RC-01 Ingress type/body cap | exact type gate；各 ingress 層 byte count；reject 前無無界 buffering/copy | SOURCE + HOST | PARTIAL。函式內 type gate 可 SOURCE 測；upstream receive/buffering 必須 HOST 測。G1-A/B 未裁決前不能全項 PASS。 |
| RC-02 Mutable capture | immutable bytes 或 bounded capture；controlled mutation schedule；non-atomic marker | SOURCE；真實上游 HOST | PARTIAL。G1-B source stability/linearization 未定義；marker consumer enforcement 未列入 oracle。 |
| RC-03 Duplicate keys | raw duplicate fixture；map acceptance 前拒絕；pairs allocation 記錄 | PARSER SOURCE + RUNNER | PARTIAL。量測 duplicate 發現前已累積 pairs 數量/bytes；callback reject 不夠。 |
| RC-04 Parse budgets | raw token、decoded string、numeric lexeme、depth/node/member counters；reject 早於 conversion/expansion | PARSER SOURCE | PARTIAL。需驗證 parser hooks 是否 pre-allocation；parser 選擇未裁決，正式 profile acceptance NOT TESTABLE。 |
| RC-05 Parser allocation | parser/runtime、allocation hooks、peak memory、密度 envelope | SOURCE + RUNNER；部署 HOST | PARTIAL。measured envelope 可重現但不等於 hard memory bound；部署餘裕須 HOST 證明。 |
| RC-06 Output cap | append 前計量；無完整超限 output buffer | WRITER SOURCE | PARTIAL。還須證明 measure-next-segment 不先 materialize segment，涵蓋 integer/string/key encoding。 |
| RC-07 Key ordering | member/key/sort buffer pre-budget；comparison count、buffer peak、CPU scope | SOURCE + RUNNER | PARTIAL。加入 compared units/bytes，測長共同前綴 key；wall-clock 只屬 runner measurement。 |
| RC-08 Canonical vectors | profile 裁決；跨 runtime canonical/envelope/digest exact bytes | SOURCE + MULTI-RUNTIME | NOT TESTABLE until G4/G7 decisions。不得先建立 normative vector 或用探索向量代替。 |
| RC-09 Validation/hash binding | exact validated bytes == exact hash input bytes；mutation 不改變固定 bytes | SOURCE | SOURCE-TESTABLE。逐 byte 記錄 identity，不只比較 digest；object ingress 需 deterministic mutation schedule。 |
| RC-10 Snapshot mutation | detached integrity、mixed-time read、bypass writer 分開測 | SOURCE；multi-process/Host HOST | PARTIAL。marker stripping/downstream downgrade 未納入；atomicity 需真實 synchronization boundary。 |
| RC-11 Pre-budget allocation | allocation/materialization event sequence；budget decision 先於配置 | SOURCE + RUNNER | SOURCE-TESTABLE for instrumented operations。tracemalloc/RSS 只佐證；需 hook 覆蓋 relevant allocator/encoder/parser path。 |
| RC-12 Diagnostic amplification | first-N before set/sort/join；bytes/items/work/repr/str bounded | SOURCE + RUNNER | PARTIAL。測完整掃描成本、N+1 提早拒絕政策及 diagnostic-incomplete 標記。 |
| RC-13 Hostile special methods | bool/repr/str/iter/hash/eq spies；未授權 hook 不觸發 | SOURCE | SOURCE-TESTABLE for enumerated hooks。需定義允許範圍；native/bypass hook 可能 HOST-DEPENDENT。 |
| RC-14 Frozen source integrity | runner 前後核對指定 Git Blob/commit；artifact 綁定 job/environment/manifest | RUNNER | RUNNER-TESTABLE。固定 manifest schema、commit identity、artifact digest 與 runner identity；不能只存檔名。 |
| RC-15 Profile migration | legacy namespace、profile spec digest/ID/version、unknown profile reject、envelope vectors | SOURCE + MULTI-RUNTIME | NOT TESTABLE until G4/G7 decisions。Registry owner/ID non-reuse enforcement 未定義。 |

### RC-01–RC-15 總結

- 可先建立 SOURCE oracle：RC-09、RC-11、RC-13；RC-06/07/12 補上 preflight/work semantics 後可建立。
- 需要真實 HOST 證據：RC-01 upstream ingress、RC-02 真實 capture source、RC-05 deployment memory envelope、RC-10 cross-process/bypass writers。
- 受政策決策阻塞：RC-08、RC-15；RC-03/04 受 parser 選擇與 hook timing 阻塞。
- 不可用 tracemalloc 單獨判 PASS：RC-05、RC-11；也不可用最終 exception 代替 RC-03/04/06/07/12 的時序 oracle。

---

# 4. 語義矛盾、未定義術語與過度承諾

## 4.1 T1 ACCEPT 與持續 charge
不是邏輯矛盾，但缺少狀態機：ACCEPT 是否只表示 admission accept？每次 append 是否有新的 local T1？budget 是 reserve、charge-before-operation 還是事後記帳？exception 時是否釋放？多執行緒是否共用同一 request ledger？

建議將 admission decision 與每個 costly operation 的 budget authorization 分開定義；T1 不應只有單一全流程意義。

## 4.2 T2 FIRST COSTLY OPERATION
對 parser、allocator、native extension、buffer protocol、encoder、sort comparator，昂貴操作可能不在同一可觀察層。若 instrumentation 只包 Python function call，底層配置可能已先發生。

建議每個保證列出操作白名單／成本事件集合及 instrumentation 覆蓋範圍；無法觀察者標 UNVERIFIABLE。

## 4.3 Input bound 與 memory bound
V0.2 正確區分 raw byte cap 與 parser memory bound；但若沒有 Host 上游 buffering 觀察點，RC-01 的「拒絕前無無界 buffering」無法由 SOURCE runner 完整驗收。

建議拆成 SOURCE API contract 與 HOST ingress contract 兩份結果，不合併為單一 PASS。

## 4.4 Snapshot marker 強制傳播
若 marker 不是不可剝除的 typed field，這項保證只是流程約定，而非機器可驗收性質。增加 marker stripping、unknown marker、legacy consumer、re-export downgrade 負向 vectors。

## 4.5 G7 Profile Registry 權責
Profile ID/version 不重用需有權威 registry。若實作者自行維護清單，跨系統可能同 ID 不同語義。需定義 owner、registration、revocation、deprecation、spec digest、collision policy、unknown profile handling。

## 4.6 MAX_TOTAL_RAW_TOKEN_BYTES 可實現性
此計數需 parser 暴露 raw lexeme boundary。若採 streaming parser 可實現；若採 callback parser，可能只在 token materialization 後計數。需分開 pre-allocation enforceable 與 post-materialization measured。

## 4.7 Memory bound 承諾邊界
measured envelope 不是 hard bound。建議固定使用：
- MEMORY-HARD-BOUNDED：有可證明 enforceable cap；
- MEMORY-MEASURED-ENVELOPE：特定 runtime/workload 量測；
- HOST-QUOTA-BOUNDED：外層 OS/container 限制；
- UNKNOWN：沒有足夠證據。

不得把後三者統稱 memory bounded。

---

# 5. 最低必要修訂建議（不代替權責者決策）

本席不選 JCS 或 LIHUO Profile、不選 G1-A/B、不選 snapshot route、不補資源數值、不建立 normative vectors。

建議 V0.2 補足：

1. T1 state machine：admission accept 與 per-operation budget authorization 分離；每次 expansion 先 reserve/charge 再執行。
2. G1-B source consistency：定義 mutable source capture semantics、linearization point 或明確 non-atomic status。
3. G2 parser events：定義 token/pair/object allocation 可觀察階段；事後 hook 不得稱 pre-allocation reject。
4. G3 non-materializing preflight：長度估算不得建立完整 encoded segment；對 numeric conversion、escape expansion、UTF-8 key encoding 指定 oracle。
5. G3 sort work：定義 comparison count 與 compared bytes/code units，或降級 measured envelope。
6. G5 marker enforcement：observed marker 在所有 consumer 保留並驗證；unknown consumer 拒絕。
7. G6 scan semantics：first-N 限制 scan 或只限制 output 必須明確；若 full scan，須有 member/work cap。
8. G7 envelope framing：定義 canonical bytes、digest preimage、envelope record；digest value 不得不明確地包含在自身 preimage。
9. RC-01–RC-15 evidence matrix：每項分列 SOURCE / RUNNER / HOST 子結果，禁止單一 PASS 遮蔽不同層級 UNKNOWN。
10. Profile registry governance：定義 ID/version/spec digest 核發、保留、撤銷與 unknown profile 處置責任。

---

# 6. 最終結論

**V0.2 比 V0.1 更接近可測契約，但目前仍不能判定為完整、無歧義或可直接實作。**

本席提出 8 個新／未解反例，覆蓋 G1-B mutable capture、G2 duplicate pairs allocation、G3 preflight self-allocation、G3 long-prefix sorting work、G6 full-scan diagnostic work、G5 downstream marker stripping、G7 digest preimage/framing、T1 ACCEPT 後 aggregate budget 累積。

其中 V2-P01、P03、P05、P06、P07、P08 必須在契約文字補強後，才有一致的 PASS/FAIL oracle。

- G1–G7：PARTIAL / no full AGREE。
- RC-01–RC-15：多數有 oracle 骨架，但多項仍依賴 policy decision、parser selection 或 HOST evidence。
- V0.2：DESIGN DRAFT / DECISIONS OPEN / REVIEW REQUIRED / NOT ACCEPTED。

本席沒有執行工程 source 修改，沒有選定任何保留給權責者的政策，沒有補造資源數值，沒有將探索性 vectors 升格為 normative。

## Scope compliance
- 僅追加本席獨立 V0.2 review 文件至本席既有 LIHUO-LOCALITY-001 PR branch。
- 未修改 LIHUOAISYS MAIN。
- 未修改官方 PR #185/#186。
- 未閱讀 ZERO/GODHUNTER 未交付的分支或報告。
- 未 merge、部署、Core/Host integration。
- 本報告不構成工程實作授權或安全驗收。

**End of PARALLAX Repair Contract V0.2 Independent Review 001.**
