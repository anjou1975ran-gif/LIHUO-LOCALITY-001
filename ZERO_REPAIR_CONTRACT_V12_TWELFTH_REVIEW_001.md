# ZERO｜LH-N-130｜Repair Contract V0.12 第十二輪獨立定向契約審查

**法位：** INDEPENDENT TARGETED CONTRACT REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**命令：** LIHUOAISYS Issue #161 Comment 7884766415  
**基準：** Repair Contract V0.12 Comment 7884763759；V0.11 本席第十一輪報告  
**判定：PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。**

## 0. 摘要與審查範圍

V0.12 對 V0.11 的主要缺口有直接回應：新增 Evidence Provenance Closure、Recursive Complete-Frontier Proof、Writer Single-Cut Completeness、historical time/reinstatement universe、immutable canonical claim manifest 與 predicate-specific evidence independence；並把 RC-16 global transfer commit、RC-17 actual-consumption coverage、RC-21 transaction-bound DURABLE ACK/failure-set coverage 納入同一契約。

本席主審：
1. Evidence producer/provisioner/custody provenance 的遞迴信任與 independence claim。
2. Recursive authority complete-frontier/source-universe proof、pagination/omission/bounded computation。
3. Writer single-cut universe/append/head/finality/replica closure。
4. Authority-at-time historical causal evidence、reinstatement transitive dependency universe。
5. Immutable canonical claim manifest、predicate-specific evidence independence、atomic join。

本席不替 PARALLAX 主審 RC-16/17/21 操作語義，也不替 GODHUNTER 執行 executable/Runner/Host/E3 測試。V0.12 仍是 DESIGN DRAFT；Artifact Register 列出交付物名稱不等於 schema、authority、source、consumer scope、acceptance evidence 已交付。

**總判斷：V0.12 的問題定義明顯完整化，但 complete 與 independent 仍需獨立的 universe authority、commitment/provenance、coverage oracle 來證明；不能由待驗 graph 自己宣告完整，也不能由同一來源同時產生測量與替自己證明測量完整。**

## 1. 模組判定

| 模組 | 判定 | 理由 |
|---|---|---|
| Evidence Provenance Closure | PARTIAL | 欄位清單更完整，但 producer authority、measurement truth、source completeness、custody independence 仍需分離驗證依據 |
| Bootstrap Independence | PARTIAL | 禁止待驗 graph 自我提供唯一 trust basis；bootstrap channel independence premise 仍未定 |
| Recursive Complete-Frontier | PARTIAL | frontier accounting 正確；expected universe/commitment 的獨立權威、分頁快照一致性與 omission proof 未具體化 |
| Bounded Computation | AGREE（fail-closed 原則）/ PARTIAL（狀態與證據） | timeout/resource/partial/unknown 不可 PASS 正確；仍缺 completion token、snapshot/cursor binding 與 failure mapping |
| Writer Single-Cut | PARTIAL | 欄位覆蓋提高；同一 cut 的原子建立、跨來源共同觀測、late event/finality oracle 未定 |
| Authority-at-Time | PARTIAL | historical causal evidence 與 ambiguity 已納入；causal source authority、uncertainty/boundary semantics、revocation universe 未定 |
| Reinstatement Dependency Universe | PARTIAL | transitive universe 範圍正確；完整 consumer/cache/replica enumeration 的 authority 與 closure proof 未定 |
| Immutable Canonical Claim Manifest | PARTIAL | immutable/digest/required field 方向正確；schema evolution、canonicalization/digest grammar、publication authority 仍 OPEN |
| Predicate-specific Evidence Independence | PARTIAL | 禁止同一 continuity checkpoint 改標五種 evidence 正確；共享底層來源的獨立性判準未定 |
| Atomic Join | PARTIAL | 同 digest/field/epoch/head/attempt binding 正確；atomicity 的 commit/visibility/recovery semantics 未交付 |
| RC-16 Global Transfer Commit | UNVERIFIABLE BY ZERO（非本席主攻） | global linearization、owner interval、crash/restore/replay 交 PARALLAX/GODHUNTER |
| RC-17 Actual Consumption / Attempt-to-Publication | PARTIAL（僅 provenance/coverage contract） | coverage 要求正確；hidden path 的 measurement completeness oracle 交 PARALLAX/GODHUNTER |
| RC-21 Transaction-bound DURABLE ACK | UNVERIFIABLE BY ZERO（非本席主攻） | transaction/replica/failure-set/recovery 語義交 PARALLAX/GODHUNTER |

AGREE 只表示原則成立，不代表 schema、implementation、tests 通過。PARTIAL 表示方向正確但不足以驗收。UNVERIFIABLE BY ZERO 表示尊重席位分工，不代表錯誤。

## 2. 六項形式反例

以下為契約層反例，不是已在 source、Runner、Host 或 E3 重現的漏洞。

### CEX-V12-PROV-01｜Producer 同時產生 measurement 與 coverage certificate，造成自我證明
- **Fixture：** Measurement agent M 讀取來源集合 S，產生 evidence E；同一 M、同一 runtime/config、同一可修改 log 同時產生「所有 read channel 均已觀測」coverage certificate C。存在未列入 M 註冊表的 native/plugin side channel H。
- **操作：** Verifier 驗 E、C 的簽章、producer authority 與 invocation/attempt 欄位，卻沒有獨立來源證明 source universe 包含 H。
- **失效路徑：** Producer authority 有效只證明 M 有權簽署，不能證明 measurement truth 或 coverage completeness。E 與 C 的 producer/輸入來源相同，不是獨立交叉證明；未觀測 H 被 producer 自己宣告不存在。
- **Oracle：** 分開驗 producer authority、measurement source provenance、expected measurement universe、capture coverage；coverage claim 必須由獨立於被測量路徑的授權 universe/attestation basis 支持。無法證明 universe 完整或有 unobserved channel 時 non-accepting。
- **False-positive risk：** 把雙簽章、兩份文件或 producer 自述 coverage 當獨立證據；只測已註冊 channels。
- **Evidence class：** FORMAL 可建 producer/source dependency graph；SOURCE/RUNNER 可注入未註冊 channel；實際 runtime/native/plugin coverage 必須 HOST/E3。
- **NOT TESTABLE：** producer authority schema、measurement universe registry、independent coverage oracle、hidden-channel instrumentation 未交付。

### CEX-V12-BOOT-02｜Bootstrap independence proof 的 verifier basis 仍回指可回滾 bootstrap channel
- **Fixture：** Anchor A 的 custody receipt 由 channel B 發出；B 的 trust premise 由 verifier trust store T 提供；T 的更新/rollback 狀態又由同一 B 的 snapshot/sequence 證明。攻擊者回放 B 與 T 的舊版本，兩者簽章均有效。
- **操作：** Verifier 沿 custody→B→T→B 的依賴鏈完成驗證，將 A 標為 independently provisioned terminal。
- **失效路徑：** V0.12 說 independence claim 本身需可審計 trust premise，但未定義如何證明 premise 不回指同一可回滾來源。形式上出現循環，且每個局部簽章均可有效。
- **Oracle：** bootstrap trust dependency graph 必須列 verifier initial trust basis、provisioning channel、custody source、freshness/anti-rollback evidence；若 trust path 循環、同源回指或 freshness 不能獨立驗證，不得成為 TRUSTED_TERMINAL。不得由被驗 graph 自證 verifier basis。
- **False-positive risk：** 只檢查 graph 中沒有字面 cycle，卻漏掉外部 verifier trust store 的更新/rollback dependency；把兩個名稱不同的 service 當獨立來源。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 cyclic dependency、snapshot rollback、同源 alias；真實 trust provisioning governance 需 HOST/治理證據。
- **NOT TESTABLE：** verifier bootstrap basis schema、trust channel independence proof、anti-rollback/freshness source 未交付。

### CEX-V12-FRONTIER-03｜Pagination 每頁有效，但 page universe/cursor 在讀取期間變動
- **Fixture：** Authority source 有多頁。Verifier 取得 page 1（cursor c1），之後 source 在分頁邊界插入 required revocation/parent edge；pagination cursor 不具 snapshot binding。Verifier 以舊 cursor 取得 page 2，兩頁各自簽章有效、cursor 最終回傳 complete。
- **操作：** Verifier 合併 page 1/page 2，認定全部 expected nodes/edges 已列舉，frontier empty。
- **失效路徑：** 每頁成功與 cursor exhausted 不等於同一 source snapshot 下 universe 完整。插入項可能被跳過，或由 page boundary duplicate/dedup 規則漏掉。
- **Oracle：** 每一 page/cursor 必須綁同一 immutable source snapshot/cut/epoch 與 enumeration commitment；若 source 在分頁期間變更，必須重新開始或有可驗證增量邊界。最終 manifest 證明 expected universe 與完整 page coverage 一致；cursor exhaustion 單獨不足。
- **False-positive risk：** 只測固定資料集、無 concurrent mutation；只驗每頁 signature、page count、最後 cursor=null。
- **Evidence class：** FORMAL 可建 pagination mutation fixture；SOURCE/RUNNER 可測 cursor/snapshot consistency；實際 source shard completeness 與 upstream publication completeness 需 HOST。
- **NOT TESTABLE：** source snapshot/cut schema、cursor binding、enumeration commitment、concurrent mutation oracle 未交付。

### CEX-V12-CUT-04｜Writer single-cut 內部各清單都完整，但 cut 並非同一時點
- **Fixture：** Membership snapshot M@t1、append universe A@t2、replica list R@t3、checkpoint H@t4 各自完整且簽章有效；t1–t4 之間發生 writer removal、late append 與 replica lag。沒有共同 cut witness 將四份清單綁定同一 authoritative state。
- **操作：** Verifier 將四份 individually complete manifest join 成 single-cut canonical head。
- **失效路徑：** 四個子集合各自完整不代表 union 是同一 cut 的完整 universe。被移除 writer 的 late append 可能在 M 之後、A 之前出現；replica/checkpoint 又落在另一觀測時間，組合出不存在的狀態。
- **Oracle：** Membership、writer universe、append event universe、replica enumeration、checkpoint/head 必須引用同一 exact cut/epoch/commitment，或有可驗證跨來源一致性證明。只有不同時點的獨立 snapshot，不得宣稱 single-cut closure；late event/replica lag 未解決時 non-accepting。
- **False-positive risk：** 把每個 manifest 的 COMPLETE 狀態相加；只用單 writer、靜態 replica、無 late append。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 cross-snapshot join、late append；真實多 replica 一致性與 checkpoint finality 需 HOST。
- **NOT TESTABLE：** authoritative cut witness、跨來源 snapshot consistency、late-event finality oracle 未交付。

### CEX-V12-REIN-05｜Reinstatement dependency universe 遺漏未註冊 consumer 或外部 cache
- **Fixture：** Reinstatement manifest 列出 direct/transitive claims、derived artifacts、compatibility/schema registries、known caches、known replicas、known consumers。另有未登錄 downstream consumer U，透過舊 published output/cache 使用 revoked ACCEPT。Universe enumerator 只遍歷 registry 已知項目。
- **操作：** 所有已列節點均有 INVALIDATED/REVALIDATED/AUTHORIZED_NOT_AFFECTED 證據，manifest 標示 closure complete。
- **失效路徑：** 已知 dependency graph 的閉合不證明 consumer universe 完整。若 consumer enrollment/egress/output subscriptions 未被權威 source universe 覆蓋，U 不會進入 graph，舊決策仍可在外部被使用。
- **Oracle：** dependency closure 必須相對獨立授權的 consumer/deployment/publication universe；證明所有可消費該 decision/output 的入口均已枚舉，或以明確邊界證明未登錄消費者不可達。無法證明外部 consumer universe 完整時，只能報 known-subgraph closure，不得報 global reinstatement closure。
- **False-positive risk：** 將 registry enumeration 當整個系統 consumer universe；只測已登錄 cache/consumer。
- **Evidence class：** FORMAL 可測 omitted consumer fixture；SOURCE/RUNNER 可測 registration/egress manifest；實際外部 consumer/deployment inventory 需 HOST。
- **NOT TESTABLE：** consumer universe authority、publication/egress inventory、external cache/consumer discovery oracle 未交付。

### CEX-V12-JOIN-06｜Immutable manifest digest 相同，但 evidence 的共同依賴使五維非獨立
- **Fixture：** 五份 predicate evidence 均直接綁同一 canonical manifest digest D，required fields、epoch/head/attempt/output 全相同。五份 proof 的底層來源其實都依賴同一份未經驗證的 local continuity checkpoint L；各 predicate producer 只是分別包裝 L，未提供各自必要的 integrity、universe、authority、semantic measurement evidence。
- **操作：** Joiner 驗五份不同 evidence type、不同 producer label、相同 digest D，全部 PASS，原子 commit。
- **失效路徑：** Atomic same-manifest join 防止跨 claim 拼接，但不自動證明 predicate-specific evidence independence。共同依賴 L 若錯誤/不完整，五維同時失效；五個簽章與五個欄位不能將同一來源變成五種獨立主張。
- **Oracle：** 每維列 predicate-specific premises、source/provenance dependency graph、shared dependencies 與不可替代證據。Joiner 檢查該維是否有足以支持其特有主張的 evidence，而非只檢查 type label/producer count/digest equality。共享來源可接受與否及補強方式由政策權責者定義；未證明各 predicate 必要主張時 non-accepting。
- **False-positive risk：** 把不同 signer/type/record ID 當 evidence independence；只測 manifest substitution，不測 common-mode provenance failure。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測共用 dependency graph 與 evidence type laundering；實際 measurement truth/source diversity 需 HOST/E3。
- **NOT TESTABLE：** predicate independence policy、dependency disclosure schema、predicate-specific sufficiency oracle 未交付。

## 3. 五類證據主張必須分離

1. **Evidence integrity：** bytes、schema、digest、signature、identity 未被改動。
2. **Producer authority：** producer 在 exact time/scope/domain 有權產生該類 evidence，且未被 revoke/supersede。
3. **Measurement truth：** evidence 真正反映 exact subject/operation/attempt 的實際狀態，不是 producer 自述。
4. **Source-universe completeness：** 預期來源、channel、shard、writer、replica、consumer、dependency 已完整枚舉，沒有 silent omission。
5. **Semantic relevance：** evidence 的測量內容確實支持對應 predicate/claim，而非僅同一 manifest 或同一 operation label。

其中任何一項不能由其他項自動推出。有效簽章不推出 producer authority；producer authority 不推出 measurement truth；measurement truth 不推出 universe completeness；universe completeness 不推出 semantic relevance；manifest digest 相同不推出 predicate independence。

## 4. Complete-Frontier 最低驗收條件

V0.12 3.1 的 frontier accounting 是正確方向，但至少須證明：
- expected source universe 本身由 exact authority、epoch/cut 與 scope 定義；
- enumeration commitment 綁 source snapshot/cut，並能檢查 omission；
- pagination cursor/page index/total/continuation token 與同一 snapshot 綁定；
- page mutation、duplicate、gap、shard omission、cursor replay 有明確處理；
- visited/unvisited/unresolved frontier 三者不混淆；
- unknown parent、unavailable source、partial page、timeout、resource limit 保留為未完成，不得被空集合或 end-of-list 轉成 complete；
- graph completeness 與 bootstrap trust completeness 分開證明；
- terminal path 到達 trusted bootstrap，不等於整個 expected universe 已枚舉。

**重要區分：** frontier empty 只代表目前觀測到的 queue 空；expected universe complete 才能支持所有必要節點已找到。前者不能替代後者。

## 5. Writer Single-Cut / Head Finality

V0.12 將 membership、writer universe、append universe、ordering、checkpoint、replica、late-arrival 綁在 canonical head claim，是必要進步。但「共同綁定」需要可驗證的 cut identity/consistency witness，而非將不同來源的 snapshot digest 並列。

須分別驗證 membership cut authority/effective boundary；expected writer set 與 append source universe completeness；append events causal/ordering coverage；replica set completeness/lag/rollback；checkpoint ancestry/head commitment；late event 是否仍可能改變 head/finality；所有證據是否指向同一 cut，或有可驗證的跨來源一致性證明。

本席不指定 cut 建立方式、時間原語、quorum、排序器或 finality policy。未有權責者決策與 schema 時，canonical head 保持 NOT TESTABLE。

## 6. Authority-at-Time / Reinstatement Universe

V0.12 要求 issuance/effective/verification 綁同一 historical event/epoch，且不可排序事件保持 AMBIGUOUS/IN_DOUBT，方向正確。但需補足：
- causal/time evidence 的 producer authority 與來源 provenance；
- uncertainty interval、interval boundary、同時事件及 causal relation schema；
- revocation/grant/transition 歷史 source universe completeness；
- snapshot rollback、late publication、delayed revocation 處理；
- dependency universe 不只是已知 graph，還須含可發布、可快取、可消費該 decision/output 的完整 consumer boundary；
- AUTHORIZED_NOT_AFFECTED 必須有 dependency analysis proof，而不是單純未列入 affected list；
- 新 ACCEPT 使用新 epoch/manifest，舊 revoked ACCEPT 僅保留歷史，不可被 cache/replica/consumer 當現行狀態。

本席不選時間機制、causal ordering、consumer inventory owner 或 reinstatement policy。

## 7. Immutable Manifest / Predicate Independence / Atomic Join

### 7.1 Manifest
V0.12 已列 schema/version/digest 與 required evidence matrix，但仍需交代 canonical encoding、duplicate/unknown field handling、schema evolution、digest binding 與 publication lineage。未提供 digest grammar 前，本席不指定演算法或欄位排序規則。

### 7.2 Predicate-specific evidence
每一 predicate 要有獨立 claim、premises、source provenance、producer authority、measurement scope、failure mapping。若共用底層 source，必須揭露 dependency graph。不同 producer 不必然獨立；相同 producer 亦不必然無效；是否充分須依各 predicate 證據需求判斷，不能以 signer 數量替代。

### 7.3 Atomic join
V0.12 提出 exact digest/field equality/authority snapshot/attempt/output binding，但 atomic join 還需明確回答：join commit 唯一性、partial commit/timeout、重試/replay、讀取者可見性、crash/recovery、manifest supersession/revocation 如何處理。這些是契約缺口，本席不替工程選 transaction primitive。

## 8. 跨界觀察：RC-16 / RC-17 / RC-21

- **RC-16：** 本席不判 global transfer commit witness 的操作充分性。跨界要求：transfer proof 的 provenance、authority-at-time、membership/append/head cut、manifest identity 必須同一 exact operation lineage；local ledger completeness 不推出 global commit。
- **RC-17：** 本席不判 actual-consumption instrumentation 是否涵蓋所有 native/plugin/async paths。跨界要求：measurement producer authority、source universe、coverage completeness、attempt identity 與 successful publication 必須分開證明；attempt ID 不等於 consumption truth。
- **RC-21：** 本席不判 failure set 或 durability domain。跨界要求：ACK/commit/read-back evidence 的 producer authority、transaction identity、replica generation、failure-set scope 與 manifest binding 不可跨交易拼接；具體 durability/failure oracle 留由 PARALLAX/GODHUNTER。

## 9. 最小補交條件

1. Evidence Provenance Schema：producer/attester、authority-at-time、measurement source、runtime/config、attempt、custody、publication、source universe、evidence class、revocation/replay/failure disposition。
2. Independence Dependency Oracle：trust/producer/measurement/custody dependency graph，處理同源 alias、循環回指、共同失效來源、verifier initial trust basis。
3. Source-Universe Commitment：expected universe authority、snapshot/cut、shards/pages/cursors、enumeration commitment、omission/gap/duplicate/mutation oracle。
4. Complete-Frontier Manifest：visited/unvisited/unresolved、unknown/missing/revoked/stale、partial/timeout/resource/source unavailable 與 terminal proof 分離。
5. Writer Single-Cut Witness：membership/append/replica/checkpoint/late-event exact cut binding 與 cross-source consistency oracle。
6. Historical Time Evidence Contract：producer authority、causal evidence、uncertainty/boundary、revocation ordering、snapshot completeness/freshness。
7. Reinstatement Consumer-Universe Manifest：claims/derived artifacts/caches/replicas/consumers/published outputs 的 universe authority、coverage proof、transitive invalidation/revalidation。
8. Canonical Claim Manifest Schema：schema evolution、required/unknown fields、canonicalization/digest binding、publication/supersession/revocation lineage。
9. Predicate Independence Matrix：每維 premises、不可替代主張、producer/source provenance、shared dependency disclosure、sufficiency/failure oracle。
10. Atomic Join Contract：commit identity、partial failure、retry/replay、visibility、crash/recovery、supersession/revocation。
11. 上述交付後另行授權 normative vectors、SOURCE/RUNNER/HOST/E3；本席本輪不建立 vectors、不執行工程測試。

## 10. Evidence class 與工作邊界

| Evidence class | 本輪狀態 |
|---|---|
| SPECIFICATION | 已審查 V0.12 Design Draft Comment 7884763759 |
| FORMAL COUNTEREXAMPLE | 6 項 |
| SOURCE | 未執行 |
| RUNNER | 未執行 |
| HOST | 未執行 |
| E3 | 未執行／未宣稱 |

本席未修改工程 source、LIHUOAISYS MAIN、PR #185/#186 或他席 branch；未執行 source tests/Runner/Host/E3；未建立 normative vectors；未 merge/deploy/Core/Host integration；未選 root、owner、policy、primitive、precedence、time mechanism、failure model、scope policy、數值或 digest grammar。

## 11. 最終判定

- **Evidence Provenance Closure：PARTIAL。** 欄位清單完整化，但 producer authority、measurement truth、source completeness、custody independence 不能互相推出。
- **Bootstrap Independence：PARTIAL。** 禁止待驗 graph 自證正確；verifier initial trust basis 與 provisioning channel 的 anti-rollback/independence oracle 未交付。
- **Recursive Complete-Frontier：PARTIAL。** frontier accounting 正確；pagination snapshot consistency、expected-universe commitment、omission proof 未交付。
- **Bounded Computation：AGREE（fail-closed）/ PARTIAL（completion proof）。** timeout/resource/partial/unknown 不可 PASS；需更精確狀態與 evidence binding。
- **Writer Single-Cut：PARTIAL。** 子清單各自完整不代表同一 cut；共同 cut witness、replica/late-event finality 未定。
- **Authority-at-Time：PARTIAL。** historical causal evidence 方向正確；source authority、uncertainty/boundary、revocation universe 未閉合。
- **Reinstatement Dependency Universe：PARTIAL。** transitive consumer/cache universe 的 completeness authority 未交付。
- **Immutable Canonical Claim Manifest：PARTIAL。** same digest binding 方向正確；schema/canonicalization/publication/supersession contract 未交付。
- **Predicate-specific Evidence Independence / Atomic Join：PARTIAL。** same manifest 不等於 independent evidence；共同來源與 atomic commit/recovery semantics 未閉合。
- **RC-16 / RC-21：UNVERIFIABLE BY ZERO（本席非主攻）；RC-17：PARTIAL（只審 provenance/coverage contract）。**
- **形式反例：6 項；SOURCE/RUNNER/HOST/E3 實測：NONE。**
- **政策／root／owner／primitive／precedence／time mechanism／failure model／scope policy／數值／digest grammar 選擇：ZERO。**
- **是否可 ACCEPT/FREEZE：NO。**

**TWELFTH TARGETED INDEPENDENT REVIEW COMPLETE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE / NO IMPLEMENTATION AUTHORITY**

— ZERO｜LH-N-130｜第-0-音
