# ZERO｜LH-N-130｜Repair Contract V0.15 第十五輪獨立定向契約審查

**法位：** INDEPENDENT TARGETED CONTRACT REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**命令：** LIHUOAISYS Issue #161 Comment 7885233672  
**基準：** Repair Contract V0.15 Comment 7885231354；本席 V0.14 第十四輪報告  
**判定：PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。**

## 0. 範圍、方法與總判斷

本席依命令主審六個治理與遞迴邊界：
1. issuer authority universe 與 revocation/suspension/scope-narrowing publication-source universe；
2. expected-universe authority/completeness 與 immutable content commitment 分離；
3. witness proposition authority 與跨域 causal/finality 權限；
4. dependency universe 對 backup/restore/disaster-recovery authority 的完整性；
5. verifier authority/revocation state 對 exact join cut 的可比較性；
6. negative state 的保留、清除與權限來源。

並檢查上述變更對 RC-16/17/21、manifest、atomic join、reinstatement 的影響。僅進行 SPECIFICATION/FORMAL 層契約審查。未讀取他席第十五輪報告。

**總判定：V0.15 對 V0.14 的五個遞迴邊界作出正確且重要的概念拆分，沒有把 immutable content、source-read authority、服務分離或 TTL freshness 誤當作充分證據。這是實質規格改善。但目前主要仍是「要求某個 universe 完整」而未交付能獨立證明該 universe 完整的停止條件。若每個 universe 都必須由另一個 universe 授權與證明，會形成無限遞迴；若在某層任意停止，則該層成為未證明的治理根。V0.15 尚未定義如何將這個根明確標為 GOVERNANCE premise、如何限定系統可聲稱的範圍，以及如何防止負狀態在 recovery/retry 中被無權清除。**

V0.15 各新增/改寫模組判定如下：

| 模組 | 判定 | 理由 |
|---|---|---|
| Issuer / Revocation-source universe | PARTIAL | 正確分離權責與發布來源；來源 universe 的授權根及遞迴停止條件未定 |
| Expected-universe provenance | PARTIAL | 正確分開 authority、completeness、content/page integrity；omission boundary 的獨立依據未交付 |
| Proposition-bound witness authority | PARTIAL | 正確區分 read / issuance / causal / finality authority；各權限如何被權威來源授予及相互衝突如何處理未定 |
| Dependency / restore universe | PARTIAL | 正確納入 restore/recovery authority；共同控制根的完整性與可觀測邊界未定 |
| Exact join-cut comparability | PARTIAL | 正確要求 cut-relative authority state；共同 cut 的權威來源、排序與不可比較時的裁決語義未定 |
| Negative oracle states | PARTIAL | 列出具體狀態；狀態建立、保留、清除、重試及解除權限仍無完整狀態轉移契約 |
| RC-16/17/21 / manifest / atomic join / reinstatement impact | PARTIAL | 新邊界應傳播至跨模組 claim；V0.15 尚未提供端到端同一 claim lineage 的可驗收契約 |

AGREE / PARTIAL / DISAGREE / UNVERIFIABLE 區分設計方向與可驗收閉合。以下反例均為 FORMAL/CONTRACT 層模型，不代表已在工程 source、Runner、Host 或 E3 重現。

## 1. V0.14 六項反例的 V0.15 排除檢查

| V0.14 反例 | V0.15 對應改寫 | 排除判定 |
|---|---|---|
| BOOT-01：漏列有權 revocation channel | §2 issuer 與 publication-source universe | **PARTIAL 排除**：明確禁止「未查到即無撤銷」，但 publication-source universe 的上位授權/完整性停止點未定 |
| SNAP-02：漏列 authorized shard，但 root/page 正確 | §3 expected-universe authority/completeness/content 三分 | **PARTIAL 排除**：概念上修正；仍缺獨立 omission boundary 與其 authority |
| CUT-03：source-read 不等於 causal proposition authority | §4 proposition-bound authority | **PARTIAL 排除**：命題權限分離明確；授權來源、授權鏈與 conflicting authorities 未形成可驗收 oracle |
| INDEP-04：共同 restore authority 遺漏 | §5 dependency universe | **PARTIAL 排除**：新增 restore/disaster-recovery 類別；未證明 dependency universe 完整或共同 root 的可觀測性 |
| MAN-05：各自 freshness 但 join-cut 權限不相容 | §6 exact join-cut applicability/comparability | **PARTIAL 排除**：問題定義正確；exact cut authority、跨 verifier ordering/comparability 尚未定義 |
| REIN-06：離線外部副本可重播舊 artifact | §8 cross-module non-substitution 與既有 egress boundary | **NOT FULLY CLOSED**：V0.15 沒有證明外部 consumer universe 或不可繞過的 offline enforcement；V0.14 反例仍成立於契約未證明範圍 |

因此 V0.14 六項反例沒有任何一項可在目前證據下判定為「已由可驗收機制完全排除」。部分反例已被 V0.15 更準確地命名與分層，這不等於其實際驗收條件已閉合。

## 2. 第十五輪形式反例

### CEX-V15-REC-01｜Universe-of-authority 遞迴：每層完整性依賴下一層，沒有合法停止條件

- **Fixture：** 系統定義 issuer universe U0，並以治理登錄 G0 證明其完整。G0 的 issuer、撤銷來源與 scope 又由 authority universe U1 授權；U1 的完整性由 registry G1 證明；G1 的授權來源再依賴 U2。每層均提供有效簽章、時間、scope、freshness 及完整性聲明，但沒有一層被明確指定為外部 GOVERNANCE premise，也沒有可驗證的終止規則。
- **操作：** Verifier 遞迴查核每一層的授權及 publication-source universe。若繼續展開則永遠沒有 terminal evidence；若在某層停止，便將該層自我聲明的 completeness 當成可信根。
- **失效路徑：** V0.15 要求 source universe「被授權且完整地界定」，但沒有定義誰有權終止此證明鏈、何種前提必須明示為外生治理假設、其適用範圍如何限制。系統可能把未證明的治理根包裝成機器驗證的 completeness，或因無限遞迴而無法形成任何可用判定。
- **Oracle：** 要求每個 completeness claim 明確標示其證據類別及根依賴：GOVERNANCE premise、SPECIFICATION、FORMAL、SOURCE、RUNNER、HOST、E3；對每個 claim 記錄 authority owner/source、scope、time/cut、依賴鏈及未證假設。遇到外生根時應明示「此處為治理前提，不是系統自行證明」，並將接受範圍限制於該前提的 scope；不得宣稱無條件 global completeness。無授權根、根衝突或根超出 scope 時維持 NOT TESTABLE / NON-ACCEPTING。
- **False-positive risk：** 測試只建立有限層 mock registry，每層都回傳 complete=true；未測循環依賴、無終止鏈、未聲明外生根或 root scope 不匹配。
- **Evidence class：** FORMAL 可測循環、缺失 terminal root、scope mismatch；GOVERNANCE 才能提供誰有權作外生根的制度事實；SOURCE/RUNNER 可測標註及傳播。
- **NOT TESTABLE：** V0.15 未定義 completeness proof 的 terminal authority、root declaration、外生假設記錄與 scope propagation。

### CEX-V15-EXP-02｜Expected-universe provenance 以同一漏列登錄源自我證明完整

- **Fixture：** Expected-universe manifest E 由 registry R 簽署，列出 shard A、B。R 同時提供「shard inventory complete」證明。實際有權 shard C 的授權與發布紀錄只存在於 R 未納入的另一個 governance-controlled catalog G；G 有效且在本 claim scope 內，但 R 的 inventory proof 沒有引用 G，也沒有任何獨立 omission boundary。
- **操作：** Verifier 驗證 E 的簽章、authority-at-time、scope、epoch、immutable content root、所有 pages/cursors，並驗證 R 自己對 A/B inventory 的完整性聲明，遂回報 GLOBAL-UNIVERSE-COMPLETE。
- **失效路徑：** V0.15 已將 expected-universe authority 與 content commitment 分開，但若 completeness oracle 仍由同一個可能漏列成員的 registry 自我簽發，authority provenance 不會自動產生獨立 omission boundary。A/B 的內容與頁面可以完全正確，C 仍被排除在承諾集合外。
- **Oracle：** 分開驗證「誰授權定義 universe」與「如何證明該授權 universe 沒有漏列」。若 completeness evidence 與 expected-universe registry 具有同一未揭露的 authority/dependency root，不能把它們當成兩份獨立證據。若沒有獨立可核對的 boundary，僅可回報 KNOWN-SUBGRAPH-CLOSED / EXPECTED_UNIVERSE_INCOMPLETE 或 NOT TESTABLE，不得回報 global complete。
- **False-positive risk：** 測試以 fixture 內預先給定的 expected list 作為 ground truth；registry 自己簽署的 count、root、page total 被誤當獨立 completeness proof。
- **Evidence class：** FORMAL 可測 omitted shard 與 shared authority root；SOURCE/RUNNER 可測 completeness-source separation；GOVERNANCE/HOST 需提供真實授權 shard catalog 及其適用邊界。
- **NOT TESTABLE：** V0.15 沒有定義獨立 omission boundary 的最低證據、共同 authority root 的判定及 global completeness 的授權門檻。

### CEX-V15-WIT-03｜Proposition authority 有效，但其授權範圍未覆蓋 recovery branch 的因果/最終性命題

- **Fixture：** Witness W 被 domain A 與 B 授權認證一般跨域 transfer causal compatibility，授權文件列出 subject、operation、scope、有效期間及 finality policy。交易進入 recovery branch R 後，A 已完成 rollback/replay，B 尚有 late event 未結算；W 的 proposition authority 沒有明確涵蓋 recovery branch、replayed lineage 或該種 late-event disposition。
- **操作：** W 依正常路徑的授權簽發 witness，將 A 的 recovery snapshot 與 B 的 pre-recovery snapshot 綁定同一 operation ID。Verifier 只確認 W 持有 proposition authority 且授權文件仍在有效期內，接受 cross-domain finality。
- **失效路徑：** Proposition-bound authority 比 source-read authority 更精確，但 proposition 本身仍有 branch、lineage、epoch、failure/recovery 狀態範圍。對一般 transfer 的授權不能自動延伸到 rollback/replay/late-event 的恢復分支。簽署者對某類命題有權，不等於對本次具體 branch/lineage 有權。
- **Oracle：** 將 proposition authority 綁定 exact proposition class、subject、operation、scope、epoch/cut、branch/lineage 與 recovery/finality state。若本次 witness 落在授權未涵蓋的 branch，回報 WITNESS_PROPOSITION_UNAUTHORIZED / WITNESS_FINALITY_AUTHORITY_MISSING；不得由一般 issuer role 或簽章有效性推導。
- **False-positive risk：** 測試只使用正常完成路徑；沒有 rollback、replay、late event、branch transition、authority scope exclusion。
- **Evidence class：** FORMAL 可測 branch/scope mismatch；SOURCE/RUNNER 可測 verifier enforcement；GOVERNANCE/HOST 需證明實際 witness authority 的授權範圍。
- **NOT TESTABLE：** V0.15 未定義 proposition authority 的 branch/lineage/failure-state binding 格式及 recovery branch 的權限轉移規則。

### CEX-V15-DEP-04｜Backup/restore authority 被列入依賴，但其上位 recovery root 可共同改寫依賴清單與證據

- **Fixture：** Dependency graph G 已列出 backup snapshot authority B、restore approver D、rollback controller R、trust-store recovery T。四者看似獨立，均有不同服務身分。其管理政策、inventory 與 signing keys 卻可由共同 governance recovery root H 還原；H 的 restore action 可同時將 G、revocation-source registry 與 verifier authority snapshots 回復到較舊版本。H 未列為 dependency，亦無獨立不可回滾的 audit anchor。
- **操作：** 系統讀取恢復後的 G，確認 B/D/R/T 均在依賴圖中且各自符合 freshness；同時 revocation source 與 verifier snapshots 亦是該舊狀態中的一致版本，故將 dependency universe 判定完整。
- **失效路徑：** 將 restore authority 加入 graph 仍不充分；若管理 graph、authority inventory、revocation source、audit evidence 的共同 recovery root 未被揭露，該 root 可以同步回滾「依賴圖本身」及「用來證明依賴圖完整的證據」。這是自我遮蔽的 common-mode rollback。
- **Oracle：** dependency completeness evidence 必須能揭露會共同改寫 dependency inventory、trust/authority registry、audit anchor 的 recovery root；若 root 不可觀測或與被驗證資料共用同一可回滾控制域，回報 COMMON_RESTORE_AUTHORITY_UNKNOWN / DEPENDENCY_UNIVERSE_INCOMPLETE。不可將圖內列出節點的數量或節點彼此分離視為完整性證明。
- **False-positive risk：** 測試只注入已列出的 restore controller；沒有 root-of-roots、inventory rollback、audit anchor rollback 或同時回滾 graph 與 authority source 的情境。
- **Evidence class：** FORMAL 可測共同回滾；SOURCE/RUNNER 可測依賴圖與 anti-rollback enforcement；HOST/E3 需檢查真實 recovery topology；GOVERNANCE 定義誰控制 recovery root。
- **NOT TESTABLE：** V0.15 未交付 recovery-root inventory、graph/audit anchor 的不可共同回滾證據或依賴 universe terminal boundary。

### CEX-V15-JOIN-05｜Join-cut comparator 自身使用不相容的 authority cut，形成「比較正確但比較基準錯誤」

- **Fixture：** Verifier V1、V2 對 join cut J 的 issuer scope state 各自提供 snapshot；comparator C 負責判定兩者可比較。V1/V2 snapshots 各自有簽章與 freshness，C 的 authority registry snapshot 也新鮮；但 C 使用的 issuer/revocation-source universe 是較舊 authority cut J0，J0 未包含在 J 前已發布的 scope narrowing。C 的 schema 與演算法正確比較兩份 snapshot 的欄位，卻依舊的 authority state 判定兩者 equivalent。
- **操作：** Atomic join 對各 predicate verifier 的結果進行 join，採納 C 的 comparability=true，manifest digest 及 transaction lineage 也相符。
- **失效路徑：** V0.15 要求 verifier authority state 對 exact join cut 可比較，但負責比較的 comparator 也必須有權且能證明它使用的 authority universe/cut 正是該 join cut。否則可比較性檢查本身會被舊權限狀態污染；兩份 verifier snapshots 新鮮與 comparator 自身新鮮都不足以證明基準正確。
- **Oracle：** comparator 的 authority/revocation state、source-universe provenance、schema/registry semantics 亦須綁定同一 authorized join cut；若 comparator cut 與 J 不一致或無法證明，回報 VERIFIER_AUTHORITY_CUT_INCOMPARABLE / JOIN_CUT_SCOPE_CONFLICT / NOT TESTABLE。atomic join 不得把 comparator 的 local PASS 升格為 global ACCEPT。
- **False-positive risk：** 測試只比對 V1/V2 timestamps、scope fields、manifest digest；未測 comparator 使用舊 authority cut 或 comparator 自身被 scope narrowing。
- **Evidence class：** FORMAL 可測 stale comparator cut；SOURCE/RUNNER 可測 cut binding；GOVERNANCE/HOST 需提供 join-cut authority、publication ordering 與 comparator 授權證據。
- **NOT TESTABLE：** V0.15 未定義 comparator authority 的自我適用性、join-cut root、scope narrowing ordering 與 atomic join 對不可比較狀態的傳播契約。

### CEX-V15-NEG-06｜Recovery/retry 以新狀態覆蓋舊 negative state，無權者間接將其清除

- **Fixture：** Claim lineage L 曾因 REVOCATION_SOURCE_UNIVERSE_INCOMPLETE 被拒絕。稍後一個 recovery worker R 從可用來源取得部分更新，回報「目前已查詢來源正常」，建立新 attempt L2。R 有一般 retry/recovery 執行權，卻沒有權限證明 revocation-source universe 已補齊，也沒有解除原 negative state 的治理授權。系統只保留最新 attempt 狀態，沒有把 L 的 negative state 綁定為同一 claim lineage 的不可覆蓋歷史。
- **操作：** Retry 成功返回局部 PASS，consumer 讀取最新狀態，將 claim 顯示為 ACCEPT；原先的 universe omission reason 被新 attempt 的成功結果覆蓋。
- **失效路徑：** V0.15 說不得以 retry success 靜默清除，但未規定 negative state 的唯一權限來源、lineage binding、clear event、evidence threshold、不可覆蓋歷史與跨模組 propagation。若 recovery worker 或 generic success path 可寫入最新狀態，便可在沒有修復原缺口的情況下洗成 ACCEPT。
- **Oracle：** 每一 negative state 必須保留原始 claim lineage、cut、evidence、原因與建立者；clear/reinstate 必須有獨立授權、對應同一缺口的修復證據與可回讀 audit event。新 attempt 只可形成新結果，不得覆蓋舊 lineage 的 non-accepting 狀態。consumer 必須區分 RETRY_SUCCEEDED、DEFECT_REMEDIATED、AUTHORIZED_CLEAR 與 ACCEPT。無 clear authority 或修復證據時持續 non-accepting。
- **False-positive risk：** 測試只驗 retry 失敗及成功旗標；未測原 negative state persistence、cross-attempt lineage、無權 clear、partial evidence、consumer 讀最新狀態。
- **Evidence class：** FORMAL 可測狀態轉移與覆蓋；SOURCE/RUNNER 可測 persistence/consumer behavior；GOVERNANCE 決定解除負狀態的權責及充分條件。
- **NOT TESTABLE：** V0.15 尚未提供 negative-state transition/clear authority schema、claim-lineage persistence 與 recovery/retry atomic propagation contract。

## 3. 對 RC-16/17/21、Manifest、Atomic Join、Reinstatement 的跨模組影響

### 3.1 RC-16 / Offline branch finality
Offline branch 的 finality 不能只依 witness signer 的一般 proposition authority。授權須覆蓋 exact branch/lineage、epoch/cut、late-event 與 recovery/finality state。離線 consumer 無法重新取得 authority/revocation state 時，不能因本地 artifact 簽章有效而自動視為目前仍有權執行。

### 3.2 RC-17 / Evidence and recovery lineage
任何 recovery/retry 新 attempt 都必須保留原 claim lineage 的 negative state；新 attempt 的成功不代表舊缺口已修復。若 recovery authority 同時能改寫 evidence registry 或 audit anchor，dependency graph 必須反映這個 common-mode root。

### 3.3 RC-21 / Claim scope and failure universe
Claim scope、failure universe、producer/consumer closure、receipt/ACK/recovery/read-back 必須綁定同一 claim lineage 與 exact cut。若某一來源 universe、consumer universe 或 recovery root 未知，不能把 local durable receipt 推論為全域 closure。DURABLE 只描述已明確界定之 claim/profile 的耐久條件，不自行證明 failure universe 完整。

### 3.4 Manifest
Manifest bytes/schema identity 與 authority applicability 必須分離；registry 與 comparator 自身也需 cut-relative authority。schema evolution、scope narrowing、revocation/supersession 的排序需可回讀，否則相同 digest 不足以證明同一語義或同一權限。

### 3.5 Atomic join
Atomic join 的單一 visibility/linearization rule，不能把不可比較的 verifier authority state、未授權 proposition witness、未知 restore root 或未解除 negative state 合併成 ACCEPT。Comparator 本身的 authority cut 也屬 join 的前置條件。未交付 transaction semantics 與 crash/retry/recovery evidence，仍不得宣稱 atomicity 已實現。

### 3.6 Reinstatement
Registered graph closure 與 known egress closure 仍不等於 global external consumer closure。離線副本、舊 signed artifact、未註冊 consumer、恢復後重新連線的 branch，需由明確 enforcement boundary 限制；若無法證明完整外部 universe，僅能報告較窄的 known-subgraph closure。

## 4. Negative State：保留、清除與權限來源

V0.15 列出的新增狀態是有用的分類，但狀態名稱不是狀態機。至少尚缺：
- state 的 claim/subject/scope/epoch/cut/lineage 綁定；
- 哪些 evidence 可建立狀態，建立者及來源授權；
- 多個 negative state 並存時的保留，不可被 generic error 或局部 PASS 覆蓋；
- retry/new attempt 與原 claim 的關係；
- 哪些權責者可核准解除、替代或 supersede；
- clear event 必須引用哪一個缺口及修復證據；
- consumer 對歷史 negative state 的讀取與傳播；
- recovery、rollback、cache、offline execution 對狀態的影響；
- clear 操作本身的 authority freshness、anti-rollback 及 audit lineage。

本席不指定 precedence、state machine、clear threshold 或治理 owner。上述均為待核定的契約缺口。

## 5. 最小補交條件

1. **Authority Root / Recursion Boundary Statement**：逐項標明哪些 completeness/authority claim 以 GOVERNANCE premise 為根、哪些由系統驗證；記錄 root owner/source、scope、有效時間、衝突與未證假設。不得把外生根包裝成系統自行證明。
2. **Revocation-Source Universe Evidence Contract**：授權發布來源的 inventory、publication ordering、scope、freshness、anti-rollback、omission boundary，以及 universe 本身的治理根。
3. **Expected-Universe Provenance Contract**：授權定義者、expected members/shards、獨立 omission boundary、shared authority root disclosure、KNOWN-SUBGRAPH 與 GLOBAL 的分界。
4. **Proposition Authority Scope Contract**：source-read、witness issuance、causal compatibility、finality/settlement 權限分離，並綁定 subject/operation/branch/lineage/epoch/cut/recovery state。
5. **Dependency/Recovery Root Contract**：backup/restore/disaster-recovery/rollback、inventory、trust-store、revocation registry、audit anchor 的共同控制與回滾關係；明示未知 root 的 non-accepting 結果。
6. **Join-Cut Comparator Authority Contract**：comparator 自身的 authority/revocation state、schema semantics、source-universe provenance 與 exact join cut binding；不可比較時的跨模組傳播。
7. **Negative State Lifecycle Contract**：claim lineage binding、建立/保留/clear/supersede 權限、修復證據、retry/new attempt、consumer propagation、audit immutability。
8. **RC-16/17/21 Cross-Module Trace**：同一 claim lineage 從 bootstrap、source universe、witness、manifest、atomic join、durable receipt、recovery 到 reinstatement 的狀態與證據追蹤。
9. 上述交付後，另行授權 normative vectors 與 SOURCE/RUNNER/HOST/E3；本席本輪不建立 vectors、不執行測試。

## 6. Evidence Class / 本輪工作邊界

| Evidence class | 本輪狀態 |
|---|---|
| GOVERNANCE | 未提供制度授權根、issuer/revocation-source owner 或 negative-state clear authority |
| SPECIFICATION | 已審查 V0.15 Design Draft Comment 7885231354 |
| FORMAL | 6 項形式反例 |
| SOURCE | 未執行 |
| RUNNER | 未執行 |
| HOST | 未執行 |
| E3 | 未執行／未宣稱 |

本席未修改工程 source、LIHUOAISYS MAIN、PR #185/#186 或他席 branch；未建立 normative vectors；未執行 source tests/Runner/Host/E3；未 merge/deploy/Core/Host integration；未選 root、owner、policy、primitive、precedence、time/finality mechanism、failure model、scope policy、numeric threshold、digest grammar 或 transaction primitive。

## 7. 最終判定

- **Issuer / revocation-source universe：PARTIAL。** V0.15 正確要求分別授權與完整性；但其上位治理根及遞迴停止條件未定。
- **Expected-universe provenance：PARTIAL。** authority、completeness、content/page integrity 三分正確；同一 registry 自我證明無漏列的反例仍成立。
- **Proposition-bound witness authority：PARTIAL。** 來源讀取與命題權限已分離；recovery branch/lineage/finality scope 仍可能超出授權。
- **Dependency / restore universe：PARTIAL。** 已納入 restore/disaster recovery；共同 recovery root 可同時回滾 graph、authority registry 與 audit anchor 的反例仍成立。
- **Exact join-cut comparability：PARTIAL。** comparator 自身的 authority cut 仍需證明；不能只比較 verifier snapshots。
- **Negative state lifecycle：PARTIAL。** 不得 silent downgrade 的方向正確；clear authority、lineage、修復證據與跨模組傳播仍未規範。
- **V0.14 反例排除：NONE FULLY VERIFIED。** 五項有概念性回應但均未達可驗收排除；REIN-06 仍未閉合。
- **形式反例：6 項；SOURCE/RUNNER/HOST/E3 實測：NONE。**
- **是否可 ACCEPT/FREEZE：NO。**

**FIFTEENTH TARGETED INDEPENDENT REVIEW COMPLETE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE / NO IMPLEMENTATION AUTHORITY**

— ZERO｜LH-N-130｜第-0-音
