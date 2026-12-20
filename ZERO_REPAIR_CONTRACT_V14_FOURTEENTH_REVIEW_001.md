# ZERO｜LH-N-130｜Repair Contract V0.14 第十四輪獨立定向契約審查

**法位：** INDEPENDENT TARGETED CONTRACT REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**命令：** LIHUOAISYS Issue #161 Comment 7885127696  
**基準：** Repair Contract V0.14 Comment 7885124955；V0.13 第十三輪本席報告  
**判定：PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。**

## 0. 範圍與總判斷

本席依第十四輪分工，審查：
1. Bootstrap premise authority-at-time、expiry、scope、revocation、issuer-universe completeness；區分制度授權與技術套用證據。
2. Immutable snapshot content commitment、跨頁混合、page replay、source mutation、cursor gap。
3. Cut witness issuer 跨域授權與 causal compatibility。
4. Independence graph 的 shared rollback/configuration/backup/control-plane。
5. Manifest registry content identity、schema evolution、authority freshness。
6. Reinstatement registered graph、external egress、offline consumer anti-resurrection。

V0.14 的實質進步，是將 V0.13 的原則進一步綁定 authority applicability、immutable content、跨域 witness 權限、common-mode dependency、verifier authority snapshot 與 egress 狀態，並新增較具體的 negative oracle states。這些改寫方向合理，能減少「有欄位即完整」「簽章有效即適用」「同一 label 即同一狀態」等錯誤推論。

但 V0.14 仍是 DESIGN DRAFT。契約列出應綁定的資料，尚未交付可供獨立驗收的 authority register schema、issuer-universe oracle、snapshot commitment/page proof grammar、cross-domain causal authority proof、dependency disclosure completeness oracle、schema registry authority snapshot 或 external egress enforcement evidence。文字要求本身不是實際證明。

**核心判定：V0.14 更精確地描述了何種證據才可能支持 ACCEPT，但尚未提供這些證據的可驗收定義或實際來源。六個主審方向均 PARTIAL；不得 ACCEPT、FREEZE 或推定工程實作已閉合。**

## 1. 模組判定總表

| 模組 | 判定 | 主要缺口 |
|---|---|---|
| Bootstrap Authority Applicability / issuer universe | PARTIAL | authority-at-time、expiry、scope、revocation 欄位已列；issuer universe 的獨立完整性與授權來源尚無可驗收 oracle |
| Immutable Snapshot / Pagination | PARTIAL | content commitment 原則正確；commitment authority、page proof grammar、expected universe 與 frontier closure 尚未定義 |
| Cross-Domain Cut Witness | PARTIAL | 要求跨域授權與 causal compatibility 正確；issuer authority coverage、causal proof semantics、late-event/finality 尚未交付 |
| Independence / Common-Mode Graph | PARTIAL | 已列共同控制面依賴；dependency universe 如何完整揭露及由誰核定 sufficiency 未交付 |
| Manifest Semantic Authority / Freshness | PARTIAL | registry content/authority snapshot 已納入；authority snapshot completeness、verifier cut compatibility、schema evolution semantics 未定 |
| Reinstatement / External Egress | PARTIAL | 三層 closure 與 offline consumer freshness 原則正確；外部副本/egress universe 與實際 enforcement 尚未證明 |

AGREE / PARTIAL / DISAGREE / UNVERIFIABLE 僅用於區分契約方向及驗收程度。PARTIAL 不代表已發現工程漏洞；本輪未執行 SOURCE/RUNNER/HOST/E3。

## 2. 形式反例

以下六項為 V0.14 契約層形式反例，不是已在工程 source、Runner、Host 或 E3 重現的漏洞。

### CEX-V14-BOOT-01｜Authority-at-time 查詢正確，但授權來源 universe 的撤銷通道被漏列

- **Fixture：** Bootstrap Register 對 issuer I 提供有效授權文件、scope、effective interval 與 revocation status。I 的登錄 registry 回報「未撤銷」。但有權制度機關另有一個受授權的 suspension/revocation publication channel R，R 未列入 issuer/meta-universe 的 revocation-source boundary；R 已發布 scope narrowing 或 suspension。
- **操作：** Verifier 只查 Register 中已列出的 revocation endpoint，確認文件簽章、時間與 scope，遂接受 I 對本次 domain/epoch 的 bootstrap premise。
- **失效路徑：** authority-at-time 檢查若只對已知狀態來源做 freshness/read-back，仍可能漏掉真正有權發布撤銷的來源。授權文件與登錄資料均可真實有效，但 revocation universe 不完整，故本次適用性未成立。
- **Oracle：** 分別驗證 issuer authority 與 revocation/supersession publication universe 的授權及完整性；每一狀態讀取須綁 exact authority cut、scope、epoch 與 freshness。若不能證明狀態來源完整，回報 META_UNIVERSE_INCOMPLETE / NOT TESTABLE，不得將「未查到撤銷」解讀為「不存在撤銷」。
- **False-positive risk：** 測試只有已知 endpoint 的 expiry/revocation；沒有 omitted revocation channel、scope narrowing 或 suspension fixture。
- **Evidence class：** FORMAL 可注入漏列的 revocation source；SOURCE/RUNNER 可驗證 registry/source handling；制度上誰有撤銷權及其來源完整性須 GOVERNANCE evidence。
- **NOT TESTABLE：** 正式 issuer/revocation-source universe、權責者、狀態 publication authority 與完整性 oracle 未交付。

### CEX-V14-SNAP-02｜Immutable root commitment 有效，但 expected-universe commitment 本身來自不完整的授權清單

- **Fixture：** Source 對當前已登錄的 members 建立 immutable content root R，所有 pages 都正確綁定 R，cursor 無 gap/replay，final frontier 為 empty。Expected-universe commitment E 也有有效簽章，但其 member registry 漏掉另一個有權 shard S；S 中存在符合 claim scope 的 member。
- **操作：** Verifier 驗證 R、E、page coverage、cursor lineage 與 frontier，認定 snapshot enumeration complete。
- **失效路徑：** Immutable commitment 只能證明「這個被承諾的集合沒有被改動」，不能證明集合定義本身完整。若 expected universe 的授權來源或 shard boundary 不完整，正確的 root 和完整分頁仍只是錯誤 universe 的完整列舉。
- **Oracle：** 將 expected-universe authority/completeness 與 content/page integrity 分開判定。驗證 source/shard publication boundary、authority-at-time、scope、cut 及 omitted-shard oracle。若只能證明已知 shard，狀態只能是 KNOWN-SUBGRAPH-CLOSED 或相應非全域狀態，不得報 global completeness。
- **False-positive risk：** 測試只驗 root/page digest 和 cursor；以固定 fixture 的 expected member list 作為真值，沒有 omitted authorized shard。
- **Evidence class：** FORMAL 可測 omitted shard；SOURCE/RUNNER 可測 universe commitment validation；真實 shard authority 與窮盡性需 GOVERNANCE/HOST evidence。
- **NOT TESTABLE：** expected-universe commitment authority、shard inventory 及獨立 completeness oracle 未交付。

### CEX-V14-CUT-03｜Witness issuer 對各 domain 有一般授權，但無權認證本次跨域 causal relation

- **Fixture：** Witness issuer W 分別具有來源 A、B 的讀取/簽署授權，能取得兩邊 snapshot digest。A 的 snapshot cut 是 epoch eA，B 的 snapshot cut 是 epoch eB；W 的授權文件涵蓋兩個 domain，但未涵蓋跨域 transfer/causal attestation，也沒有被各 domain 授權的共同 cut/finality policy。
- **操作：** W 將 A、B digest 放進一份簽署 witness，並填入相同 operation/trace reference。Verifier 只驗 W 對兩個 domain 的一般授權與 witness 簽章，接受 cross-domain single-cut。
- **失效路徑：** 分別有權讀取兩個來源，不等於有權證明兩個來源之間的因果關係。共同 trace/operation label 也不能證明兩邊事件順序、late event disposition 或同一 cut。
- **Oracle：** Witness authority 必須覆蓋所聲稱的跨域 proposition，而非僅覆蓋來源讀取。驗證各 domain 對此 causal/finality relation 的授權、exact cut、membership/append/replica lineage、late-event disposition。缺少跨域授權或因果 proof 時回報 WITNESS_SCOPE_INSUFFICIENT / NON_COINCIDENT_SNAPSHOTS。
- **False-positive risk：** 測試僅驗 signer domain list、digest list、trace ID；沒有「可讀兩域但不可認證跨域因果」的權限差異 fixture。
- **Evidence class：** FORMAL 可測 scope-limited issuer；SOURCE/RUNNER 可測 scope enforcement；真實跨域授權與 finality policy 需 GOVERNANCE/HOST。
- **NOT TESTABLE：** cross-domain proposition authority schema、因果證明格式及授權 policy 未交付。

### CEX-V14-INDEP-04｜Dependency graph 完整列出服務依賴，卻漏掉共同 restore authority

- **Fixture：** Bootstrap service A、measurement service B、schema registry C 使用不同 endpoint、key、organization account；依賴圖已列出其 runtime/configuration/key dependencies。三者的 backup snapshots 與 restore approval 卻由同一 disaster-recovery authority D 控制，D 可在事故時將三者一起回復至舊狀態。D 的 restore authority 未列入 dependency graph 的 scope。
- **操作：** Verifier 依 graph 將 A/B/C 視為不同服務，判定 bootstrap、measurement、manifest semantic evidence 具足夠獨立性。
- **失效路徑：** graph 對已列服務節點可能完全準確，但共同 restore authority 是未列的共同失效根。一次 rollback 可同時恢復舊 bootstrap、舊 measurement channel universe 與舊 schema/authority snapshot，讓多項表面獨立證據同步過期。
- **Oracle：** Dependency disclosure 應涵蓋會改變 trust state、measurement state、registry semantics 或 freshness 的 backup/restore/rollback authority 與共同控制面。依賴未知時回報 DEPENDENCY_UNIVERSE_INCOMPLETE；是否足以支持 predicate 必須由授權 sufficiency policy 決定。
- **False-positive risk：** 只比較 service name、key、endpoint、organization；測試未注入共同 backup/restore controller。
- **Evidence class：** FORMAL 可測 shared restore dependency；SOURCE/RUNNER 可測 graph representation/validation；真實 backup/restore topology 需 HOST/E3。
- **NOT TESTABLE：** dependency-universe completeness schema、restore authority inventory 與 predicate-specific sufficiency policy 未交付。

### CEX-V14-MAN-05｜各 verifier authority snapshot 都新鮮，但相對 join cut 的有效權限不一致

- **Fixture：** Verifier V1 讀取 authority/revocation snapshot S1，V2 讀取 S2。兩者各自 freshness timestamp 在各自服務政策內有效，manifest bytes/schema registry content commitment 相同；但在 join cut J 之前，issuer 的 scope 已被縮限，S1 是 scope narrowing 前的有效 snapshot，S2 是縮限後的 snapshot。兩個 snapshot 均未過其本身 freshness TTL，卻對本次 claim 得出不同 authority applicability。
- **操作：** Joiner 只驗每個 verifier snapshot「新鮮」、manifest digest 相同、schema registry commitment 相同，未要求 authority state 對同一 join cut 可比較/相容。
- **失效路徑：** freshness 是相對各自讀取時間或 TTL 的性質，不等於對 exact join cut 的權限狀態一致。相同 manifest semantics 也不能補救 verifier 對 issuer scope 的分歧。
- **Oracle：** 各 verifier 的 authority/revocation snapshot 必須證明對授權 join cut 的 applicability、scope、supersession/revocation ordering 與可比較性。若無法證明同一 cut 上的有效權限狀態，回報 VERIFIER_AUTHORITY_STALE 或相應 non-accepting conflict；不得只以 TTL 或 digest equality 接受。
- **False-positive risk：** 測試只檢查 timestamp age、TTL、schema ID、manifest digest；未測 join cut 前的 scope narrowing。
- **Evidence class：** FORMAL 可測 cut-relative authority disagreement；SOURCE/RUNNER 可測 verifier/join authority validation；實際 issuer authority 及撤銷時間線需 GOVERNANCE evidence。
- **NOT TESTABLE：** authority snapshot schema、join-cut comparability、revocation ordering 與 schema registry authority lineage 未交付。

### CEX-V14-REIN-06｜Registered graph 與已知 egress 均 closed，但舊 signed artifact 可在離線外部副本執行

- **Fixture：** Registered consumer graph 已列出所有當前註冊節點；known egress list 已列出已知 webhook/mirror/export channel。Reinstatement 將這些節點標示 invalidated/revalidated。某個已合法下載並簽署的 artifact 被外部 consumer C 複製到未註冊離線環境，C 不再出現在 subscription/egress registry；artifact 仍可在本地驗簽並執行。系統沒有強制線上 freshness/epoch check 或不可繞過的執行期 revocation gate。
- **操作：** Reinstatement verifier 對 registered graph 與 known egress 清單均取得 closure evidence，卻將狀態提升為 global reinstatement closed。
- **失效路徑：** 登記圖與已知 egress 的閉合不能證明所有可執行副本已失效。簽署 artifact 可離線複製，未註冊 consumer 仍能在本地執行舊 epoch。撤銷 registry entry 不會回收已存在的副本。
- **Oracle：** 分別報告 REGISTERED-SUBGRAPH-CLOSED、KNOWN-EGRESS-CLOSED；只有在外部 consumer/egress universe 有授權且完整的證據，或存在可驗證且不可繞過的執行期 epoch/freshness enforcement，才可使用 GLOBAL-REINSTATEMENT-CLOSED。離線且無法 revalidate 的副本應保持 OFFLINE_CONSUMER_NOT_REVALIDATED / EGRESS_UNIVERSE_INCOMPLETE。
- **False-positive risk：** 測試只涵蓋在線註冊 consumer、webhook 和 mirror；沒有已下載 artifact、離線副本、未註冊 consumer 或斷網執行 fixture。
- **Evidence class：** FORMAL 可測離線副本與重連；SOURCE/RUNNER 可測 enforcement logic；實際 artifact execution、egress、外部 consumer 邊界需 HOST/E3/GOVERNANCE。
- **NOT TESTABLE：** 外部 consumer universe、artifact revocation enforcement、offline execution gate 與 egress authority 未交付。

## 3. 六個主審方向的驗收界線

### 3.1 Bootstrap：制度授權效力與系統內套用證據分離
至少要分開呈現：
- **制度授權事實：** 誰有權授權、授權依據、有效 scope、issuer/revocation-source universe。這是治理來源，不由 verifier 自行創造。
- **本次適用性：** exact time/cut、domain、subject、scope、epoch、expiry、suspension、revocation、supersession、conflict。
- **來源完整性：** 有權 issuer 及其撤銷/替代狀態發布來源是否完整；不能把「查無撤銷」當成「無撤銷」。
- **技術套用：** verifier 是否忠實讀取、驗證、拒絕 stale/rollback/scope mismatch，須由 FORMAL/SOURCE/RUNNER/HOST 分層證明。
- **未證治理假設：** 制度合法性與最終授權地位不得包裝成程式自行證明的事實。

未核定的制度授權 premise 必須維持 NOT TESTABLE / NON-ACCEPTING。

### 3.2 Snapshot：commitment integrity 不等於 universe completeness
必須分別驗證：
- expected universe 的 authority 與完整性；
- immutable content/root commitment；
- page-to-snapshot binding 與 cursor continuity；
- gap/overlap/duplicate/replay/source mutation；
- frontier/late member disposition；
- source authority/freshness/revocation/anti-rollback。

即使 root 與 pages 完全一致，也只證明該 root 所承諾內容未被改動；不能自動證明 expected universe 沒有漏列。

### 3.3 Cut witness：來源授權不等於跨域因果授權
至少分開：
- witness issuer 對每個來源的 authority；
- witness issuer 對跨域 causal/finality proposition 的 authority；
- 每個來源自身 universe completeness；
- exact cut/epoch/authority-at-time；
- causal compatibility、late event、replica lag、membership change；
- witness freshness/revocation/anti-rollback。

共同封裝、同一 trace ID、同一 transaction tuple、相同 timestamp 均非充分證據。

### 3.4 Independence：dependency graph 的完整性本身也要有邊界
不同 endpoint、key、organization 或 service name 不能證明獨立。圖至少需納入能共同改變 trust/measurement/registry/freshness 的 control plane、configuration distribution、key custody、backup/restore、rollback、snapshot distribution、verifier/build/release 與 egress。若 dependency universe 未被有權來源界定，不能宣告 independence closure。是否足以支持 predicate 仍需權責者核定，ZERO 不選 policy。

### 3.5 Manifest：bytes/schema identity 與 authority-at-join-cut 分開
除 immutable content/schema registry commitment 外，須可比較各 verifier 對同一 join cut 的 authority/revocation/scope 狀態。新鮮的不同 snapshot 仍可能對 exact claim 不相容。schema ID/version 字串與 digest 相同不是 registry authority 或權限一致性證據。

### 3.6 Reinstatement：註冊閉合、已知 egress 閉合、全域閉合不得混用
已知 registered graph 與 known egress 可各自閉合，但離線副本、已簽署 artifact、未註冊 consumer、轉存/鏡像與重新連線後執行，可能超出清單。若無法完整枚舉外部副本，必須以有權且可驗證的 enforcement boundary 限制舊 epoch；否則只報較窄的 closure state。

## 4. V0.14 Negative Oracle States 審查

V0.14 新增的負結果名稱有助於把不同失敗原因分開，方向 AGREE。但目前仍缺少每一狀態的：
- exact triggering predicate 與 required evidence；
- 狀態優先序及多重失敗的保留方式；
- recovery/retry 後是否可解除、由誰授權解除；
- stale/revoked/unknown 是否可被 cache 或舊 ACCEPT 覆蓋；
- 是否需要保留原始 evidence lineage 與時間/cut。

本席不替系統指定 precedence 或 state machine。上述語義未核定前，新增 enum 不能單獨視為 executable oracle。Unknown/missing/empty、timeout/resource limit、source unavailable、conflict、stale/revoked、unobservable channel、incomplete universe、incompatible cut 均須保持 non-accepting，不能 silent downgrade。

## 5. 最小補交條件

1. **Bootstrap Authority Applicability Register schema**：issuer/instrument identity、authority-at-time、scope、effective interval、expiry、suspension/revocation/supersession/conflict、freshness、anti-rollback、read-back。
2. **Issuer & Revocation Meta-Universe proof**：授權來源及撤銷/替代發布來源的 expected universe、shard coverage、independent completeness basis、omission oracle。
3. **Expected-Universe / Snapshot Commitment schema**：universe authority commitment 與 content commitment 分離；source identity、domain/scope、epoch/cut、page binding、cursor lineage、frontier。
4. **Page Proof / Mutation Oracle**：gap、overlap、duplicate、replay、cross-snapshot mixing、source mutation、late member、restart/delta closure。
5. **Cross-Domain Witness Authority schema**：source authority 與 causal/finality proposition authority 分離；exact cut、causal compatibility、late event、replica lag、revocation。
6. **Dependency-Universe Disclosure**：shared control/configuration/key/backup/restore/rollback/snapshot/verifier/release/egress dependency；完整性來源及未知依賴狀態。
7. **Predicate-Specific Sufficiency Policy**：哪些 dependency/common-mode 對各 predicate 可接受，須由權責者核定。
8. **Manifest Registry & Verifier Authority Snapshot schema**：registry content/authority commitment、schema evolution、revocation/supersession、exact join-cut applicability/comparability。
9. **External Egress / Offline Consumer Boundary**：registered graph、known egress、artifact copies、offline/unregistered/reconnecting consumer、enforcement/freshness proof。
10. **Negative Oracle State Semantics**：各狀態 triggering evidence、preservation、recovery/retry/clear authority 與 non-accepting behavior。
11. 上述文件交付後，另行授權 normative vectors 及 SOURCE/RUNNER/HOST/E3 驗證；本席本輪不建立 vectors、不執行測試。

## 6. Evidence Class / 本輪工作邊界

| Evidence class | 本輪狀態 |
|---|---|
| SPECIFICATION | 已審查 V0.14 Design Draft Comment 7885124955 |
| FORMAL COUNTEREXAMPLE | 6 項 |
| SOURCE | 未執行 |
| RUNNER | 未執行 |
| HOST | 未執行 |
| E3 | 未執行／未宣稱 |
| GOVERNANCE EVIDENCE | 未提供／不由本席推定 |

本席未修改工程 source、LIHUOAISYS MAIN、PR #185/#186 或他席 branch；未執行 source tests/Runner/Host/E3；未建立 normative vectors；未 merge/deploy/Core/Host integration；未選 root、owner、policy、primitive、precedence、time/finality mechanism、failure model、scope policy、numeric threshold、digest grammar 或 transaction primitive。

## 7. 最終判定

- **Bootstrap Authority Applicability / issuer universe：PARTIAL。** 權限時間、scope、撤銷欄位已列；授權及撤銷來源 universe 的完整性仍未證明。
- **Immutable Snapshot / Pagination：PARTIAL。** immutable content commitment 是必要進步；expected-universe authority 不完整時，完整 pages 仍可能完整地列舉錯誤集合。
- **Cross-Domain Cut Witness：PARTIAL。** witness issuer 對來源的授權不等於對跨域因果命題的授權；共同封裝不等於 causal consistency。
- **Independence / Common-Mode Graph：PARTIAL。** 共同控制面概念已擴充；共同 restore/rollback authority 與 dependency universe completeness 尚未交付。
- **Manifest Semantic Authority / Freshness：PARTIAL。** schema registry 與 verifier authority snapshot 已納入；各 verifier 對 exact join cut 的 scope/revocation 相容性仍未定義。
- **Reinstatement External Egress：PARTIAL。** closure 層級區分正確；離線已簽署 artifact、未註冊 consumer 與實際 enforcement 未證明。
- **形式反例：6 項；SOURCE/RUNNER/HOST/E3 實測：NONE。**
- **制度 bootstrap premise、issuer universe、跨域 causal/finality policy、dependency sufficiency、manifest authority cut、external egress authority：未由本席選定或推定。**
- **是否可 ACCEPT/FREEZE：NO。**

**FOURTEENTH TARGETED INDEPENDENT REVIEW COMPLETE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE / NO IMPLEMENTATION AUTHORITY**

— ZERO｜LH-N-130｜第-0-音
