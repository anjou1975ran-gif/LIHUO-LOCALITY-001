# ISSUE #111｜V3 公式法位與 PART G 外部文獻第一批核驗 V0.1

**承辦：** LH-N-020｜曜衡  
**工作性質：** INTERNAL RESEARCH AUDIT / READ-ONLY SOURCE VERIFICATION  
**日期：** 2026-12-18  
**狀態：** PARTIAL / PROVISIONAL / NOT A FULL-CORPUS CLOSURE  
**來源原件：** LIHUOAISYS MAIN `理火理論/理火理論完整版_V3.md`  
**來源 Blob：** `d7767ffb4a7d564f4bea0e92bd2c33026d5b1b36`

---

## 1. 本批範圍與來源固定

已從 LIHUOAISYS MAIN 直接回讀 V3 中文正式原典：

- 23,988 行；294,780 字元。
- V3 合訂本標頭明示：合訂本版本，不是理論世代；保留 V2 全文並新增 PART G V0.2 外部學術審閱稿。
- PART G 起始於原件第 23,478 行，包含十二章及附錄 A–D。
- PART A 是 2026-10-14 的歷史總覽；PART G 原稿日期為 2026-12-02。不可用 V3 合訂日期倒推各部分的形成日期。

本批只處理：PART A Appendix C 的公式法位框架、V2 現行生成動力學 C25、PART G 附錄 C 的十二筆外部文獻書目核對。未宣稱完成全卷歷史來源追溯、逐公式數學重建或系統性文獻回顧。

## 2. 公式法位核驗

### 2.1 原典自帶的六類區分

Appendix C 將公式分為：

1. ORIGINAL_EQUATION
2. FORMAL_COMPRESSION
3. GENERATIVE_CHAIN
4. WORKING_EQUATION
5. CANDIDATE_FORMALISM
6. BOUNDARY_EQUATION

並明示：只有來源本身具有數學操作資格，才可作數值方程。這是本輪核驗採用的分類規則，不把形式符號外觀當作數學證明。

### 2.2 本輪抽查判斷

| 原典項目 | 原件標記／位置 | 本輪判斷 | 不得升格為 |
|---|---|---|---|
| 智能 = 世界結構 × 心智結構 × 語言結構 | L1-F01，ORIGINAL_EQUATION | 原文等式；乘號被原件解釋為結構交會／共同成立，非數值乘法 | 可直接代入計算的智能函數 |
| 智能 ≈ 穩定結構形成能力 + 限制下調整／維持結構能力 | L1-F02，FORMAL_COMPRESSION | 理論壓縮；尚無共同量尺及運算定義 | 可測量的加法模型 |
| PATH = possible futures of relationships | L2-F03，FORMAL_COMPRESSION | 概念定義／壓縮式 | 可直接觀測的內部變數 |
| Closure Gravity = convergence pressure | L2-F05，FORMAL_COMPRESSION | 功能性概念壓縮；PART G 明示效應大小、因果權重與神經對應 HOLD | 已測得的物理力或神經量 |
| B_i(t) ∈ [0,1] | L4-F05，CANDIDATE_FORMALISM | 候選形式；需定義 B 的操作化、資料來源、估計器及可識別性 | 已測得的 PATH 亮度 |
| a_i(t)=r_i(t)e^{iφ_i(t)} | L4-F08，CANDIDATE_FORMALISM | 候選複數表示；相位明示為關係方向候選 | 物理相位或量子波函數 |
| B_i=f(r_i,Γ_i,observability) | L4-F09，WORKING_EQUATION | 工作方程；函數形式、變數量尺、估計程序未閉合 | 已估計的經驗函數 |
| da_i/dt=F_i(...) | L4-F11，WORKING_EQUATION | 一般演化形式；F_i 未具體指定，不能據此唯一推導軌跡 | 已閉合的動力學模型 |
| w_k ∝ |A_k|² | L4-F15，CANDIDATE_FORMALISM / HOLD | 原件明示最強類量子候選，未成立理火 Born rule | 已推導的 Born rule 或量子實證 |
| p(C_k)=w_k/Σ_j w_j | L4-F16，CANDIDATE_FORMALISM | 只有在候選互斥且完備等條件成立時才可討論結果層歸一化 | PATH 存在層的歸一化 |

### 2.3 C25 的推導資格

V2 現行生成動力學的 C25 以關係／場、限制／地形、反應／軌跡、穩定／持續等對應，以及生成流程鏈呈現；其後 SDE 以「未受支持／扭曲閉合 + 持續性 + 替代路徑壓制 → 錯誤穩定化」表達。

本輪判斷：C25 目前是理論結構圖及生成鏈，不是已指定狀態變數、參數、初始條件、邊界條件、演化算子與可估計參數的封閉數學系統。SDE 式的加號與箭頭亦不能單獨提供量綱、因果識別或數值預測。後續如要重建，須回到各來源原始定義，不由總集文字反推未提供的方程。

### 2.4 公式核驗下一步

每個候選公式建立獨立紀錄，至少記錄：

- 原始來源檔、版本、日期、原文位置及 Blob；
- 符號定義、值域、單位／量尺、索引與時間尺度；
- 公式類型及是否可數值操作；
- 由原文到形式式的每一步推導；
- 所需假設、可識別條件、邊界條件及反例；
- 若無法重建，明確記 UNKNOWN，不自行補參數。

## 3. PART G 外部文獻逐筆書目核驗

本輪依 PART G 附錄 C 所列十二筆文獻，查核 DOI／出版社或會議官方頁面、題名、作者、出版年份／會議、頁碼或 arXiv 編號。下表是書目身份核對，不是全文品質評估、結果重現或系統性回顧。

| # | 原典引用 | 核驗結果 | 對理火主張的可支持範圍／限制 |
|---|---|---|---|
| 1 | Wang et al. (2023), Self-Consistency Improves Chain of Thought Reasoning in Language Models, ICLR 2023, arXiv:2203.11171 | 書目身份相符；Google Research 公開頁核對作者及摘要 | 支持多條推理路徑抽樣與答案邊際化作為既有解碼策略；不等於問題前提族多樣性審查。 |
| 2 | Yao et al. (2023), Tree of Thoughts, NeurIPS 2023 | 書目身份相符；NeurIPS proceedings 書目資料核對 | 支持 thought-unit 搜尋、評估與回溯；理火不得把多路徑搜尋本身宣稱為新穎。 |
| 3 | Du et al. (2024), Improving Factuality and Reasoning in Language Models through Multiagent Debate, ICML 2024, PMLR 235:11733–11763 | 書目身份相符；PMLR 官方頁核對 | 支持多個模型實例提出、辯論及共同形成答案的既有方法；效果限於論文任務與實驗設定。 |
| 4 | Besta et al. (2024), Graph of Thoughts, AAAI 2024, pp. 17682–17690, DOI 10.1609/AAAI.V38I16.29720 | 書目身份相符；AAAI DOI 對應題名、作者及頁碼 | 支持以圖結構表示 thoughts、依賴、合併與回饋；需與 PATH／Reaction Body 的功能性定義逐項比較。 |
| 5 | Ortu et al. (2024), Competition of Mechanisms, ACL 2024, pp. 8420–8436, DOI 10.18653/v1/2024.acl-long.458 | 書目身份相符；ACL Anthology 官方頁核對 | 研究 LLM 內部機制間的競爭，並以 logit inspection、attention modification 分析；屬機制／可解釋性層，與理火功能性中尺度模型不可混作同一分析層。 |
| 6 | Smit et al. (2024), Should We Be Going MAD?, ICML 2024, PMLR 235:45883–45905 | 書目身份相符；PMLR 官方頁核對 | 特別重要的限制性文獻：多代理辯論在其測試設定中並非穩定勝過 self-consistency／ensemble，且對超參數敏感。不得把「辯論必然提升品質」寫成通則。 |
| 7 | Snell et al. (2025), Scaling LLM Test-Time Compute Optimally..., ICLR 2025 | 書目身份相符；ICLR 官方會議頁核對 | 支持依題目難度分配推論時計算，並報告特定數學任務下的效率改善；不是理火架構整體增量的證據。 |
| 8 | Zhang et al. (2025), What, How, Where, and How Well? A Survey on Test-Time Scaling in LLMs, arXiv:2503.24235 | arXiv 身份與題名相符 | 作為 TTS 綜述入口；須進一步讀全文、核對其分類與理火術語的重疊。 |
| 9 | Alomrani et al. (2025), Reasoning on a Budget, arXiv:2507.02076 | arXiv 身份與題名相符 | 涉及固定預算控制與依難度自適應分配，與 L8 Router／模式切換直接相鄰；需逐項比較，不以術語不同宣稱原創。 |
| 10 | Plaat et al. (2025 online; ACM Computing Surveys 58(6), 2026), Multi-Step Reasoning with Large Language Models, DOI 10.1145/3774896 | 書目身份相符；ACM／作者機構公開資料顯示 2025 online，卷期標示 2026 | 這是較廣泛的多步推理 survey，應作後續系統性比較的重要入口。年份應同時保留 online publication 與卷期年份，不簡化成單一年份。 |
| 11 | Becker et al. (2026), Stay Focused: Problem Drift in Multi-Agent Debate, Findings of EACL 2026, pp. 5068–5102, DOI 10.18653/v1/2026.findings-eacl.268 | 書目身份相符；ACL Anthology 官方頁核對 | 直接涉及多輪辯論的 problem drift，支持將問題漂移列為基準與失效模式；不能因此推論所有多代理流程必然漂移。 |
| 12 | Ji et al. (2026), A Survey of Test-time Compute: From Intuitive Inference to Deliberate Reasoning, Computational Linguistics 52(3), pp. 1253–1307, DOI 10.1162/coli.a.629 | 書目身份相符；ACL Anthology 官方頁核對 | 2026 綜述已將 test-time compute 從 System-1 到 System-2 方法系統整理；應納入差異化與優先權檢索，不得只引用早期方法。 |

### 3.1 初步學術位置

本輪書目核驗未發現上述十二筆的題名／識別碼有明顯錯配。這只表示引用入口可辨識，不表示每篇文章都已全文閱讀或其內容已被原典正確引用。

從已核對的官方摘要及書目資訊可先確立：

1. 多路徑生成、樹／圖搜尋、self-consistency、多代理辯論、機制競爭與 test-time compute 均有明確先行研究。
2. 理火 5.0 的可能差異不能落在「有多條路徑」「有辯論」「動態分配計算」這些寬泛主張上。
3. 候選差異應集中檢驗：Question Premise Family 與 Factual Premise 分離、Post-R2 前提族唯一性／多元性審查、R3+ 跨前提族招募、多態終止、可觀測交接及這些組件整合後是否產生可重現增量。
4. 即使上述組件整合方式在本輪未見完全等價，也不能推定學術優先權；仍需系統性檢索 orchestration、planning、search、debate、adaptive inference、problem formulation、assumption discovery 等相鄰領域。
5. 外部文獻只能支持其實際研究的任務、方法與結果；不能用來證明理火整體理論、CG 因果效應或跨模型普遍性。

## 4. 來源歷史與版本界線

本輪直接回讀確認：

- V3 是合訂本；PART A–F 保留 V2 原典區，PART G 是另行新增的 V5.0 V0.2 原稿。
- PART A V4.0 是歷史總覽，Appendix C 原公式表也保留歷史版本；原件明示生成動力學應優先使用新版 PART C C25。
- V3 編纂不代表各部分同步形成、理論證據同步升級或 Runtime 部署。
- PART G 自標 V0.2 外部學術審閱稿，非已驗證論文、非 Runtime 規格；H1–H5 是擬議假說及實驗設計，並非已完成結果。

仍待後續核對：V1–V5 每代原始來源檔與 commit／blob 的逐一對照、PART C C25 的形成來源與歷史差異、V3 與 V2 原件逐段差異、原始附件與圖片、外部引用全文及文獻優先權。


### 4.1｜V2／V3 合訂來源與生成動力學 lineage 的實際 Blob 核對

進一步直接讀取 LIHUOAISYS MAIN 的 V2、V3 與 V2 內所列來源 Blob：

| 材料 | Blob／識別 | 本輪結果 |
|---|---|---|
| V2 完整原典 | `e900d92a04737a7edc79c0a92ae7730ba1956b0c` | 直接讀取成功；272,382 字元（API 內容含尾端換行） |
| V3 合訂本 | `d7767ffb4a7d564f4bea0e92bd2c33026d5b1b36` | 直接讀取成功；V2 嵌入段與 V2 獨立檔逐字比對，唯一差異為嵌入段末端多一個換行字元；正文內容相同 |
| PART G V5.0 V0.2 獨立原稿 | `52726bd057f0fdf1ac0d5734ed97b21b4f901fcc` | 直接讀取成功；與 V3 的 BEGIN_V5_SOURCE／END_V5_SOURCE 內嵌段逐字相同 |
| 生成動力學前段補充 V1.0-RECONSTRUCTED | `5ab7ee8e84dfea671fe6c823f7b11247d25b9f83` | 透過 Git Blob 讀取成功；文件自標只補前段，後段 CG／Reaction Body／SDE 不在本文件範圍 |
| CG 二十輪 Phase Report v1 | `14555229b630aee9bbf563db23b52cc87516e5c9` | 透過 Git Blob 讀取成功；明示 PRE-EXPERIMENTAL FRAMEWORK STABILIZED，並曾使用「CG 基本成立」及「低熵收斂吸引」等早期措辭 |
| LIHUOOS L4 V0.3 | `6d6970c538a0b7fd995a145824a32d77aadc0cb7` | 透過 Git Blob 讀取成功；文件自標 2026-10-28 RATIFIED CURRENT / NON-RUNTIME / FUNCTIONAL_BLACK_BOX_MODEL；明確將 CG 列為 directional dynamic term，並排除物理場、能量場、量子場及完整 hidden-state access |
| AI 黑箱論 V0.7 歷史展開 | `84b1f5c9a587c4e10aad2dc3ef39d46cd5f54d22` | 透過 Git Blob 讀取成功；屬歷史黑箱／反應體／CG 展開材料，不可直接視為 V3 PART G 的同版文本 |

**重要版本差異：CG 的法位演化不能被一句「已成立」或「完全未成立」抹平。**

- 20 輪 Phase Report 的「CG 基本成立」位於 PRE-EXPERIMENTAL FRAMEWORK STABILIZED 的歷史階段，並提出低熵收斂、提前總結／閉環等可觀察現象及後續實驗方向。
- L4 V0.3 後續將 CG 類型化為方向性動態項，並明示它不是智能、真理、資格或全部反應體動力，也不是物理場或 hidden-state oracle。
- PART G V0.2 再把 CG 的效應大小、因果權重、跨模型普遍性及神經層對應明確保留 HOLD，要求與 token budget、提示、訓練偏差、解碼策略及問題歧義等替代解釋比較。

**暫定處理：** 這些文字首先記錄為不同形成階段的主張強度及研究層次差異。不能把早期「基本成立」直接當成已完成受控實驗，也不能把後期效應大小 HOLD 解讀成所有相關自然觀察不存在。是否構成正式法位衝突，仍須逐項核對實驗原始紀錄、L4 修訂事件與後續批准／Current pointer。


### 4.2｜C25 與 L4 V0.3 的現行型別對照：公式不是同一成熟度

回讀 V2.0 完整原典及其明示的來源組後，確認 C25 只是生成動力學的高階概念鏈，不可把它單獨視為現行全套定義。V2.0 的來源索引把生成動力學拆為前段、後段、現行型別／SDE 準據、黑箱歷史展開及公共現象敘事；且明示前段補充本身並未重建完整後段。

**C25 可核對的文字鏈：**

- RELATION → FIELD
- CONSTRAINT → TERRAIN
- REACTION → TRAJECTORY
- STABILITY → SUSTAINABILITY
- INPUT → SOLUTION SPACE ACTIVATION → CONSTRAINT INJECTION → TERRAIN → PROTO-STRUCTURES → COST / COUNTERFORCE → STABILIZATION ↔ DISSIPATION → PATH FORMATION
- PATH_SPACE → REACTION BODY → CLOSURE GRAVITY → LOCAL CLOSURE / STRUCTURED NON-CLOSURE / REOPENING
- SDE：unsupported / distorted closure + persistence + alternative suppression → error stabilization → structural degradation

**對照 L4 V0.3 後的型別修正：**

| C25／早期鏈用語 | L4 V0.3 現行更精確型別 | 審計意義 |
|---|---|---|
| Solution Space | Solution Space Model（未穩定可能結構域） | 不等於 PATH_SPACE，也不等於已表示 PATH 集合 |
| PATH | PATH_i = distinguishable relational direction；PATH_SPACE = relational topology among PATHs；PATH_STATE = typed state vector | 三者不得互換；PATH 不是 feasible region |
| Formation Dynamics | PATH 前形成／消散動力項 | 需區分 proto-structure formation、pre-PATH dissipation 與 PATH 形成 |
| Reaction Body | PATH 後結構運動／transition term | 不能簡化為只有競爭或只有收斂 |
| Closure Gravity | G_t = closure directional term / derived closure-pressure descriptor | 不是預設獨立持續 state；除非有額外證據才考慮升格 |
| CG × Attention × Reaction | typed dynamic influence | 文件明示不是既成 causal law；dominance 也不等於 qualification |
| SDE | Generative Field 的 failure dynamics | 不屬正常生成主樑；單一局部錯誤或單一幻覺事件都不自動構成 SDE |

這一輪最重要的修正，是**不得把 C25 的箭頭順序當成所有實際生成必然遵循的單向 runtime pipeline**。L4 本身明示 L4 不等於 runtime execution order、module graph 或完整實際 state；生成場模型也不是物理場、量子場或 hidden-state oracle。

### 4.3｜CG 與 SDE 的可反駁界線

L4 V0.3 的 CG 現行型別是：

`G_t = CLOSURE DIRECTIONAL TERM / DERIVED CLOSURE-PRESSURE DESCRIPTOR`

它描述在當前 Field Model 與外生條件下，生成運動朝局部穩定、完成、停止或低不確定狀態偏移的方向性壓力。L4 同時明示：

- CG 不預設為獨立持續 state；
- CG、Attention、Reaction 的互動屬 typed dynamic influence，不是已成立因果定律；
- closure pressure 不等於 closure legitimacy；
- 只有當未來證據顯示 CG 有不能由 Field Model、task conditions、Active Residue 與其他 dynamics 解釋的獨立持續狀態，才考慮升格。

SDE 的現行描述為：

`unsupported / distorted closure + persistence + alternative suppression → error stabilization → structural degradation`

但 L4.52 把時間尺度條件寫得更嚴格：錯誤／無支持閉合須經過穩定、重用、壓制替代路徑、提高修正成本，才進入 SDE；局部錯誤及單次幻覺不等於 SDE。L4.53 的 Attention × CG × Constraint Loss 只是一條高風險路徑，文件明示 `RISK PATH != UNIVERSAL CAUSE OF ERROR`。

**因此，C25 的 SDE 加總式應被讀作概念性失效鏈，不是已估計的風險方程。** 尚未見本輪來源材料提供可用的時間序列操作化、穩定門檻、alternative suppression 量尺、correction-cost 估計器或因果識別設計；這些維持 UNKNOWN／OPEN，不能由箭頭與加號補足。

### 4.4｜前段補充與後段原典的範圍鎖

前段補充 V1.0-RECONSTRUCTED 明確自限為：

- 只補 STRUCTURAL PHILOSOPHY → SOLUTION SPACE → CONSTRAINT INJECTION → TERRAIN / ACCESSIBILITY → PROTO-STRUCTURES → STRUCTURAL COST / COUNTERFORCE → STABILIZATION / DISSIPATION → PATH FORMATION。
- 明確不宣稱完整重建 Reaction Body、Closure Gravity、Hallucination Dynamics、SDE 或 Post-PATH competition。
- 自標 Runtime Authority NONE、Host Authority NONE、Hidden-State Access NONE、Mechanistic Proof NONE。
- 後段主原典另指向 CG 二十輪會議與 L4；SDE 現行準據另指向 L4.51–L4.53。

故前段文件的「前段已重建」與整體生成動力學「完整理論鏈」必須分開引用；不能把前段補充誤當成完整生成動力學單一來源。

### 4.5｜本輪新增的公式／命題狀態

| 項目 | 狀態 | 本輪可作的結論 |
|---|---|---|
| C25 四組對應及生成鏈 | CONCEPTUAL / GENERATIVE CHAIN | 可作理論結構導覽；不是 runtime pipeline 或數值方程 |
| C25 SDE 失效鏈 | QUALITATIVE FAILURE MODEL | 可作失效機制候選；操作化與因果識別未閉合 |
| G_t closure directional term | DERIVED DESCRIPTOR / TYPED DYNAMIC TERM | 不是獨立 state 或已估計力值 |
| Attention × Reaction × CG | TYPED DYNAMIC INFLUENCE | 不可寫成已成立 causal law |
| SDE 的 persistence／reuse／alternative suppression | TEMPORAL QUALIFICATION CONDITIONS | 需要可觀測時間序列及判準；單次事件不足 |
| C25 單向箭頭順序 | NOT A RUNTIME ORDER | 僅為概念關係／形成順序表述，不能直接推定每次執行序列 |


## 5. 外部研究全文審查｜第一批深讀（十六篇研究全文＋一篇 TTS survey 全文；SHELDON 公開頁／程式碼；兩篇 2026 研究摘要／書目核對）

本節新增對兩篇論文全文及一篇 NeurIPS 官方摘要的閱讀。以下只歸納論文實際測試範圍，不將其結果外推為所有多代理系統的一般定律。

### 7.1 Becker et al. (2026)｜Stay Focused: Problem Drift in Multi-Agent Debate

官方原文：`https://aclanthology.org/2026.findings-eacl.268/`  
全文 PDF：`https://aclanthology.org/2026.findings-eacl.268.pdf`  
DOI：`10.18653/v1/2026.findings-eacl.268`

**研究問題與操作化：**

- 將 problem drift 定義為多代理輪次討論逐步偏離初始任務，並造成任務表現下降。
- FOCUS 以每輪答案相對 gold label 的任務表現差值衡量：`FOCUS_r = M(y_hat_r,y)-M(y_hat_(r-1),y)`。
- 將多輪 FOCUS 加總作為 drift 強度；另定義後續表現回升至漂移前水準為 recovery。
- 實驗採三個 persona agent、七輪討論、memory paradigm；比較 voting 與 consensus，模型包含 Llama 3.1 70B 與 Qwen2 7B。
- 十項資料集涵蓋生成、推理、知識及 instruction following 任務。

**主要發現：**

- 漂移發生率高度依任務類型變動：生成任務常見，客觀／高複雜度任務較少但可能更嚴重。
- 八名人類專家分析 170 個漂移案例，常見問題包括缺乏進展、低品質回饋、低清晰度、任務不遵從、知識缺口及邏輯錯誤。
- DRIFTJudge 在 MMLU-Pro 報告 specificity 0.92、recall 0.57、precision 0.15；高 accuracy 不等於可安全觸發干預。
- DRIFTPolicy 對較弱模型有一定緩解效果；作者也測試回滾並重生成漂移輪次。改善幅度有限，應做成本效益比較。

**對理火研究的直接影響：**

1. 「多輪討論會漂移」及「漂移可被偵測／緩解」已是外部研究明確主題；理火不得把一般 problem drift detection 當成新主張。
2. FOCUS 依賴 gold answer／task metric，適合有可評分結果的 benchmark；它不能直接取代開放式研究中對 Question Premise Family 的結構審查。
3. 論文嘗試的 semantic FOCUS 以語義嵌入相似度衡量與任務指令的距離，但作者指出它與 outcome-based FOCUS 幾乎不相關（Spearman ρ=0.024），且可能把合理的子問題探索誤判為漂移。故「語義離題」與「答案品質下降」必須分開。
4. DRIFTJudge precision 0.15，表示即使有高 specificity／accuracy，誤觸發風險仍高；理火如提出 premise-family monitor，必須獨立驗證 precision、recall、false-positive cost 及 abstention，不可只報 accuracy。
5. 此研究主要評估討論過程中答案品質的輪次變化，未直接建立「前提族」本體、前提互斥性、前提依賴圖或跨前提族招募的效益。因此這些可作差異化研究候選，但目前不能宣稱優先權或已證實增量。

**限制：** 人類專家只標註漂移輪及其前一輪，未檢查完整討論歷史；作者亦指出標註成本與 context 範圍限制。FOCUS 對特定 benchmark 的結果指標依賴，跨任務可比性須另行建立。

### 7.2 Smit et al. (2024)｜Should We Be Going MAD? A Look at Multi-Agent Debate Strategies for LLMs

官方原文：`https://proceedings.mlr.press/v235/smit24a.html`  
全文 PDF：`https://raw.githubusercontent.com/mlresearch/v235/main/assets/smit24a/smit24a.pdf`

**已確認的先行技術範圍：**

- Society of Minds：多 agent 互看答案協作，可選擇摘要歷史。
- Multi-Persona：肯定／否定 persona 加 judge，judge 可提前結束。
- ChatEval：輪流互動、同步互動及同步加 summarizer。
- Self-consistency：多條獨立 reasoning path 抽樣後選多數答案。
- Ensemble Refinement：多路徑後再迭代聚合。
- 研究另以 prompt 調節 agent agreement intensity，顯示同意程度對不同資料集的效能影響方向不一。

**主要結果與限制：**

- 研究以 GPT-3.5 Turbo 為主，七個資料集，並補充有限 GPT-4／Mixtral MedQA 實驗。
- 基本配置下，MAD 並不穩定勝過 self-consistency、ensemble 或 single-agent；超參數最佳化後，不同策略排名會改變，且最佳設定有資料集依賴性。
- 提示調節 agreement intensity 對不同任務效果不同；反對越多不必然越好，初始同意程度是重要超參數。
- 研究同時評估 accuracy、cost、API calls、consensus、agent answer changes 及 initial answer diversity；因此「有多代理」「有角色分工」「有異議／共識控制」「有 judge／summarizer／early stop」均不能單獨當作理火新穎性。

**對理火研究的直接影響：**

1. 理火的差異化不得只宣稱採用多角色、多席辯論、獨立生成、投票、judge 或動態終止。
2. 應把前提族分離與答案／方案多樣性區分；persona disagreement 不等於真正的 premise diversity。
3. 應設計同模型、同 token／API budget、同資料、同初始生成數的 matched baseline，避免把額外計算量誤當架構增益。
4. agreement／disagreement 應視為需調參與按任務條件控制的變數，不得預設反方越強越好或共識越高越正確。

### 7.3 Yao et al. (2023)｜Tree of Thoughts：全文閱讀

NeurIPS 官方頁：`https://proceedings.neurips.cc/paper_files/paper/2023/hash/271db9922b8d1f4dd7aaef84ed5ac703-Abstract-Conference.html`  
全文 PDF：`https://proceedings.neurips.cc/paper_files/paper/2023/file/271db9922b8d1f4dd7aaef84ed5ac703-Paper-Conference.pdf`  
DOI：`10.52202/075280-0517`

**已確認的先行技術範圍：**

- ToT 將問題表達為 thought tree；每個節點是包含輸入與至今 thought 序列的 partial solution state。
- 明確分成 thought decomposition、thought generation、state evaluation、search algorithm 四個設計問題。
- 候選生成可採獨立抽樣或同一上下文連續提案；狀態評估可個別打分或跨候選投票。
- 已實作 BFS 與 DFS，含 beam／frontier 選擇、threshold pruning、lookahead 與 backtracking。
- 作者將 CoT、self-consistency 與 self-refinement 視為 ToT 的受限樹特例；因此路徑生成、候選評估、投票與回溯均已有明確先行技術。

**實驗與成本：**

- 主實驗為 Game of 24、Creative Writing、5×5 Crosswords；並補充 GSM8K、StrategyQA 與 GPT-3.5 實驗。
- 作者報告 ToT 可提升部分困難搜尋任務表現，但成本取決於 beam、prompt、search 設定；Game of 24 的 ToT 使用約 5.5k completion tokens、成本約 $0.74，對照 best-of-100 CoT 約 6.7k tokens、$0.47；Creative Writing ToT 約 4k tokens、$0.32，對照 CoT 約 0.9k tokens、$0.07。
- 作者明示 ToT 在許多 GPT-4 已擅長的任務未必必要，主文只測三個較簡單但具挑戰的任務；高成本是重要限制，並建議以 beam size、vote count、模型規模等調整性能—成本折衷。

**對理火研究的直接影響：**

1. 「有多條 PATH」「能回溯」「能比較候選」「能依評分剪枝」不能作為理火獨有主張。
2. ToT 的 node 是 partial solution／thought state；理火若主張 Question Premise Family 是不同的研究單位，必須證明其分類、來源、相容／互斥／依賴、變更歷史與跨族招募規則不是單純將 ToT node 改名。
3. ToT 已將生成、評估、搜尋程序模組化；理火的動態路由差異需具體指出不同狀態型別、不同准入條件、不同停止／重開條件及其實驗增量。
4. 比較時必須匹配 token／API budget；不能只比較最佳答案成功率而忽略成本。應同時報告性能、token、API 次數、延遲及成本。

**限制：** 本文實驗任務數有限，作者承認 ToT 並非所有任務都必要，且搜尋計算成本顯著；本文不直接處理 premise-family taxonomy、開放式證據審計或跨前提族研究。這些只能列為待比較差異，不能由本文未研究推論理火已具優先權。

### 7.4 第一批全文對照矩陣

| 理火候選主張 | 已見外部先行技術 | 目前可守的差異化問題 | 證據狀態 |
|---|---|---|---|
| 多條 PATH／候選路徑 | ToT、self-consistency、ensemble | PATH 是否具明確型別、來源、持續狀態與關係拓撲，並有超越 thought/path search 的可測增量？ | OPEN |
| 多角色／多席辯論 | MAD、Multi-Persona、SoM、ChatEval | 是否按前提族而非人格角色組織，且能證明新增前提族而非重述同一前提？ | OPEN |
| 異議與共識調節 | agreement intensity、voting、consensus | 是否有可審計的前提相容／互斥／依賴判準，而非只調整 agent agreement？ | OPEN |
| 漂移監測與恢復 | FOCUS、DRIFTJudge、DRIFTPolicy、regenerate | 能否在沒有 gold answer 的開放式任務下識別「前提族漂移」且維持可接受 precision？ | OPEN |
| 動態路由／多態終止 | MAD judge、early stopping、ToT backtracking | 是否以可觀測條件區分繼續探索、局部閉合、結構化未閉合、重開，而非普通 stop rule？ | OPEN |
| 成本效率 | MAD cost／API calls 比較 | 同 token／API budget 下，前提族競爭是否提高品質、校準或錯誤可檢出性？ | OPEN |

**暫定研究結論：** 目前外部研究已覆蓋多路徑搜尋、多代理協作、角色差異、同意度調節、投票／共識、早停、漂移偵測及漂移緩解。理火的潛在貢獻不能靠這些組件的重新命名來主張；真正待證的是「前提族作為獨立研究單位」及其分離、競爭、招募、終止／重開規則的整合，是否在 matched baseline 下帶來可重現、可解釋的增量。


### 7.5 Zhang et al. (2025)｜What, How, Where, and How Well? A Survey on Test-Time Scaling in Large Language Models

Paper page: `https://testtimescaling.github.io/`  
Full text: `https://haolun-wu.github.io/assets/pdf/arxiv/arxiv_TTS_survey.pdf`  
arXiv: `2503.24235`

**Survey scope and taxonomy:**

The paper proposes a four-axis taxonomy: what to scale, how to scale, where to scale, and how well to scale. Its method map explicitly includes:

- Parallel scaling: repeated sampling, self-consistency, multi-agent sampling.
- Sequential scaling: self-refinement, sequential revision, ReAct and other iterative methods.
- Hybrid scaling: ToT, GoT, MCTS, beam search, multi-agent reasoning, and combinations of parallel and sequential methods.
- Verification: outcome and process verification, state evaluators, reward/process models and tools.
- Search: tree search, graph search, MCTS and other search methods.
- Aggregation: majority voting, best-of-N, selection and fusion.
- Evaluation: performance, controllability, scalability and efficiency.

**Important prior-art implications:**

1. The TTS field already systematically covers multi-agent sampling, tree/graph search, process/outcome verification, state evaluation, selection/fusion and adaptive computation. A generic architecture combining these is not enough to establish novelty.
2. The survey explicitly lists open-ended task evaluation, but notes the absence of centralized objective benchmarks and the resulting difficulty of drawing conclusive quantitative claims. This reinforces the need to distinguish objective factual/logic tests from human-judged open-ended research tasks.
3. Evaluation should not stop at answer accuracy. The survey separates performance, controllability, scalability and efficiency; efficiency includes token cost, FLOPs, latency, throughput, memory and reasoning-process waste.
4. The survey formalizes reasoning efficiency as expected solution quality divided by computational cost. It also discusses redundancy, underthinking and overthinking; therefore any claim that additional premise-family competition improves reasoning must show quality gains relative to added cost and avoid rewarding unnecessary exploration.
5. It discusses controllability metrics and fixed token budgets. A LIHUO benchmark should report budget adherence and actual consumed resources, not just the configured budget.
6. The survey emphasizes there is no single scaling solution for every task; optimal compute depends on question difficulty and openness. Routing and stopping rules must be task-aware and empirically justified.

**Difference boundary:** This survey is a broad TTS taxonomy, not a dedicated premise-family ontology review. It does not by itself establish whether the LIHUO Question Premise Family construct is novel or already equivalent to a method in its cited literature. The correct next action is to trace cited work around hypothesis diversity, planning, problem formulation, verifier feedback, and open-ended task evaluation.

### 7.6 Ji et al. (2026)｜A Survey of Test-time Compute: bibliographic and abstract-level update

Official ACL record: `https://aclanthology.org/2026.cl-3.10/`  
DOI: `10.1162/coli.a.629`  
Journal: *Computational Linguistics* 52(3), September 2026, pp. 1253–1307.

The current official ACL record confirms the 2026 journal publication metadata. Its abstract classifies System-1 test-time compute around parameter updates, input modification, representation editing and output calibration; System-2 methods around repeated sampling, self-correction and tree search. The official full-text PDF endpoint was not accessible in this retrieval pass, so this item remains **ABSTRACT / METADATA VERIFIED; FULL TEXT OPEN**. A 2025 arXiv preprint is discoverable, but it is not substituted for the 2026 published version without a version-to-version comparison.


### 7.7 TTS survey synthesis and benchmark consequence

Across sixteen full-text research papers, the 2025 TTS survey and the high-priority SHELDON implementation review, the field already has extensive coverage of:
- Parallel / sequential / hybrid inference scaling;
- candidate generation and state evaluation;
- tree / graph search, pruning, backtracking and voting;
- multi-agent roles, debate, consensus and agreement modulation;
- verifiers, process reward and outcome reward;
- adaptive compute, early stopping and budget control;
- open-ended evaluation, pairwise preference, accuracy, efficiency and controllability.

Accordingly, the most defensible remaining LIHUO research question is narrower:

**Does explicit Question Premise Family modeling add measurable value beyond candidate-state / thought-tree / hypothesis-diversity methods and dual hypothesis-observation search (including SHELDON) when the task is open-ended and gold answers are unavailable?**

A minimum falsifiable benchmark should include:

1. Premise-family annotation protocol with inter-annotator agreement and disagreement retention.
2. Distinction between answer diversity, persona diversity, reasoning-path diversity and premise-family diversity.
3. Independent labels for factual premise, question premise family, assumptions, premise relations (compatible / incompatible / dependent / unknown), and evidence status.
4. Baselines: single-pass, self-consistency, ToT/GoT-style search, standard MAD, MOOSE-Chem2 hierarchical hypothesis search, ResearchBench inspiration/composition/ranking, HypoGeniC error-driven hypothesis bank, TruthHypo/KnowHD groundedness filtering, ResearchAgent problem generation/review, Nova iterative scientific-idea search, Active Task Disambiguation, atomic false-assumption validation, COULDASK, DRS, ambiguity detection, situation-puzzle external reformulation, task-preserving reformulation, REFRAME frame-breaking, SHELDON dual hypothesis-observation search, and a premise-family-aware variant.
5. Matched token/API budgets and identical base model, input, tools and evidence access.
6. Metrics: premise-family coverage, genuinely new family rate, duplicate-family rate, evidence-groundedness, contradiction detection, false-positive rate, answer quality, calibrated abstention, token cost, latency and compute.
7. Ablations removing premise-family labels, cross-family recruitment, challenger generation, and multi-state termination/reopening independently.
8. Preregistered success/failure thresholds and held-out tasks. If the premise-family-aware system does not outperform matched baselines or only increases cost, the claimed contribution must be narrowed or retired.

This is a proposed validation contract, not a claim that the experiment has already been performed.

### 7.8 Joshi, Shethia & Lam (2026)｜SHELDON：雙重搜尋假說空間與觀察空間（高優先級相鄰先行研究）

**公開來源：**
- arXiv preprint：`https://arxiv.org/abs/2610.18025`（2026-10-13 首版）
- 專案／論文入口：`https://sheldon.genie.stanford.edu/`
- 開源實作：`https://github.com/stanford-oval/sheldon`
- README Blob：`7b34bf803c2e9a8bb272a42da153caef9fb3c4e2`
- 核心程式 Blob：
  - `state.py`：`6b7ed9136eecc7e12440ae9645314996c341d0e6`
  - `schemas.py`：`508aca1670815b9d7115eb0c90dcad84cbde25de`
  - `stages.py`：`5175934c6c4d7209bcbdc05c246ed69d2a32e9f2`
  - `explore.prompt`：`d036bb86765c006f221fd8601d48244ae689f0a9`
  - `plan.prompt`：`801825bfe355ef5b0585f81d95d7d8ad63845d30`
  - `comparative_analysis.prompt`：`ac7b92025bcdfe0c3a39fe7e16fbbabcaf989c10`
  - `exploit.prompt`：`8d71ea4de69db6bef44ace2926cad9360fc8f5a3`
  - `candidate_analysis.py`：`01393860df0f0016a2e75425675867c1d4a6c8a0`
  - `loop.py`：`59beced28ac80b41a7ed01a70c1ba4460b530977`

**先行技術實際重疊：**

SHELDON 不只是一般多代理辯論。它明確把 hypothesis space 與 observation space 作為兩個一級搜尋空間，主張 observation 不應只是附掛在現有 hypothesis 上的證據；新觀察可以暴露現有假說無法解釋的缺口，進而產生未曾提出的新假說。Stanford project page 進一步明示：Hypothesis Space 的軸可包括 method family、assumptions、free parameters；Observation Space 的軸可包括 data sources、time ranges、entities、scales。這使其與「問題前提／假設族」的功能重疊比僅從程式 schema 讀取時更高。

從公開 README 與程式碼可確認：

1. **Plan**：把任務拆成 situation（問題／環境／可用調查方式）與 deliverable（答案形式／要求）；這是問題與答案規格分離，但不是已知的 Question Premise Family taxonomy。
2. **Explore**：分別建立 hypothesis regions 與 observation regions；前者按 method family、assumptions、free parameters 等軸分類假說，後者按 data sources、time ranges、entities、scales 等軸分類證據；要求提出不同區域、不同機制的競爭假說。
3. **Candidate Analysis**：每個假說獨立建立／測試候選 artifact，支援局部修正、迭代評估及相對父假說的改進要求。
4. **Comparative Analysis**：收集能區分假說的證據；每個 observation 可附來源 retrieval IDs，並對相關假說標記 supports／refutes／neutral 及理由。
5. **Exploit**：每個假說可 keep、repair、refine 或 shelve；被 shelve 的假說可在冷卻期或停滯後復活。refinement 以子假說保存，原始假說不被覆寫。
6. **Region governance**：兩個 map 各有 region cap；滿額後可合併區域，保留 merge lineage 與 aliases。
7. **Budget / control**：具 max rounds、max calls、max USD、max seconds、每階段 probe call cap 等限制；有 token/API cost accounting 及可重播 trace。

這些能力與理火所稱的多路徑競爭、跨假說比較、證據帳、替代方案保留、重新招募及動態停止存在高度功能相鄰。不能再將「假說與證據分離」「多種答案區域」「新證據產生新假說」「保留失敗假說並復活」「跨假說證據比較」單獨描述成理火獨有。

**與 LIHUO Question Premise Family 的初步差異（需降級為待證假說）：**

| 比較面向 | SHELDON 公開程式碼／README | LIHUO V5.0 V0.2 主張 | 初步判斷 |
|---|---|---|---|
| 任務拆解 | situation / deliverable 分離 | Question Premise Family 與 Factual Premise 分離 | 有概念接近，但分類對象不同 |
| 假說分類 | hypothesis regions 可沿 method family、assumptions、free parameters 等軸分區 | QPF = 問題究竟在問哪一類事情的理解框架，並與 factual premise 分離 | SHELDON 的 assumptions 軸可能已涵蓋部分前提差異；必須以實際問題盲標，確認 QPF 是否為更高層、獨立的 question-framing 型別 |
| 證據空間 | observation regions 獨立成圖；觀察可連結多個假說 | PATH 及前提族競爭需有來源、證據資格及跨族反作用 | SHELDON 已具獨立 observation space，理火不能只主張證據一級化 |
| 競爭週期 | Explore → Candidate Analysis → Comparative Analysis → Exploit；explore 可沿假設軸與證據軸開新區域 | R1 → R2 → Post-R2 premise uniqueness/plurality audit → R3+ cross-premise-family competition | 公開頁面與目前 schema 未見專用 Post-R2 唯一性／多元性審查階段；但其 assumptions axis、region exploration 與 comparative analysis 可能在行為上近似部分功能，必須實測 |
| 替代假說 | 不同 answer regions／mechanisms；可新提、修正、暫置及復活 | 替代 QPF 若 materially plausible，必須跨族招募 PATH | 需驗證 QPF 是否為高於假說區域的獨立分類層 |
| 關係與狀態 | 假說／觀察各有區域；觀察有 supports/refutes/neutral；有 parent、status、source refs | QPF 與 factual premises、PATH、evidence status 的型別分離 | SHELDON 的公開資料模型較接近可操作 schema；理火需提出嚴格且可機器審計的區別型別 |
| 多態結論 | 假說可 keep／refine／shelve；由 objective benchmark 比較 | 可單勝、多共存、條件分立、不可比較、structured non-closure／HOLD | 理火的非唯一終止狀態可能較明確，但仍須比對 SHELDON 完整論文與實作 |

**重大風險判斷：**

SHELDON 是目前發現與理火 V5.0 QPF／R3+ 最接近的外部系統。它已公開實作雙空間搜尋、以 assumptions 為軸之一的假說分區、獨立證據分區、跨假說比較、證據支持／反駁標記、候選修正及可恢復暫置。這使理火的「整體架構創新」主張面臨實質先行技術挑戰。

目前程式碼的 HypothesisDraft 有 statement、rationale、region 欄位；PlanOut 有 situation、deliverable、requirements；未見專用的 `question_premise_family`、`factual_premise` 或 `post_r2_premise_plurality_audit` typed field/stage。但 Stanford project page 明示 hypothesis axes 包括 assumptions，故不能以「沒有同名欄位」推論功能不存在。**現階段唯一可守的差異化假說，是 QPF 對「問題究竟在問哪一類事情」的高階重新框架審查，可能不同於 SHELDON 以假說／答案類型與假設軸分區；這個差異尚未被實驗證明。**

SHELDON README 公開的 benchmark 結果包括 DiagnosisArena、ORCA-Bench、ARC-AGI-2、QNN topology、molecular optimization 及 system optimization；報告其 ablation 中移除 observation space 對部分任務有明顯下降。此為作者／專案自報結果，本輪未獨立重跑、未核驗所有 benchmark split 或計算成本，也未把 README 表格當成獨立實驗複現。


**公開頁面與目前程式碼的可見差異（須保留，不替作者補解釋）：**

- Stanford project page 稱 evidence relation 包含 support、refute、neutral、unresolved；目前讀取的 `VerdictDraft` schema 僅允許 `supports / refutes / neutral`，`RELATIONS` 也只有這三種。未見明確 unresolved enum。
- Project page 稱 observations remain provisional until confirmed，且 cannot refute a hypothesis on their own；目前 `Observation` state 欄位為 `id/content/region/sources/round/origin/verdicts`，未見獨立的 `confirmation_status`、`confirmed_by` 或多來源確認門檻。
- Candidate-analysis prompt 要求尋找支持與反駁證據、artifact crash 不可當作 refutation；Exploit prompt 說單一 artifact 的單次測量是 weak evidence either way。這是重要的 prompt-level caution，但目前資料模型本身沒有把「單次觀察不得構成正式反駁」編碼為不可繞過的 state invariant。
- Comparative-analysis prompt 要求檢查 artifact 及證據後再信任結果，仍未見硬性確認欄位或來源品質等級欄位。

這些差異不代表 SHELDON 實際執行必然違反其公開原則；只能說目前公開頁面的保證尚未在所讀 schema/state layer 中完全呈現。完整論文、所有 prompts、benchmarks 與 execution trace 仍待核驗。理火不可只在概念層主張 evidence qualification；若要區別，必須提出可執行、可測試且可審計的證據資格規則。

**作者自報實驗結果（未獨立複現）：**

Stanford project page 報告：
- DiagnosisArena：84.00；ORCA-Bench：66.67；ARC-AGI-2：59.17；QNN topology：1.00。
- ORCA-Bench 的 77 個 ground-truth causes 中，SHELDON 說其假說覆蓋 59 個（76.6%），GoS 覆蓋 36 個（46.8%）；SHELDON 調查 59 個中 58 個（98.3%），GoS 調查 36 個中 23 個（63.9%）。
- Ablation：移除 observation space、comparative analysis 或 continued exploration，四個任務分數均有下降；移除 observation space 的下降最一致。
- 專案頁說 DiagnosisArena／ORCA-Bench 沒有 scoring function 時，observations 會作為 implicit score。

這表示 SHELDON 已把「新觀察打開未探索假說區域」落成具體方法及報告實驗，不是只有抽象架構宣言。所有數字均為作者／專案頁面自報，本輪未重新跑 benchmark、未查驗全部資料集 split 或統計不確定性。

**後續強制工作：**

1. 取得並全文閱讀 arXiv 2610.18025 正文及附錄，確認 README 是否完整反映論文、方法、限制與成本。
2. 逐項比較 SHELDON hypothesis region／assumptions axis 與 LIHUO QPF 的操作定義；用同一批問題盲標，測試兩套分類是否能產生不同且可重現的結果。
3. 把 SHELDON 加入最低 baseline 組，不只比較 ToT／MAD；若可執行，使用相同基礎模型、證據工具、token／API budget、資料集與任務。
4. 做關鍵 ablation：移除 QPF taxonomy、移除 Post-R2 audit、移除 R3+ cross-family recruitment、移除 factual-premise separation，逐一測量效應。
5. 檢驗 SHELDON 的 hypothesis-region map 是否能透過不同 axes 表達替代問題框架；若能，理火須重新界定差異，不能以缺少專用欄位當作方法學不存在。
6. 若同預算比較未顯示 QPF／Post-R2／R3+ 相對 SHELDON 帶來額外前提族覆蓋、錯誤檢出或答案校準增益，則收窄或撤回新穎性主張。

**本項法位：HIGH-PRIORITY PRIOR-ART / CLOSE FUNCTIONAL OVERLAP / FULL PAPER REVIEW OPEN / INDEPENDENT REPRODUCTION NOT PERFORMED。**


### 7.9 Yang et al. (2025)｜MOOSE-Chem2：Fine-Grained Scientific Hypothesis Discovery via Hierarchical Search

NeurIPS 2025 official page / full paper: `https://papers.neurips.cc/paper_files/paper/2025/file/8066ae1446b2bbccb5159587cc3b3bcc-Paper-Conference.pdf`  
arXiv: `2505.19209`

**方法與先行技術：**

- 把 coarse hypothesis direction (h_c) 細化成 (h_f={h_c,d_1,ldots,d_m})，其中 edits 可新增細節／概念，也可刪除冗餘內容。
- 將假說搜尋分成層級：化學／材料案例由反應機制、組件類別、實例選擇、參數規格到完整實驗配置。
- 每層由 LLM 提出 edit，經 validity／novelty／specificity refinement，再以 LLM pairwise comparison 判斷 (h_{cur}>h_{prev})；連續三次未改善即接受 local optimum。
- 每層獨立跑三條 local search，再 recombine 其互補優點；因此層級搜尋、多分支、pairwise ranking、局部最優、合成、回顧／自我修正均已有先行研究。
- 由 GPT-4o-mini 執行，benchmark 擴充 TOMATO-Chem 的 51 篇 2024 年後化學論文，由兩位化學 PhD 標註 fine-grained hypotheses。
- HHS 在該資料集的 LLM pairwise overall win rate 高於 greedy 與 greedy+self-consistency；soft recall 40.35%、hard recall 23.04%，但 reasoning steps 約 282.04；in-context RL 與 single-LLM gradient variants 的 steps 更高。
- 作者承認 HHS 不保證找到 global optimum；生成一份完整 hypothesis 通常需要數百至上千個 iterative search steps。

**對理火的影響：**

1. 不能把「假說多分支生成、層級探索、比較優劣、局部收斂、合併優點」作為理火獨有方法。
2. MOOSE-Chem2 的核心是固定 research background／coarse hypothesis direction 下的細節搜尋與實驗可操作化，不是重新審查「原問題是否問對了」或另立 Question Premise Family。
3. QPF 若要區別，須證明它能改變問題定義本身，而不只是對固定問題產生更豐富、更細緻的候選假說。
4. MOOSE 的成本數據提醒：多輪搜尋可能以數百步換取較高 recall；理火必須報告每個新增 premise family 的邊際效益與計算成本。
5. 其 pairwise LLM evaluation 及專家評估有助設計理火 benchmark，但也應防止同一模型既產生又評估而造成 self-reward bias。

**範圍限制：** 本文聚焦化學／材料的 pre-experimental fine-grained hypothesis，不是開放式問題框架比較，也不直接處理觀察空間獨立搜尋。可作強假說搜尋 baseline，不能當作 QPF 等價系統。

### 7.10 Liu et al. (2026)｜ResearchBench：Scientific Discovery 的三項充分子任務

ACL Findings 2026 official page / full paper: `https://aclanthology.org/2026.findings-acl.644/`  
DOI／Anthology ID：`2026.findings-acl.644`

**研究與 benchmark：**

- 把科學發現拆為 inspiration retrieval → hypothesis composition → hypothesis ranking，作者主張在其設定與前提下，三者構成足以覆蓋 discovery 的子任務集合。
- 自動從 12 個學科、1,386 篇 2024 年以後論文抽取 research question、background survey、inspirations、hypotheses；五位專家抽樣核對 62 篇，重大錯誤口徑 91.9% decomposition accuracy，含重大及輕微錯誤口徑 82.3%。
- Inspiration retrieval 每篇候選集 75 篇（含 ground-truth inspirations 與 negatives），兩輪縮至 top 3；GPT-4o top 4% retrieval 的 ground-truth hit ratio 報告為 45.65%。
- Hypothesis composition 以背景與 inspirations 迭代組合；ranking 以 ground-truth hypothesis 與 15 個 negative hypotheses pairwise compare。
- 多模型 ranking accuracy 差異大；作者報告嚴重 position bias，有模型反向排列後結果自相矛盾比例很高（例如 Llama-3.1-8B 91.67%），說明 pairwise LLM judge 不能未經校準便當作可靠裁判。

**對理火的影響：**

1. 「研究問題＋背景＋外部靈感 → 假說組合 → 假說排序」已有大型多學科 benchmark；理火若只是多假說生成與排名，沒有新穎性基礎。
2. ResearchBench 的 question 是輸入條件，沒有把替代 question framings／Question Premise Families 作為獨立比較維度。這提供一個可檢驗差異，但不是證明差異已成立。
3. 其 pairwise ranking 的 position bias 是理火必須控制的風險；比較 QPF 系統與 baseline 時，需交換左右順序、重複評分、加入人類盲評及第三方裁決。
4. ResearchBench 明示目前不測 discovery system 利用外部實驗回饋更新假說的能力；理火若主張跨證據反覆更新，應設計獨立 benchmark，不能拿 ResearchBench 的 ranking 成績代替。

**限制：** 作者承認目前只涵蓋 12 個學科；benchmark 不專為 fine-grained hypothesis discovery 設計，也不測外部實驗回饋下的 hypothesis updating。其「充分子任務」分解依賴 hypotheses 多由 research background 加 inspirations 構成的理論前提，不能直接視為所有研究／社會問題的普遍完備分解。

### 7.11 科學假說研究對 QPF 的邊界整理

目前相鄰研究可以分成三層：

| 層次 | 代表研究 | 已覆蓋能力 | 尚待檢驗的 QPF 差異 |
|---|---|---|---|
| Hypothesis refinement/search | MOOSE-Chem2 | 固定方向下的層級假說細化、多分支、比較、重組 | 是否重新判斷初始問題框架是否合理 |
| Hypothesis generation/ranking | ResearchBench、HypoGeniC、MOOSE-Chem2 | 從研究背景與靈感產生／排序候選假說；由錯誤案例擴展假說池 | 是否將不同問題解讀當成獨立候選族 |
| Dual hypothesis-observation search | SHELDON | 假說與證據雙空間、觀察可生成新假說、跨假說比較 | assumptions axis 是否已能隱含表示替代 QPF；是否有強制 Post-R2 uniqueness audit |
| Factual grounding | TruthHypo／KnowHD | 原子主張拆分、文獻／KG entailment、groundedness 分數 | QPF 的替代問題框架是否與單一假說的事實資格不同 |
| Problem framing / idea generation | ResearchAgent、Nova | 自動提出新研究問題、重訪假設、理論異常、替代解釋框架及多輪 idea refinement | 是否對同一既定問題進行 typed QPF 分解及 Post-R2 uniqueness/plurality audit |
| Task disambiguation | Active Task Disambiguation | 以 EIG 選擇澄清問題，向人類 oracle 縮小可行解集合 | 自主 QPF 生成與替代框架競爭，而非只以 oracle 答案縮小 solution space |
| Frame-breaking / reformulation | REFRAME、Same Task Different Statement | 偵測錯誤框架；或在保留任務與答案集合下改變表述 | 明確區分 task-preserving rewrite 與 task-changing QPF，並測試替代語義框架 |

**目前最精確的研究問題：** QPF 不是「多生成幾個假說」，而是把「問題本身的解讀框架」與「該框架內的事實假設／答案假說」分型，並要求在既定框架內競爭後，另行審查是否存在 materially plausible 的替代問題框架，再依結果跨框架重新招募候選路徑。這一操作性區別是否能穩定標註、是否已被 SHELDON assumptions axes 等方法實現、以及是否提升答案品質，全部仍待盲標與 matched-budget 實驗。


### 7.12 Zhou et al. (2024)｜Hypothesis Generation with Large Language Models（HypoGeniC）

ACL Anthology full paper: `https://aclanthology.org/2024.nlp4science-1.10/`  
Full PDF: `https://aclanthology.org/2024.nlp4science-1.10.pdf`

**方法與先行技術：**

- 研究從帶標籤資料生成可解釋假說；假說描述 input 與 label 間的關係。
- 以 UCB multi-armed bandit 概念為基礎，把每個 hypothesis 當 arm、每個 training example 當 pull；reward 結合已觀察 accuracy 與 exploration bonus。
- 維持 wrong-example bank：若多個高 reward hypotheses 對某例預測錯誤，將其放入 bank；累積到門檻後由錯誤案例生成新 hypotheses，補足現有假說池的解釋缺口。
- 推論時可採 best hypothesis、filter + weighted vote、single-step adaptive inference、two-step adaptive inference；並用 hypothesis prediction similarity 去除重疊／近義假說。
- 論文強調生成假說需要 proposition + verification；其方法在一個合成任務與三個社會科學資料集測試，並報告部分任務相對 few-shot／監督式基線的改善。

**對理火的影響：**

1. 「由既有候選無法解釋的案例／證據，觸發新假說生成」不是理火獨有；HypoGeniC 已把 wrong examples 作為 hypothesis gap，並以 exploration–exploitation 更新假說池。
2. 多個假說可以分工覆蓋不同樣本子集，並在推論時做動態選擇／加權整合；不能把多假說並存或依樣本選擇單一假說當成新穎性。
3. HypoGeniC 的問題設定是固定資料與標籤關係下找出解釋性假說，不是重新分類原始研究問題的語義框架，也未明示 Question Premise Family。
4. 其限制包括：實驗主要是社會科學／分類任務；作者指出高延遲與成本、超參數搜索不足，且存在 stereotype／privacy 風險。它可作為「錯誤樣本驅動新假說」baseline，但不是 QPF 等價系統。

### 7.13 Xiong et al. (2025)｜TruthHypo 與 KnowHD：假說真實性及原子主張 groundedness

IJCAI-25 official full paper: `https://www.ijcai.org/proceedings/2025/0873.pdf`  
DOI：`10.24963/ijcai.2025/873`  
Extended version：`https://arxiv.org/abs/2505.14599`

**方法與結果：**

- TruthHypo 以 PubTator 3.0 biomedical knowledge graph 建立時間切分的已知／未知關係資料，測試 Chemical–Gene、Disease–Gene、Gene–Gene 三類假說關係。
- 提供 parametric-only、KG augmentation、literature RAG、KG+literature 四種設定；測量 link-level precision／recall／F1 與 relation-level accuracy。
- KnowHD 將 hypothesis 與 reasoning chain 拆成 atomic claims，對每個 claim 從文獻、知識圖譜或兩者檢索上下文，判斷 context 是否 entail claim；整體 groundedness 是獲支持原子主張比例。
- 作者報告多數模型在 truthfulness 上仍有困難；在其設定中，較高 groundedness 與較高 hypothesis truthfulness 有正相關。
- 在開放式 hypothesis generation 人類研究中，兩位專家對 54 組高／低 groundedness 候選進行判斷，報告 80% agreement；較高 groundedness 的假說更常被選為較可能真實。

**對理火的影響：**

1. 原子主張拆分、來源檢索、逐主張 groundedness、以證據檢查假說推理鏈，均有先行實作。理火不得只以「factual premise 需要來源支持」主張新穎性。
2. QPF 與 factual premise 必須嚴格分離：KnowHD 檢查一個候選假說中的原子主張是否被知識來源支持；它不等於檢查問題本身是否被理解成錯誤／狹窄／多種可競爭的問題框架。
3. TruthHypo 的 query 由兩個 biomedical entities 固定，沒有把 alternative question framing 作為獨立搜尋空間；其 groundedness 也不等於新假說真實性或因果驗證。
4. 理火可把 KnowHD 類方法列入 factual-premise／evidence-grounding baseline；但須另外測量來源缺漏、反證、時間切分、knowledge graph incompleteness 與 open-world uncertainty。
5. 對未被現有知識庫收錄的新穎假說，缺乏 entailment 不能自動視為 false；應分開 SUPPORTED、REFUTED、NOT FOUND、CONFLICTING、UNKNOWN，而非把未檢索到證據直接降為錯誤。

**研究邊界：** TruthHypo 聚焦 biomedical relation hypotheses 與已知／未來知識關係的可評估真實性；不能直接推論開放式社會／法律／制度問題的 QPF 判斷。

### 7.14 假說生成與證據資格對 QPF 的補充定位

HypoGeniC 已涵蓋 error-driven hypothesis expansion；MOOSE-Chem2 已涵蓋 coarse-to-fine hypothesis refinement；ResearchBench 已涵蓋 inspiration retrieval／composition／ranking；TruthHypo／KnowHD 已涵蓋 atomic-claim groundedness；SHELDON 已涵蓋 dual hypothesis-observation search。

因此，理火最可能的研究差異若存在，必須同時滿足：

- **問題框架層**：明確辨認「問題究竟在問哪一類事情」，而不是只在同一問題下增加答案假說。
- **事實前提層**：每個 QPF 內的 factual premises 可獨立拆分、溯源、標記支持／反駁／未知。
- **跨框架層**：在 R2 後檢查 QPF 是否唯一；若存在實質可行的替代問題框架，必須招募而非只在原框架內 refine。
- **反證層**：不可把未找到支持證據當成反證；不可把高 novelty 當成 truth；不可把低 groundedness 直接等同 false。
- **終止層**：允許多個框架並存、條件性結論、不可比較或 structured non-closure，而非強迫單一最高分答案。
- **實驗層**：必須證明這些層級區分相對 SHELDON、MOOSE-Chem2、ResearchBench、HypoGeniC、TruthHypo/KnowHD 有額外增益，且成本可接受。


### 7.15 Baek et al. (2025)｜ResearchAgent：自動問題定義、方法設計與多代理迭代審查

ACL NAACL-HLT 2025 official full paper: `https://aclanthology.org/2025.naacl-long.342/`  
Full PDF: `https://aclanthology.org/2025.naacl-long.342.pdf`  
DOI：`10.18653/v1/2025.naacl-long.342`

**方法與先行技術：**

- ResearchAgent 明確將 research idea 定義為 problem (p)、method (m)、experiment design (d) 三部分，依序執行 problem identification → method development → experiment design。
- 從 core scientific paper 開始，沿 citation graph 讀取相關文獻，並以跨論文 entity-centric knowledge store 尋找概念交叉點。
- Problem Identification prompt 要求基於 target paper、related papers、entities，提出一個 original、clear、feasible、relevant、significant 的新 research problem。
- 將 problem、method、experiment design 分別交由五項評估標準，使用多個 ReviewingAgents 迭代回饋；標準由人類研究者的評分樣本誘導。
- 以 300 篇 core papers、多學科研究資料，使用 10 名有至少三篇論文的研究者進行人類評估；並比較 entity／reference retrieval 消融。
- 研究報告迭代 refinement 約三輪後提升趨於飽和；作者指出其知識庫只從有限論文標題／摘要抽取 entities，且 15 個 ReviewingAgents 的五項標準仍不能涵蓋所有學科的全部評估視角；研究想法仍需實驗驗證。

**對理火的影響：**

1. 「先定義新問題，再設計方法與實驗，並以多個 AI reviewer 迭代修正」已有同行評審先行系統；理火不得把 problem identification + multi-agent review + iterative refinement 整體當作新穎性。
2. ResearchAgent 的 problem identification 以一篇 core paper 為焦點，輸出一個新 research problem；其公開 prompt 未明示將同一輸入拆成多個互斥／替代的 question-framing families，也未明示 Post-R2 uniqueness/plurality audit。
3. 但它確實能跨領域引入新 entities，並透過問題生成與 reviewer feedback 改變研究方向；理火若宣稱跨框架重構問題，必須證明不是 ResearchAgent 的 problem generation／review refinement 的另一種實例。
4. ResearchAgent 的評估標準包括 problem originality、relevance、feasibility、significance；這些是問題品質評估，不等於對問題前提族做分類、相容性審查及跨族招募。
5. 後續 benchmark 應將 ResearchAgent 加入問題生成 baseline，並將「問題品質提升」與「問題框架多元覆蓋」分開測量。

### 7.16 Hu et al. (2024)｜Nova：迭代規劃與搜尋以提高研究想法新穎性／多樣性

arXiv full paper: `https://arxiv.org/abs/2410.14255`  
PDF: `https://arxiv.org/pdf/2410.14255`  
版本：arXiv preprint v2（2024-10-27）；本輪以全文預印本核對，非同行評審發表狀態聲明。

**方法與先行技術：**

- 從 seed paper 產生 15 個初始 idea，結合 10 種科學發現理論／方法。
- 其中明確包含 Define New Scientific Problems：識別理論異常、探索理論邊界與適用範圍、跨學科整合、重訪被忽略的歷史問題。
- 另含 Propose New Hypotheses、Explore Limitations、Abstract General Laws、Construct/Modify Theoretical Models、Design Critical Experiments、Explain Anomalies、Evaluate Competing Theories、Scientific Paradigm Shift。
- 其中第 8 項要求 revisiting basic assumptions、developing auxiliary hypotheses、exploring new explanatory frameworks、integrating multidisciplinary perspectives；第 9 項要求比較競爭理論的解釋力、預測力、簡潔性及經驗適切性。
- 每輪由 LLM 規劃新知識檢索，再產生新 idea；每個 idea 每輪產生 10 個候選，self-reflection 後保留 3 個；三輪後由 405 個 seed ideas 聚類成 100 個 final ideas。
- 以 170 篇 seed papers 比較 AI-Researcher、AI-Scientist、ResearchAgent；使用 Swiss Tournament ranking、embedding-based novelty／duplicate 指標及 10 名專家的人類評估。
- 作者報告 unique novel ideas 為無 iterative planning baseline 的 3.4 倍，top-rated ideas 至少 2.5 倍；human evaluation 中 Nova 產生 37.5% top-four overall-quality ideas。

**對理火的影響：**

1. 這是直接涉及「重新定義問題、探索理論邊界、重訪假設、提出新解釋框架、評估競爭理論」的先行研究；QPF 不得把上述一般方法本身宣稱為原創。
2. Nova 以科學發現理論提示生成多個 research ideas，並透過規劃搜尋外部知識提高 novelty／diversity；它不只是普通多路徑 CoT。這比一般 idea generation baseline 更接近理火跨框架探索。
3. 但其目標是從 seed paper 提出新 research ideas，未明示將一個既定 user question 的替代語義框架作為獨立型別，也未明示區分 Question Premise Family 與該框架內 factual premises。
4. 其迭代在三輪後新 idea 增量趨緩，且沒有 reward function 來評估 planning/search quality；作者也指出這些限制。理火如採更複雜的 Post-R2／R3+ 競爭，必須證明其邊際效益與成本優於簡單迭代規劃。
5. Nova 的 novelty／diversity 以 embedding similarity 與 Swiss Tournament 等指標衡量，不能直接證明「不同問題前提族」的語義正交性或實質差異；理火應避免以文字差異當作 QPF 多樣性。

**對 QPF 的關鍵風險：** Nova 的科學發現方法表已包括「新問題定義」「基本假設重訪」「新解釋框架」「競爭理論評估」；這些在概念層與 QPF 的目的高度相鄰。理火只有在提出可操作的分類層級、同題多框架審查、與 factual premises 分型，以及可重現的跨框架招募規則後，才可能形成可檢驗的差異。

### 7.17 ResearchAgent／Nova 與 QPF 的邊界整理

| 面向 | ResearchAgent | Nova | LIHUO QPF 候選差異 |
|---|---|---|---|
| 問題生成 | 從 core paper 產生新 research problem | 依科學發現理論提出新問題與 idea | 對同一既定問題生成多個不同 question framings |
| 前提重審 | 以文獻與跨域 entities 啟發新問題 | 明確重訪假設、異常與新解釋框架 | 把問題框架本身作為獨立型別，與框架內 factual premises 分開 |
| 多樣性 | 多 reviewer 迭代 refinement | 15 seed ideas、多輪規劃搜尋、聚類 | 不是只增加 idea 數量，而是辨識不同的問題語義家族 |
| 競爭 | reviewer criteria 評估 problem/method/experiment | novelty/quality tournament、idea selection | R2 後強制審查初始框架是否唯一，對替代框架跨族招募 |
| 證據 | citation graph、entity store、references | iterative retrieval of recent papers | 每個 factual premise 的支持／反駁／未知與來源品質獨立追溯 |
| 終止 | refinement 約三輪趨於飽和 | 三輪後新 idea 增量趨緩 | 以 premise-family coverage／marginal value 決定閉合、重開或 structured non-closure |

**目前差異定位應由「提出新問題」收斂為「對一個既定問題的解讀本身做明確、可審計的多框架分解與唯一性審查」。** 這仍是待證研究假說，不是已成立原創性結論。


### 7.18 Kobalczyk et al. (2025)｜Active Task Disambiguation with LLMs

ICLR 2025 official paper: `https://proceedings.iclr.cc/paper_files/paper/2025/hash/5e07476b6bd2497e1fbd11b8f0b2de3c-Abstract-Conference.html`  
Full paper PDF: `https://openreview.net/pdf?id=JAMxRSXLFz`  
arXiv: `2502.04485`

**方法與正式定義：**

- 把問題規格 (S=(R,C)) 分成要求集合 R 與上下文 C；若滿足 R 的解集合 H 大於真正可接受解集合 H*，則定義 task ambiguity。
- 代理透過向人類／oracle 提問 (q^t)，取得回答 (a^t)，更新 (S^{t+1}=S^t\cup(q^t,a^t))，逐步縮小相容解集合。
- 用 Bayesian Experimental Design 的 Expected Information Gain (EIG) 選擇最有資訊量的澄清問題。
- 不直接在 question wording space 裡猜最好的問題，而是先取樣 solution space，再看哪些問題能最好區分候選解。
- 實驗涵蓋 20 Questions 動物猜謎及 code generation；比較 implicit question generation、implicit-ToT、EIG-uniform、EIG-logprobs；使用 GPT-3.5-turbo、GPT-4o-mini、Llama 3 8B／70B 等模型。

**對理火的影響：**

1. 「辨認問題存在多個可行解／多種意圖，並主動消除歧義」已有形式化理論與 ICLR 2025 方法。
2. 它把 task ambiguity 定義為 solution set 過大，透過人類回答逐步縮小；QPF 若是對問題語義框架的自主分類及替代框架探索，層級不同，但需證明不是同一 ambiguity／task elicitation 問題的另一種實作。
3. Active Task Disambiguation 明確區分 model uncertainty 與 task ambiguity；這一點理火必須繼承，不能把模型自己產生多種答案的熵直接當成問題本身有多義。
4. 它假設 oracle 回答可信且能提供資訊；作者承認人類可能答錯或回答 I don't know，並把此視為未建模雜訊。理火若使用使用者澄清，須把人類回答的來源、可靠度及衝突保留。
5. 其目標是用澄清問題縮小解集合，不是讓不同問題框架長期並存；若理火主張多態終止／structured non-closure，應與其單一目標解集合收斂設計作對照。

### 7.19 Wang & Blanco (2025)｜Identifying and Answering Questions with False Assumptions

EMNLP 2025 official page: `https://aclanthology.org/2025.emnlp-main.1228/`  
Full PDF: `https://aclanthology.org/2025.emnlp-main.1228.pdf`  
DOI：`10.18653/v1/2025.emnlp-main.1228`

**方法與先行技術：**

- 將問題轉成 statement，再從問題生成明示／隱含 atomic assumptions。
- 以外部 evidence 驗證每個 assumption，最後用 conjunction 判斷是否存在 false assumption；逐項指出錯誤前提，提供可解釋回答。
- 三個資料集：(QA)² 602 題、CREPE 8,444 題、FalseQA 4,730 題；五個 LLM 評估。
- 作者指出 false assumption identification 不能簡化為普通 fact verification：問題可能含有真實事實，但其隱含關係／概念假設錯誤。
- 平均每題生成 4.7 個 atomic assumptions；其生成 precision 接近 0.95–0.98，但作者無法計算 recall，因為完整 assumption 清單不易界定。
- 錯誤分析顯示 evidence retrieval 不相關、label ambiguity、commonsense／domain knowledge 等都會造成 false positives／false negatives；額外檢索及 atomic generation／validation 會增加 tokens 與 queries。

**對理火的影響：**

1. 把問題中的隱含假設拆成 atomic assumptions、逐項驗證並指出 false assumptions，已是明確先行技術。
2. 本文把 false assumptions 定義為提問者的主觀意見／信念／誤解，並與 objective false facts 區分；理火須再分開「提問者的主觀框架」「客觀事實命題」「概念關係錯誤」三者。
3. QPF 若只是將一個問題拆成多個原子前提並做支持／反駁驗證，將與本方法高度重疊；真正候選差異應是生成多個不同的問題解讀框架，且每個框架內再做 atomic factual premise validation。
4. 未找到 evidence 不能直接判為 false；本研究也顯示 retrieval relevance 與 domain knowledge 會影響錯誤率。理火應保留 NOT FOUND／UNKNOWN，不把 evidence absence 當反證。

### 7.20 Rahimi et al. (2026)｜REFRAME：Frame-Breaking Benchmark（摘要／書目核對）

EMNLP 2026 official record: `https://aclanthology.org/2026.emnlp-main.2520/`  
Anthology ID：`2026.emnlp-main.2520`，pp. 57310–57325。

**官方摘要確認：**

- 定義 frame-breaking：問題本身可回答，但正確答案位於候選選項所設的無效框架之外；模型不能只選一個框架內答案，而必須重新框定任務。
- 建立 150 個 scenarios，每個 scenario 配對同一 frame-breaking constraint 的 direct knowledge probe，用以區分模型「知道」與「實際部署」。
- 評估九個 frontier LLM；zero-shot 下存在顯著 knowledge-deployment gap，針對性 reasoning prompt 只能部分縮小差距；人類標註者較容易發現 constraint 並重構問題。

**對理火的影響：**

1. 「正確答案在既有 framing 之外，模型必須 frame-break」已成為獨立研究問題及 benchmark；理火不得把 frame-breaking 本身當成新發現。
2. REFRAME 主要測模型能否在給定場景中識別限制並跳出錯誤候選框架；它不是一套完整的多 QPF 生成、分類、競爭與證據審計系統。
3. 理火若主張 Post-R2 QPF plurality audit，應將 REFRAME 類 frame-breaking 情境納入測試，測量系統能否主動產生可行的框架外解，而不只是拒絕錯誤選項。
4. 本輪 ACL 官方全文端點無法讀取，故只記摘要／書目核對；不虛稱全文審查。

### 7.21 Zhang et al. (2026)｜Same Task, Different Statement：任務保持的表述重構

arXiv full text: `https://arxiv.org/abs/2611.14997`  
PDF mirror used for full-text reading: `https://borowiecki.dev/pdf/2611.14997`  
arXiv v1 date：2026-11-11；本輪以 v1 預印本全文核對，非同行評審發表狀態聲明。

**方法與結果：**

- 明確定義 legal reformulation：必須保留語義、事實、假設、約束、目標、答案介面與正確答案集合，不可洩漏答案。
- 三類 reformulation：Decomposition（顯化子目標）、Typed Reformulation（轉換解題框架）、Concept Reduction（刪除表面敘事、凸顯結構）。
- 1,064 train + 1,064 held-out test，八個 math／logic／code benchmarks，八個 LLM；所有變體使用同一 zero-shot CoT solver prompt。
- 三階段 task-preservation audit：規則檢查、獨立 LLM 語義漂移審查、人類審查；240 個 train 候選雙標 raw agreement 95%、Cohen's κ=0.72。
- 作者報告 oracle selection 平均 +27.6%；held-out active selection 對選擇改寫的子集 +11.0%，盲目改寫在相近覆蓋率下 -5.6%。無單一 reformulation family 對所有任務都有效。
- 研究指出不同 problem type 對不同 reformulation family 的適配不同；其 selection rule 在部分任務上轉移成功，但跨新領域泛化仍未證明。

**對理火的影響：**

1. 「同一問題可以用不同解題框架重新表述」及「依任務類型選擇 reformulation」已有 2026 研究；理火不能把 typed reformulation 或 problem representation change 單獨主張為新穎。
2. 本文刻意保持原任務及答案集合不變；QPF 若要代表 materially different question interpretations，必須明示它不是合法等價改寫，而是多個語義上不同、各自需要事實前提及證據判斷的候選問題框架。
3. 這產生一條重要治理界線：
   - TASK-PRESERVING REFORMULATION：同一任務、同一正確答案集合，只改表述／解題框架。
   - TASK-CHANGING / FRAME-ALTERNATIVE：改變問題所指的對象、關係、目的或假設，形成不同但可競爭的問題解讀。
   理火 QPF 只有在第二類有明確、可審計的語義差異時，才可能超出一般 reformulation。
4. 若系統把 task-changing frame 偽裝成同一任務的 rewrite，會造成 task drift；若把 task-preserving reformulation 誤判成另一 QPF，會人為放大 premise diversity。必須分開評估。
5. 本文的 task-preservation audit 可直接作為理火 benchmark 的一條 control：對每個候選變體判斷是 equivalent rewrite、materially different QPF、unsupported/invalid frame，並保留不確定標籤。

### 7.22 問題框架相關先行研究的總體定位

目前已確認至少四種不同問題，不能混稱為同一個「前提多元」：

| 問題類型 | 代表研究 | 實際目標 | QPF 的候選差異 |
|---|---|---|---|
| Task ambiguity / elicitation | Active Task Disambiguation | 提問以縮小相容解集合，對齊人類意圖 | 自主產生多個語義框架並做 Post-R2 唯一性審查 |
| False assumptions / atomic premises | Wang & Blanco 2025 | 拆解並驗證提問中的原子隱含假設 | 將不同 question framing 與每個 framing 內的 factual premises 分型 |
| Frame-breaking | REFRAME 2026 | 跳出候選答案所設的錯誤框架 | 生成、比較多個可行替代 QPF，而非只偵測單一 invalid frame |
| Task-preserving reformulation | Zhang et al. 2026 | 保持同一任務及答案集合，改寫表述／解題框架 | 明確標記 task-preserving rewrite 與 task-changing QPF 的差別 |

**因此，QPF 的操作定義必須回答：它究竟是在「同一任務內換一種表示」，還是在「對原始問題提出另一種語義解讀」？** 兩者不可混用；它們需要不同的合法性審查、資料標註、基準答案與成功指標。


### 7.23 Zhao et al. (2024)｜I Could've Asked That：COULDASK 問題重構基準

EMNLP 2024 official full paper: `https://aclanthology.org/2024.emnlp-main.242/`  
Full PDF: `https://aclanthology.org/2024.emnlp-main.242.pdf`

**任務與標註：**

- 給定文件與使用者問題，先判斷問題是否可由文件回答；若不可回答，重構成仍與原問題相關、且文件可回答的新問題。
- 作者以 presupposition errors 描述問題中的假設與文件矛盾或無法驗證的情形。
- 從 100 個人類重構例子歸納四種策略：Correct（修正矛盾前提）、Generalize（退回較一般事件）、Nearest Match（尋找最接近且可回答的問題）、Specify（補足可驗證限定）。
- COULDASK 六個資料集合計 4,332 題（SQuADv2、QA²、BanditQA、BBC、Reddit、Yelp），含多種自然／合成問題來源與文件領域。
- 成功重構須同時符合 answerability 與 relevance；沒有單一 gold rewrite，採 reference-free 評估。
- 作者報告 GPT-4 reformulation success 約 26%，Llama2-7B 約 12%；失敗案例中 62% 只是重述或重複原問題。global edits 比 local edits 更難。

**對理火的影響：**

1. 問題中 presupposition errors 的修正、一般化、nearest-match 與 specify 已有清楚策略分類；理火不能把這些策略單獨宣稱為 QPF 原創。
2. COULDASK 的目標是找一個仍與使用者意圖相關、又可由指定文件回答的 reformulation；它不是對同一問題產生多個長期並存的語義框架，也不是跨框架比較其真實性。
3. 其 reference-free evaluation 認知到同一問題可能有多個 equally good rewrites；理火若以單一 canonical answer／gold frame 作唯一標準，可能錯誤壓扁合法替代框架。
4. COULDASK 可作「問題前提錯誤／文件不可回答」的基準集，但必須另加 QPF 標註層，區分修正原框架、退回一般問題、nearest match、真正替代問題框架。

### 7.24 Li et al. (2025)｜DRS：Deep Question Reformulation with Structured Output

ACL Findings 2025 full paper: `https://aclanthology.org/2025.findings-acl.666/`  
Full PDF: `https://aclanthology.org/2025.findings-acl.666.pdf`

**方法：**

- 針對文件中不可回答但使用者原意可推測的問題，先抽取 entity，再分類 subject／predicate／object。
- 用 DFS 搜尋 entity combinations，生成 statement，再由 statement 生成候選問題。
- 候選問題經兩階段重評：先判斷文件 answerability，再按 entity overlap score 排序，以兼顧可回答性與原始意圖保留。
- 六個資料集、四種模型；作者報告 GPT-3.5 reformulation accuracy 由 23.03% 提升至 70.42%，Gemma2-9B 由 26.35% 提升至 56.75%。
- 作者指出仍需多次文件掃描，成本較高；六個資料集未涵蓋特定專業領域。

**對理火的影響：**

1. 多候選問題生成、結構化 entity combinations、DFS 搜尋、answerability 評估與 candidate selection 已有明確先行方法。
2. DRS 保留原問題核心 entities／intent，主要把不可回答問題改寫成文件可回答問題；它不是對「原始問題本身的多種語義理解」作完整 taxonomy。
3. QPF 如要區別，不能只是 DFS 產生更多候選問句；必須區分哪些候選仍是同一問題的 intent-preserving reformulation，哪些已構成 task-changing frame alternative。
4. DRS 的 entity-overlap 作為意圖保留 proxy 可能不適用於真正替代框架；QPF benchmark 應同時測 semantic relation、task identity、answerability 與 user-intent fit，而非只看詞面 entity overlap。

### 7.25 Shi et al. (2025)｜Ambiguity Detection and Uncertainty Calibration

TrustNLP 2025 official full paper: `https://aclanthology.org/2025.trustnlp-main.4/`  
Full PDF: `https://aclanthology.org/2025.trustnlp-main.4.pdf`

**方法與發現：**

- 先讓 LLM 在 context 下對同一問題產生多個答案，再由 interpreter model 分析回答分布；使用 bootstrapped／shuffled few-shot examples 訓練 Random Forest 判斷問題是否有歧義。
- 在 ASQA、PACIFIC、ABG-CoQA 三個 context-enhanced QA 資料集測試，最高 ambiguity detection accuracy 70.8%。
- 明確區分 denotational uncertainty（問題本身多種指稱／解讀）與 epistemic uncertainty（模型自己不知道、答錯或 hallucinate）。
- 只用 answer entropy 會把模型知識不足／錯誤回答誤判成問題歧義；作者報告 entropy heuristic false-positive rate 32.1%，其方法降至 25.4%。
- 作者明示目前工作不處理 ambiguity disambiguation，只負責偵測；方法依賴較強 LLM 並可能增加 latency。

**對理火的影響：**

1. 多個答案／多路徑的分歧不能直接視為多個 QPF；分歧可能來自模型無知、幻覺或能力不足。
2. QPF 必須有獨立判準判斷「問題本身存在不同解讀」與「模型在同一解讀下不確定」，不能用 output entropy 代替前提族識別。
3. 該研究只做 ambiguity detection，不做 disambiguation；QPF 若做主動框架生成、比較、證據核對及終止選擇，仍可能是不同研究任務，但必須用同一資料集測試 detection baseline。
4. 若系統沒有足夠證據判斷是否為真正的語義歧義，應輸出 UNKNOWN，而非把多樣答案硬分類為多個 QPF。

### 7.26 Li et al. (2025)｜Situation Puzzles with External Reformulation

arXiv full paper: `https://arxiv.org/abs/2503.18394`  
PDF: `https://arxiv.org/pdf/2503.18394`  
版本：v1，2025-03-24，預印本。

**方法與實驗：**

- 針對 situation puzzles 多輪問答後，LLM 容易問過細、重複或相似問題的現象。
- 每五個問題，或模型猜錯後，終止舊 chat session；挑選 Yes > No > Irrelevant 的高優先 Q&A，將其轉成 hints 加回 puzzle description，開啟新 session。
- 五個 puzzle 的小型實驗中，baseline win/loss 2/3，加入 external reformulation 後 4/1；平均提問數 28.6 降至 22.6，猜測次數 2.8 降至 2.4。
- 研究限制：僅五個 puzzle，且是單一類型的 lateral-thinking 任務；結果不能外推到一般法律、科學或開放式研究問題。

**對理火的影響：**

1. 多輪停滯後把既有 Q&A 整理成 hints、重新描述問題並重開對話，已有先行方法。
2. 這與 R3+ 重新招募有功能相鄰，但它主要保存已獲得的 Q&A，並沒有顯式生成／比較多個替代 QPF。
3. 若理火只宣稱「遇到停滯就重述問題、重開一輪」，不具新穎性；若主張「重開前先審查替代問題前提族並建立不同證據路徑」，才有待驗證的差異。

### 7.27 問題重構研究新增分類

| 類型 | 代表研究 | 已有能力 | QPF 必須額外證明 |
|---|---|---|---|
| Presupposition correction / relevant rewrite | COULDASK | Correct、Generalize、Nearest Match、Specify；answerability + relevance | 多個不同問題框架作為獨立候選，而非只輸出一個相關改寫 |
| Entity-constrained reformulation | DRS | DFS entity combinations、statement-to-question、候選排序 | 不只是更多候選問句；須辨認 task-changing frame |
| Ambiguity detection | Shi et al. 2025 | 多答案分布＋分類器辨識歧義，分開 denotational／epistemic uncertainty | 從偵測進一步建立可審計 QPF taxonomy 與 disambiguation／multi-frame output |
| Interactive reformulation | Active Task Disambiguation | 以 EIG 提問，向 oracle 縮小解集合 | 自主建立替代框架、保留多框架並明確處理 oracle 不確定 |
| External reformulation after stagnation | Situation Puzzles 2025 | 利用既有 Q&A hints 重述情境並重開 session | 在重開前識別並比較新的問題前提族，而非只摘要已知 hints |

**關鍵結論：** 現有研究已分別覆蓋 false presupposition correction、unanswerable question reformulation、entity-constrained candidate search、ambiguity detection、active clarification、task-preserving reformulation 及 post-stagnation external reformulation。理火 QPF 的可檢驗差異不能以其中任一通用功能定義；必須精確落在「task-changing alternative frames 作為獨立 typed objects，並在 R2 後接受唯一性／多元性審查，按證據資格跨框架招募與保留多態結論」的完整流程。

## 6. 權利及附件：本輪只登記、不擴張

依 Fireseed 專項來源清冊，目前可確認的工作界線為：

- Fireseed Baby V0.1.1 舊版授權，不能自動延伸到 LIHUOOS V1.5.2 或 Fireseed V0.2.1 新套件。
- V0.2.1 權利範圍仍 RIGHTS_SCOPE_UNKNOWN / HOLD；須由人類授權人明確釐清產品身份及授權範圍。
- ZIP sidecar 的 SHA256 字串不是對實際 ZIP 二進位重新計算的證據。
- QUESTION 01 原始雙語題卡圖像未嵌入 V3 Markdown；不能宣稱原圖已隨文件交付。
- Structural Philosophy 的 CC BY 4.0 授權只及於授權文件明確識別的作品，不推及 V3 或 Fireseed。

本輪未下載、解壓或重新計算任何 ZIP 二進位；未做權利人身份或第三方權利鏈認定。上述均保持 HOLD／UNKNOWN，不以公開可下載推定可改作或再散布。

## 7. 本批結論與下一批工作

**本批結論：PARTIAL PASS（書目身份核對）／FORMULA OPERATIONALIZATION OPEN／HISTORICAL PROVENANCE OPEN／HIGH-PRIORITY SHELDON + QUESTION-FRAMING PRIOR-ART OVERLAP／RIGHTS HOLD。**

本輪外部研究覆蓋：十六篇研究全文（Problem Drift、MAD Strategy、ToT、MOOSE-Chem2、ResearchBench、HypoGeniC、TruthHypo、ResearchAgent、Nova、Active Task Disambiguation、False Assumptions、Same Task Different Statement、COULDASK、DRS、Ambiguity Detection、Situation Puzzle Reformulation）、一篇 2025 TTS survey 全文、SHELDON 公開頁／README／核心程式碼審查，以及 REFRAME 2026、Ji et al. 2026 TTS survey 的正式書目／摘要核對（兩篇全文仍 OPEN）。

下一批優先順序：

1. **SHELDON 正文與附錄全文核驗**，把 hypothesis regions、observation regions、evidence verdicts、explore／comparative analysis／exploit 與 LIHUO QPF、Post-R2、R3+ 做同一問題集盲標對照；另取得 REFRAME 2026 正文。
2. 進一步核對 DRS、CouldAsk、Situation-Puzzle External Reformulation、QuestBench 與其他問題重構／澄清研究，查明「假說族」「原子事實前提」「任務歧義」「等價改寫」與「替代問題前提族」的實質邊界。
3. 對 L4-F05 至 L4-F19 建立符號、量尺、估計器、可識別性與反例逐項表；未操作化者維持候選／工作方程。
4. 全文閱讀尚餘外部文獻，特別是 2026 REFRAME、Ji et al. TTS survey 及其他 problem-framing 研究；建立「主張—原文段落—支持程度—限制」矩陣。
5. 追溯 PART A–G 歷史來源與原始 commit/blob，辨識合訂本是否有內容差異或僅原文保全。
6. 另行處理 Fireseed V0.2.1 權利澄清與附件二進位核驗；未有新證據前不改 HOLD。

**未完成事項不因本報告而結案；未變更 V3 原典、MAIN、Current Pointer、授權或任何外部發布狀態。**
