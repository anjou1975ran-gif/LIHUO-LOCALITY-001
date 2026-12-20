# ZERO｜LH-N-130｜Repair Contract V0.2 第二輪契約反向審查

**文件法位：** INDEPENDENT CONTRACT REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY  
**基準草案：** LIHUOAISYS Issue #161, Comment 7883259474  
**審查命令：** LIHUOAISYS Issue #161, Comment 7883262072  
**前輪報告：** \`ZERO_REPAIR_CONTRACT_REVIEW_001.md\`  
**本輪主責：** G4 / G5 / G7；共同審查 G1–G7、RC-01–RC-15  
**結論摘要：** V0.2 明顯改善了契約的可反駁性及證據分層，但仍不能直接成為唯一、可跨實作驗收的完整契約。主要未解點不是缺少更多 MAX 數值，而是「計量本身的成本」、「拒絕前的因果證明」、「observed snapshot 語義傳遞」及「digest envelope 的精確雜湊範圍」仍未封閉。

---

## 1. 總判定

| Guarantee | ZERO 判定 | V0.2 已改善之處 | 仍不能宣稱的部分 |
|---|---|---|---|
| G1 Ingress Identity & Capture | PARTIAL | §2 G1 區分 immutable bytes 與 bounded-copy；明確揭露 upstream buffering | bounded-copy 的來源穩定性、捕獲一致性及量測成本尚無唯一操作語義 |
| G2 Parse Bounds | PARTIAL | §2 G2 拆開 raw token、decoded string、numeric lexeme、結構計量及 duplicate-key 階段 | Parser hook 發生時點與 parser 內部預先配置的界線仍未固定；數值轉換成本未封閉 |
| G3 Canonical Output & Ordering Bounds | PARTIAL | §2 G3 將 writer、sort buffer、key materialization、work 分開 | 計量 key/encoded bytes 本身的成本、排序工作量與記憶體證據仍不充分 |
| G4 Canonicalization Semantics | PARTIAL | §2 G4 設置 JCS / LIHUO Profile 決策閘門，禁止默認 Python json 等同 JCS | Option JCS 的 profile 邊界、I-JSON 子集、數字解析入口與跨實作 conformance 尚未唯一化；Option LIHUO 仍只是待填規格清單 |
| G5 Snapshot / Object Adapter | PARTIAL | §2 G5 分開 Snapshot Integrity 與 Atomic Source Snapshot，指出 GIL/deepcopy/私有 lock 不足 | OBSERVED_NON_ATOMIC 標記如何不可移除地傳遞、被驗證、被下游拒絕及防止語義升格未定義 |
| G6 Bounded Diagnostics & Work | PARTIAL | §2 G6 first-N、有限摘要、special-method 限制及 CPU deadline 分層 | first-N 的選取順序與確定性、計量器自身工作、logger/traceback/exception side effects 未納入完整邊界 |
| G7 Digest / Trust Separation & Envelope | PARTIAL | §2 G7 加入 domain tag、format version、profile/spec identity、algorithm、length、legacy namespace | digest 欄位是否在 hash preimage 內造成自我參照；envelope 的精確 byte grammar、spec digest 的定義及 algorithm policy 未定 |

**整體：AGREE WITH DIRECTION / PARTIAL AS CONTRACT.**  
本席不把任何一項標成完整 AGREE。這不是否定 V0.2 的設計方向，而是表示每項仍有至少一個會改變可接受輸入、輸出或可證明範圍的契約缺口。

V0.2 的「DECISIONS OPEN / NOT ACCEPTED」法位正確。現階段不應建立 normative golden vectors，也不應把 RC 的測試框架成功當成 contract acceptance。

## 2. G4 — Canonicalization Semantics

### 2.1 Option JCS 與 Option LIHUO 的比較仍不夠對稱

V0.2 §2 G4 已正確指出 Python \`json.dumps(sort_keys=True)\` 不等同 RFC 8785，並列出 JCS 的 UTF-16 property sorting、ECMAScript number serialization、Unicode validity、duplicate-key 與 surrogate 等重要面向。

但 Option JCS 仍把數個不同層次混在「列出實際支援的 I-JSON／number domain」一句：

1. **RFC 8785 profile identity**：是完整採用 RFC 8785，還是採用一個受限子集？若是子集，它必須有自己的 profile identity/spec digest，不能只標示為 JCS。
2. **Input parsing semantics**：RFC 8785 的 canonicalization 不會替不同 parser 的數值解析差異背書。必須指定原始 JSON number lexeme 如何被解析、何時拒絕超範圍值、是否容許 parser 先轉成 binary64 再檢查。
3. **I-JSON compatibility**：須列出實際接受域及拒絕域；「支援 I-JSON」不是足夠精確的 runtime 行為規格。
4. **Duplicate member names**：必須明定拒絕的 parser 階段及 parser 是否已配置完整 pair collection。map acceptance 前拒絕，不代表 pair allocation 前拒絕。
5. **Implementation conformance**：指定實作與版本之外，還須指定對應的 RFC test vectors、錯誤類別及 unsupported-domain behavior。

Option LIHUO 則列出需自行定義的語義，但仍缺少一份可檢查的規格結構，例如 grammar、value domain、canonical byte grammar、error taxonomy、跨語言 conformance suite、profile lifecycle、相容性及 migration 規則。

**結論：** 目前可以比較「標準採用」與「自訂控制」的方向，還不能公平比較兩個已完整定義的 profile。任何實作方都不能從這段文字推導唯一結果。

### 2.2 新反例 CEX-V02-01：相同 JCS 名稱、不同輸入解析入口

- **前置條件：** 實作 A 將 JSON number 先解析成 IEEE-754 binary64；實作 B 先保留原始 lexeme，依自訂範圍規則拒絕或轉換。
- **輸入：** \`9007199254740993\`。
- **失效路徑：** A 的 binary64 解析可能失去原始整數精度；B 可以保留 lexeme 並依其 domain policy 拒絕。若 profile 只寫「JCS」而未固定 parse boundary，兩者的接受／拒絕結果可能不同。
- **可觀察 Oracle：** 記錄 raw lexeme、parser output type/value、conversion event、canonical bytes；同一 profile identity 下要求完全一致，或在 domain gate 明確拒絕。
- **證據層：** PARSER SOURCE + MULTI-RUNTIME。
- **判定：** CONTRACT AMBIGUOUS；不是 SHA collision，也不是宣稱 RFC 8785 本身有此錯誤。

### 2.3 新反例 CEX-V02-02：Unicode key 排序規則與排序前編碼

- **前置條件：** 自訂 Profile 只寫「Unicode ordering」或「encoded-key sorting」，未規定排序比較的 byte domain。
- **輸入：** object keys \`U+E000\` 與 \`U+10000\`。
- **失效路徑：** code-point order、UTF-16 code-unit order、UTF-8 byte order 可導致不同順序；實作可能在排序前先建立所有 encoded keys，令「先計量再 materialize」又有額外成本。
- **可觀察 Oracle：** exact ordered key sequence、canonical bytes、encoded-key buffer allocation event、sort comparison count。
- **證據層：** SOURCE + MULTI-RUNTIME。
- **判定：** V0.2 已要求明定排序，但尚未給出 LIHUO Profile 的實際規則；OPEN 是正確狀態。

### 2.4 G4 必須補明的最小條款

- JCS 完整採用或 JCS-derived restricted profile，必須有不同且不可混淆的 profile identity。
- 原始 lexeme 到 semantic value 的 parser contract 必須固定。
- Profile 必須定義 accepted domain、rejection stage、error code、canonical bytes。
- Golden vectors 應包含 raw input、parsed value、canonical bytes、envelope bytes、digest 及預期拒絕點。
- 跨語言一致性須比較 exact bytes，不可只比較解析後語義相等或 digest 字串格式。

## 3. G5 — Snapshot Semantics & Downstream Non-Escalation

### 3.1 兩種 Snapshot 性質的區分正確，但標記本身不是防護

V0.2 §2 G5 把 Snapshot Integrity 與 Atomic Source Snapshot 分開，是必要且正確的修正。

但「輸出攜帶 \`snapshot_semantics=OBSERVED_NON_ATOMIC\` 類型的明確標記」仍只描述標記存在，沒有定義下游如何被迫遵守它。若標記可由呼叫端刪除、重新序列化時省略、轉成一般 dict、或在另一個 envelope 中未被綁定，語義就能被升格。

### 3.2 新反例 CEX-V02-03：Observed 標記被序列化／轉接時剝除

- **前置條件：** Adapter 產生一份 detached observed snapshot，並附 \`OBSERVED_NON_ATOMIC\`；下游 API 只接收普通 JSON object 或只驗 digest，不驗 snapshot semantics。
- **輸入／操作：** 將 snapshot 複製到新 dict，省略標記，再交給要求 atomic source state 的下游消費者。
- **失效路徑：** 下游把 mixed-time observed data 當成 atomic snapshot；原始 adapter 的正確標記並未阻止語義升格。
- **可觀察 Oracle：** 下游必須拒絕缺少／未知 snapshot semantics 的輸入；對 observed 標記必須拒絕所有要求 atomicity 的操作；標記需與 envelope integrity 綁定。
- **證據層：** SOURCE；跨 process／Host routing 為 HOST。
- **判定：** CONTRACT AMBIGUOUS。V0.2 尚未定義傳遞與消費端 enforcement。

### 3.3 新反例 CEX-V02-04：Detached 不等於巢狀 detached

- **前置條件：** Adapter 只做 top-level copy，或只凍結外層 container；巢狀 list/dict 仍引用呼叫端物件。
- **輸入／操作：** snapshot 建立後，修改原始巢狀 list 的元素或巢狀 dict 欄位。
- **失效路徑：** snapshot 的 nested content 改變，違反 Snapshot Integrity；即使頂層 object identity 不變也可能誤判。
- **可觀察 Oracle：** 建立 snapshot 後記錄 exact canonical representation/bytes；修改所有可達來源 reference 後，snapshot bytes 必須不變；檢查巢狀 alias。
- **證據層：** SOURCE。
- **判定：** PARTIAL。V0.2 定義了性質，但未把 ownership/alias graph 的完成條件寫成明確 oracle。

### 3.4 新反例 CEX-V02-05：Copy 期間混合時間狀態仍可能是 detached

- **前置條件：** 允許 bounded detached observed snapshot；來源可由另一執行緒／process 同時更新。
- **輸入／操作：** writer 先更新欄位 A，再更新欄位 B；adapter 在兩次更新之間讀取 A/B。
- **失效路徑：** snapshot 完成後已與來源分離（detached），但內容是跨時間混合狀態。這符合 OBSERVED_NON_ATOMIC，卻不能被下游解讀成 atomic。
- **可觀察 Oracle：** 以可控 interleaving 記錄每個欄位讀取序號；證明產物可能不是任何單一來源狀態，並驗證 atomic-only consumer 拒絕。
- **證據層：** SOURCE 可證明 deterministic interleaving；真實多 process／外部 writer 屬 HOST。
- **判定：** V0.2 已承認非原子語義，但缺少 downstream enforcement oracle。

### 3.5 G5 必須補明的最小條款

- Snapshot semantics 是 envelope 的必填、受完整性保護欄位；不能只放在易被剝除的旁註。
- Consumer 必須採 fail-closed：缺失、未知或不支援的 semantics 均拒絕。
- Atomic-only operation 必須拒絕 OBSERVED_NON_ATOMIC；不得靠呼叫端自行宣稱。
- 明定 detached 的遞迴 ownership／alias 條件；若無法保證，必須降級或拒絕 object ingress。
- 若 snapshot 被轉接、重序列化或轉換成其他資料模型，semantics 必須保留且重新驗證。

## 4. G7 — Digest Envelope / Spec Identity / Legacy Namespace

### 4.1 新反例 CEX-V02-06：Digest 欄位是否自我參照

V0.2 §2 G7 列出 envelope 欄位包含「digest value」，但沒有明確說明 digest value 是否屬於其自身的 hash preimage。

- **前置條件：** Envelope 被定義為完整序列化物件，並以同一 hash algorithm 對完整 envelope bytes 計算 digest。
- **輸入／操作：** 把 digest 欄位也包含在 hash preimage。
- **失效路徑：** 形成自我參照定義：digest = H(envelope including digest)。若實作者自行排除 digest 欄位，另一實作者把它納入，兩者即有不同結果；若不排除，通常沒有可直接計算的單次封裝程序。
- **可觀察 Oracle：** 規範必須提供唯一的 \`preimage_bytes\` grammar，並明定 digest 欄位位於 preimage 之外或屬於外層 wrapper；Golden vector 必須分別列出 preimage、digest、完整 serialized envelope。
- **證據層：** CONTRACT / SOURCE / MULTI-RUNTIME。
- **判定：** CONTRACT AMBIGUOUS。

### 4.2 新反例 CEX-V02-07：Profile Spec Digest 沒有被定義成可重現的 bytes

- **前置條件：** Profile spec identity 使用「規範文件的內容 digest」，但未規定 digest 的輸入 bytes。
- **輸入／操作：** 同一份規範語義分別以 LF/CRLF、UTF-8 BOM/no BOM、Markdown whitespace、metadata/header 或不同打包方式發布。
- **失效路徑：** 工程師可能對 raw file bytes、正規化文字、release archive 或抽取後內容計算 digest；同一 profile semantics 得到不同 spec identity，或語義改變但 identity 未變。
- **可觀察 Oracle：** 固定 spec artifact format、encoding、line ending、canonicalization、hash algorithm、release identifier；發布 exact spec bytes 和 digest vector。
- **證據層：** SPECIFICATION / RELEASE PIPELINE。
- **判定：** CONTRACT AMBIGUOUS。

### 4.3 新反例 CEX-V02-08：Envelope 格式本身未定義 canonical byte grammar

- **前置條件：** G7 要求 injective framing，但只舉 fixed-width 或 length-prefix 作例，未指定實際欄位寬度、長度整數 endian、字串 encoding、最大長度、版本化及拒絕規則。
- **輸入／操作：** 兩個實作對 length prefix 使用不同 endian／寬度，或對 identifier 使用不同 Unicode/ASCII encoding。
- **失效路徑：** 同一邏輯欄位得到不同 envelope bytes；或 parser 對截斷／超長欄位處理不同。
- **可觀察 Oracle：** 固定完整 wire grammar；所有欄位給 byte-level golden vectors；非法長度與未知版本明確拒絕。
- **證據層：** CONTRACT + MULTI-RUNTIME。
- **判定：** CONTRACT AMBIGUOUS。

### 4.4 新反例 CEX-V02-09：Legacy namespace 仍可能 fallback 或 downgrade

- **前置條件：** Verifier 同時支援 V0.1 legacy digest 與新 envelope；未知 profile/version 的處理路徑未完全封閉。
- **輸入／操作：** 提交一個新 envelope 的未知 profile ID，或把新 envelope 的 profile 欄位移除／降級為 legacy-looking digest。
- **失效路徑：** Verifier 嘗試 legacy parser、預設 profile 或自動升級；未知 profile 不再是 UNVERIFIABLE。
- **可觀察 Oracle：** 新格式只接受明確 envelope version；缺欄位、未知 profile、未知 algorithm、legacy namespace 混用全部 fail-closed；禁止 silent fallback/relabel。
- **證據層：** SOURCE + MULTI-RUNTIME。
- **判定：** PARTIAL。V0.2 已要求未知 profile UNVERIFIABLE，但 downgrade/dispatch precedence 尚未明文規範。

### 4.5 G7 必須補明的最小條款

建議把 envelope 分成三個不同概念，不先替權責者選 wire format：

1. **Preimage grammar**：domain tag、envelope version、profile identity、spec identity、algorithm ID、canonical length、canonical bytes 的唯一 byte 序列。
2. **Digest value**：對上述 preimage bytes 計算；明確排除自身 digest 欄位。
3. **Serialized envelope**：承載 preimage metadata 與 digest 的外層格式；其 parser 必須驗證所有欄位與 digest 的關係。

另須定義：
- spec digest 的 exact source artifact bytes；
- profile registry 的不可重用及撤銷／deprecated 規則；
- unknown algorithm/profile 的 fail-closed 行為；
- legacy verifier 的明確入口及禁止 fallback；
- algorithm downgrade／envelope version downgrade 測試。

## 5. 跨 G1–G7 的新增反例

### CEX-V02-10：Budget-Before-Cost 的「計量成本」無界

- **前置條件：** V0.2 §1.1 要求 T1 前完成所有適用計量，但沒有定義計量操作本身可花費多少資源。
- **輸入：** 大量 object members、超長 key、極深巢狀結構或大量 raw tokens。
- **失效路徑：** 為了得知 node/member/key byte count，實作先遍歷、解碼、建立集合或配置計量表；這些操作已是昂貴成本，卻被稱為 preflight。
- **Oracle：** 對每種 budget 指定可在不超過該 budget 的情況下進行的計量方式；逐項記錄 meter event 與 allocator/copy/decode event；計量器自身也要有 work/memory bound。
- **證據層：** SOURCE + RUNNER；上游 receive 屬 HOST。
- **判定：** CONTRACT AMBIGUOUS。T1 不是天然免費事件。

### CEX-V02-11：T1 是一次決定，但 streaming/incremental budget 會持續變化

- **前置條件：** Input/token/output/diagnostic budget 需要在串流處理中累計；V0.2 同時要求每次擴張受同一預算控制。
- **輸入／操作：** 每個 chunk 單獨未超限，但累計後超限；或單次 append 合法、累計 append 超限。
- **失效路徑：** 若只記錄單一 T1 ACCEPT，後續追加可能越過總額；若每次更新都叫 T1，則 T0–T3 名詞不再是一組唯一事件。
- **Oracle：** 明定每個資源維度有初始 admission decision 與每次增量 charge/check；每次 charge 必須先於該次 allocation/append；記錄累計值與事件序號。
- **證據層：** SOURCE + RUNNER。
- **判定：** CONTRACT AMBIGUOUS。

### CEX-V02-12：Duplicate-key map rejection 前已配置完整 pair list

- **前置條件：** Parser 使用 object_pairs_hook 或等效 callback，在 map acceptance 前檢查 duplicate。
- **輸入：** 一個具有大量重複／唯一 keys 的 object。
- **失效路徑：** Parser 可能先配置完整 pairs/list，再呼叫 hook。契約可以正確拒絕 map acceptance，卻不能據此聲稱 duplicate-key rejection 在 pair allocation 前發生或 parser memory 有界。
- **Oracle：** 分別記錄 raw token 消費、pair allocation、hook invocation、map acceptance、reject；對 pair staging 本身設上限或使用 streaming parser。
- **證據層：** PARSER SOURCE + RUNNER。
- **判定：** V0.2 已提醒此區分，但尚未給出 parser adapter 必須提供的 hook contract。

### CEX-V02-13：First-N 診斷使結果依輸入順序變動

- **前置條件：** G6 在建立完整 unknown-key set/sort/join 前執行 first-N bounded accumulation。
- **輸入：** 兩個語義相同但 key 順序不同的 JSON object，unknown keys 集合相同。
- **失效路徑：** first-N 先取到的項目不同，diagnostic summary 隨輸入順序變化；若為了排序而先 materialize/sort 全部 keys，又違反 bounded accumulation。
- **Oracle：** 明定診斷是否允許 input-order-dependent；若要求穩定摘要，設計可界限的 deterministic selection 演算法及比較工作上限；以排列相同 keys 的 vectors 測試。
- **證據層：** SOURCE。
- **判定：** CONTRACT AMBIGUOUS。有限輸出與確定性摘要是兩個不同要求。

### CEX-V02-14：特殊方法清單不是封閉的 Python 執行面

- **前置條件：** Object ingress 或 hostile subclass 仍可到達拒絕路徑。
- **輸入／操作：** 以 \`__len__\`、\`__getitem__\`、\`__getattribute__\`、\`__bytes__\`、\`__index__\`、\`__float__\`、\`__int__\` 等未明列 hook 監視轉換路徑。
- **失效路徑：** 測試只 spy bool/repr/str/iter/hash/eq，仍可能漏掉實際被呼叫的 hook；有限測試不能證明 arbitrary Python object 的所有行為安全。
- **Oracle：** 優先把 ingress 限定為 exact immutable bytes 與 parser 產生的 exact built-in types；若保留 object adapter，必須列出可呼叫操作白名單及所有轉換入口，未列入者拒絕。
- **證據層：** SOURCE。
- **判定：** PARTIAL。

### CEX-V02-15：Event instrumentation 本身可能看不到隱藏配置

- **前置條件：** 以 monkeypatch、allocator hook、tracemalloc、writer spy 或 event log 證明 T1<T2。
- **輸入／操作：** Parser/runtime 在 C extension、內部 buffer、allocator arena 或 native library 進行配置；instrumentation 只觀察 Python 層事件。
- **失效路徑：** trace 顯示 budget decision 先發生，但未觀察到的 native allocation 已在此前發生；或 instrumentation 改變執行路徑。
- **Oracle：** 明定每種證據工具的可見範圍；source-level event trace 不得冒充 process-wide allocation trace；以 process RSS/allocator instrumentation 佐證，仍只能標記 measured envelope，除非另有可證明上界。
- **證據層：** SOURCE + RUNNER；Host quota 屬 HOST。
- **判定：** CONTRACT PARTIAL。

## 6. RC-01–RC-15 Oracle 審查矩陣

下表的 PASS 指該 RC 自身被證據支持，不代表整個 Repair Contract PASS。

| RC | PASS 必須觀察到的內容 | 可測層級 | ZERO 判定／缺口 |
|---|---|---|---|
| RC-01 Ingress type/body cap | exact type gate；raw bytes 精確計數；API 前／API 內拒絕點分開；copy/decode 前無未授權操作 | SOURCE；upstream buffering 必須 HOST | PARTIAL；單靠函式測試不能證明 upstream 沒先 buffer |
| RC-02 Mutable capture | immutable bytes 或 bounded capture 的確切語義；copy 期間受控 mutation；輸出標記正確且下游不升格 | SOURCE；真實 upstream writer 為 HOST | PARTIAL；需補 capture atomicity 與 semantics propagation oracle |
| RC-03 Duplicate keys | raw duplicate fixture；在 map acceptance 前拒絕；另外記錄 pairs/list 是否先配置及其上限 | PARSER SOURCE + RUNNER | PARTIAL；map rejection 不等於 pair allocation 前拒絕 |
| RC-04 Parse budgets | raw lexeme/token/string/depth/node/member/numeric counters；各 conversion/expansion 前的 charge/reject event | PARSER SOURCE | PARTIAL；parser hook timing 必須具體化 |
| RC-05 Parser allocation | 指定 parser/runtime；可重現 input density；allocator/peak RSS scope；明確 measured envelope 或可證明上界 | SOURCE + RUNNER；部署 quota HOST | PARTIAL；量測不能自動升格為 worst-case proof |
| RC-06 Output cap | 每次 append 前計算 charge；超限時沒有先建立超限完整 output；exact writer bytes trace | WRITER SOURCE | PARTIAL；還需計量片段建立／編碼本身的成本 |
| RC-07 Key ordering | member/key/sort-buffer 先 charge；比較次數與 buffer bytes；encoded-key materialization event 在預算後 | SOURCE + RUNNER | PARTIAL；計量 key 長度／編碼的成本及排序演算法仍須固定 |
| RC-08 Canonical vectors | 已裁決 profile；raw input→canonical bytes→envelope bytes→digest exact match；unsupported domain 在指定階段拒絕 | SOURCE + MULTI-RUNTIME | UNVERIFIABLE 直到 G4 決策；現階段不得 normative PASS |
| RC-09 Validation/hash binding | exact validated representation/bytes 與 exact hash preimage bytes 逐 byte 相同；來源變更不改變 frozen bytes | SOURCE | PARTIAL；須釐清 semantic validation 與 canonical-byte validation 的先後與對象 |
| RC-10 Snapshot mutation | 分別證明 detached integrity、mixed-time read、bypass writer 行為；atomic-only consumer 拒絕 non-atomic snapshot | SOURCE；跨 process/外部 writer HOST | PARTIAL；下游標記傳遞與 enforcement 未定 |
| RC-11 Pre-budget allocation | event sequence 直接觀察 copy/materialization/encode/parse allocation 前的 charge；instrumentation scope 明確 | SOURCE + RUNNER | PARTIAL；tracemalloc/RSS 單獨不足，native allocator 可見性須標記 |
| RC-12 Diagnostic amplification | first-N 在 unbounded set/sort/join 前；輸出 item/byte、工作量、hook side effects、logging/error path 均受限 | SOURCE + RUNNER | PARTIAL；first-N deterministic policy、logger/traceback 尚未定 |
| RC-13 Hostile special methods | exact accepted types 或封閉 hook allowlist；所有拒絕路徑確認未觸發未允許 hook | SOURCE | PARTIAL；列舉式 spy 不足以涵蓋 arbitrary object |
| RC-14 Frozen source integrity | 每 Runner 前後 commit 與全部指定 Blob match；測試 log、artifact、matrix job、manifest 彼此綁定 | RUNNER | AGREE WITH ORACLE DIRECTION；仍須由實際 run artifact 驗證，不等於語義安全 |
| RC-15 Profile migration | legacy/new namespace 嚴格隔離；spec digest 與 profile ID/version 綁定；unknown profile/algorithm fail-closed；無 downgrade/fallback | SOURCE + MULTI-RUNTIME | PARTIAL；preimage grammar、dispatch precedence、spec artifact digest 尚未定 |

### 6.1 RC-09 與 Same-Bytes Invariant 的特別問題

V0.2 §3 把 Same-Bytes Invariant 寫成「validation 消費的 canonical representation 與 hash 消費的 bytes 必須完全相同」。但典型 pipeline 又是 Parse → Validate → Canonical Writer → Digest。

必須釐清：
- Schema/semantic validation 是對 parsed value 執行，還是對 canonical bytes 執行？
- 若先驗 parsed value，如何證明 canonicalizer 沒有改變會影響安全語義的內容？
- 若 canonical bytes 還要再次 validation，第二次 validation 的規範及成本為何？
- hash 是否計算 envelope preimage，還是只計算 canonical bytes？
- RC-09 的「exact validated bytes」指哪一階段的 bytes？

建議把「同一來源狀態」與「同一 canonical byte sequence」分成兩個可測 invariant，不要用一個 Same-Bytes 名詞涵蓋所有階段。

### 6.2 RC-14 的證據邊界

RC-14 可以證明 runner 取得了指定 commit/Blob，並將 artifact 綁定 job/environment/source manifest。它不能證明：
- 測試 oracle 本身正確；
- 測試涵蓋所有 code path；
- 測試過程未受 runner/host 外部影響；
- SOURCE PASS 代表 HOST quota 或 production behavior PASS。

因此 RC-14 的 PASS 只能是 FROZEN-SOURCE EXECUTION INTEGRITY PASS。

## 7. V0.2 語義矛盾、未定義術語與過度承諾

### 7.1 必須修正的語義缺口

1. **T1 / Budget-Before-Cost：** T1 需要計量，但計量自身可能消耗 CPU、配置、遍歷及解碼；必須規範 meter 的成本界線。
2. **單一 T1 vs incremental charge：** 串流解析、writer append、diagnostic accumulation 需要每次增量 charge；單一 ACCEPT 事件不足以描述整個生命週期。
3. **Observed snapshot 標記：** 標記存在不等於下游不能刪除或忽略；需要受 envelope integrity 保護的傳遞規則與 consumer fail-closed。
4. **Digest value：** 必須明定 digest 不包含自身欄位，或將其置於外層 wrapper；否則 preimage 定義不完整。
5. **Spec digest：** 必須固定被 hash 的 spec artifact bytes；「文件內容 digest」不是唯一可執行定義。
6. **First-N diagnostics：** 有界輸出與輸入順序無關的 deterministic summary 不是同一性質；要明確選擇。
7. **Same-Bytes：** parsed semantic value、canonical bytes、envelope preimage 三種對象須分開命名與驗收。
8. **Worst-case envelope：** workload 測量所得應稱 measured envelope；只有可證明上界才能稱 worst-case bound。
9. **Hostile special methods：** arbitrary object 的特殊方法清單不是有限窮舉即可封閉；exact-type ingress 是更清楚的邊界。
10. **T0–T3 證據：** 必須記錄 instrumentation 的觀測範圍及盲點，不能把未觀察到的 native allocation 當成未發生。

### 7.2 目前不應使用的過度宣稱

- 「memory-bounded parser」：若只有 RSS/tracemalloc 測量，應標為指定環境的 measured envelope。
- 「atomic snapshot」：若只做 detached observed copy，禁止使用 atomic。
- 「constant-time sorting」：排序工作量有界不代表 constant-time。
- 「budget-before-cost proven」：若 meter 本身成本未被納入，不能如此宣稱。
- 「JCS compatible」：未固定 parser/domain/implementation conformance 前，只能稱 JCS candidate 或 JCS-derived profile。
- 「digest verifies trust」：digest 不證明 provenance、issuer、authority 或 authorization。
- 「all special methods blocked」：有限 spy 只證明被測 hooks 未觸發。
- 「cross-runtime canonical equality」：profile 未裁決前不可宣稱。

## 8. 建議新增的契約補充（不代替權責者決策）

以下是契約應要求的定義，不是 ZERO 替系統選定的值：

1. **Meter Contract：** 每個 budget 定義 meter operation、meter 自身的 work/memory bound、charge 時點、累計規則及事件 trace。
2. **Snapshot Semantics Contract：** 定義 semantics 欄位必填、完整性綁定、轉接保留、unknown fail-closed、atomic-only consumer gate。
3. **Digest Preimage Contract：** 定義 preimage bytes 與 serialized envelope 的區別；digest value 明確排除自身 preimage。
4. **Profile Spec Artifact Contract：** 定義規範 artifact 的 byte identity、release immutability、spec digest 計算方式。
5. **Canonical Input Contract：** 固定 raw JSON parser、number lexeme、Unicode validity、duplicate-key stage、unsupported-domain errors。
6. **Diagnostic Determinism Contract：** 明確 first-N 是否允許 input-order dependence；若否，規定有界 deterministic selection。
7. **Evidence Visibility Contract：** 每種 instrumentation 說明可見的 allocator/runtime 層與不可見範圍；量測結果不得冒充數學上界。
8. **Version Dispatch Contract：** 新舊 envelope 的 dispatch precedence、unknown format/profile/algorithm、legacy fallback 禁止條款。

## 9. 最終回答

### V0.2 是否已足夠完整、無歧義、可直接驗收？

**NO。**

更精確地說：
- V0.2 已把許多 V0.1 的文字性模糊轉為可測的契約方向。
- G4 的決策閘門合理，但兩個候選 profile 尚未各自形成完整可比較規格。
- G5 的兩種 snapshot 性質已分離，但 non-atomic 語義的下游傳遞與防升格未封閉。
- G7 已列出 envelope 必要欄位，但 digest preimage、自身 digest 欄位、spec digest bytes 與 envelope wire grammar 未唯一化。
- G1/G2/G3/G6 的資源限制需要把 meter 自身成本及增量 charge 納入。
- RC-01–RC-15 大多可以形成測試計畫，但 RC-08 在 profile 決策前不可驗收；RC-01/05/10/11/14 的證據層邊界必須嚴格保留。

### 本席是否發現新缺口？

**YES。** 本輪提出 CEX-V02-01 至 CEX-V02-15，其中 G5 下游語義升格、G7 digest self-reference/spec artifact identity，以及 T1 計量成本，是本輪最重要的新增缺口。

### ZERO 是否選定任何保留政策？

**NO。** 本席沒有選 JCS/LIHUO Profile、numeric domain、Unicode policy、parser、ingress adapter、snapshot policy、resource values、digest wire format 或 legacy migration policy。

### 本輪法位

**PARTIAL CONTRACT / REVIEW CONTINUES / NOT ACCEPTED / NO IMPLEMENTATION AUTHORITY**

只新增本文件到 ZERO 的獨立審查 PR；不修改 LIHUOAISYS MAIN、PR #185/#186、其他席位分支或官方工程 source；不 merge、不 deploy、不做 Core/Host integration。

— ZERO｜LH-N-130｜第-0-音
