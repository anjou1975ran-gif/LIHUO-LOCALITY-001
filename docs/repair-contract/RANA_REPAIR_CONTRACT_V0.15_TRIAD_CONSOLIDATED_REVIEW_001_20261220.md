# RANA V2.0-A｜Repair Contract V0.15 三席第十五輪共同整合審查

**文件編號：** RANA-RC-V015-TRIAD-CONSOLIDATED-001  
**日期：** 2026-12-20  
**基準：** LIHUOAISYS Issue #161，Repair Contract V0.15 Comment 7885231354  
**命令：** LIHUOAISYS Issue #161 Comment 7885233672  
**審查席位：** LH-N-120 PARALLAX／LH-N-110 GODHUNTER／LH-N-130 ZERO  
**整合法位：** TRIAD CONSOLIDATION / RESEARCH SYNTHESIS / REVIEW ONLY  
**總判定：** AGREE DIRECTION / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE  
**工程權限：** NO SOURCE MODIFICATION / NO IMPLEMENTATION AUTHORITY / NO MERGE / NO DEPLOY

---

## 0. 本文件的目的與界線

本文件把三席第十五輪獨立審查轉化為一份可追溯的共同研究判定。它不是第四份獨立席位報告，不取代三席原件，也不把不同席位的反例數量誤認為互不重疊的缺陷數量。

三席原始報告共提出 **19 項形式／契約層反例**：

| 席位 | 反例數 | 原始成果 |
|---|---:|---|
| PARALLAX | 5 | [PR #96／Commit dc0ea0f](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/commit/dc0ea0f18a1b71e92671c24ddb25834b6fa90c40) |
| GODHUNTER | 8 | [PR #97／Commit cf54078](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/commit/cf54078191c5546353de173b94219b9c2eb9513f) |
| ZERO | 6 | [Commit 1c9ddac](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/commit/1c9ddac375e79c54ada418d777cf1ff64b3ddc30) |
| **合計** | **19** | 三席成果已讀取並核對 |

19 是原始報告項目總數，不代表 19 個彼此獨立、已重現的工程漏洞。以下整合按共同失效機制分類；保留席位來源與差異，不以去重為由刪除原始反例。

本輪證據邊界：
- SPECIFICATION：已審查 V0.15 契約文本。
- FORMAL：三席共提出 19 項契約／形式反例。
- GOVERNANCE：授權根、政策、owner、來源 universe 等尚未由本輪建立。
- SOURCE／RUNNER／HOST／E3：本輪均未執行。
- 未宣稱任何工程漏洞已重現、修復或通過測試。

## 1. 共同結論

V0.15 相對 V0.14 有實質規格改善。它正確拆分了五組容易混淆的命題：

1. Issuer 當前狀態，與有權改變該狀態的發布來源是否完整。
2. Immutable Content Commitment，與 Expected Universe 是否完整。
3. Source Read Authority，與 Witness 對特定跨域命題的認證權。
4. 服務／金鑰分離，與 Backup、Restore、DR、Rollback 的共同控制依賴。
5. 單一 Verifier 的局部 freshness，與所有 Verifier 在同一 Exact Join Cut 的權限可比較性。

但 V0.15 主要仍是提出「必須完整」的要求，尚未提供充分、獲授權且可獨立核驗的完整性停止條件。規格改善不等於治理根已成立；形式 oracle 不等於實作 enforcement；局部 PASS 不等於全域 ACCEPT。

**共同判定：V0.15 是更好的設計草案，但不是已閉合的接受契約。**

## 2. 七個共同失效機制

### C01｜Governance Root 與遞迴停止邊界

**核心問題：** 每一個 Authority／Completeness Universe 都可能要求另一個 Universe 為它背書。若無限展開，沒有可用的終點；若任意停止，便把未證明的根包裝成系統自行證明的事實。

**共同整合：**
- ZERO：CEX-V15-REC-01，指出 authority universe 的無限遞迴與缺少 terminal root。
- GODHUNTER：要求 completeness 的 authority owner、scope、time/cut、依賴鏈及未證假設可追溯。
- PARALLAX：指出 issuer/revocation universe 的上位授權與 omission boundary 仍 OPEN。

**尚缺：** 明確區分外生 GOVERNANCE premise 與系統可驗證技術事實；聲明 root owner/source、scope、有效期間、衝突處理及未證假設。外生根只能作為明示前提，不能宣稱為系統自證。

### C02｜Authority State 與 Revocation-Source Universe

**核心問題：** 查不到撤銷，不代表不存在撤銷。Issuer 狀態可能由未列入清單的授權發布來源變更；來源延遲、不可用、被回滾或被漏列時，局部查詢仍可能顯示有效。

**共同整合：**
- GODHUNTER：GH-V15-01，漏列有權發布 suspension／scope narrowing 的來源。
- PARALLAX：V15-P01，offline recovery root 可帶回競爭 successor 或舊 authority state。
- ZERO：要求 source universe 的授權根、遞迴終止與 omission boundary。

**尚缺：** 誰有權發布 grant／revoke／suspend／narrow／supersede；來源 inventory 如何建立；publication ordering、effective time、freshness、anti-rollback 與 source unavailable 的非接受行為。不能以已知來源全部回覆正常，推論全體授權來源已完整。

### C03｜Expected Universe、Omission Boundary 與 Immutable Content

**核心問題：** Root、頁面、簽章、cursor 全部正確，仍可能完整地承諾一個漏列成員的集合。內容不可變，只能證明被承諾的內容沒有被悄悄改動，不能證明承諾集合一開始就完整。

**共同整合：**
- GODHUNTER：GH-V15-02，授權 shard 在 root 建立前遭漏列。
- ZERO：CEX-V15-EXP-02，同一 registry 以自身 inventory 證明自身無漏列。
- PARALLAX：V15-P03，shared restore/rollback root 同時回滾 registry catalogue 與 generation marker。

**尚缺：** 授權定義者、expected members、獨立 omission boundary、catalogue generation provenance、共同 authority/restore root disclosure，以及 KNOWN-SUBGRAPH 與 GLOBAL completeness 的明確區分。

**可先落地的窄範圍原則：** 若只能證明已知子圖閉合，就只宣稱 KNOWN-SUBGRAPH-CLOSED；不得升格為 GLOBAL-UNIVERSE-COMPLETE。

### C04｜Proposition-Bound Witness Authority

**核心問題：** 能讀取兩個來源，不等於有權認證兩者的因果相容性；有一般 transfer witness 權限，也不等於有權裁定 rollback/replay/recovery branch 的 finality。

**共同整合：**
- GODHUNTER：要求 exact proposition、subject、operation、scope、cut 與 witness authority 一致。
- PARALLAX：V15-P04，source reader 不能自行把觀測簽章升格為 causal/finality 證明。
- ZERO：CEX-V15-WIT-03，正常路徑的 proposition authority 不自動涵蓋 recovery branch、late event 或 replay lineage。

**尚缺：** 分離 source-read、witness issuance、causal-compatibility、finality／settlement authority；再綁定 subject、operation、branch、lineage、epoch、cut、recovery state。超出授權範圍時必須非接受，不得從簽章有效或一般角色推導命題權限。

### C05｜Dependency Universe 與共同 Restore Root

**核心問題：** 把 backup、restore、DR、rollback controller 加進 dependency graph，仍不保證 graph 完整。某個更上位 recovery root 可能同時回滾 dependency inventory、authority registry、revocation source、verifier snapshot 與 audit anchor。

**共同整合：**
- GODHUNTER：GH-V15-04／GH-V15-08，restore authority 遺漏與 offline/exported artifact 經 recovery 復活。
- PARALLAX：V15-P01／P03，authority-bearing recovery root 可帶回競爭分支或回滾 universe catalogue。
- ZERO：CEX-V15-DEP-04，共同 root 可同時改寫依賴清單與證據。

**尚缺：** recovery-root inventory、共同控制關係、rollback lineage、anti-rollback 證據，以及 dependency universe 的可辯護終止邊界。不同服務名稱、不同金鑰或不同 bucket 不能單獨證明獨立。

### C06｜Exact Join-Cut、Verifier 與 Comparator Authority

**核心問題：** Verifier snapshots 各自新鮮，不表示它們對同一 cut 可比較；即使 Comparator 正確執行比較，也可能使用過期或不適用的 authority cut。

**共同整合：**
- GODHUNTER：GH-V15-05，scope narrowing 在 exact join cut 前生效，但不同 verifier 仍採用不相容狀態。
- PARALLAX：V15-P05，漏列或延遲的 revocation source 使兩個 locally fresh snapshot 無法證明同一 cut 適用性。
- ZERO：CEX-V15-JOIN-05，Comparator 自身使用舊 authority cut，造成「比較正確、基準錯誤」。

**尚缺：** exact join cut 的授權來源、publication/effective-time ordering、verifier state compatibility relation，以及 Comparator 自身的 authority/revocation provenance。Comparator 也是被驗證鏈的一部分，不得自動成為可信旁觀者。

### C07｜Negative State Lifecycle 與 Retry/Recovery

**核心問題：** 一個 claim 曾因來源 universe 不完整而被拒絕，後續 retry 局部成功不能自動抹除原缺口。若只保存最新 attempt，負狀態可能被一般成功路徑洗掉。

**共同整合：**
- GODHUNTER：GH-V15-06，timeout／source omission 經 retry、cache、recovery 被清空。
- PARALLAX：要求 negative states 跨 attempt、restore、join、consumer 保留 provenance。
- ZERO：要求建立、保留、clear、supersede、修復證據與權限來源形成完整 lifecycle。

**尚缺：** state 的 claim lineage/cut 綁定、建立者與證據、clear authority、修復門檻、audit event、retry/new attempt 關係，以及 consumer propagation。

必須分清：
- RETRY_SUCCEEDED
- DEFECT_REMEDIATED
- AUTHORIZED_CLEAR
- ACCEPT

四者不可互相冒充。新 attempt 可以產生新結果，但不得覆蓋舊 claim 的歷史負狀態。

## 3. 跨模組共同條件

RC-16、RC-17、RC-21、Manifest、Atomic Join、Reinstatement 不可各自局部 PASS 後直接拼成全域 ACCEPT。

共同最小關聯至少要能追溯：

- Claim／Subject／Scope／Profile
- Authority State 與 Revocation Source Universe
- Expected Universe 與其 omission boundary
- Witness proposition 與授權範圍
- Attempt／Transaction／Replica Generation
- Recovery／Restore Lineage
- Producer／Consumer Closure
- Exact Join Cut 與 Comparator Authority
- Negative State History
- Receipt／Commit／ACK／Read-back

**RC-16：** 任何可產生競爭 successor、恢復舊 authority state 的相關 offline/recovery branch 未有授權 finality/fencing 證據前，不得宣稱 global settled。

**RC-17：** 已知 channel enumeration 不等於語義消費完整；恢復、外部副本、非同步/native/plugin 路徑仍需適當的觀察邊界。未能證明全體外部消費者時，只能宣稱已知範圍閉合。

**RC-21：** Profile、scope、topology、failure universe、producer/consumer closure、receipt/ACK/recovery/read-back 必須屬於可比較的同一 claim lineage 與 exact cut。相同 label 或 ID 不足以證明同一有效命題。

**Atomic Join：** 不得把 authority 不可比較、proposition 未授權、restore root 未知或 negative state 未解除的證據合併成 ACCEPT。Atomicity 本身仍須有明確 transaction/visibility/recovery semantics 與實測證據。

## 4. V0.14 反例排除判定

三席一致沒有任何 V0.14 反例家族達到「已由可驗收機制完全排除」。

| 反例家族 | V0.15 效果 | 整合判定 |
|---|---|---|
| Stale／revoked／scope-narrowed authority | 增加 source universe | NARROWED，未排除 |
| Expected-universe／shard omission | 分離 authority、completeness、content | NARROWED，未排除 |
| Cross-domain witness authority | 增加 proposition-bound authority | NARROWED，未排除 |
| Shared restore／rollback root | 擴大 dependency universe | NARROWED，未排除 |
| Verifier／join-cut incompatibility | 增加 exact-cut comparability | NARROWED，未排除 |
| Offline branch／external egress／reinstatement | 增加 recovery 與外部依賴概念 | 未閉合 |

## 5. 增量推進方案：先有再好

本整合不建議立即把所有未知治理問題變成新欄位，也不建議等全域完整性證明成熟後才允許任何工程工作。

建議分成三個可分離的增量：

### Increment A｜明示證明範圍

建立一份簡明的 Root & Scope Statement：
- 哪些是外生 GOVERNANCE premise。
- 哪些是系統可驗證事實。
- 哪些依賴尚未證明。
- 本次 claim 允許宣稱的最窄範圍。
- 不可比較、來源不可用、universe 不完整時的非接受結果。

這不是替治理根選 owner 或政策；是要求每個 claim 誠實標示自己依賴什麼。

### Increment B｜先讓 Negative State 不會被洗掉

優先定義最小可審計 lifecycle：
- 原始 negative state 與 claim lineage 綁定。
- Retry 建立新 attempt，不覆寫歷史。
- Clear 必須引用原缺口、修復證據與有權解除的授權。
- Consumer／join／recovery 必須保留未解除狀態。

此增量可先做形式向量與 source-level 候選設計；治理授權仍未成立的部分保持 NOT TESTABLE。

### Increment C｜限定範圍的端到端驗收

先選一個明確、有限、可盤點的 claim profile，驗證其 authority、source、witness、join、receipt、recovery/read-back lineage。只對已證明的範圍作結論。

不得把單一 profile 的成功外推為全域 completeness、所有 failure universe 或所有外部 consumer 的 closure。

## 6. V0.16 候選結構（未定案）

可將下一版研究候選分為：
1. Governance Root & Recursion Boundary
2. Authority／Revocation Source Contract
3. Expected-Universe Provenance & Omission Boundary
4. Proposition-Bound Witness Scope
5. Dependency／Restore Root Disclosure
6. Exact Join-Cut & Comparator Authority
7. Negative State Lifecycle
8. RC-16／17／21 Cross-Module Claim Trace

以上是研究結構候選，不是已批准條文；尚未選擇 root owner、policy、primitive、precedence、time/finality mechanism、failure model、scope policy、numeric threshold、digest grammar 或 transaction primitive。

## 7. 交付與後續驗收門檻

本文件完成的是三席第十五輪的共同整合，不是 V0.16 正式發布，也不是工程完成。

建議後續依序：
1. 核對本整合是否忠實保留三席各自的 Finding 與異議。
2. 先處理 Governance Root／Scope Statement 與 Negative State Lifecycle 的最小契約。
3. 對明確限定的 claim profile 形成少量 normative vectors。
4. 取得適當授權後，再分別進入 SOURCE、RUNNER、HOST、E3；每一層只宣稱實際取得的證據。
5. 逐步擴大 claim profile 與 universe，不將局部通過冒充全域通過。

**本輪最終法位：** TRIAD CONSOLIDATION COMPLETE / V0.15 PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。  
**工程狀態：** 無 Source 修改、無 Runner／Host／E3 執行、無 merge、無 deploy、無 Issue／PR 結案。  
**原則：** 先建立可用且誠實標示範圍的真實，再逐步逼近完整；不以完整為開工條件，不以可用冒充完整。

---
*本文件為整合研究成果，保留三席原始報告作為獨立來源；如整合敘述與原始報告有差異，以原始席位報告為核對依據。*
