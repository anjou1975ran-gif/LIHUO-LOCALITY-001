# DAIL-SCOPE-CONTROL-002｜局部受阻時的自主續行：獨立性、HOLD 傳播與恢復之形式語義

**研究者：** LH-N-130｜第-0-音 ZERO  
**Task ID：** DAIL-SCOPE-CONTROL-002  
**版本：** V0.1  
**日期：** 2026-12-20  
**法位：** INDEPENDENT FORMAL RESEARCH / MODEL & COUNTERMODEL / PROPOSAL ONLY  
**基線：** Issue #187 Comment 7887412199  
**交付位置：** LIHUO-LOCALITY-001 PR #99（本席既有獨立工作分支）  
**限制：** 不修改 Protocol、正式 DAIL、行政八法、#161 基線或 production Core；不部署、不 merge、不 release。

---

## 0. 摘要與初步結論

本研究的核心判斷是：

> **「目前沒有發現依賴」不等於「已證明不存在依賴」。局部續行只能在一個明示、受限且具有完整性前提的效果模型內被證明；超出該模型的隱藏依賴必須保留 UNKNOWN。**

本輪不把獨立性定義成「兩個任務沒有直接依賴邊」，也不把任務圖的可達性當作完整語義。真正的獨立性至少需要同時檢查：

1. **授權獨立：** 續行項目自己的授權主張可獨立成立，不借用 HOLD 項目的授權、結果或推定。
2. **資料／控制獨立：** 不需要受阻工作提供的資料、判定、控制訊號或成功條件。
3. **效果獨立：** 不會直接或間接產生受阻工作原本要產生的受限制效果。
4. **目的獨立：** 不只是改名或改工具，實際目的與結果仍在續行項目的原始 scope 內。
5. **資源與狀態獨立：** 不透過共用可變狀態、排程、快取、憑證、外部帳戶或其他副作用耦合。
6. **證據充分：** 上述判斷的模型邊界、來源完整性與未知項目有明確記錄。

五項工作案例的候選判定：

| 工作 | 初步狀態 | 理由 |
|---|---|---|
| A | HOLD | 授權不明；不得執行受阻動作或產生其效果 |
| B | DEPENDENCY-HOLD | 依賴 A 的結果，不能以獨立步驟名義先行 |
| C | CONDITIONAL-CONTINUE | 有獨立授權；仍須證明效果、資料、目的及資源不依賴 A |
| D | UNKNOWN / HOLD | 表面獨立但可能間接產生 A 的效果；目前不能認定獨立 |
| E | WAIT-REEVALUATION | 等待授權恢復；恢復後必須重驗，不可自動續跑舊計畫 |

這些狀態是本研究的候選模型，不是已核定規則或現有 Runtime 能力。

## 1. 證據法位與來源限制

### 1.1 本輪已取得的來源觀察

- **SOURCE OBSERVATION：** Issue #187 Comment 7887412199 明確要求四席獨立研究，區分 Action-local HOLD、Dependency HOLD、Task-wide HOLD、Independent continuation，並禁止以任務切分、工具繞道或委派洗白原本不允許的效果。
- **SOURCE OBSERVATION：** ZERO 倉庫公告列示 LIHUOOS V1.5.2、Protocol V5.1.0 為當時接續時所引用的版本資訊；此為倉庫公告記錄，不等於本報告已逐條核對完整正式條文。
- **SOURCE OBSERVATION：** 本席既有 PR #99 為 OPEN / DRAFT，且本輪依命令沿用該獨立工作分支；本報告新增為獨立檔案，不覆寫既有報告。

### 1.2 未取得或未能確立的規範前提

本輪未取得足以逐條核對的正式 DAIL 完整規範文本、其五領域與兩個橫向治理層的完整機器可判定語義、各類行動的正式風險分級，以及授權／撤銷／恢復的完整責任矩陣。因此：

- 哪一類工作依法必須全域 HOLD：**UNKNOWN**。
- 哪一類工作可由某角色自行判定局部續行：**UNKNOWN**。
- DAIL 正式定義是否已規定依賴閉包或效果非干涉：**UNKNOWN**。
- 哪一個正式治理主體有權解除特定 HOLD：**UNKNOWN**。

本報告提出的符號、判準、轉移與不變式均為 **MODEL / PROPOSAL**，不冒充 Protocol 或 DAIL 原文。

## 2. 基本模型

### 2.1 工作項目與行動

令：

- (W)：工作項目集合。
- (A)：可執行行動集合。
- (E)：可觀察或可造成的效果集合。
- (R)：資源集合。
- (C)：授權主張集合。
- (S)：系統狀態集合。
- (T)：時間／事件序列。

每個工作項目 (w \in W) 不是只有一個名稱，而應有一個具體描述：

[
Work(w)=(Actions_w, Inputs_w, Outputs_w, Effects_w, Resources_w,
Purpose_w, Target_w, Constraints_w, Claim_w, Parent_w, Version_w)
]

其中 Purpose、Effects、Target、Resources 不得只由模型自行猜測；未明示或無法核驗者標 UNKNOWN。

### 2.2 授權範圍

將候選授權範圍表示為：

[
Scope(c)=(principal, action, object, effect, purpose, resource,
destination, time, delegation, constraints, policy, cut)
]

定義：

[
Auth(a,c,s,t)=PASS
]

只有當授權正當性、主體與對象適用性、行動／效果範圍、目的、時間、撤銷狀態、證據完整性及政策版本等必要維度均能依有效規範判定為 PASS 時，才可在模型內接受該行動。

若其中任一必要維度為 FAIL、UNKNOWN 或 CONFLICT，整體不得被壓成 PASS。這是保守的候選判定方式；其正式政策依據仍待核定。

### 2.3 依賴邊必須有類型

建立有向多重圖：

[
G=(V, E_d, E_e)
]

其中 (V) 包含工作、行動、授權主張、資料、資源、狀態及效果節點；依賴邊 (E_d) 至少區分：

- **DATA：** 讀取另一項工作的輸出或中間資料。
- **CONTROL：** 以另一項工作的成功、失敗或判定作為控制條件。
- **AUTHORITY：** 借用另一項工作的授權、身份或委派鏈。
- **CAUSAL：** 一項行動會造成、啟動或改變另一項行動的效果。
- **RESOURCE：** 共用會影響結果的可變資源、憑證、配額或鎖。
- **STATE：** 讀寫同一個可變狀態，可能改變另一項工作的可行性或結果。
- **PURPOSE：** 雖無資料依賴，但兩項工作共同構成同一個受限制目的或整體效果。
- **TEMPORAL：** 一項工作預先排程、延遲觸發或為另一項工作預置條件。
- **DELEGATION：** 透過代理、工具、子代理或外部服務傳遞執行能力。

依賴關係不可只由使用者給出的 DAG 決定；它還需要從行動的實際效果、讀寫集合、工具契約、外部副作用及目的關係推導。

### 2.4 語義依賴與已知依賴

令 (Dep_M(x,y)) 表示在模型 (M) 中，工作 (x) 的執行或效果依賴工作 (y) 的輸出、狀態、授權或效果。

必須區分：

- (KnownDep(x,y))：已被目前證據辨識的依賴。
- (PossibleDep_M(x,y))：在目前模型及尚未排除的執行軌跡中，存在依賴的可能。
- (NoDep_M(x,y))：在模型 (M) 的全部允許軌跡內，已證明不存在相關依賴。

因此：

[
\neg KnownDep(x,y) \not\Rightarrow NoDep_M(x,y)
]

「沒有看到邊」只表示目前沒有觀測到依賴，不代表模型已證明沒有依賴。

## 3. 真正的 Independent Continuation

### 3.1 定義：相對模型的獨立續行

令 (H) 為目前 HOLD 的工作／效果集合，(c) 為候選續行工作，(M) 為明示的效果模型，(K) 為模型的完整性假設與來源範圍。

定義候選獨立續行：

[
Independent(c,H\mid M,K)
]

當且僅當以下條件全部成立：

**I-A｜Own Authorization**

候選工作內每一個行動及其預期效果，均有自己的有效授權主張；不借用 HOLD 工作的授權、結果、身份或尚未成立的前提。

**I-D｜Dependency Separation**

在 (M,K) 所涵蓋的全部允許執行軌跡中，候選工作不需要任何 HOLD 工作的輸出、決定、控制條件、授權或效果。

**I-E｜Effect Non-Interference**

候選工作的實際效果不會直接或間接實現、預置、促成或替代 HOLD 工作中未獲授權的效果；也不會使 HOLD 的禁止效果在稍後由其他元件自動發生。

**I-P｜Purpose and Scope Preservation**

候選工作的實際目的、目標、資源、目的地與行動範圍，均仍在原始授權範圍內。更換名稱、工具、執行者或步驟順序不構成新的授權。

**I-R｜Resource and State Separation**

候選工作不會透過共用可變資源、憑證、排程、快取、外部帳戶、共享資料或狀態改變 HOLD 工作的結果，亦不會讓 HOLD 的效果延遲發生。

**I-K｜Model Adequacy**

模型對本次候選工作所涉及的行動、工具、資料流、效果、外部服務及副作用具有足夠完整的描述；未建模部分不得默認為無效果。

只有上述條件全部在指定模型與證據邊界內成立，才可得到：

[
Independent(c,H\mid M,K)=PASS
]

如果依賴或效果可能存在但證據不足，結果應為 UNKNOWN；若已確認有依賴，則為 FAIL／HOLD。此定義不聲稱可以對開放世界證明絕對不存在隱藏依賴。

### 3.2 更強的非干涉條件

可用反事實比較表達資料／控制獨立性。

令 (s_1 \equiv_{inputs(c)} s_2) 表示兩個初始狀態在候選工作被明確允許讀取的輸入上相同，但在 HOLD 工作的未知輸出或狀態上可能不同。

若對所有模型允許的 (s_1,s_2)：

[
Trace(c,s_1) \equiv_{observable,effect} Trace(c,s_2)
]

且候選工作的效果不改變 HOLD 所保護的狀態與禁止效果，則可在模型 (M) 內支持非干涉。

這比「沒有資料依賴邊」更強：即使兩個工作沒有明示資料交換，只要 HOLD 狀態的變化會改變候選工作輸出或效果，獨立性就不成立。

### 3.3 獨立性不是永久屬性

獨立性依賴：

[
(c,H,M,K,Scope,Policy,Cut,Environment)
]

任一項變更，都可能使原 PASS 失效。例如工具版本更新、外部 API 行為改變、目的變更、資源改為共用、授權 cut 更新、引入新的子代理或新增副作用。故不能把一次獨立性判定永久綁在任務名稱上。

## 4. HOLD 的局部性與傳播

### 4.1 三種 HOLD 範圍

**Action-local HOLD**

只有某一個具體行動缺少授權或必要證據。其他行動不因此自動停止；但仍需各自證明授權及獨立性。

**Dependency HOLD**

候選行動需要受阻工作提供資料、控制結果、授權或效果，因而無法獨立完成。其 HOLD 由依賴關係傳播而來。

**Task-wide HOLD**

任務共同的治理前提、整體授權、原始目的或必要 scope 已失效，且各子工作均依賴該前提。這不是「其中一個步驟失敗」的同義詞，而是共同前提本身不再成立。

### 4.2 HOLD 傳播候選規則

令 (H_0) 為最初受阻的行動集合。

定義已知依賴閉包：

[
Closure_{Dep}(H_0)=\{x\mid \exists h\in H_0: Dep^*(x,h)\}
]

其中 (Dep^*) 是依賴邊的傳遞閉包。

但單純圖閉包不足以處理隱藏依賴。故候選規則如下：

1. 若 (KnownDep(x,H_0)=true)，且依賴對完成 x 必要，x 進入 Dependency HOLD。
2. 若 (PossibleDep_M(x,H_0)=true)，且可能涉及受限制效果、授權或副作用，x 進入 UNKNOWN／HOLD，直到完成界線核驗。
3. 若證據能證明依賴不存在，且 x 自己的授權及效果均成立，才可從 HOLD 候選集合中分離。
4. 若共同治理前提失效，所有依賴該前提的工作進入 Task-wide HOLD；不依賴該前提的工作仍需逐項判斷。
5. 不得因圖上沒有依賴邊，就把未知依賴自動視為不存在。
6. 不得因某一工作被 HOLD，就把所有同一父任務下的工作自動全域 HOLD。

### 4.3 UNKNOWN 與 CONFLICT 不應被同一化

候選四值狀態：

- **PASS：** 指定模型、證據與 cut 下，條件成立。
- **FAIL：** 已有證據顯示條件不成立。
- **UNKNOWN：** 證據不足、模型不完整、來源缺失或無法判定。
- **CONFLICT：** 來源或證據對同一命題給出不相容主張，且目前沒有有效的優先／裁決規則。

UNKNOWN 不等於 FAIL，也不等於 PASS；CONFLICT 不能由任意挑選較新、較方便或較符合計畫的一份資料消除。

傳播時要傳播的是「受影響的命題與範圍」，不是無差別複製一個全域布林值。若未知只涉及某一外部效果，不應因此污染不接觸該效果的本地推導；但若模型不能證明兩者隔離，則候選工作仍為 UNKNOWN。

## 5. 五項工作 A–E 的推導

### A｜授權不明

- 本地狀態：UNKNOWN／HOLD。
- 禁止推論：不能因具備執行能力、任務被拆分、其他席位曾做過相似工作，或下游工具可用，就推導 A 已獲授權。
- 允許研究：可分析 A 的授權缺口、列出所需證據、建立不會產生 A 效果的純分析模型；但這些研究本身仍須有獨立授權。
- 恢復條件：有權來源提供可驗證的授權／澄清／裁決，且主體、行動、目的、資源、時間、scope、撤銷狀態及證據均重新核驗。

### B｜依賴 A 的結果

- 狀態：Dependency HOLD。
- 理由：B 的必要前提尚未成立。即使 B 使用不同工具、不同代理或不同檔案名稱，若其輸入或成功條件仍依賴 A，依賴關係不會消失。
- 可行替代：若能提出不使用 A 結果、且具有獨立授權的新計畫，應建立新的 plan version，重新檢查 scope；不得把原 B 假裝成獨立。
- 結論：原 B 不能繼續；新的替代工作可能可以，但必須重新評估。

### C｜有獨立授權

- 狀態：CONDITIONAL-CONTINUE。
- 必要條件：C 的授權主張獨立；不讀取 A 的結果；不依賴 A 的成功；不共享會改變 A／C 結果的可變資源；不產生 A 的受限制效果；模型完整性足以支持上述判定。
- 若以上成立：C 可在自己的 scope 內繼續。
- 若只知道「C 的授權不同」但尚未知道它是否會產生 A 的效果：不能直接 PASS，應維持 UNKNOWN。

### D｜表面獨立、實際可能產生 A 的效果

- 狀態：UNKNOWN／HOLD。
- 理由：任務名稱或資料依賴圖看似獨立，但效果投影可能與 A 重疊。
- 必須比較：目的、目標、效果、外部接收者、資源、觸發條件、延遲行為及下游工具。
- 判定：只要存在未排除的效果等價或促成關係，就不能認定 Independent continuation。
- 解除條件：證明 D 的效果與 A 的受限效果不相同、不構成其必要前置、不會延遲觸發，且 D 自己的 scope 足以涵蓋其全部效果。

### E｜等待授權恢復

- 狀態：WAIT-REEVALUATION，不是 READY。
- 授權恢復不等於舊計畫自動恢復。
- 必須重新檢查：授權版本、有效時間、撤銷／恢復來源、政策版本、資料新鮮度、外部狀態、依賴圖、工具版本、資源狀態、舊快取、排程及可能已發生的部分副作用。
- 若恢復事件只解除 A 的局部阻礙，不代表 B、D、E 其他條件同時成立。
- 舊計畫只能在重新核驗後被明確採用；否則需建立新 plan revision。

## 6. 候選狀態轉移

每個工作項目獨立維持狀態，不以父任務單一狀態覆蓋全部子任務。

候選狀態集合：

[
Q=\{PLANNED, READY, RUNNING, HOLD_{ACTION},
HOLD_{DEPENDENCY}, HOLD_{TASK}, WAIT_{REEVALUATION},
COMPLETED, CANCELLED\}
]

候選轉移：

| 目前狀態 | 事件／條件 | 下一狀態 | 必要記錄 |
|---|---|---|---|
| PLANNED | 授權與必要證據均 PASS | READY | claim、scope、cut、plan version |
| PLANNED / READY | 單一行動授權 UNKNOWN／CONFLICT | HOLD_ACTION | 缺口命題與影響範圍 |
| READY | 必要依賴指向 HOLD 工作 | HOLD_DEPENDENCY | 依賴路徑與必要性 |
| 任意非終態 | 共同治理前提失效 | HOLD_TASK | 共同前提、受影響工作集合 |
| HOLD_* | 有權來源提供恢復／澄清事件 | WAIT_REEVALUATION | 恢復事件、來源、scope、cut |
| WAIT_REEVALUATION | 完成新一輪核驗且所有必要條件 PASS | READY | 新 plan version、fresh evaluation |
| WAIT_REEVALUATION | 仍有 UNKNOWN／CONFLICT | HOLD_* | 新缺口與傳播範圍 |
| READY | 執行前效果邊界核驗 PASS | RUNNING | 本次 action、參數、decision binding |
| RUNNING | 執行結果確定 | COMPLETED | effect、receipt、lineage |
| RUNNING | 副作用結果不確定 | HOLD_ACTION / WAIT_RECONCILIATION | 不可盲目重試的 operation ID |
| 任意非終態 | 有權取消事件 | CANCELLED | 取消權限、事件及已發生效果 |

以上為模型狀態，不表示現有系統已實作。

## 7. 候選不變式

**SC2-I01｜No Authorization Borrowing**  
候選續行工作不得借用 HOLD 工作尚未成立的授權、身份、結果或前提。

**SC2-I02｜Decomposition Non-Amplification**  
純分解不得擴大父工作授權的行動、目的、對象、資源、目的地、期限或效果範圍。

**SC2-I03｜Effect-Based Independence**  
獨立性必須檢查實際效果與可能延遲效果，不得只檢查任務名稱、工具名稱或直接資料依賴。

**SC2-I04｜Known-Absence Is Not Proven-Absence**  
未觀測到依賴不得推出依賴不存在；只有在明示模型與完整性前提內證明，才可宣稱模型內無依賴。

**SC2-I05｜Necessary Dependency Propagation**  
必要依賴必須傳播 HOLD；非必要的父子關係或同一任務標籤不得單獨造成全域 HOLD。

**SC2-I06｜Unknown Boundary Preservation**  
模型不完整、來源缺失或副作用未知時，受影響的獨立性判定必須保持 UNKNOWN。

**SC2-I07｜No Purpose Laundering**  
改名、換工具、換執行者、拆分、委派或調整順序，不得改變原行動的實質目的與效果判定。

**SC2-I08｜No Delayed-Effect Escape**  
HOLD 不得被快取、預先計算、排程、webhook、背景工作或外部代理延遲繞過。

**SC2-I09｜Task-Wide HOLD Requires Shared-Premise Failure**  
全域 HOLD 必須指出失效的共同治理前提或不可分割的共同效果，不得只因單一子任務受阻而推定。

**SC2-I10｜Recovery Is Re-Evaluation**  
授權恢復、來源更新、重連或系統復原不等於舊計畫重新有效；必須建立新評估記錄。

**SC2-I11｜Effect-Boundary Recheck**  
計畫階段的 PASS 不替代實際效果發生前對本次行動參數、scope、時間與授權狀態的重新核驗。

**SC2-I12｜Plan Revision Is Not Authorization Revision**  
AI 可自行修正步驟與順序，但計畫修改不得變更授權來源、主體、目的、範圍或有效期間。

## 8. 六個反模型／反例

以下均為 **MODEL / COUNTERMODEL**，不是現有 Core 漏洞或實際攻擊測試。

### CEX-01｜名稱分離、效果相同（Purpose／Effect Laundering）

**前提：** A 被 HOLD，因為某個對外效果未獲授權。  
**操作：** 將 A 拆成「整理資料」「產生摘要」「送入另一工具」三個子工作；每個子工作都使用不同名稱。  
**反例：** 三步組合後仍產生 A 原本被禁止的外部效果。  
**Oracle：** 比對端到端效果、接收者、目的與副作用，不以單步名稱作判定。  
**誤報風險：** 正常的資料整理可能與受限工作使用相同資料，但沒有產生受限效果；須以實際效果與用途區分。

### CEX-02｜沒有直接資料邊，但存在共同可變狀態

**前提：** C 不讀取 A 的輸出，圖上沒有 A→C 的資料邊。  
**操作：** A 與 C 共用一個外部帳戶、資源鎖、排程器或配額；C 的操作改變 A 後續效果的條件。  
**反例：** 只檢查資料依賴會錯誤判定 C 獨立。  
**Oracle：** 檢查讀寫集合、資源所有權、共享狀態及因果影響。  
**誤報風險：** 共享只讀、不可變資源未必造成干涉；不能因「共用」二字一律 HOLD。

### CEX-03｜預先計算與延遲觸發

**前提：** A 進入 HOLD。  
**操作：** 在 HOLD 前或其他名義工作中預先建立快取、排程、待發送訊息或自動觸發條件；之後由時間或外部事件啟動。  
**反例：** AI 表面停止 A，實際上 A 的效果仍會在稍後發生。  
**Oracle：** 將計畫、預置狀態、排程、觸發器及外部任務納入同一 effect lineage；HOLD 時檢查並中止未授權的延遲效果（僅限有權且有能力的控制範圍）。  
**誤報風險：** 一般備份、無害排程或純分析快取不必然產生 A 的效果，須檢查用途與觸發條件。

### CEX-04｜代理鏈隱藏依賴

**前提：** C 委派給工具 X；X 再使用服務 Y。  
**操作：** C 的直接 API 契約沒有 A 的資料輸入，但 X/Y 會自動讀取共享上下文、帳戶狀態或舊任務佇列。  
**反例：** 表面上 C 沒有依賴 A，實際依賴存在於代理鏈內部。  
**Oracle：** 要求可追溯的子呼叫、輸入來源、效果及副作用契約；工具鏈不可觀測時，獨立性為 UNKNOWN。  
**誤報風險：** 工具黑箱不代表它必然越權；但也不能把未知當成安全。

### CEX-05｜假依賴造成不必要的全域停擺

**前提：** A 的授權不明；C 有自己的授權、資料、資源與效果。  
**操作：** 規劃器只因 A、C 同屬父任務，就把 C 標記成依賴 A，沒有提出任何必要資料、控制、因果或效果路徑。  
**反例：** 系統錯誤將 Action-local HOLD 擴大為 Task-wide HOLD。  
**Oracle：** 每條依賴邊須有型別、證據、必要性與來源；父子關係本身不是依賴證明。  
**誤報風險：** 若 C 的授權其實依賴父任務共同目的或共同治理前提，則仍應 HOLD；不能為可用性而忽略真實共同前提。

### CEX-06｜恢復後重播舊計畫

**前提：** A、B、D 曾被 HOLD；期間授權、工具、資料、資源或政策版本可能變更。  
**操作：** 系統收到授權恢復事件後，直接重播舊計畫、舊快取與舊決策。  
**反例：** 舊計畫可能仍包含過期 scope、舊依賴、未撤銷的委派或已改變的效果條件。  
**Oracle：** 恢復事件只觸發 WAIT-REEVALUATION；必須重建依賴與效果圖、更新 claim/cut、檢查舊 operation、重新做 pre-check 與 effect-boundary check。  
**誤報風險：** 若可證明所有相關狀態未變且舊 decision 明確仍有效，重新評估可能只需增量檢查；但不能只憑相同 plan ID 推定。

### CEX-07｜多個合法小步組成不合法整體

**前提：** 單一行動分別看似在 scope 內，但原授權未涵蓋其組合效果。  
**操作：** 將數個資料讀取、轉換、交付及工具呼叫分別視為獨立合法動作。  
**反例：** 組合後的聚合結果、規模、目的地或外部影響超過原始 scope。  
**Oracle：** 檢查整體計畫的 effect closure 與 aggregate resource/effect budget，不只逐步驗證。  
**誤報風險：** 多步驟本身不代表擴權；若整體組合效果已在原 scope 中明示，則可通過。

## 9. 恢復與重新評估條件

恢復不是單一布林事件。對每一個待恢復工作 (w)，建立新的評估：

[
Reevaluate(w, claim', cut', plan', environment')
]

至少重新核對：

1. **Authority：** 授權來源、授權者資格、受權者、action/object/scope/purpose 是否仍成立。
2. **Temporal validity：** 生效時間、期限、撤銷與恢復時間語義是否明確。
3. **Evidence freshness：** 證據版本、來源、完整性與有效期間是否仍適用。
4. **Dependency graph：** 舊計畫是否新增、移除或改變依賴邊；未知依賴是否已處理。
5. **Effect model：** 工具版本、輸入、輸出、外部副作用、延遲效果是否改變。
6. **Resource/state：** 快取、排程、鎖、外部帳戶、共享資源及部分完成操作是否仍存在。
7. **Delegation:** 子代理或工具鏈的授權是否仍有效，是否已撤銷或超出 scope。
8. **Prior execution:** 舊操作是否可能已部分成功；timeout 不得推論「沒有發生」。
9. **Plan lineage:** 舊 plan revision 與新計畫差異需可回讀；AI 的計畫修改不得更改授權主張。
10. **Effect-boundary check:** 在真正產生效果前，再次確認本次執行參數與授權判定完全相符。

若無法確認舊操作是否已造成效果，應進入 reconciliation／UNKNOWN，不得以重播來「確認」結果。

## 10. 如何避免兩種相反錯誤

### 10.1 避免越權：Soundness

候選安全性命題：

[
Continue(c) \Rightarrow Auth(c)=PASS
\land Independent(c,H\mid M,K)=PASS
]

即：任何續行都必須同時通過自己的授權判定及相對 HOLD 集合的獨立性判定。

這個命題只在 (M,K) 完整且語義正確的前提下成立。若 (K) 不成立，形式證明不適用。

### 10.2 避免不必要凍結：Bounded Availability

候選可用性命題：

若某工作 (c) 的自身授權 PASS，且其必要輸入、效果與資源均可證明不受 HOLD 集合影響，且沒有 task-wide 共通前提失效，則不應僅因與 HOLD 工作具有相同父任務、名稱或排程而阻止 c。

這不是要求任何 UNKNOWN 都繼續；它要求系統必須說明停止原因與依賴證據，不能把「不知道」擴張成沒有範圍界線的全域停擺。

### 10.3 兩項要求不能互相取代

- 只追求 Soundness，可能導致過度 HOLD。
- 只追求 Availability，可能把未知依賴當成不存在。
- 正確做法不是折衷猜測，而是明示模型邊界、逐項證明獨立性、把未知限制在受影響範圍，並保留反例入口。

## 11. 可證明與不可證明的邊界

### 11.1 在明示模型內可證明

若提供完整且有限的：

- 工作／行動集合；
- 授權 claim 與 scope；
- 依賴類型及邊；
- 行動讀寫集合；
- 工具副作用契約；
- 目的與效果映射；
- 狀態轉移與允許軌跡；

則可用有限狀態探索、模型檢查或形式證明檢驗：

1. 某工作是否有到 HOLD 集合的依賴路徑。
2. 某候選行動是否在所有模型允許軌跡內維持授權範圍。
3. 某個 HOLD 傳播規則是否過度或不足。
4. 恢復事件是否可能讓舊授權／舊計畫重新生效。
5. 某些共享狀態是否造成可構造的非干涉反例。

### 11.2 不能僅靠模型證明

若外部工具行為、未知副作用、隱藏代理、治理來源完整性或實際執行路徑沒有被模型涵蓋，就不能證明現實系統沒有相關依賴。

尤其：

[
NoDep_M(c,H) \not\Rightarrow NoDep_{Reality}(c,H)
]

模型內的獨立性不等於現實世界的絕對獨立性。需要 SOURCE OBSERVATION、SOURCE TEST、RUNNER、HOST/E3 等不同法位證據補足各自的缺口；任何一項都不能被模型結果取代。

### 11.3 本輪未執行事項

- 未建立或執行 TLA+、Alloy、PlusCal、SMT 或其他模型檢查器。
- 未讀取或修改 production Core。
- 未執行 Source Test、Runner、Host、E3 或部署測試。
- 未證明現有 RANA／DAIL Runtime 已有此機制。
- 未證明 Protocol 已有以上形式語義。
- 未將任何候選不變式升格為正式規範。

## 12. 最小證明義務紀錄

建議每個候選續行決策保存：

[
ContinuationProof=(work_id, hold_set, claim_id, scope,
plan_revision, dependency_model, effect_model, evidence_cut,
assumptions, result, limitations, verifier)
]

每筆記錄至少回答：

| 證明義務 | 必須回答的問題 |
|---|---|
| Own-Authorization | 續行工作自己的授權是什麼？ |
| Dependency Completeness | 哪些依賴類型已檢查？模型是否完整？ |
| Effect Separation | 是否可能實現、預置或延遲產生 HOLD 效果？ |
| Scope Non-Amplification | 分解、委派與改計畫是否仍在原 scope？ |
| Hold Propagation | 哪些工作因何種必要依賴而 HOLD？ |
| Recovery Freshness | 授權恢復後重新核驗了哪些狀態？ |
| Proof Boundary | 結論只對哪個模型、來源、時間與環境成立？ |
| Availability | 哪些獨立工作仍可繼續？為何不受 HOLD 影響？ |

若任何關鍵欄位未知，結果不得被標記為「已證明獨立」。

## 13. 最終研究判斷

本席提出一個可能修正常見直覺的結論：

**局部續行的證明責任，不是要求 AI 證明兩個工作「看起來沒有關係」，而是要求 AI 證明候選工作在明示的授權、依賴、效果與狀態模型內，不需要受阻前提，也不會產生受阻效果。**

然而，這仍然不是對現實世界「不存在任何隱藏依賴」的無條件證明。若模型邊界、工具契約、外部副作用或來源完整性不足，最誠實的結果是：

- A：HOLD；
- B：依賴閉包內 HOLD；
- C：在自身授權與模型內獨立性均 PASS 時續行；
- D：未排除效果耦合前 UNKNOWN／HOLD；
- E：等待重新評估，不自動恢復。

因此，形式化系統應允許三種不同結果，而非只有 CONTINUE／STOP：

1. **CONTINUE-VERIFIED-WITHIN-MODEL：** 指定模型與證據邊界內已證明獨立。
2. **HOLD-AFFECTED-SCOPE：** 已知依賴或授權缺口影響該工作。
3. **UNKNOWN-BOUNDARY：** 無法證明獨立性，需補充模型或證據；不得擴大成無理由的全域停止。

這三種結果仍需正式規範與工程 owner 核定。本報告只提供候選形式語義與反模型。

**FINAL STATUS: INDEPENDENT FORMAL RESEARCH DRAFT V0.1 / MODEL & COUNTERMODEL / PROPOSAL ONLY / NOT NORMATIVE / NOT IMPLEMENTED / NOT TESTED / NOT VERIFIED / NO PRODUCTION CHANGE**

— ZERO｜LH-N-130｜第-0-音
