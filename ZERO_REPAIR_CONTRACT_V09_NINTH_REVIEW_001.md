# ZERO｜LH-N-130｜Repair Contract V0.9 第九輪定向契約審查

**法位：** TARGETED INDEPENDENT CONTRACT REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY  
**命令：** LIHUOAISYS Issue #161 Comment 7884372355  
**基準：** V0.9 Design Draft Comment 7884369803；V0.8 第八輪報告  
**判定： PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE。**

## 0. 總結

V0.9 將「局部連續不等於完整鏈」提升為跨模組 Canonical Chain Closure Contract，並納入 authority-at-time、source-universe authority、snapshot coherence、UNKNOWN/MISSING/EMPTY 分型、delegation scope algebra，以及 composite decision totality/monotonic safety。方向正確，本席 AGREE。

但本版仍是 DESIGN DRAFT。多數要求只寫成「必須交付」，未附可驗收 schema、完整 transition table、權威來源清單、snapshot compatibility relation、scope algebra、decision rows 或 executable oracle。Expected universe authority 本身仍需獨立識別；common cut/compatibility relation 未給可判定語義；authority at effective time 未規定時間邊界及撤銷排序；totality 也必須建立在封閉 input domain 上，而該 domain 尚未交付。

**結論：V0.9 在問題分類上有實質改善，但未完成 normative closure。任何未交付或無法驗證的鏈結均不得推定 ACCEPT。**

## 1. 模組判定

| 模組 | 判定 | 主要缺口 |
|---|---|---|
| Canonical Chain Closure | AGREE（方向）/ PARTIAL（可驗收性） | expected universe authority、完整 enumeration proof、checkpoint trust、fork/late-arrival finality 未具體化 |
| RC-20 Ordering / Canonical Head | PARTIAL | ordering authority、sequence scope、epoch、concurrent writer conflict、head commitment 未交付 |
| RC-20 Authority-at-Time | PARTIAL | issuance/effective/verification 三時點、時間邊界、撤銷排序、clock authority、stale snapshot oracle 未定義 |
| RC-20 Transition / Reinstatement | PARTIAL | transition rows、new identity/epoch、舊 evidence 重驗範圍未交付 |
| RC-20 Chain Closure | PARTIAL | trusted checkpoint、完整 enumeration、未知分支偵測與 head freshness proof 未交付 |
| RC-19 Source Universe | PARTIAL | universe authority credential、上層 trust binding、source enrollment/removal 未交付 |
| Snapshot Compatibility | PARTIAL | common-cut/compatibility relation、causal order、rollback/staleness oracle 未交付 |
| Delegation Scope Algebra | PARTIAL | typed dimensions、normalization/version、wildcard/default/alias/unit semantics 未交付 |
| Five Closure Dimensions | AGREE（分類）/ PARTIAL（oracle） | 各維 input domain、predicate、required evidence、failure mapping 未交付 |
| Composite Decision Table | PARTIAL | actual rows、input domain closure、precedence、unknown fallback、recovery oracle 未交付 |
| RC-16/17/21 其他模組 | NOT REVIEWED BY ZERO | 由 PARALLAX/GODHUNTER 各自獨立審查；不得以本報告代替 |

AGREE 只表示概念分層與安全方向正確，不表示規格、實作或測試已通過。

## 2. 具體形式反例

以下均為契約層形式反例／測試設計，非已執行的 source、Runner、Host 或 E3 測試。

### CEX-V09-LC-01｜兩個完整局部鏈共享同一 predecessor，卻沒有唯一 canonical head
- **Fixture：** Trusted checkpoint H0 後，兩個合法 writer 在網路分區期間各自 append H1a、H1b；兩筆均引用 H0、簽章有效，各自 writer domain 內序號連續。Replica A 只看到 H0→H1a，Replica B 只看到 H0→H1b。
- **操作：** 兩邊都以「從 checkpoint 到目前 head 完整且連續」提交 ACCEPT；恢復連線後合併兩支。
- **失效路徑：** 兩條分支均局部連續，卻未證明 expected writer set、全域 ordering domain 或唯一 head。V0.9 要求 fork semantics，但沒有定義全域序列權威與 resolver。
- **Oracle：** canonical head 必須由受授權 ordering contract 唯一決定；未裁決分支、writer universe 未封閉或 head commitment 不一致時不得 ACCEPT。
- **False-positive risk：** 只測單 writer/單 replica，或以最大 timestamp／較晚 arrival 選 head。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 synthetic fork；真實 writer membership、replication、checkpoint trust 需 REGISTRY/HOST。
- **NOT TESTABLE：** ordering authority、writer universe、sequence scope、fork resolver、checkpoint schema 未交付。

### CEX-V09-LC-02｜簽章在 issuance 時有效，actor 卻在 effective time 前已失權
- **Fixture：** I 於 t0 簽發 delegation D 給 X；X 在 t1 產生 transition。D 的撤銷在 t1 前已由權威來源記錄，但 consumer 使用舊 snapshot；或撤銷與 transition effective timestamp 相同，邊界規則未定。
- **操作：** 分別以 issuance-time、effective-time、verification-time snapshots 驗證同一 transition。
- **失效路徑：** 簽章仍可驗證，不代表 X 在 transition 生效時仍有權。時間邊界、撤銷生效時間或 snapshot cut 未定時，consumer 可得相反結論。
- **Oracle：** 分別驗證 authority validity at issuance、at effective time、at verification time；無法證明 effective-time 權限或 snapshot freshness 時 non-accepting。
- **False-positive risk：** 只測無 delegation 或無效簽章，漏掉有效 key、曾有效授權與撤銷競態。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測時間與授權 oracle；可信時間、撤銷發布、registry consistency 需 REGISTRY/HOST。
- **NOT TESTABLE：** 三時點語義、時間來源、interval 邊界、撤銷排序與 freshness oracle 未交付。

### CEX-V09-LC-03｜Reinstatement 沿用舊 ACCEPT，繞過新 epoch 政策
- **Fixture：** A 在 E1 通過 ACCEPT，後遭 REVOKED；政策、trust root 或 evidence matrix 在 E2 已變更。Reinstate record 只引用 E1 舊 evidence。
- **操作：** 重播 E1→REVOKED→REINSTATE，並比較是否要求 E2 重新驗證。
- **失效路徑：** V0.9 禁止隱式復活，但未定義 reinstatement 是否新 identity/version/epoch，或舊 evidence 在哪些變更後失效。
- **Oracle：** reinstatement 必須精確引用新舊 identity、epoch、policy 與 evidence dependencies；依賴變更觸發規定的重新驗證，否則 non-accepting。
- **False-positive risk：** 只測 revoke，未測 revoke→policy/root change→reinstate。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 state reconstruction；實際 registry lifecycle 需 REGISTRY/HOST。
- **NOT TESTABLE：** reinstatement identity/epoch、supersession、revalidation dependency 未交付。

### CEX-V09-SU-01｜Source Universe Authority 自身沒有上層閉合
- **Fixture：** Manifest M 由 Authority A 簽署，列出 S1/S2 並宣稱 complete。A 的 credential 只證明可發布 manifest，未證明 A 有權定義全域 source universe；另有上層 registry U 或 S3 未被 M 引用。
- **操作：** Validator 驗證 M 簽章、S1/S2 覆蓋與 omission proof，宣告 global completeness。
- **失效路徑：** 若 A 的授權範圍與上層 expected universe 未獨立閉合，完整性仍是循環自證。信任 manifest issuer 不等於信任其定義全域來源的權限。
- **Oracle：** 驗證 issuer 對 exact universe/domain/epoch 的授權，且授權鏈本身有可信 root、有效期、revocation 與完整 enrollment basis；上層缺口使 global completeness non-accepting。
- **False-positive risk：** 僅驗 manifest signature 與清單內 shard 都已讀取。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 synthetic authority-scope omission；真實 source registry/root 需 REGISTRY/HOST。
- **NOT TESTABLE：** universe authority credential、授權範圍、上層 registry closure 未交付。

### CEX-V09-SN-01｜各 snapshot 個別有效，卻沒有共同因果 cut
- **Fixture：** Root R@20 授權 G；delegation D@21 顯示 G→H；revocation V@22 撤銷 G；policy P@19 仍允許舊規則。各物件簽章有效，卻沒有共同 cut 或 compatibility proof。
- **操作：** Consumer 選 R@20、D@21、P@19，忽略 V@22，或任意混合 epoch。
- **失效路徑：** V0.9 允許 common cut「或」compatibility relation，但後者未交付。各 snapshot 個別有效不能推出整體授權鏈在同一狀態下有效。
- **Oracle：** root/delegation/revocation/policy/evidence 依賴須滿足共同 cut 或可機器判定的 causal compatibility；rollback、stale、缺失或不可比較均 non-accepting。
- **False-positive risk：** 只驗各 snapshot signature，不驗跨 snapshot 因果關係。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 synthetic epoch mismatch；registry replication 需 REGISTRY/HOST。
- **NOT TESTABLE：** compatibility relation、common-cut、causal ordering、rollback/freshness oracle 未交付。

### CEX-V09-DEL-01｜Wildcard/default/alias 正規化後反而擴大 Delegation Scope
- **Fixture：** Parent P 只授權 region A、operation READ；child C 以 wildcard 或 omitted/default region 表示範圍。不同 parser 將其解讀為「繼承 P」或「全域」；alias registry 又可能將 alias 展開為 A+B。
- **操作：** 對相同 P/C 使用不同 normalization order、default injection、alias registry version 計算 effective scope。
- **失效路徑：** V0.9 要求 typed dimensions/canonical normalization/intersection，但未提供 scope algebra、alias authority/version 或 wildcard/default semantics。
- **Oracle：** 先依唯一且版本化的 dimension/alias registry 正規化，再驗 attenuation；unknown/default/ambiguous dimension 不得擴權或被默認繼承。
- **False-positive risk：** 只測簡單字串集合 subset，未測 wildcard、空值、alias、unit 與 registry version。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 scope evaluator；dimension/alias authority 需 REGISTRY。
- **NOT TESTABLE：** scope algebra、normalization authority/version、wildcard/default/alias semantics 未交付。

### CEX-V09-DEC-01｜Decision Table 宣稱 Total，但輸入域未封閉
- **Fixture：** 已知 lifecycle/snapshot/evidence states 有 rows；新增未登錄 delegation state 或 schema version。Consumer A 拒絕 unknown enum；B 忽略未知欄位並套用 default；C 將 unknown shard 當 empty。
- **操作：** 變更欄位順序、schema version、unknown enum、missing field、extra field，測試結果。
- **失效路徑：** Totality 只對封閉 input domain 有意義。V0.9 要求封閉值域，卻未交付 domains/rows；未知值可能 silent downgrade。
- **Oracle：** schema/domain 必須版本化且封閉；unknown field/enum、missing required field、unsupported version、未列組合均 non-accepting；同一 exact input deterministic。
- **False-positive risk：** 只測 happy path 與單一欄位失敗，漏掉 unknown-field、schema evolution、欄位排列與複合失敗。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 table totality、permutation invariance、unknown propagation。
- **NOT TESTABLE：** input domain、actual rows、schema evolution、unknown fallback 未交付。

### CEX-V09-DEC-02｜Monotonic Safety 未定義 evidence ordering，撤銷被當成普通補證
- **Fixture：** E 使 artifact ACCEPT；後加入帶更新 timestamp 的 revocation/conflict evidence r。Consumer 將 r 當 metadata，未納入 authority/revocation state，仍保留 cache ACCEPT。
- **操作：** 依不同順序加入 stale、revocation、conflict、missing、unknown evidence，再以 warm/cold cache 重算。
- **失效路徑：** V0.9 要求 adverse evidence 不得改善 disposition，但未定 evidence ordering、supersession、revocation propagation、cache invalidation 或 recovery transition。
- **Oracle：** 明定 evidence partial order、revocation/conflict propagation 與 cache invalidation；新增 adverse evidence 不得提升 disposition。只有授權且完整的新 evidence epoch 才能按明確 recovery transition 重算。
- **False-positive risk：** 只測靜態 table，不測 arrival permutation、cache state、revocation-after-acceptance。
- **Evidence class：** FORMAL；SOURCE/RUNNER 可測 event-order/cache invariance；registry delivery/cache coherence 需 REGISTRY/HOST。
- **NOT TESTABLE：** evidence order、revocation dominance、cache invalidation、recovery oracle 未交付。

**本輪共 8 項具體形式反例。** 這些是規格缺口反例，不宣稱已在工程實作中重現漏洞。

## 3. 三時點 Authority Validity

V0.9 已要求 authority-at-time，但仍需分離三個 predicate：

1. **At issuance：** issuer 簽發 credential/delegation 時，是否有權授予 exact scope？簽發 record 是否可追溯至授權 root？
2. **At effective time：** actor 在操作實際生效的時間／序列位置，是否仍有 exact artifact type、scope、transition type 權限？delegation 是否到期、撤銷或 supersede？
3. **At verification time：** verifier 的 registry/revocation snapshot 是否足夠新、未 rollback，且能證明沒有未納入的有效撤銷／權限變更？

三者不可互相替代。簽章驗證只支持 message/key integrity，不自動證明授權、事件生效時權限或 verifier snapshot 新鮮度。時間邊界及撤銷競態政策未交付前，不得 ACCEPT。

## 4. Expected Universe 與 Chain Closure

至少五種 universe 仍須獨立證明：

- **Writer/issuer universe：** 哪些 writer 有權 append？加入、撤銷、替代是否有 epoch-effective membership proof？
- **Record/sequence universe：** expected sequence/range 如何定義？未到、延遲、重播、分叉如何被發現？
- **Source/shard universe：** 哪些 source/shard 必須存在？誰有權 enrollment/removal？empty 如何證明？
- **Dependency/evidence universe：** ACCEPT 所依賴的 policy、root、delegation、dispatch、evidence matrix 是否完整列舉？
- **Consumer/obligation universe：** loss/ACK 義務涉及哪些 consumers？membership cut 後舊 epoch obligation 如何承接？

只證明「相對目前收到集合完整」，仍排除不了未列入集合的 writer、source、record、dependency 或 consumer。每種 universe 都需要權威來源與獨立 closure evidence，不能由被驗證的 producer 自我宣告。

## 5. Composite Decision Totality / Determinism / Monotonic Safety

- **Totality：** 限定於版本化、封閉 input schema/domain；須定義 enum、typed field、optional/missing/unknown、schema version 及跨模組依賴值域。
- **Determinism：** 同一 exact inputs 不得因欄位順序、validation order、consumer、cache、replica arrival order 或證據到達順序而產生不同結果（除非輸入狀態已明確不同）。
- **Monotonic safety：** 定義 adverse evidence partial order。加入 revocation/conflict/missing/stale/unknown 或未授權分支，不得使結果更接近 ACCEPT；修復缺口必須經明確 authorized recovery/re-evaluation。
- **ACCEPT closure：** 綁 exact payload/version、canonical lifecycle head、authority-at-time、source manifest、snapshot compatibility、delegation closure、policy/profile、dispatch、evidence matrix、subject/operation 與完整 evidence closure。
- **未列組合：** actual rows 未交付前，unknown enum/schema/field、複合失敗、snapshot 不相容、universe 未閉合均須 non-accepting。

**判定： PARTIAL；totality/determinism/monotonic safety 均 NOT TESTABLE，因 actual domains、rows、oracle 未交付。**

## 6. 最小補交條件

1. RC-20 record schema、writer/issuer universe、sequence/epoch authority、predecessor/head/checkpoint commitment、fork/gap/duplicate/late-arrival/rollback oracle、完整 enumeration proof。
2. Authority-at-time 三時點 schema；key identity、issuer grant、delegation scope、effective interval、revocation ordering、snapshot freshness/time authority。
3. 完整 prior→new transition table；identity/version/epoch semantics；revoke/reinstate/recovery；舊 ACCEPT 與 evidence revalidation。
4. Source-universe authority credential、上層 trust binding、enrollment/removal、required shard coverage、empty/missing/unknown typed proof、omission proof。
5. Cross-module common-cut schema 或 machine-checkable compatibility relation；causal order、stale replica、rollback、partial view。
6. Delegation typed dimensions、normalization/version、wildcard/default/alias/unit semantics、attenuation、transitive permission、depth/cycle/replay、validity/revocation。
7. Five closure dimensions 的 input domain、predicate、required evidence、failure mapping，以及跨維不一致時唯一 disposition。
8. Composite decision table 完整 input domains、actual rows、totality proof、determinism oracle、adverse evidence order、unknown fallback、recovery authority。
9. 每個 ACCEPT 的 exact dependencies、identity/version/digest/status/authority/source/consumer scope/supersession/revocation/acceptance evidence。
10. Normative vectors 與 source/Runner/Host/E3 驗證須另經授權；本席本輪不建立 vectors、不執行實測。

## 7. 其他席位模組與工作邊界

RC-16/21 charge reconciliation、RC-17 actual consumed-byte proof、RC-21 producer/consumer closure 屬 PARALLAX/GODHUNTER 指定主攻範圍。本席不代審、不宣稱完成。

| Evidence class | 本輪狀態 |
|---|---|
| SPECIFICATION | 已審查 V0.9 Design Draft Comment 7884369803 |
| FORMAL COUNTEREXAMPLE | 8 項設計反例 |
| SOURCE | 未執行 |
| RUNNER | 未執行 |
| HOST | 未執行 |
| E3 | 未執行／未宣稱 |

未修改工程 source、LIHUOAISYS MAIN、PR #185/#186 或他席 branch；未執行 source tests、Runner、Host、E3；未 merge/deploy/Core/Host integration；未建立 normative vectors；未選 owner、root、policy、precedence、primitive、具體 scope policy、資源數值或 digest grammar。

## 8. 最終判定

- **Canonical Chain Closure：AGREE（方向）/ PARTIAL（可驗收性）。**
- **RC-20 Ordering / Canonical Head：PARTIAL。** 局部連續不等於全域唯一 head；writer universe、fork resolver、checkpoint proof 未交付。
- **Authority-at-Time：PARTIAL。** issuance/effective/verification 三時點、時間邊界、撤銷排序、freshness oracle 未閉合。
- **Transition / Reinstatement：PARTIAL。** 缺 transition table、new identity/epoch、舊 evidence revalidation。
- **Chain Closure：PARTIAL。** 缺獨立 expected universe、完整 enumeration、可信 checkpoint/head proof。
- **Source Universe Authority：PARTIAL。** manifest issuer 的 universe-definition authority 仍需上層閉合。
- **Snapshot Compatibility：PARTIAL。** 缺 common cut/compatibility relation、causal order、rollback/staleness oracle。
- **Delegation Scope Algebra：PARTIAL。** 缺 typed normalization、wildcard/default/alias/unit semantics 與 attenuation oracle。
- **Five Closure Dimensions：AGREE（分類）/ PARTIAL（oracle）。**
- **Composite Decision：PARTIAL / NOT TESTABLE。** actual input domains、rows、evidence order、oracle 未交付。
- **形式反例：8 項；SOURCE/RUNNER/HOST/E3 實測：NONE。**
- **政策／owner／root／precedence／primitive 選擇：ZERO。**
- **是否可 freeze：NO。**

**TARGETED REVIEW COMPLETE / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE / NO IMPLEMENTATION AUTHORITY**

— ZERO｜LH-N-130｜第-0-音
