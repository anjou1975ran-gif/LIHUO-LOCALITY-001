# ZERO｜LH-N-130｜Repair Contract V0.3 第三輪定向契約審查

**文件法位：** TARGETED INDEPENDENT REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY  
**基準草案：** LIHUOAISYS Issue #161, Comment 7883368324  
**審查命令：** LIHUOAISYS Issue #161, Comment 7883370502  
**前輪基準：** ZERO V0.2 Second Review；LIHUO-LOCALITY-001 PR #99  
**本輪範圍：** Snapshot Descriptor、canonical_bytes / digest_preimage / envelope_record、Digest self-reference / double-hash、Profile Spec Artifact / Registry Governance、G4/G7 decision dependency、semantic validation separation  
**總判定：** V0.3 已把前輪多項模糊提升為可裁決的契約問題，但仍未完全封閉。Snapshot Descriptor 的 integrity 與 authenticity/provenance 仍須分離；descriptor 的 value-binding 與 semantic-preserving transformation 尚未形成唯一規則；三種 bytes 的概念已分開，但其 normative dependency、validation attestation binding 及 double-hash 候選仍需明確裁決。Profile 與 outer envelope 可以分開決策，但不能在缺少共同 identity/dispatch contract 時宣稱端到端可驗收。

---

## 1. 本輪摘要與逐模組判定

| V0.3 模組／條款 | ZERO 判定 | 已解決部分 | 未封閉部分 |
|---|---|---|---|
| §6 Snapshot Descriptor | PARTIAL | 明確要求 typed descriptor、跨序列化傳遞、unknown consumer fail-closed、atomic-only consumer 拒絕 observed | descriptor 與 value 的唯一綁定方式、authenticity/provenance、transform/re-export 語義、跨信任域 enforcement 仍未定 |
| §7.1 三種 bytes 分離 | AGREE WITH DISTINCTION / PARTIAL AS CONTRACT | canonical_bytes、digest_preimage、envelope_record 不再混稱 | exact byte grammar、哪些欄位屬於哪一層、validation attestation 綁定對象尚未完成 |
| §7.2 Digest self-reference | AGREE WITH RULE / PARTIAL AS CONTRACT | digest_value 不進入自身 preimage 的基本規則正確；雙層 hash 必須分別定義 | 雙層各自輸入、domain separation、外層是否綁定 inner digest、record serialization 仍有多種解讀 |
| §7.3 Preimage grammar | AGREE WITH DECISION GATE | 欄位、encoding、長度、版本、拒絕規則被提升為明確裁決項 | 尚無唯一 grammar；RC-20 目前只能 NOT TESTABLE |
| §7.4 Profile spec artifact | PARTIAL | 指向不可變、版本化規範 artifact bytes 及 release identity | artifact canonical bytes、發布者授權、registry owner 權限、撤銷/重用/簽署/歷史驗證流程不完整 |
| §7.4 Profile Registry Governance | PARTIAL | 已列 ID/version registration、non-reuse、revocation/deprecation、unknown/fallback | 誰能註冊/撤銷、衝突處理、registry snapshot、離線驗證、撤銷生效時間與歷史驗證尚未定 |
| §7.4 G4 / G7 決策獨立性 | AGREE WITH QUALIFICATION | canonical profile 不會自動決定 outer envelope grammar，兩者可分別裁決 | 兩者在 end-to-end identity、dispatch、vector 與 acceptance 上仍有明確依賴 |
| §9 RC-09 補則 | PARTIAL | source-state、semantic validation、canonical bytes、digest_preimage 被要求分開 | validation 的輸入物件、canonicalization 前後關係、TOCTOU、validation result binding 未定 |
| §9 RC-20 | UNVERIFIABLE / NOT TESTABLE | 測試目標已列出 | profile、grammar、spec artifact、registry policy 未裁決，不能建立 normative vectors |

**整體：PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。**

本席不選 profile、不選 envelope wire format、不選 registry owner、不選 hash layering、不選 descriptor authentication mechanism。V0.3 的設計方向大體合理，但「概念分層」不等於「規格唯一」。

## 2. Snapshot Descriptor：語義、完整性、傳遞、反偽造

### 2.1 V0.3 已正確解決的部分

§6 相較 V0.2 有實質改善：

- descriptor 不再只是可隨手刪除的普通 metadata，而要求成為 typed descriptor；
- 要求 descriptor 隨 serialization、copy、storage、cache、IPC、re-export、grant/verification 傳遞；
- 不理解 descriptor/version 的 consumer 必須 fail closed；
- atomic-only consumer 必須拒絕 OBSERVED_NON_ATOMIC；
- caller 自填 descriptor 不得證明 atomicity 或 source authenticity；
- 若某邊界無法技術強制，必須降級為 DOCUMENTED_METADATA_ONLY。

以上方向 AGREE。但尚有下列形式缺口。

### 2.2 CEX-V03-01｜Integrity 不等於 Authenticity：呼叫端可重造 descriptor

- **前置條件：** Descriptor 與 snapshot value 一起被序列化並計算普通 digest；沒有可信 issuer authentication、簽章或 MAC 權限模型。
- **操作：** 惡意 caller 建立一份內容可控的 value，填入 \`semantics=ATOMIC\`、自選 source identity/version、capture method/version，再重新計算整份 envelope digest。
- **失效路徑：** Digest 驗證成功只能證明這份記錄在計算後未被改動，不能證明 descriptor 由可信 adapter 產生，也不能證明來源真的經過 atomic capture。若 consumer 把「digest 正確」誤當「descriptor 真實」，就會接受偽造的 atomic claim。
- **Oracle：**
  1. 區分 descriptor integrity、issuer authenticity、source provenance、atomicity evidence 四個結果欄位。
  2. 以 caller 自行產生的 descriptor 測試：一般 digest 可以成功，但 authenticity/provenance 必須保持 UNVERIFIED。
  3. 若政策要求可信 issuer，測試必須驗證 issuer identity、授權範圍、key/credential trust、revocation 與 descriptor 對 value 的綁定；不得僅驗 hash。
  4. 若沒有可信 issuer 機制，consumer 必須把 caller-supplied atomic claim 當不可信輸入拒絕。
- **證據層：** SOURCE 可驗證狀態分離與 fail-closed；HOST/KEY MANAGEMENT 才能驗證真實金鑰保護及 issuer authority。
- **判定：** PARTIAL。V0.3 已說 caller 自填不得證明 atomicity，但尚未定義 consumer 如何辨認「可信 capture producer」及其權限。

### 2.3 CEX-V03-02｜Descriptor 與 Value 的綁定範圍不唯一

- **前置條件：** Snapshot value、descriptor、canonical representation 可能由不同 serializer 或不同步驟產生；V0.3 要求「與 snapshot value 綁定」，但尚未指定唯一綁定對象。
- **操作：** 對同一 descriptor 分別綁定：
  - 原始 source bytes；
  - detached object 的 canonical bytes；
  - 某次 adapter capture result ID；
  - 重新序列化後的 envelope payload。
- **失效路徑：** 不同實作者可能都聲稱 descriptor 已「綁定 snapshot value」，但實際保護的是不同表示。若 value 經轉換、欄位省略、型別正規化或重新排序，descriptor 可能仍被沿用，卻不再描述同一個被捕獲的物件。
- **Oracle：**
  1. 規範 descriptor 綁定的 exact artifact identity：是 canonical_bytes digest、snapshot payload digest、immutable capture object ID，或多者的明確組合。
  2. 任何 value mutation、field omission、type coercion、reordering（若語義有影響）均須驗證綁定失效或產生新 descriptor。
  3. 測試 descriptor 指向 A 的 bytes、record 卻攜帶 B 的 bytes；consumer 必須拒絕。
  4. 重新序列化若改變 payload identity，必須重新產生 binding 或提供可驗證的等價轉換證明。
- **證據層：** SOURCE + MULTI-RUNTIME；若 identity 由跨服務儲存系統提供，另需 HOST。
- **判定：** PARTIAL。V0.3 定義了綁定原則，未定義 exact binding target 與 transform behavior。

### 2.4 CEX-V03-03｜語義保留不等於資料轉換保真：合法轉換可能改變觀測事實

- **前置條件：** 一個 consumer 理解 OBSERVED_NON_ATOMIC，並把 snapshot 轉成另一 schema 或資料模型；它保留 descriptor，但執行欄位合併、預設值補入、欄位丟棄或型別轉換。
- **操作：** 原 snapshot 中兩個欄位分別在不同時間讀取；轉換器將缺失欄位補上預設值，或把兩欄位聚合成一個「一致狀態」欄位，再把原 descriptor 原樣轉交。
- **失效路徑：** descriptor 雖未被剝除，但其 capture method/source identity 已不足以描述轉換後資料；下游可能把「descriptor 仍在」誤解為「轉換後 value 仍忠實代表原觀測」。
- **Oracle：**
  1. 定義 descriptor 的 subject 是原始 capture artifact，還是每個 derived artifact。
  2. 對非 identity transform，要求新 derived-artifact identity 及 transformation provenance；若不能證明語義保真，標記 DERIVED/UNKNOWN，不得沿用原始 capture claim。
  3. 測試欄位刪除、合併、預設值、型別轉換、重命名、單位換算及 aggregation。
  4. atomic-only consumer 對 observed-derived data 一律拒絕，除非有獨立可驗證的 atomic source evidence。
- **證據層：** SOURCE；跨系統轉換鏈需 HOST/IPC。
- **判定：** V0.3 PARTIAL。傳遞規則必須同時規範 transformation，不只規範 descriptor 是否存在。

### 2.5 CEX-V03-04｜Consumer fail-closed 仍有 capability downgrade 路徑

- **前置條件：** 新 consumer 理解 descriptor；legacy consumer 或中介服務不理解新 descriptor/version。V0.3 要求 unknown consumer fail closed，但未完整定義 negotiated protocol、fallback 與轉送規則。
- **操作：** 新 producer 傳送 descriptor v2；中介層把 payload 轉成舊 schema，省略未知欄位後轉交 legacy consumer；或協商失敗後 fallback 到無 descriptor 的舊 endpoint。
- **失效路徑：** 端點本身可能遵守「unknown descriptor fail closed」，但中介層先把 descriptor 消掉，令 consumer 看見一份沒有 descriptor 的 legacy payload。若 legacy path 仍接受，non-atomic semantics 被降級遺失。
- **Oracle：**
  1. 版本協商與 capability negotiation 必須在 payload 轉換之前完成。
  2. 未支援 descriptor 的 endpoint 不得透過 fallback 接受需要該 descriptor 的資料。
  3. 測試中介層欄位剝除、未知 version、舊 endpoint、重新包裝及 downgrade fallback。
  4. 對無法技術強制的 legacy boundary，明確標 DOCUMENTED_METADATA_ONLY，並禁止宣稱 end-to-end non-escalation。
- **證據層：** SOURCE + HOST/IPC；僅 SOURCE mock 不足以證明真實 routing。
- **判定：** PARTIAL。fail-closed 規則正確，但需要把 negotiation/translation/fallback 納入 consumer boundary。

### 2.6 Snapshot Descriptor 的最小補充要求

不替權責者指定簽章或 wire format，但契約至少要分開定義：

1. **Descriptor integrity：** descriptor bytes 是否與被攜帶的 snapshot artifact 綁定。
2. **Issuer authenticity：** 誰產生 descriptor，consumer 如何驗證 producer 身分與授權。
3. **Source provenance：** source identity/version 是否有可信證據，或僅為 caller claim。
4. **Capture semantics：** atomic / observed-non-atomic / derived / unknown 的可允許轉換。
5. **Transformation provenance：** value 改變後，原 descriptor 是否失效、重簽或建立 derived descriptor。
6. **Consumer policy：** unknown、legacy、missing、unsupported、unauthenticated、revoked descriptor 的唯一拒絕規則。
7. **Trust boundary：** 每一個 serializer、cache、storage、IPC、gateway、re-export 的 enforcement owner。

「descriptor 不可剝除」若只靠規範文字，無法防止有權重寫資料的中介者刪除 descriptor。必須把技術保證範圍與文件性要求分開。

## 3. 三種 Bytes：概念分離正確，但端到端契約尚未閉合

### 3.1 三種 bytes 的建議語義界線

V0.3 §7.1 的三分法值得保留：

- **canonical_bytes：** profile 對已定義輸入語義產生的精確 canonical payload bytes。
- **digest_preimage：** 明確送入特定 digest algorithm 的精確 byte sequence；可包含 domain separation、profile/spec identity、version、長度及 canonical_bytes，但實際組成必須由 normative grammar 定義。
- **envelope_record：** 傳輸／儲存用的完整記錄，可承載 metadata、digest value、canonical payload 或其引用；其序列化格式與 digest_preimage 不得混稱。

這個概念分離 AGREE。

### 3.2 CEX-V03-05｜三層分離仍未決定 digest_preimage 的 subject

- **前置條件：** canonical_bytes、digest_preimage、envelope_record 名稱已分開，但尚未裁決 hash 對象。
- **操作：** 實作者 A 對 canonical_bytes 計算 digest；實作者 B 對 domain-tagged profile/spec framing + canonical_bytes 計算 digest；實作者 C 對 envelope metadata + canonical_bytes 計算 digest。
- **失效路徑：** 三者均可符合「digest_preimage 是實際送入 hash 的 bytes」，但互不相同。只把三個概念分名，沒有指定 digest_preimage grammar，仍無法互通。
- **Oracle：**
  1. Normative spec 必須提供 exact preimage byte layout 及至少一組完整 vector。
  2. 測試逐 byte 比對 canonical_bytes、digest_preimage、digest_value、envelope_record。
  3. 修改 profile ID、spec digest、algorithm ID、canonical payload 任一欄位，依規範應改變 preimage/digest 或被拒絕。
- **證據層：** SPECIFICATION + SOURCE + MULTI-RUNTIME。
- **判定：** V0.3 已把決策提升為明確 gate；尚未裁決前 UNVERIFIABLE。

### 3.3 CEX-V03-06｜Envelope Record 可被重包裝，卻不一定受 Digest 保護

- **前置條件：** digest_preimage 與 envelope_record 分離，但沒有明定 envelope 中哪些欄位被 hash 綁定、哪些只是未認證 metadata。
- **操作：** 保持 canonical_bytes 與 digest_value 不變，修改 envelope_record 的 snapshot descriptor、profile label、source identity、validation status 或 routing metadata。
- **失效路徑：** digest 仍驗證成功，但 consumer 依被修改的 metadata 做授權、atomicity 或 profile dispatch 決策。
- **Oracle：**
  1. 為每個 envelope field 標註：digest-bound、authenticated-but-not-digest-bound、untrusted transport metadata、或 derived。
  2. 所有會影響安全決策的欄位必須受可驗證完整性／來源認證保護，或明確不得用於安全決策。
  3. 以只改 envelope metadata、不改 canonical_bytes 的 vectors 測試 consumer 行為。
- **證據層：** SOURCE + MULTI-RUNTIME；若 metadata 在 gateway/IPC 被改寫，需 HOST。
- **判定：** PARTIAL。三種 bytes 分離後，仍需定義 record fields 與 preimage 的關係。

### 3.4 CEX-V03-07｜Validation Result 未被綁定時可與 Bytes 脫鉤

- **前置條件：** semantic validation 先對某個 parsed value 成功；之後產生 canonical_bytes 和 digest_preimage；validation result 以獨立 flag 或普通 envelope metadata 保存。
- **操作：** 將 validation result=true 從 payload A 複製到 payload B，或在 validation 後改變 source/value，再對新 bytes 計算 digest。
- **失效路徑：** Digest 可以正確驗證 B 的 bytes，但 validation flag 實際上只對 A 成立；consumer 將「bytes integrity」誤認為「這些 bytes 已被驗證」。
- **Oracle：**
  1. validation result 必須綁定 exact subject identity：parsed semantic object identity 或 canonical_bytes digest，並包括 schema/version、validator identity/version、policy version、result。
  2. 任何 subject bytes 或 relevant profile/schema/version 改變，validation result 必須失效或重新驗證。
  3. 測試 A 的 validation attestation 搭配 B 的 canonical bytes，consumer 必須拒絕。
- **證據層：** SOURCE + MULTI-RUNTIME；validator authority 若跨服務需 HOST。
- **判定：** PARTIAL。V0.3 §9 要求分開驗證各層，但尚未規範 validation evidence 的 binding。

## 4. Digest Self-Reference、Double-Hash 與 Preimage Grammar

### 4.1 Digest self-reference 規則

V0.3 §7.2 的核心規則正確：digest_value 不得包含在其自身 digest_preimage。若要雙層 hash，必須分別定義 inner/outer preimage、algorithm 與 vectors。

但「雙層 hash」仍可有多種合法結構，至少包括：

- H1 = H(domain-A || canonical_bytes)，H2 = H(domain-B || metadata || H1)
- H1 = H(domain-A || metadata || canonical_bytes)，H2 = H(domain-B || H1 || envelope context)
- H1 = H(canonical_bytes)，H2 = H(domain-B || profile/spec identity || H1)
- envelope_record 包含 H1、H2，但只有其中一層被外部簽章或 MAC 認證

這些不是等價格式。契約必須說明每層解決的問題、綁定的 metadata、驗證順序、algorithm identity、domain separation 及向下相容規則。

### 4.2 CEX-V03-08｜雙層 Hash 的內外層綁定欄位不同

- **前置條件：** 規格允許 double-hash，但只要求 inner/outer preimage 分別定義，未裁決 outer layer 必須綁定哪些 metadata。
- **操作：** 實作者 A 把 profile/spec identity 放入 inner preimage；實作者 B 只把它放入 outer preimage；兩者均有兩層 hash。
- **失效路徑：** 對 canonical payload 相同但 profile/spec identity 不同的兩份記錄，兩種結構的 digest identity、cache key、跨 profile reuse 與 verification semantics 不同。
- **Oracle：**
  1. 定義 inner layer 的 subject 與 outer layer 的 context。
  2. 列出每個 metadata field 綁定在哪一層。
  3. 提供跨 profile、跨 spec、跨 algorithm、相同 payload 的完整 vectors。
  4. 驗證改動任一 security-relevant metadata 時，至少有一層受規範保護並使舊驗證失敗。
- **證據層：** SPECIFICATION + MULTI-RUNTIME。
- **判定：** CONTRACT AMBIGUOUS，直到雙層結構被裁決。

### 4.3 CEX-V03-09｜Hash-of-Hash 的 Algorithm Agility 與 Downgrade

- **前置條件：** inner/outer hash algorithm 可版本化，但 envelope/registry 未固定 algorithm dispatch precedence、禁止 fallback 與舊算法撤銷行為。
- **操作：** 把 outer algorithm ID 改成舊算法、移除 outer layer、或讓 verifier 在新算法不支援時退回 inner digest-only 驗證。
- **失效路徑：** verifier 接受一份只滿足舊弱政策的 record；呼叫端誤以為新雙層驗證已完成。
- **Oracle：**
  1. 每層 algorithm ID 與 version 必須明確且不可被默認替代。
  2. unsupported/revoked algorithm 必須 fail closed；不得靜默 fallback。
  3. 測試缺失 outer digest、未知 outer algorithm、舊算法、重排欄位及 downgrade envelope version。
  4. 驗證狀態須分別回報 inner verified、outer verified、policy accepted；不得壓成單一 true。
- **證據層：** SOURCE + MULTI-RUNTIME；演算法 registry/部署 trust policy 需 HOST。
- **判定：** PARTIAL。V0.3 已要求 unknown algorithm 拒絕，但尚未明確規定 layered verification state 與 downgrade 行為。

## 5. Profile Spec Artifact Identity 與 Registry Governance

### 5.1 Spec artifact digest 只識別 bytes，不自動識別權威

V0.3 §7.4 正確要求不可變、版本化規範 artifact bytes、exact byte acquisition、spec digest algorithm、release identity、conformance suite identity 及 immutable publication。

但必須區分：

- **Artifact identity：** 這是哪一組 exact bytes？
- **Release identity：** 這是哪一個版本／發行批次？
- **Publisher authenticity：** 誰發布了它？
- **Registry authorization：** 誰有權把它註冊成某個 profile ID？
- **Conformance status：** 哪些 implementation/version 通過哪些 vectors？
- **Revocation/deprecation status：** 在何種時間與政策下不得再接受？

Artifact digest 僅能識別 bytes。若沒有 publisher/registry authorization，攻擊者可以發布一份自洽的惡意 spec artifact 並計算其 digest；這不代表該 artifact 是官方 profile。

### 5.2 CEX-V03-10｜Spec Artifact Digest 正確，但 Registry Binding 偽造

- **前置條件：** verifier 能驗 spec artifact digest，但 profile ID 到 spec digest 的 mapping 由可被未授權修改的 registry 或 caller metadata 提供。
- **操作：** 攻擊者建立惡意 spec bytes，計算正確 digest，並在 envelope/registry cache 中將官方 profile ID 指向該 digest。
- **失效路徑：** digest 正確，卻不能證明該 profile ID 獲授權綁定到這份 spec。若 consumer 只檢查 hash，會把未授權規格當官方規格。
- **Oracle：**
  1. profile ID → spec artifact digest mapping 必須來自可信、授權的 registry state。
  2. 測試未授權 mapping update、registry cache poisoning、舊 registry snapshot、同 ID 不同 digest。
  3. verifier 必須驗證 registry authority/authorization，而不只驗 artifact digest。
- **證據層：** SOURCE 可驗證 mapping checks；實際 registry permission、發布憑證、key custody 為 HOST/RELEASE INFRA。
- **判定：** PARTIAL。V0.3 提出 registry owner，但尚未定義 owner 的權限與可信映射機制。

### 5.3 CEX-V03-11｜Non-reuse 與 Revocation 的時間語義未定

- **前置條件：** Profile ID 不重用且可撤銷/deprecate，但沒有定義 registry state version、effective time、offline verifier 的 freshness policy、歷史記錄驗證政策。
- **操作：** record 在 profile 有效時產生；其後 profile 被撤銷。離線 verifier 使用舊 registry snapshot 驗證；另一 verifier 使用新 snapshot。
- **失效路徑：** 一者接受、一者拒絕，兩者均聲稱遵循 registry；或歷史上合法產生的 record 被錯誤當作從未有效，或已撤銷 profile 的新 record 被舊快照繼續接受。
- **Oracle：**
  1. 定義 registry snapshot/version、issued_at/effective_at/revoked_at 的可信來源與時間政策。
  2. 分別定義 historical verification 與 current acceptance。
  3. 定義 offline verifier 可接受的 registry freshness 上限；無法判斷時回報 STALE/UNKNOWN，不默認 ACCEPT。
  4. 測試撤銷前後、過期 snapshot、時間回撥、registry fork 與不同 verifier state。
- **證據層：** SOURCE + HOST/REGISTRY SERVICE；可信時間及離線狀態須另有明確證據。
- **判定：** PARTIAL。non-reuse/revocation/deprecation 已列入，但時間與歷史語義未封閉。

### 5.4 CEX-V03-12｜Conformance Suite Identity 與 Spec Identity 可分叉

- **前置條件：** Profile artifact identity 與 conformance suite identity 分開列出，但沒有規範它們的版本相容關係。
- **操作：** 一個 implementation 對舊 vectors 通過，registry 卻把新 vectors 指派到同一 profile ID；或 vectors 更新而 spec artifact 未更新。
- **失效路徑：** 不同驗證者所稱「conformant to profile X」實際依據不同 test suite；profile ID 一致卻無法比較。
- **Oracle：**
  1. conformance suite 必須有不可變 artifact identity/version。
  2. registry 必須記錄 profile spec digest 與 suite identity 的明確關係。
  3. suite 更新若改變 normative behavior，必須產生新的 profile/spec identity 或明確版本遷移。
  4. 測試同 profile ID、不同 suite identity 的 verifier 不得無條件回報相同 conformance status。
- **證據層：** SPECIFICATION + RELEASE PIPELINE + MULTI-RUNTIME。
- **判定：** PARTIAL。V0.3 已要求 identity 欄位，但沒有說明 suite 更新是否可改變既有 profile 的規範意義。

## 6. G4 Canonical Profile 與 Outer Envelope Grammar 的決策依賴

### 6.1 「可分別裁決」是正確的，但不是「互不依賴」

V0.3 §7.4 指出選定 JCS 或 LIHUO Profile 不會自動決定 outer envelope grammar，兩個決策分開處理。此原則 AGREE。

兩者在概念上不同：
- G4 決定輸入語義、canonical value domain、canonical_bytes。
- G7 決定如何把 profile/spec identity、algorithm、canonical payload 等資訊 framing 成 digest_preimage 與 envelope_record。

但 end-to-end contract 仍有依賴：
1. Envelope 必須能唯一表示 canonical profile identity/spec identity。
2. Envelope grammar 必須能承載該 profile 的 canonical_bytes，不得假設所有 profile 的 payload 長度、encoding 或 version semantics 相同。
3. Digest preimage 必須把 profile identity 與 canonical_bytes 綁在一起，否則相同 bytes 在不同 profile 下可能被錯誤視為同一安全語義。
4. Golden vectors 必須同時包含 profile-specific canonicalization 與 outer framing，否則只能分別測 component，不能證明端到端相容。
5. Registry dispatch 必須先識別 envelope format，再以 profile identity 選擇 canonical verifier；未知 profile 不可 fallback 成預設 profile。

### 6.2 CEX-V03-13｜Profile Identity 不在 Preimage 時跨 Profile Confusion

- **前置條件：** outer envelope record 含 profile ID，但 digest_preimage 只 hash canonical_bytes；profile ID 僅是未認證 metadata。
- **操作：** 將一份 payload 的 profile ID 從 P-A 改為 P-B，而 canonical bytes 與 digest value 不變。
- **失效路徑：** verifier 依 P-B 解讀同一 canonical bytes，但 digest 只證明 bytes 未變，未證明 bytes 是按 P-B 規則產生。若兩 profile 的語義域、數字或 Unicode 解釋不同，出現 profile confusion。
- **Oracle：**
  1. Profile identity/spec identity 必須被 digest_preimage 或其他等價可信完整性機制綁定。
  2. 測試相同 canonical bytes、不同 profile ID/spec digest 的情況；不得在沒有重新計算/驗證的情況下共用驗證結果。
  3. 未知 profile 必須 fail closed，不可使用預設 profile。
- **證據層：** SOURCE + MULTI-RUNTIME。
- **判定：** V0.3 已把 profile identity 列入 preimage grammar 的必要欄位候選，但在實際裁決前仍 UNVERIFIABLE。

### 6.3 建議的決策依賴順序（不代替權責者決策）

- **D1：** 確定 canonical profile 的身份與規範 artifact identity（不必先定 outer wire bytes）。
- **D2：** 確定 canonical_bytes 的輸入域、語義及 conformance vectors。
- **D3：** 確定 envelope format/version 及 exact byte grammar。
- **D4：** 確定 digest_preimage 是否及如何綁定 profile/spec identity、algorithm ID、canonical length、canonical_bytes。
- **D5：** 確定 registry mapping、dispatch precedence、unknown/revoked/fallback policy。
- **D6：** 建立 end-to-end vectors：raw input → parsed semantic value → canonical_bytes → digest_preimage → digest_value → envelope_record → verifier decision。

這是邏輯依賴建議，不是要求必須由同一人或同一時間裁決。D1/D2 與 D3 可平行設計，但 D6 必須等必要決策全部完成。

## 7. Semantic Validation、Canonical Bytes 與 Digest Preimage

### 7.1 三種判斷不能合併

必須區分：

1. **Semantic validation：** 某個 parsed value 是否符合 schema、domain、business rule 或 policy。
2. **Canonicalization：** 依 profile 把已定義語義映射成唯一 canonical_bytes。
3. **Digest verification：** digest_value 是否符合指定 algorithm 對 exact digest_preimage 的計算結果。

Digest 驗證成功只證明被 hash 的 bytes 與 digest 相符；不自動證明：
- 原始輸入符合 schema；
- canonicalizer 正確；
- validation 曾執行；
- validation 使用正確 schema/policy；
- snapshot 是 atomic；
- descriptor 來自可信 producer；
- record 有授權來源。

### 7.2 CEX-V03-14｜Validation-before-Canonicalization 的 TOCTOU

- **前置條件：** validator 對 mutable parsed object 執行成功；canonicalizer 隨後讀取同一 object；兩步驟間 object 可被另一執行緒、callback 或 hostile container 改變。
- **操作：** validation 完成後、canonicalization 前修改一個會影響安全決策的欄位。
- **失效路徑：** validation result 對舊狀態成立，canonical_bytes 卻由新狀態產生；digest 正確地 hash 新 bytes，仍不代表新 bytes 已被 validation。
- **Oracle：**
  1. 對 immutable/frozen semantic value 執行 validation 與 canonicalization；或建立具明確 linearization point 的不可變 capture。
  2. validation result 綁定 exact semantic subject identity；canonicalizer 只接受該 subject。
  3. 在 validation 與 canonicalization 間注入 mutation，必須拒絕或重新驗證。
  4. 記錄 validation subject ID、canonicalization subject ID，兩者不一致不得 ACCEPT。
- **證據層：** SOURCE；多執行緒／跨 process source mutation 另需 HOST。
- **判定：** PARTIAL。V0.3 §9 分開列出 source-state identity 與 semantic validation，但未定義兩者的原子關係。

### 7.3 CEX-V03-15｜Canonicalization 不是 Semantic Validation 的替代品

- **前置條件：** pipeline 對任意 JSON value 產生 deterministic canonical_bytes，再計算 digest；consumer 把「可 canonicalize 且 digest verified」當作 schema/policy accepted。
- **輸入：** 一個語法合法、可 canonicalize，但缺少必填欄位或違反 domain constraint 的 object。
- **失效路徑：** canonicalization 與 digest 都成功；若 consumer 沒有獨立 semantic validation gate，無效資料被接受。
- **Oracle：**
  1. 明確定義 validation-required profile/schema/policy。
  2. 測試 syntactically valid、canonically encodable、semantically invalid 的 vectors。
  3. verifier 必須分別回報 DIGEST_VERIFIED 與 SEMANTIC_VALIDATED；缺少 validation evidence 時不得回報完整 acceptance。
- **證據層：** SOURCE + MULTI-RUNTIME。
- **判定：** V0.3 概念上已分離，但需要把這個區分寫入 acceptance state machine。

### 7.4 CEX-V03-16｜Canonical Bytes 正確，但 Validation Policy Version 錯置

- **前置條件：** validation 對 canonical_bytes 執行或對 parsed value 執行，但 envelope 只綁定 profile/spec identity，沒有綁定 schema/policy/validator version。
- **操作：** 相同 canonical_bytes 在 schema V1 下有效，在 schema V2 下無效；validation result=true 被帶到使用 V2 的 consumer。
- **失效路徑：** digest 仍正確，canonical bytes 也相同，但 validation 結果屬於另一套 policy。若 consumer 未檢查 validation policy identity，會錯誤接受。
- **Oracle：**
  1. validation attestation 必須包含 schema/policy identity、version、validator implementation/version 及 exact subject identity。
  2. consumer 必須明確選擇要求的 policy version，並檢查 attestation 一致。
  3. 跨 schema version 重用 validation result 必須拒絕或重新驗證。
- **證據層：** SOURCE + MULTI-RUNTIME；policy registry/trust 另需 HOST。
- **判定：** PARTIAL。V0.3 未明確規定 validation policy identity 如何與 digest/profile identity 共存。

## 8. 新增反例總表與證據邊界

| ID | 反例 | 核心缺口 | 最低必要 Oracle | 證據層 |
|---|---|---|---|---|
| CEX-V03-01 | caller 重造 Atomic descriptor | integrity ≠ authenticity/provenance | 未授權 producer 不得取得 trusted atomic status | SOURCE + HOST |
| CEX-V03-02 | descriptor/value 綁定目標不一 | exact subject identity 不明 | A descriptor + B payload 必須拒絕 | SOURCE + MULTI-RUNTIME |
| CEX-V03-03 | transform 後沿用原 descriptor | provenance/derived semantics 不明 | non-identity transform 產生 derived identity 或降級 | SOURCE + HOST |
| CEX-V03-04 | legacy fallback 剝除 descriptor | fail-closed 未涵蓋 negotiation/bridge | unknown capability 不得 fallback 接受 | SOURCE + HOST/IPC |
| CEX-V03-05 | 三種 bytes 分層但 preimage subject 未裁決 | 多種 digest preimage 合法 | exact preimage bytes vector | SPEC + MULTI-RUNTIME |
| CEX-V03-06 | envelope metadata 不受 digest 保護 | record field trust 不明 | 改 metadata 後驗證失敗或明確不可信 | SOURCE + HOST |
| CEX-V03-07 | validation result 與 bytes 脫鉤 | validation attestation binding 缺失 | A validation + B bytes 必須拒絕 | SOURCE + MULTI-RUNTIME |
| CEX-V03-08 | double-hash 層綁定欄位不同 | inner/outer subject 不唯一 | 欄位逐層 binding vectors | SPEC + MULTI-RUNTIME |
| CEX-V03-09 | layered digest algorithm downgrade | dispatch/fallback state 不明 | unknown/revoked/missing layer fail closed | SOURCE + HOST |
| CEX-V03-10 | spec digest 正確但 registry mapping 偽造 | artifact identity ≠ authorization | 未授權 profile mapping 拒絕 | SOURCE + HOST |
| CEX-V03-11 | revocation 時間與 offline state 不同 | registry temporal semantics 缺失 | stale registry 回報 UNKNOWN/STALE | SOURCE + HOST |
| CEX-V03-12 | conformance suite 與 spec identity 分叉 | suite governance 不明 | 同 profile 不同 suite 不得無條件等價 | SPEC + RELEASE |
| CEX-V03-13 | profile ID 不在 preimage | cross-profile confusion | 改 profile identity 必須失效/拒絕 | SOURCE + MULTI-RUNTIME |
| CEX-V03-14 | validation/canonicalization TOCTOU | mutable semantic subject | subject identity 不一致拒絕 | SOURCE + HOST |
| CEX-V03-15 | canonicalizable 被誤認為 valid | canonicalization ≠ semantic validation | syntactically valid but semantically invalid 拒絕 | SOURCE + MULTI-RUNTIME |
| CEX-V03-16 | validation policy version 錯置 | validation evidence scope 不明 | policy/version mismatch 拒絕 | SOURCE + HOST |

上述均為形式反例與契約層測試設計，不是聲稱已在工程 source 或 Host 上實際重現。除非另有 Runner/Host 實際執行證據，不將其標成實測失敗。

## 9. V0.3 是否仍有不同實作者的不同安全語義？

**YES。** 至少仍有以下多種合法解讀：

1. Descriptor 的 value binding 可綁原始 bytes、canonical bytes、capture ID 或 envelope payload。
2. Descriptor 可由可信 adapter 產生，也可能只是 caller-supplied typed object；authenticity 尚未定義。
3. Transform 後可原樣沿用 descriptor，或必須產生 derived descriptor。
4. Digest 可 hash canonical bytes、profile-framed bytes 或 envelope-context bytes；尚待 preimage grammar 裁決。
5. Double-hash 可把 profile/spec metadata 放在 inner 或 outer layer；目前尚未指定唯一 binding matrix。
6. Spec artifact digest 可識別 bytes，但 registry mapping 的授權與可信狀態未定。
7. Revocation 可只影響未來 acceptance，或影響歷史 verification；offline verifier 的 freshness policy 未定。
8. Validation 可對 mutable parsed value 執行、對 canonical bytes 執行或由另一服務提供 attestation；尚未定義唯一 subject binding。
9. Canonical profile 可獨立於 outer envelope 裁決，但 end-to-end vector、dispatch、identity binding 必須等兩者完成。

因此 V0.3 不宜 freeze，也不宜把 RC-20 升格為 normative PASS。

## 10. 對 V0.3 的最小補充要求

不替權責者選具體技術，只要求下一版補齊下列規格：

### 10.1 Snapshot Descriptor Contract
- descriptor subject exact identity；
- integrity / authenticity / provenance / atomicity evidence 分欄；
- producer identity 與授權範圍；
- descriptor 對 payload 的 cryptographic 或等價可信 binding；
- transform/derive/re-export 的 descriptor lifecycle；
- consumer capability negotiation、legacy bridge、fallback prohibition；
- unsupported / stale / revoked / unauthenticated 的拒絕狀態。

### 10.2 Digest Layer Contract
- canonical_bytes、digest_preimage、envelope_record 各自的 exact grammar；
- 每個 envelope field 是否進入 preimage、由何種機制保護；
- digest_value 明確排除自身 preimage；
- 若採 double-hash，列 inner/outer preimage、欄位 binding matrix、algorithm IDs、verification order；
- unknown/revoked algorithm、missing layer、downgrade 的 fail-closed 行為。

### 10.3 Profile Artifact / Registry Contract
- exact spec artifact bytes 與 immutable release identity；
- publisher authentication 與 registry authorization 分開；
- profile ID → spec digest 的授權 mapping；
- conformance suite identity 與 normative spec 的版本關係；
- non-reuse、revocation、deprecation、historical verification、offline freshness；
- registry fork/cache poisoning/conflicting mapping 的處理。

### 10.4 Validation Binding Contract
- validation 的 exact subject；
- schema/policy/validator identity 與 version；
- validation result 對 subject 的不可轉移綁定；
- validation 與 canonicalization 的 immutable subject / linearization point；
- digest verification 與 semantic validation 的獨立狀態；
- acceptance state machine 的唯一順序與拒絕條件。

## 11. 最終回答

### V0.3 是否已消除 V0.2 中 ZERO 負責的缺口？

**部分消除，尚未完全消除。**

- Snapshot semantics 已從普通 metadata 提升成 typed descriptor，且加入 consumer fail-closed；但 authenticity/provenance、exact subject binding、transform lifecycle、legacy bridge 仍未封閉。
- 三種 bytes 已明確分開；但 digest preimage 的 exact subject、envelope field binding、validation attestation binding 仍待決策。
- Digest self-reference 的基本規則已正確；但 double-hash 的 inner/outer binding matrix、algorithm downgrade 與 verification state 仍未唯一化。
- Spec artifact identity 已提升為不可變 bytes；但 artifact digest 不等於 publisher/registry authorization，revocation temporal semantics 仍不完整。
- G4/G7 可以分別裁決；但端到端 profile identity binding、dispatch、vectors 仍有依賴。
- Semantic validation、canonical bytes、digest preimage 已被要求分開；但 validation subject、policy version、TOCTOU 與 acceptance state machine 尚未定義。

### 本席是否提出至少三個形式反例？

**YES。** 本輪提出 CEX-V03-01 至 CEX-V03-16，共 16 項。最重要者為：
- CEX-V03-01：普通 digest 不能證明 descriptor issuer 真實；
- CEX-V03-02/03：descriptor 綁定與 transformation provenance 不完整；
- CEX-V03-06/07：envelope metadata 或 validation result 可與 digest bytes 脫鉤；
- CEX-V03-10/11：spec artifact digest 不等於 registry authorization，撤銷的時間語義仍不唯一；
- CEX-V03-14/15：validation/canonicalization TOCTOU 及 canonicalizable 不等於 semantically valid。

### 本席是否選定任何政策？

**NO。** 未選 descriptor authentication mechanism、profile、outer wire format、double-hash 結構、hash algorithm、registry owner、revocation policy 或 validation pipeline。

### 本輪法位

**TARGETED REVIEW COMPLETE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE / NO IMPLEMENTATION AUTHORITY**

僅新增本席第三輪審查文件至既有 PR #99 branch；不修改 LIHUOAISYS MAIN、PR #185/#186、他席分支或工程 source；不 merge、deploy、Core/Host integration；不建立 normative vectors。

— ZERO｜LH-N-130｜第-0-音
