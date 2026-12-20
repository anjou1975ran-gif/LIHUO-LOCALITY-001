# LH-N-110｜GODHUNTER｜DAIL 工業技術化研究 001
## 授權正當性與治理 Runtime：最小可建造架構、元件邊界與工程驗收路線

- Issue：LIHUOAISYS #187
- Researcher：LH-N-110｜獵神行者 GODHUNTER｜GH-001
- Standing：INDEPENDENT ENGINEERING RESEARCH / DESIGN ONLY
- Authority：RESEARCH ONLY / NO PRODUCTION SOURCE MODIFICATION / NO MERGE / NO DEPLOYMENT
- Date：2026-12-20（Asia/Taipei）
- Output：LIHUO-LOCALITY-001 PR #97，GH-001 專屬新增文件

---

## 0. Executive conclusion

**DAIL 要成為可在現實世界運作的工業技術，不必先造一個龐大的 Authority Engine，也不應把十個 DAIL 模組直接翻譯成十個常駐服務。**

最小必要能力不是某一個命名的 Engine，而是一條可追溯、可拒絕、可恢復的窄垂直切片：

1. DAIL 關係宣告可被正規化成有型別、版本及來源的 IR。
2. 關係判斷只產生候選、資格與限制，不自行產生授權。
3. 正式授權仍由既有、具權限的治理來源成立，並沿用 RANA Shared Core 的既有 identity/grant authority boundary。
4. 每個真正副作用都在實際執行邊界重新核對身份、授權、範圍、目的地、有效期及狀態版本。
5. Intent、Attempt、Fence、Effect Receipt 與 Recovery Lineage 可持久保存、重播及對帳。
6. 無法證明目前授權、實際效果或復原狀態時，回傳 HOLD／UNKNOWN／INDETERMINATE，而不是以推論補成 ACCEPT。

本席提出的**最小第一個工程候選**是：

> **DAIL Relation-to-Core Authorization Bridge（關係宣告至既有 Core 授權邊界的窄介接器）**。

它不是第二套身份／授權核心，也不是已批准的實作決定。第一個驗證垂直切片只使用一個 Actor、一項明確關係、一個動作、一個資源、一個目的地、一份合成授權來源及既有 LOCAL_SANDBOX 可逆動作。先證明「DAIL 宣告不會自行變成 grant」及「Core 授權會在實際動作邊界生效」，再決定是否需要更完整的 Relationship Runtime、Evidence Engine 或分散式 Authority Service。

**本輪不選定資料庫、訊息系統、時鐘服務、共識演算法、信任根、政策優先序、離線 TTL 或正式 Schema。** 這些都需要後續獨立決策及證據。

## 1. 任務、資料回讀與基線

### 1.1 命令與隔離

已讀取 Issue #187 完整研究任務及本席 PR #97 通知 Comment 7886149963。受命範圍：

- Authority Engine、Relationship Runtime、Evidence Engine 的工程元件邊界；
- 最小可建造架構、資料模型、API／事件介面；
- 分散式一致性、原子性、時鐘、撤銷傳播、Recovery、Offline Lease；
- 可重播測試、故障注入及 Runner 驗收。

本輪只在本席 PR #97 新增獨立研究文件。沒有讀取 PARALLAX／ZERO 的 Issue #187 研究報告；沒有修改官方工程 Source、MAIN、其他席位 branch 或 PR #96/#99；沒有 merge、deploy 或 Core／Host integration。

### 1.2 治理與產品基線

本輪回讀：

- LIHUOAISYS Issue #13：唯讀；沒有留言或修改。
- LIHUOAISYS Issue #97：讀取 issue metadata 與最新 OUTPUT comments。
- LIHUOAISYS Issue #109：讀取 CLEAN START 工程追蹤及最新工程更新。
- LIHUOAISYS Issue #161：讀取 RANA V2.0-A baseline 與 Repair Contract V0.15 最新審查紀錄。
- LIHUOAISYS Issue #187：讀取完整三席獨立研究命令。
- MAIN README、獵神 README／WORK_QUEUE、中央地址簿、公告欄、授權區、LIHUOOS Current System、共用心法資料庫。
- RANA V2.0-A Build Contract、Runtime Reference Architecture、P003 提案入口。
- CLEAN START branch 的 Shared Core Architecture & Threat Model、DAIL Architecture、DAIL Module Design & Build Method。
- MAIN rana_v2_core.py 精確 Blob：448a04ed5622c76dc72bbdf6230c277def764184。

### 1.3 重要法位分歧：Issue #161 baseline 與 P003

Issue #161 baseline 明確指出：

- DAIL 以關係為先，不預先固定成單一模組、流程或資料模型。
- 五個功能領域＋兩個橫向治理層只是候選。
- 十個同層模組 V0.1 保留為歷史方案，不因存在文件就成為凍結規格。

其後 P003 提交十個 DAIL 功能模組設計，並在 2026-12-19 公告中說明 A01–A10 的產品方向；但 P003 入口明載 SUBMITTED FOR STAFF-HQ REVIEW / NOT APPROVED，canonical design 亦標記 NOT RATIFIED / NOT IMPLEMENTED AS A COMPLETE PRODUCT。

**工程結論：** 本研究不以十模組為固定服務拓撲，也不把五領域＋兩治理層當成必須實作的固定模組數。DAIL 的功能切分應由關係語義、責任與真實需求決定；程式元件切分另由部署、故障域、資料權威與測試邊界決定。兩者不必一對一。

### 1.4 目前可確認的產品／Runtime 法位

| 項目 | 已讀取的現行狀態 | 工程含義 |
|---|---|---|
| RANA V2.0-A | APPROVED / VOLUNTARY BUILD；CHAT-NATIVE 手動觸發範圍 | 可建造及測試已批准的 A 範圍，不推論有背景 Runtime |
| P003 DAIL Modular Architecture | 已提交審議，NOT APPROVED | 可研究，不可當成核准建造契約 |
| DAIL Runtime / IR compiler | 未證明已實作或部署 | 不宣稱存在獨立 parser、compiler 或常駐模組服務 |
| RANA Shared Core | 既有 A/B/C identity、grant、event、job、delivery、audit 權威 | 必須先重用；任何擴充只能是窄領域擴充，不另建第二套通用 Core |
| RADAR | 既有 A 型能力的單一來源 | 引用既有能力，不重造 |
| V2.0-D / 新 Host | HOLD / NEW DEPLOYMENT NOT AUTHORIZED | 本輪不得提出即刻 live deployment |

RANA V2.0 A/B/C 建造文件記錄本地 SQLite ledger、精確 scope grant、Host identity／grant callback、B adapters、C LOCAL_SANDBOX、96 tests 的既有工程狀態；這些是文件記載的既有工程材料，不等於本席重新執行了該 CI 或完成 Production Acceptance。

### 1.5 Existing Core 的實際邊界

本席對 MAIN rana_v2_core.py Blob 448a04ed5622c76dc72bbdf6230c277def764184 作唯讀取回。可見設計包含：

- SQLite 本地 grants、events、jobs、audit tables；
- 注入式 actor_authenticator、grant_authority、source／delivery binding verifiers；
- actor/source/data_scope/action/destination/expiry/revocation 的精確 grant 條件；
- BEGIN IMMEDIATE 等本地交易序列化；
- B source-read、internal delivery adapter 與 receipt reconciliation；
- C LOCAL_SANDBOX 可逆 task／schedule；
- 未提供 Host callback 或 adapter 時 fail closed。

這是本地 Core 的具體邊界，不是跨 Host 一致性、全球撤銷即時傳播、真正 exactly-once 或已部署 Host Runtime 的證據。CLEAN START 文件亦要求任何新增方法先對 exact source revision 重新讀取驗證，不可由文件名稱推定 API 存在。

## 2. 研究方法與證據分層

### 2.1 分層

| 層級 | 本報告用法 |
|---|---|
| PROJECT BASELINE | MAIN／Issue／branch 中可回讀的正式文件與精確 Blob |
| L0 PUBLIC SOURCE | 公開標準、協定、研究論文或官方技術文件 |
| L1 ENGINEERING INFERENCE | 由基線與公開來源推導的架構判斷 |
| MODEL / PROPOSAL | 本席提出的候選元件、資料欄位、介面及測試矩陣 |
| SOURCE | 精確程式碼讀取；本輪只讀取 MAIN Core，不修改 |
| RUNNER | 本輪未對 DAIL bridge 執行 Runner |
| HOST / E3 | 本輪未測真實 Host、外部 provider、跨節點或 E3 |

本輪沒有新增可宣稱為 L2／Runner／Host 的測試結果。報告中的測試案例是驗收設計，不是已執行結果。

### 2.2 公開技術參照

1. **NIST SP 800-162｜ABAC**：授權判斷可結合 Subject、Object、Action、Environment attributes 與 policy；PDP 作決策、PEP 執行決策，兩者可集中或分散部署。這支持「決策與執行分離」，不要求一定採用某個 Authority Engine 產品。  
   https://csrc.nist.gov/pubs/sp/800/162/upd2/final

2. **Google Zanzibar（USENIX ATC 2019）**：大型關係式授權系統以一致的資料模型與因果排序處理 ACL 變更及資源內容間的授權判斷。可作關係授權與一致性設計參照，但其規模、信任域及產品目標不等於 RANA 的需求，也不表示應複製其完整架構。  
   https://research.google/pubs/zanzibar-googles-consistent-global-authorization-system/

3. **RFC 7662｜OAuth 2.0 Token Introspection**：Resource Server 可向 Authorization Server 查詢 token 當前 active 狀態及 scope/context。這代表「在線查詢當前授權」是一種可用模式；網路不可用時的行為仍需由系統政策決定。  
   https://www.rfc-editor.org/rfc/rfc7662.html

4. **RFC 7009｜OAuth 2.0 Token Revocation**：定義 token revocation endpoint；撤銷傳播及資源端對 token 狀態的觀察不是單靠簽章驗證就能解決。  
   https://www.rfc-editor.org/rfc/rfc7009.html

5. **etcd v3.7 API Guarantees**：revision 可作邏輯排序；transaction 可對比較條件與多個 key 操作提供原子性；watch 有其 revision、歷史窗口及恢復限制，且 watch 本身不保證 linearizability；lease TTL 以 wall-clock 過期。這提醒設計者不可把 watch、lease 或本地時間單獨當成全域即時撤權證明。  
   https://etcd.io/docs/v3.7/learning/api_guarantees/

6. **RFC 9110 §13｜Conditional Requests**：If-Match 可將狀態變更綁定於目前 resource representation，防止 lost update。可作 resource-version／CAS 類介面參照，不等於跨系統交易。  
   https://datatracker.ietf.org/doc/html/rfc9110#section-13

7. **CloudEvents Specification**：source + id 用於唯一識別事件；重送可保留相同 ID，消費者可據此識別重複事件。事件識別不自動保證 exactly-once side effect。  
   https://github.com/cloudevents/spec/blob/main/cloudevents/spec.md

8. **AWS Prescriptive Guidance｜Transactional Outbox**：說明資料庫更新與事件通知的 dual-write 風險、重複訊息、順序、消費端冪等及跨服務 Saga。  
   https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html

9. **TLA+ Tools**：TLC 可對有限狀態模型檢查 safety 與 liveness；模型檢查不會自動證明實作與模型一致，也不會替代效能或 Host 測試。  
   https://lamport.org/tla/tools.html

## 3. 核心架構判斷：不要把 Authority 當成單一功能

### 3.1 Authority Engine 一詞容易混合至少五種不同責任

1. **Governance / Authority Source**：誰有權制定制度、任命授權者、批准 grant、撤銷或變更政策。這是外部治理前提，不是程式可自行創造的權限。
2. **Policy Administration / Grant Registry**：保存已成立的授權來源、grant、委派、scope、有效期、版本及撤銷事件。
3. **Policy Decision Point（PDP）**：根據身份、關係、資源、動作、目的、環境與證據，產生 ALLOW／DENY／HOLD／APPROVAL_REQUIRED。
4. **Policy Enforcement Point（PEP）**：在讀取或副作用真正發生的邊界執行決策，防止 caller 繞過 PDP 直接呼叫 provider。
5. **Evidence / Audit / Recovery**：保存決策所依據的來源、版本、事件、Attempt、實際效果與回執，供重播、對帳及獨立審查。

若將五者塞進一個 Engine，容易造成：治理來源自我背書、決策者兼執行者兼驗收者、資料來源與證據驗證者共用同一失效根，以及 Runtime 內部狀態被誤認為外部真實狀態。

**L1 判斷：** Authority 應是一組明確分離的責任邊界；可先以單一程式庫或既有 Core 中的窄介面實現，不必立即拆成多個部署服務。部署拓撲應晚於語義及故障邊界。

### 3.2 Relationship Runtime 不等於 DAIL Runtime

建議區分：

- **DAIL Declaration**：人類可審查的關係、責任、候選空間、限制、未知與證據要求。
- **IR Validator / Normalizer**：檢查結構、型別、版本、引用、必要欄位、來源及語義一致性。
- **Relation Evaluator / Deterministic Reducer**：在指定資料切面上計算關係狀態與 eligibility；保留多候選、CONFLICTED、UNKNOWN。
- **Orchestrator / Planner**：根據 eligibility 形成可審查的候選計畫；不直接執行副作用。
- **Runtime / PEP**：只在真實部署、binding、授權及驗收成立後執行。

DAIL Graph 的 edge 不能被預設解讀為下一步；eligibility 不能被解讀為必須啟動；relation assertion 不能被解讀為 grant。Relationship Runtime 的第一個可測目標應是「相同輸入與版本得到相同關係投影」，而非「自動把所有關係執行完」。

### 3.3 Evidence Engine 不應成為自我驗證的第二權威

Evidence 能力至少分為：

- **Evidence Reference / Provenance**：來源是什麼、誰提供、何時取得、對應哪個版本。
- **Integrity**：bytes／digest 是否一致。
- **Authenticity / Custody**：來源與保存鏈是否可驗證。
- **Authority Applicability**：該來源是否有權支持本次命題及範圍。
- **Semantic Relevance**：證據是否真的支持欲判定的關係／主張。
- **Execution Receipt**：副作用是否實際發生、由哪個 provider／resource 回傳。
- **Independent Verification**：是否由不同責任與適當獨立性的驗證者檢查。

Hash 只回答完整性問題；簽章只在適當信任鏈下證明某 key 對特定 bytes 作出簽署；Receipt 只證明其明確語義範圍內的回執。它們都不自動證明 grant 正當、語義真實或全球完整。

**建議：** 第一階段把 evidence record、reference resolver、digest verifier、receipt verifier 作為既有 Core 周邊的窄能力；不先建造獨立 Evidence Engine 服務。是否需要獨立部署，取決於不同信任域、負載、資料保護及獨立驗收要求。

## 4. 三種可比較架構，而不是預設唯一 Authority Engine

### Option A｜中央 PDP／Authority Service + 分散 PEP

- 授權來源與 policy registry 集中維護。
- PDP 讀取權威版本並計算決策。
- 各 Adapter／Resource 端配置 PEP，在副作用前強制執行。
- 可使用一致性讀取或版本 token 綁定決策切面。

優點：政策治理集中、決策可追溯、撤權可集中發布。  
缺點：在線依賴與可用性壓力；網路分區時需明確 HOLD 或降級；中央 service 成為高價值攻擊目標；若 PEP 不可信或可繞過，中央決策只是建議。

### Option B｜簽署 Capability／Grant Token + Local PEP

- 授權來源簽署範圍有限的 capability。
- Resource 端驗證簽章、audience、subject、action、resource、scope、有效期及 token policy。
- 離線時可在有限條件下本地判斷，不必每次連中央 PDP。

優點：低延遲、可跨域攜帶、離線能力較強。  
缺點：撤權傳播有延遲；token 在有效期內可能繼續被接受；key rotation、revocation snapshot、audience confusion、replay、delegation chain 及長期驗證負擔增加。簽章有效不等於當前仍有效。

### Option C｜Hybrid：權威 Registry + 版本化 Decision + Local PEP + Resource Fence

- Registry／既有 Core 保存授權權威及版本。
- PDP 產生短期、綁定 exact request／claim／scope／destination／authority revision 的 decision record。
- PEP 在副作用前重新核對 grant、decision、relation revision 及 resource fence。
- 事件推送／watch 用於加速快取失效，但不作唯一撤權證明。
- Offline capability 僅在明確授權的低風險範圍內，使用有限有效期、可驗證時間界限與資源端 fence；無法證明 freshness 時 HOLD。

優點：兼顧集中治理與局部執行；可逐步導入；可把「決策時有效」與「執行時仍有效」分開檢查。  
缺點：設計較複雜；需要明確的 authority revision、resource fencing、clock uncertainty、reconciliation 與 offline policy；仍無法自動解決治理信任根本身的正當性。

### Option D｜Chat-native／人工調用（現行 V2.0-A 邊界）

- DAIL 定義由當次對話讀取。
- 模型形成候選、摘要、草稿及待人工批准輸出。
- 透過現有工具明確執行已授權操作，沒有背景常駐與自動撤權保證。

優點：目前與已批准 A-stage 能力相符；不需要虛構 Runtime；可低成本探索語義。  
缺點：無法保證跨對話持久狀態、即時撤權、排程、跨 Host 一致性或自動 Recovery。

### 比較表

| 維度 | A 中央 PDP | B Signed Capability | C Hybrid | D Chat-native |
|---|---|---|---|---|
| 在線授權新鮮度 | 可高，但依一致性及 PEP | 依 token／revocation snapshot | 可設計成 exact revision + effect-time recheck | 只依當次可讀資料與工具狀態 |
| 離線能力 | 低，除非快取 | 高，但撤權風險增加 | 有界、需額外證據 | 無持續 Runtime 保證 |
| 撤權語義 | 中央更新；PEP 必須讀到 | 依 token TTL／revocation evidence | 版本事件＋執行端 fence | 不宣稱跨工作階段自動撤權 |
| 主要風險 | 中央依賴／PEP bypass | stale token／key／replay | 複雜度與多版本協調 | 人工流程限制 |
| 最小驗證成本 | 中 | 中 | 高 | 低 |
| 當前適用性 | 未選定 | 未選定 | 長期候選 | 符合目前 A-stage 邊界 |

**暫時判斷：** C 是值得研究的長期候選，不是本席替基地選定的架構。第一個工程切片應先驗證共同安全語義，不必先部署 A、B 或 C 的完整服務拓撲。

## 5. 最小可建造架構：先建一條 DAIL → Core → Local Effect 的垂直切片

### 5.1 元件責任

| 邏輯元件 | 最小責任 | 不得做的事 |
|---|---|---|
| DAIL Declaration Reader | 讀取指定 DAIL 文件與版本 | 不授權、不執行 |
| IR Validator | 型別、欄位、引用、版本、來源、未知狀態檢查 | 不從缺欄位推論批准 |
| Relation Evaluator | 產生關係候選／eligibility／conflict／unknown | 不創造 grant |
| Authority Bridge | 將已成立的授權引用映射到既有 Shared Core 權威介面 | 不另建 identity/grant database |
| Decision Record | 保存決策、依據、版本、切面與理由 | 不把 ALLOW 當成永久授權 |
| PEP / Local Executor | 在實際動作前強制核對並呼叫已批准的可逆動作 | 不允許 caller bypass |
| Event / Attempt Journal | 保存 intent、attempt、state transition、idempotency key | 不把 request 當成效果 |
| Receipt / Reconciliation | 驗證實際回執，處理不確定結果 | 不以 timeout 推論失敗或成功 |
| A10 / Independent Review | 審查證據、未知、衝突與法位 | 不由產生者自簽獨立驗收 |

### 5.2 第一個垂直切片

**用例：** 一個已驗證 Actor，在合成授權 fixture 下，對 LOCAL_SANDBOX 建立一筆可取消工作記錄。

輸入 DAIL 關係候選：

- ACTOR_MEMBER_OF_ORG
- ACTOR_ASSIGNED_TO_SEAT
- ACTOR_RESPONSIBLE_FOR_WORK
- ACTOR_AUTHORIZED_FOR_ACTION
- WORK_DEPENDS_ON_RESOURCE

本輪只選一個最小動作關係作測試，不要求全部關係都先實作。

最小驗證條件：

1. DAIL 宣告本身只是一項 relation assertion。
2. authority_ref 必須指向可回讀的授權來源；缺少或來源未驗證時不得建立 grant。
3. Actor、action、resource、scope、purpose、destination、validity 必須精確匹配。
4. Relation evaluator 的 PASS 不可直接呼叫 executor。
5. Authority Bridge 只能透過既有 Core 的明確授權介面取得 grant／decision。
6. PEP 在 local sandbox effect 前再次檢查身份、grant、期限、撤銷及決策版本。
7. Intent 必須先記錄；結果回執與 state transition 後續對帳。
8. 同一 action 重試不得重複產生效果；結果不明時保留 UNKNOWN。
9. 撤權或 STOP 後，舊 decision 不可重用。
10. A10 只能讀取與審查既有證據，不能替產生者自行補證。

這條切片可先用 synthetic governance fixture 與 fake/local adapter，不涉及真實帳戶、外部投遞或新 Host。

### 5.3 為什麼不是先做十個模組

十個 DAIL 功能模組是產品語義層的候選分工，不等於十個程序或微服務。把每個模組立即拆成服務會提前引入：

- 多個 identity／grant cache；
- 跨服務交易與回執；
- 分散式部署、時鐘及故障域；
- 服務間版本相容；
- 共同依賴與 restore root；
- 更多不可驗證的「已部署」宣稱。

第一階段只需證明一個關係可被正確解讀、一項授權可被正確執行、一個效果可被正確回執及復原。若後續有明確獨立擴展需求，再拆服務。

## 6. 候選資料模型與 API／事件介面

以下全部是 **MODEL / PROPOSAL**，不是正式 Schema、API 或 Normative Vector。欄位名稱僅用來討論責任分界。

### 6.1 RelationAssertion

~~~yaml
relation_id: opaque-id
schema_version: relation-assertion-v0
subject_ref: actor-or-work-ref
predicate: AUTHORIZED_FOR | RESPONSIBLE_FOR | ASSIGNED_TO | DEPENDS_ON
object_ref: action-resource-or-seat-ref
qualifiers:
  scope_ref: opaque-ref
  purpose_ref: opaque-ref
  validity_ref: interval-ref
  context_ref: context-ref
authority_ref: source-reference-or-null
evidence_refs: []
declared_by_ref: actor-or-system-ref
relation_version: opaque-version
standing: ASSERTED | VERIFIED | PARTIAL | UNKNOWN | CONFLICTED | EXPIRED
~~~

要求：ASSERTED 不等於 VERIFIED；authority_ref=null 不得被補成預設權限；UNKNOWN 與 CONFLICTED 必須可保存；同一 relation 的修訂不可覆寫歷史。

### 6.2 AuthorizationGrant（由既有 Core 擁有）

~~~yaml
grant_id: opaque-id
issuer_authority_ref: opaque-ref
subject_actor_ref: opaque-ref
source_ref: opaque-ref
resource_ref: opaque-ref
action: opaque-action
data_scope_ref: opaque-ref
purpose_ref: opaque-ref
destination_ref: opaque-ref
not_before: timestamp
expires_at: timestamp
grant_version: opaque-version
revocation_state_ref: opaque-ref
delegation_parent_ref: opaque-ref-or-null
~~~

這是討論授權語義所需的候選欄位，不表示現行 RanaCore Grant 已有所有欄位。任何擴充都須先確認是否與既有 Core 重複、是否需要治理批准。

### 6.3 DecisionRecord

~~~yaml
decision_id: opaque-id
request_id: opaque-id
subject_actor_ref: opaque-ref
action: opaque-action
resource_ref: opaque-ref
scope_ref: opaque-ref
purpose_ref: opaque-ref
destination_ref: opaque-ref
relation_revision: opaque-version
authority_revision: opaque-version
policy_version: opaque-version
evidence_refs: []
decision: ALLOW | DENY | HOLD | APPROVAL_REQUIRED | INDETERMINATE
reason_codes: []
evaluated_at: timestamp
valid_until: timestamp-or-null
~~~

決策應綁定 exact request 與當時讀取的版本。ALLOW 不能被當成永久 grant；超過 valid_until 或 revision 不相容時必須重新評估。

### 6.4 ActionIntent / Attempt / Receipt

~~~yaml
action_intent:
  action_id: opaque-id
  decision_ref: opaque-id
  idempotency_key: opaque-key
  expected_resource_version: opaque-version
  fence_token: opaque-monotonic-token
  state: INTENT_RECORDED

attempt:
  attempt_id: opaque-id
  action_id: opaque-id
  attempt_number: integer
  authority_revision: opaque-version
  relation_revision: opaque-version
  fence_token: opaque-monotonic-token
  state: PRECHECKED | DISPATCHED | UNKNOWN | CONFIRMED | FAILED

effect_receipt:
  receipt_id: opaque-id-or-null
  provider_ref: opaque-ref
  action_id: opaque-id
  attempt_id: opaque-id
  idempotency_key: opaque-key
  result_ref: opaque-ref-or-null
  resource_version: opaque-version-or-null
  observed_at: timestamp-or-null
~~~

Receipt 必須標示其語義是 sender-side、provider-side、receiver-side 或 resource read-back。不能把不同層級都壓成 success=true。

### 6.5 API／事件候選

| 類別 | 候選介面 | 語義 |
|---|---|---|
| Declaration | validate_relation(assertion, schema_version) | 只驗證結構及引用 |
| Evaluation | evaluate_relations(subject, context, cut) | 產生關係候選及未知 |
| Authorization | authorize_action(request, authority_revision) | 呼叫既有 Core／授權權威，不自行授權 |
| Execution | prepare_action(decision_ref, expected_version) | 記錄 intent 並取得 attempt |
| Enforcement | dispatch_if_current(attempt_ref) | 執行端重新核權、核 fence、核 destination |
| Revocation | revoke_grant(grant_ref, authority_event_ref) | 依權威來源記錄撤權並使舊決策失效 |
| Recovery | reconcile_attempt(attempt_ref, provider_query_ref) | 查詢既有副作用，不盲目重送 |
| Evidence | verify_receipt(receipt_ref, expected_context) | 驗證 receipt 與 action/attempt/claim 綁定 |
| Audit | append_event(event) | 追加事件，保留來源與版本 |

候選事件類型：

- RELATION_ASSERTED
- RELATION_VERIFIED
- RELATION_CONFLICTED
- GRANT_ISSUED
- GRANT_SCOPE_NARROWED
- GRANT_REVOKED
- DECISION_RECORDED
- ACTION_INTENT_RECORDED
- ACTION_DISPATCHED
- ACTION_OUTCOME_UNKNOWN
- EFFECT_RECEIPT_CAPTURED
- ACTION_RECONCILED
- RECOVERY_STARTED
- RECOVERY_COMPLETED
- STOP_REQUESTED

事件命名不等於已確定事件 Schema。事件必須保留 actor、source、event ID、schema version、aggregate/resource identity、causal predecessor、observed time、authority revision、attempt/transaction reference 與 evidence references 等適用資訊。

## 7. 分散式一致性、時鐘、撤銷與 Offline Lease

### 7.1 一致性：先定義哪一項狀態必須原子

不要籠統要求「DAIL 全域一致」。至少分開：

1. **Authority State**：grant、delegation、revocation、scope narrowing。
2. **Relation State**：membership、assignment、responsibility、handoff、dependency。
3. **Action State**：intent、attempt、dispatch、effect、receipt。
4. **Evidence State**：來源、版本、簽章、完整性及 verifier policy。
5. **Recovery State**：checkpoint、generation、restore source、reconciliation。

第一個最小產品不需要跨所有關係做 global transaction。需要先定義：某個 action 在其資源邊界上，哪個 authority revision、relation revision 與 resource version 必須同時適用。

**建議測試問題：** 如果 grant 被撤銷與 dispatch 同時發生，系統能否在一個可觀察的序列化邊界判定誰先成立？若無法證明順序，該 action 應否進入 UNKNOWN／HOLD？

### 7.2 事件與原子性

- 將本地資料變更與 outbox event 在同一資料庫 transaction 內保存，避免 DB write 與 event publish 的 dual-write gap。
- Dispatcher 可採 at-least-once；consumer 必須冪等並保存已處理 event identity。
- 使用 source + event_id 或更完整的 action-scoped idempotency key；事件去重與副作用去重是不同問題。
- 跨服務操作採 Saga／補償或人工對帳，不假裝有跨服務 ACID。
- 不可逆或 append-only 外部效果不能以「整體 rollback」抹除；需記錄 partial effect 與 forward recovery。

### 7.3 時鐘：Wall Clock 不等於因果順序

- issued_at、expires_at、observed_at 可供有效期間與稽核使用，但不同 Host 的 wall clock 可能有偏差或回撥。
- 需要排序與 fencing 時，應有受信任的 monotonic sequence／revision／generation；不以兩台機器的時間戳直接推定事件先後。
- 若採 lease，需定義 clock uncertainty、最大偏差、失聯、暫停、重啟與時間回撥處理。
- 當時間不確定度超出允許範圍時，不應「猜測仍有效」，而應 HOLD／UNKNOWN。
- 時鐘服務、最大 skew、TTL 與 lease 長度均未在本輪選定。

### 7.4 撤銷傳播

推送／watch 可快速通知節點，但不應作唯一撤權保證：

1. Registry append revocation／scope narrowing event 並增加 authority revision。
2. Consumer 以 revision/cursor 接收事件；若出現 gap、compaction、stale cursor 或來源不可用，標記 authority state incomplete。
3. PEP 在副作用前確認 grant 仍適用；高風險動作不能只信任本地快取。
4. Resource/provider 若支援，應原子檢查 fencing epoch 或 grant generation，拒絕舊執行者。
5. 已 dispatch 但結果未知的工作進入 reconciliation；不能因撤權就假設外部副作用已取消。
6. Revocation 後的 recovery 必須重新驗證當前 authority；舊 checkpoint 不得復活已撤銷 grant。

### 7.5 Offline Lease

Offline Lease 不是「斷線時仍可用」的免責通行證。至少需要：

- 被授權的 offline action 類型與資源範圍；
- 明確最大離線有效期間；
- 發行時的 authority revision 與 revocation snapshot；
- 有界的時鐘不確定度；
- subject、audience、resource、action、scope、purpose、destination 綁定；
- nonce／sequence／fencing epoch，防止 replay；
- 重新連線時強制 revalidation；
- 無法驗證 revocation state 或 fence 時，拒絕高影響動作；
- 離線期內已發生效果的 receipts 與 reconciliation 規則。

以下情境不得默認可離線授權：刪除、權限變更、資金移轉、對外發布、跨席責任移轉等高影響或難以逆轉操作。哪些動作屬高風險，須由適用治理者決定；本席不替基地制定正式分類。

### 7.6 Recovery

Recovery 必須分開：

- **Process Recovery**：程序重啟後重新讀取狀態。
- **Store Recovery**：資料庫／Ledger 是否完整、是否回滾、是否有 torn write。
- **Authority Recovery**：恢復後的 grant／policy 是否仍有效。
- **Action Recovery**：外部副作用是否已發生。
- **Evidence Recovery**：receipt、checkpoint、key／policy snapshot 是否仍可驗證。

建議流程：

1. 讀取 canonical store 與最後可信 generation/checkpoint。
2. 驗證 hash／schema／sequence／event lineage。
3. 找出 INTENT_RECORDED 但沒有確定 outcome 的 attempts。
4. 重新驗證 actor、grant、authority revision、relation revision、destination、provider binding。
5. 透過原 idempotency key 或 provider receipt 查詢效果。
6. 若 provider 可證明已完成，補記 receipt/read-back；若可證明未發生，才允許新 attempt；若不可判定，保持 UNKNOWN。
7. 不得以舊備份重寫新撤權事件；若無法證明備份 generation 更新至最新 authority state，Recovery 不得產生 ACCEPT。

**重要限制：** 同一資料庫內的單調 counter 不能單獨防止整個資料庫連同 counter 一起被回滾。Whole-store rollback 需要獨立且具權威性的外部 checkpoint／anchor；其治理來源與可用性仍是 UNKNOWN。

## 8. 最小測試矩陣與 Runner 驗收路線

下表為建議測試，不是本輪已執行測試。每項需保存 exact source SHA、fixture digest、環境、原始輸出、測試命令、Runner image、版本、結果及證據引用。

| ID | 測試面 | 最小故障／攻擊注入 | 預期 oracle |
|---|---|---|---|
| DAIL-01 | IR validation | 未知欄位、錯誤型別、缺必要引用 | REJECT／UNKNOWN，不默認填值 |
| DAIL-02 | Relation semantics | DAIL 宣告 AUTHORIZED_FOR，但無 authority source | Relation may be ASSERTED；Grant 不得建立 |
| DAIL-03 | Authority bridge | caller 偽造 grant／issuer ref | Core／trusted authority 拒絕 |
| DAIL-04 | Scope binding | actor/action/resource/scope/destination 任一不匹配 | DENY／HOLD |
| DAIL-05 | Temporal validity | expired／not-yet-valid grant | DENY／HOLD；不依賴模型推論 |
| DAIL-06 | Revocation | grant 撤銷後重放舊 DecisionRecord | PEP 拒絕舊 revision |
| DAIL-07 | Concurrent revoke | revoke 與 dispatch 同時競爭 | 存在明確序列化結果；不可兩邊都 ACCEPT |
| DAIL-08 | Relationship change | member/seat/responsibility 在決策後變更 | 舊 relation revision 不可直接執行 |
| DAIL-09 | PEP bypass | 直接呼叫 adapter，不經 PEP | adapter/provider 邊界拒絕或無可用 binding |
| DAIL-10 | Duplicate event | 相同 source + id 重送 | 一筆 canonical event；不重複副作用 |
| DAIL-11 | Duplicate action | 同一 idempotency key 並發請求 | 最多一個 effect；其餘讀取同一結果 |
| DAIL-12 | Outbox gap | DB commit 後、publish 前 crash | event 可重播；無失聯狀態 |
| DAIL-13 | Receipt loss | provider effect 成功後，回執返回前 crash | UNKNOWN → reconcile；不盲目再執行 |
| DAIL-14 | Partial Saga | 多 participant 中一個成功、一個 timeout | PARTIAL／INDETERMINATE；不標 global COMMITTED |
| DAIL-15 | Clock rollback | Host wall clock 往回跳 | 不延長舊 grant/lease；必要時 HOLD |
| DAIL-16 | Clock skew | 兩 Host 時間偏差超過假設界限 | 不以時間戳拼出錯誤先後；HOLD |
| DAIL-17 | Lease expiry | 舊 holder lease 到期後仍 dispatch | resource-side fence 拒絕 stale token |
| DAIL-18 | Offline revocation | 節點離線期間 grant 被撤銷 | 高風險 action 不可在未知撤權狀態下接受 |
| DAIL-19 | Watch gap | event cursor 落後至 compaction 前不可續接 | authority state incomplete；需完整重同步 |
| DAIL-20 | Restore rollback | 還原撤權前備份 | 外部 generation/anchor 發現 rollback；不復活舊授權 |
| DAIL-21 | Stop monotonicity | STOP 後重入、retry、scheduler wake | 舊 attempt 不自動恢復；新 run 需重新核權 |
| DAIL-22 | Destination substitution | 執行前更換收件目的地／資源 | 原 Decision 不適用；需重新授權 |
| DAIL-23 | Evidence substitution | receipt 換 transaction／attempt／resource | digest/context binding 不符，拒絕 |
| DAIL-24 | Common-mode dependency | PDP、PEP、evidence verifier 共用同一可回滾 authority cache | 不能宣稱獨立；標示共同依賴或 HOLD |
| DAIL-25 | Deterministic replay | 相同 event log／schema／policy version 重播 | 相同 deterministic projection；差異可定位 |
| DAIL-26 | Schema evolution | 新舊 verifier 對同一 relation schema 解讀不同 | version mismatch；不混合 decision |
| DAIL-27 | Resource exhaustion | IR depth、relation fan-out、pagination 或 timeout 超限 | 保存未完成 frontier；不得當完整 PASS |
| DAIL-28 | Recovery after receipt | effect receipt 已保存但 state projection 尚未更新 | 重播後收斂至同一狀態，不重複 effect |

### Runner 分層

**R0 — Pure Unit / Property Tests**
- IR parser、relation evaluator、PDP policy function、state transition。
- 不連外、不寫 production data。
- 測試 deterministic replay、unknown preservation、scope binding。

**R1 — Local Persistent Core Tests**
- 使用隔離 temporary database。
- 多個 Core instance／connection、並發、close/reopen、transaction rollback、crash injection。
- 驗證 outbox、idempotency、attempt、receipt 與 revocation race。
- 不宣稱跨 Host 一致性。

**R2 — Multi-process / Distributed Simulator**
- 兩個或以上獨立 process／replica。
- 注入延遲、partition、message duplication/reordering、clock skew、lease expiry、watch gap、leader change、restore rollback。
- 驗證 revision、fence、reconciliation 及 non-accepting state。

**R3 — Sandboxed Adapter Integration**
- 只有取得明確授權後，使用隔離測試 provider。
- 驗證 provider-side idempotency、resource fence、receipt semantics、revocation 與取消。
- 每個 adapter／actor／destination 分別驗收。

**R4 — Host / E3**
- 需另有明確 Host、帳戶、工具、資料範圍及執行授權。
- 以真實 Host identity、授權來源、provider receipts、backup/restore、offline/reconnect、consumer read-back 驗證。
- 本輪未授權、未執行。

CI PASS 只能證明該精確 source、fixture、環境與測試範圍內的結果。R0/R1 PASS 不可推論 R2/R3/R4 PASS；合成 adapter 不可冒充真實 provider。

## 9. 工程依賴與未決問題

### 9.1 進入任何 Runtime 實作前的必要依賴

1. **Governance source**：誰能建立、縮限、委派、撤銷、恢復授權；該來源的制度效力與授權範圍。
2. **Identity binding**：Actor／Seat／Role／Execution Instance／Host identity 的區分與可信解析。
3. **Existing Core API inventory**：以 exact MAIN source revision 確認可用 API；新增 domain extension 前證明沒有重造 identity/grant/audit。
4. **Policy contract**：動作風險、預設拒絕、HOLD、APPROVAL_REQUIRED、DENY 的適用條件與衝突處理。
5. **Relation IR contract**：版本、型別、語義、來源、有效時間、未知、衝突及 deterministic reduction。
6. **Storage contract**：transaction isolation、durability、backup、restore、retention、encryption、concurrency。
7. **Clock / Revision contract**：時間來源、clock uncertainty、monotonic sequence、revision、fence generation。
8. **Provider contract**：實際副作用邊界、idempotency、fencing、receipt、query/reconciliation、cancellation。
9. **Key / Trust management**：key custody、rotation、revocation、recovery anchor、offline verification material。
10. **Privacy / Data minimization**：跨席資料範圍、敏感欄位、保留期限、更正及刪除政策。
11. **Observability**：原始事件、決策理由、trace/attempt ID、拒絕與未知原因、監控及警報。
12. **Independent acceptance**：工程實作者與驗收者的責任分離，精確 source／runner／host 證據可追溯。

### 9.2 不可由本席自行填補的 UNKNOWN

- 誰是每一類授權的制度權威與 bootstrap trust root？
- 授權來源 universe 是否有完整且可獨立查驗的登錄？
- 是否需要跨組織／跨法律主體授權？適用法律與責任移轉規則為何？
- 哪些 action 可接受 bounded offline lease？哪些必須 online revalidation？
- 哪些資源可提供真正 provider-side fencing？哪些只能人工對帳？
- 哪些跨服務操作可補償，哪些是不可逆外部效果？
- 是否存在可用的可信時間、外部 monotonic checkpoint 或 restore anchor？
- 哪些關係必須強一致，哪些可接受 eventual consistency？
- DAIL relation semantics 的最終治理與版本批准程序為何？
- 現行 Core 的哪些 grant 欄位／介面可擴充，哪些必須保留原權威？
- A1/A2/A3 各階段的正式工程範圍、成本與 Host 授權何時變更？

## 10. 建議的最小增量路線（研究建議，非派工）

| 增量 | 目標 | 可驗收成果 | 停止條件 |
|---|---|---|---|
| I0 | Domain / threat boundary | 單一 use case、資產、Actor、授權來源、動作、資源、失效假設 | governance owner/source UNKNOWN 時不得實作 live authority |
| I1 | DAIL Relation IR | Typed IR、strict validator、unknown/conflict preservation、deterministic reducer | IR 不可把宣告變授權 |
| I2 | Relation-to-Core bridge | 一項關係對應既有 Core grant 檢查；Local Sandbox action | Core API 不符或授權來源不明時 HOLD |
| I3 | Intent / Attempt / Receipt | durable intent、idempotency、attempt lineage、receipt verification | 未有 provider receipt contract 不做外部副作用 |
| I4 | Revocation / Recovery | revoke race、stop monotonicity、crash recovery、rollback detection | 無可靠 authority revision/fence 時不得聲稱 stale executor 已被阻止 |
| I5 | Distributed simulation | multi-process、partition、clock skew、watch gap、restore、offline replay | 模擬 PASS 不得升格 Host PASS |
| I6 | Sandboxed provider | 一個隔離 provider 的真實 receipt/fence/reconciliation | 需明示 adapter/帳戶/資料/動作授權 |
| I7 | Host / E3 | 實際 Host identity、authority source、provider side effect、independent read-back | 另案批准後才可啟動 |

### 10.1 最小第一個工程元件的候選驗收條件

若後續決定建造 I1/I2，至少應證明：

- 同一 DAIL relation fixture 在固定 schema/policy/source 版本下產生 deterministic result。
- relation declaration、role、capability、grant、decision、effect、receipt 是不同資料與不同狀態。
- 無可信 authority source 時，無法建立 grant。
- scope、actor、action、resource、destination、purpose 任一不符即拒絕。
- revoke/expiry/STOP 後舊 decision 無法再次執行。
- 執行前 PEP 會再次核對；單純取得 PDP ALLOW 不足以繞過 PEP。
- timeout／receipt loss 不會被轉成成功或失敗猜測。
- recovery 不會以舊快照復活已撤銷授權。
- 所有重要狀態可由 exact event lineage 重播；失敗與 UNKNOWN 不會被覆寫。

## 11. 本席獨立結論

### 11.1 可以立即轉成工程規格的部分

- DAIL declaration 與 authority grant 分離。
- Actor identity、Seat、Role、Capability、Responsibility、Authorization 分離。
- PDP 決策與 PEP 執行分離。
- Decision 綁定 subject/action/resource/scope/purpose/destination/authority revision。
- 副作用前重新核權。
- Intent／Attempt／Effect／Receipt 分離。
- UNKNOWN、CONFLICTED、EXPIRED、PARTIAL、INDETERMINATE 保留。
- idempotency、outbox、reconciliation、fencing 與 deterministic replay 的測試要求。
- CHAT ONLY、Sandbox、Host、Production 的法位分離。

### 11.2 仍只有概念或待決政策的部分

- 授權正當性最終由誰及何種制度來源成立。
- 全部 issuer／revocation source／delegation source 的完整 universe。
- DAIL IR 的最終語義、版本及 canonical schema。
- exact authority cut 的共同定義。
- offline lease 的可接受範圍與有效期間。
- 多 Host 一致性與可用性取捨。
- 可信時間、外部 rollback anchor、key custody 與 restore authority。
- Evidence independence 的最低要求。
- A1/A2/A3 之間的產品與工程界線。

### 11.3 最重要的反證

1. **PDP ALLOW 不等於副作用已受保護。** 若 PEP 可被繞過，決策服務再正確也無法保證執行邊界。
2. **有效簽章不等於現行授權。** 舊 token／grant 可能在撤權後仍被離線接受。
3. **Watch 收到撤權不等於所有節點已收到撤權。** Watch gap、compaction、網路分區及 cache rollback 必須保留為不完整狀態。
4. **Lease 到期不等於舊 holder 停止工作。** 若資源端不檢查 monotonic fencing token，舊 holder 仍可能寫入。
5. **本地 Recovery 成功不等於全局狀態最新。** Whole-store rollback 可能連同本地 counter、audit 與撤權記錄一起回滾。
6. **不同 Engine 名稱不等於獨立證據。** PDP、PEP、Evidence verifier 若共用同一 registry／backup／key／clock，仍有 common-mode failure。
7. **DAIL Graph 不等於可執行 Workflow。** 將關係 edge 當成 pipeline，會把候選空間壓成固定程序並隱藏 UNKNOWN。

### 11.4 最終判定

**AGREE WITH THE INDUSTRIALIZATION GOAL / PARTIAL / DESIGN-ONLY / NOT READY FOR RUNTIME FREEZE。**

本席認為 DAIL 工業化的第一個可驗證成果，不是先推出一個「全能 Authority Engine」，而是建立一個可證明邊界的單一垂直切片：**DAIL 關係宣告 → typed IR → 既有 Core 授權判斷 → effect-boundary PEP → durable attempt/receipt → recovery/replay**。

此切片若不能證明「宣告不創造授權、決策不繞過執行門、撤權後舊決策失效、未知效果不盲目重送、Recovery 不復活舊授權」，則不應擴大成多模組 Runtime。

本席沒有認定 Option C 為唯一架構；也沒有認定 Authority Engine、Relationship Runtime 或 Evidence Engine 必須各自成為獨立部署服務。這些是可比較的邏輯責任，是否拆成 library、Core extension、process 或 service，應由下一階段的真實負載、信任域、故障域、部署授權及獨立測試決定。

**執行聲明：** 本輪完成專案基線回讀、精確 MAIN Core source read、公開標準研究、架構選項比較、最小垂直切片設計、候選資料模型/API、分散式一致性／時鐘／撤權／Recovery／Offline Lease 分析、28 項測試矩陣及分層 Runner 路線。未修改任何 production Source；未實作 DAIL Runtime；未執行本報告測試矩陣；未啟動 Runner、Host、E3；未建立新的授權、Host、服務、成本或外部 binding；未 merge/deploy；未選定正式治理 root、policy、schema、clock、database、consensus、offline TTL、numeric threshold 或 transaction primitive；未讀取其他席位 Issue #187 未封存成果。

**LH-N-110｜GODHUNTER｜GH-001**
