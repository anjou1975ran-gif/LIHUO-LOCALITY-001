# ISSUE #111｜V3 歷史公式來源與版本法位補充核驗 V0.4

**日期：** 2026-12-19  
**性質：** INTERNAL EDITORIAL SOURCE AUDIT / READ-ONLY PROVENANCE CHECK  
**範圍：** L2-F01–F05｜生成動力學主鏈、PATH、Reaction Body、Closure Gravity  
**狀態：** PARTIAL / HISTORICAL TEXTUAL LINEAGE LOCATED / EXACT FIRST-USE DATES PARTIAL / MATHEMATICAL OR MECHANISTIC VALIDATION NOT CLAIMED

---

## 0. 與前版的關係

本文件承接 V0.1（V4.0／V1.0／V2.0 歷史公式表及版本同一性）、V0.2（L1-F01–F09 原典定位）、V0.3（L2-F06／F07 及 SDE 來源），本輪只處理 L2-F01–F05。

原則：公式表列出的短式、早期理論文件中的定義、後續整理本中的重新命名，以及現行型別文件中的限制，必須分層記錄。某一概念有早期來源，不代表 V4.0 的精確英文短式已在同一份早期文件逐字出現。

## 1. 固定來源與版本身分

| 材料 | Git Blob | 本輪用途 |
|---|---|---|
| V4.0《理火理論總集》 | `dd20ff509ebcdedb140ff712e2aeadb8aa85ddbd` | Appendix C L2-F01–F05 登記式與法位 |
| V1.0 完整合訂本 | `0c8d7ebd1844e7d5c26c1f3b64e35733307c2613` | 2.0 生成動力學段落及定義性文字 |
| 《理火2.0：生成动力学》二十輪總報告 | `14555229b630aee9bbf563db23b52cc87516e5c9` | CG 會議脈絡、歷史主張強度及 PRE-EXPERIMENTAL 法位 |
| AI 黑箱論 V0.7 | `84b1f5c9a587c4e10aad2dc3ef39d46cd5f54d22` | PATH、Reaction Body、CG 的多輪修訂及定義演化 |
| Reaction Body Core v1.0 | `b768e0fbce1d537e4d7ebb0549620c44c8495308` | 反應體早期核心定義、時間持續性、可檢驗條件 |
| 《從反應體角度重解 PATH 理論》 | `d99fb2dc36eeda9ecdc3cdc7dbf34df8584d10ac` | PATH 與 Reaction Body 的早期重新解釋 |
| 《SAC × PATH × Reaction Body 工程架構圖》 | `fa1ff8775f8fb9675cc1715ea7360c1c4c72004b` | 工程接口語境，不能當成實際部署證據 |
| 生成動力學前段補充 V1.0-RECONSTRUCTED | `5ab7ee8e84dfea671fe6c823f7b11247d25b9f83` | 前 PATH 形成範圍鎖及後段來源分工 |
| LIHUOOS V1.2.3 | `65fbf3ca9d3e1fef2af07d35cebb4574f5297116` | 後續型別修正及 SDE／CG 限制參照 |

Git Blob 是 Git 物件識別碼，不是 SHA-256。文件自載日期、歷史形成時間、合訂時間與 Git 物件身分不可混為一談。

## 2. L2-F01｜Chaos → WORLD → Attention → PATH → Reaction Body → Closure Gravity → Manifestation

### 2.1 公式登記與歷史主張

V4.0 Appendix C 第 1017 行將此鏈列為 `GENERATIVE_CHAIN`，說明為「生成動力學本體主鏈」。V1.0 合訂本 PART II 亦以這條鏈概括 2.0 生成動力學。

二十輪 CG Phase Report 的主線並不是一開始就以這條完整鏈作為經驗證機制；它記錄會議從「是否必須完成」、CG、Freeze Delay、Structured Non-Closure、Closure Legitimacy 等問題逐步形成生成動力學研究框架，並自標 `PRE-EXPERIMENTAL FRAMEWORK STABILIZED`。

### 2.2 前後段來源不可合併成單一原件

2026-10-28 的生成動力學前段補充明確只涵蓋：

`STRUCTURAL PHILOSOPHY → SOLUTION SPACE → CONSTRAINT INJECTION → TERRAIN → PROTO-STRUCTURES → STRUCTURAL COST / COUNTERFORCE → STABILIZATION / DISSIPATION → PATH FORMATION`

同一文件明確排除 Reaction Body、Closure Gravity、Hallucination Dynamics、SDE 及 Post-PATH competition，並指定後段回接 CG 二十輪會議及相關原件。

因此，L2-F01 是後來的整合性生成鏈／主鏈摘要；不能把前段補充、CG 會議與後段文件說成同一份原始文件在同一時間完整提出全部環節。

### 2.3 暫定法位

`GENERATIVE_CHAIN_REGISTERED / MULTI-SOURCE_HISTORICAL_LINEAGE / NOT_A_RUNTIME_ORDER`

各節點有來源材料與後續整合文本；精確箭頭順序的最早首次出現位置仍未完成定位。V1.2.3 及 V2.0 C25 的後續型別修訂亦明示概念鏈不能直接當成固定 Runtime pipeline。

## 3. L2-F02｜WORLD → Attention → PATH

V4.0 Appendix C 第 1018 行將其列為 `GENERATIVE_CHAIN`，並稱為「存在域 → 局部可見 → 展開方向」的最小生成三角。

V4.0 同一章節對 Attention 的功能性描述，是決定哪些關係、位置、概念與 PATH 取得生成亮度；並將 Transformer 改變「哪些可能性被看見」標記為理論假說，而非既定神經科學結論。PATH 的存在、可見性、資格及輸出權亦被明確分離。

目前可核對的是三者在理火 2.0／3.0 整理中的功能分工：WORLD 為存在域，Attention 為局部可見／顯著性，PATH 為可展開方向。它們不是已直接觀察到的三個內部模組，也不是已證實的單向神經執行序列。

**暫定法位：** `FUNCTIONAL_GENERATIVE_CHAIN / EARLY_CONCEPTUAL_SUPPORT / EXACT_FIRST_FORMULATION_PARTIAL`。

## 4. L2-F03｜PATH = possible futures of relationships

### 4.1 原典與早期措辭

V4.0 Appendix C 第 1019 行列出 `PATH = possible futures of relationships`，法位為 `FORMAL_COMPRESSION`。

AI 黑箱論 V0.7 的早期 PATH 定義並非只有一種措辭：

- 第 2239 行：PATH 是在特定宣告與結構下，仍可展開的意義閉合路線。
- 第 6064–6078 行附近：PATH 是在某組前提下仍可走的解釋路徑，且不是答案，而是答案出現前仍可能成立的方向。
- 其後版本將 PATH 重新整理為「可能關係未來」的更短表述。

這些文字有明確語義承接，但本輪尚未在上述早期段落找到 V4.0 英文短式的逐字首次出現位置。

### 4.2 必須保留的現行區分

後續 LIHUOOS 型別文件已把 PATH、PATH_SPACE、PATH_STATE 分開；PATH 不是 feasible region，也不能把 PATH existence、visibility、qualification、output right 混為一談。

因此，V4.0 的短式是概念壓縮，不是可直接計算的「未來關係集合」或機率分布。

**暫定法位：** `FORMAL_COMPRESSION / SEMANTIC_ANCESTOR_LOCATED / EXACT_ENGLISH_FIRST_USE_UNRESOLVED`。

## 5. L2-F04｜Reaction Body = structural motion among PATHs

### 5.1 早期核心定義並不完全同形

V4.0 Appendix C 第 1020 行將此式列為 `FORMAL_COMPRESSION`，並說明反應體不是答案集合，而是 PATH 間的結構運動。

Reaction Body Core v1.0 的核心定義是：在約束條件下顯影的 PATH，於時間中維持內洽並持續消解不穩定因素所形成的動態結構；其核心分工為 PATH 定義可存在性，Reaction Body 定義可持續性。該文件另提出時間穩定性、自洽性、不穩定消解能力及三項可檢驗條件。

AI 黑箱論 V0.7 的後續修訂則從「戰爭」隱喻逐步轉向「動態閉合場／動態關係場」，並在後續段落以多組前提、多個概念群、多條 PATH 的競爭與裁決來描述反應體。

因此，V4.0 的「structural motion among PATHs」是後來的簡短整合描述；早期 Reaction Body Core 的「跨時間持續性」與 V0.7 後期的「PATH 間動態關係場」屬於不同形成層次，不應把它們當作同一原句。

### 5.2 重要邊界

早期 Reaction Body Core v1.0 曾將 LLM 描述為 Reaction Body 的語言投影器，並提出更換 LLM 不應影響結構本體的測試想法。這些是當時理論模型及可檢驗主張，不是已經完成的實驗結果，也不證明實際系統中存在獨立於模型的反應體實體。

**暫定法位：** `FORMAL_COMPRESSION / MULTI_STAGE_DEFINITION_LINEAGE_LOCATED / EMPIRICAL_TEST_RESULTS_NOT_VERIFIED`。

## 6. L2-F05｜Closure Gravity = convergence pressure

### 6.1 歷史語義

V4.0 Appendix C 第 1021 行將 CG 列為 `FORMAL_COMPRESSION`，簡寫為 `Closure Gravity = convergence pressure`。

AI 黑箱論 V0.7 的不同階段使用過「完成感重力」「完成壓力」及「推動閉合」等表述；V0.7 第 2287 行附近明確將 CG 說成完成感重力，並將其功能描述為推動閉合；第 6154 行附近則直接寫為「CG = 完成壓力」，並說明它使系統傾向將未完成狀態收束為完整答案。

二十輪 CG Phase Report 對 CG 的歷史主張更強，稱其「基本成立」，並以提前總結、提前解釋、提前閉環、completion instinct、forced helpfulness 等現象作為當時的觀察描述，另以「低熵穩定凍結路徑」解釋。該報告自標 PRE-EXPERIMENTAL FRAMEWORK STABILIZED；這不是已完成受控實驗或普遍因果定律的證明。

### 6.2 後續型別修正

LIHUOOS V1.2.3 及後續生成動力學文件將 CG 收窄為方向性收斂描述，不等於智能、真理、資格或合法性，也不自動代表獨立物理力量或可直接讀取的 hidden state。PART G 對效應大小、因果權重及跨模型普遍性另有 HOLD。

因此，早期「CG 基本成立」是歷史研究階段的主張，後期「效應大小／因果權重 HOLD」是後續證據法位收緊；兩者不能被簡化為「已證明」或「完全不存在」其中之一。

**暫定法位：** `FORMAL_COMPRESSION / HISTORICAL_FUNCTIONAL_HYPOTHESIS / CAUSAL_MAGNITUDE_AND_GENERALITY_HOLD`。

## 7. L2-F01–F05 總表

| ID | V4.0 公式法位 | 已定位來源 | 未閉合事項 |
|---|---|---|---|
| L2-F01 | GENERATIVE_CHAIN | V1.0 2.0 主鏈、CG 二十輪會議、前段補充及後段來源分工 | 完整箭頭鏈最早首次出現位置；不可當 Runtime order |
| L2-F02 | GENERATIVE_CHAIN | WORLD／Attention／PATH 功能描述與 V4.0 章節 | 精確三角式首次出現位置；不可當已觀察內部模組 |
| L2-F03 | FORMAL_COMPRESSION | V0.7 PATH 可能路徑／解釋路線定義 | V4.0 英文短式首次出現位置；數值／集合操作化 |
| L2-F04 | FORMAL_COMPRESSION | Reaction Body Core v1.0、V0.7 多階段修訂 | 精確英文短式首次出現位置；早期持續性模型與後期 PATH 動態場的測試連接 |
| L2-F05 | FORMAL_COMPRESSION | V0.7 完成感重力／完成壓力、CG 二十輪報告 | CG 效應大小、因果識別、跨模型普遍性及獨立狀態證據 |

## 8. 本輪結論

1. L2-F01–F05 均有可回讀的歷史語義來源或後續整合文本，但 V4.0 的每一條短式不能因此被說成早期原件逐字原式。
2. PATH 的早期定義、Reaction Body 的早期持續性模型與後期多 PATH 動態場、CG 的完成感重力／完成壓力，均存在版本演化；應保留演化，不把後期術語倒灌到早期原文。
3. CG 二十輪報告的「基本成立」屬 PRE-EXPERIMENTAL 歷史法位；不得冒充受控實驗已證明。
4. C25 是概念地形圖／生成鏈，不是固定 Runtime pipeline；L2-F01–F05 亦不得被直接提升為神經機制或數值定律。
5. 本輪完成的是文本 lineage 與法位分層，不是 L2 全部公式、推導及實證的最終審計。

**狀態：** L2-F01–F05 HISTORICAL SEMANTIC LINEAGE LOCATED / EXACT FIRST-USE PARTIAL / CURRENT TYPE BOUNDARIES PRESERVED / MATHEMATICAL AND EMPIRICAL VALIDATION NOT CLAIMED.

---

## 9. 下一批工作

- L3-F01–F14：逐項回到場性智能論原件，分離原文命題、形式壓縮、生成鏈、候選形式及邊界式。
- L4-F01–F23：回到量子態理火原件，逐項核對候選式、工作方程、物理類比與明確 HOLD。
- 回讀 V3 中文原典 PART E、PART G 及歷史快照，補足全卷覆蓋與反證映射。
- 對已建立的 127 篇中文觀點文章做來源回讀、論點完整性、反例、措辭強度與交叉重複審查。

**本文件為內部來源審計紀錄，不是對外發表稿、數學證明或理論正式批准。**
