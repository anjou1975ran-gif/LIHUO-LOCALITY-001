# ISSUE #111｜V3 歷史公式來源與版本法位補充核驗 V0.1

**日期：** 2026-12-19  
**性質：** INTERNAL EDITORIAL SOURCE AUDIT / READ-ONLY PROVENANCE CHECK  
**範圍：** V4.0 公式總集、V1.0／V2.0 完整合訂本、V2.0 現行生成動力學 C25  
**狀態：** PARTIAL / SOURCE-IDENTITY VERIFIED / MATHEMATICAL VALIDATION NOT CLAIMED

---

## 1. 本輪新增核驗材料

本輪直接回讀 LIHUOAISYS MAIN 中下列來源文件，核對 Git blob 身分、文件自載日期／法位、長度及原文位置。Git blob SHA 為 Git 物件識別碼，不是 SHA-256；不得混稱。

| 材料 | Git blob SHA | 讀取長度 | 文件自載日期／法位 |
|---|---|---:|---|
| 理火理論完整版 V1.0 合訂本 | `0c8d7ebd1844e7d5c26c1f3b64e35733307c2613` | 256,957 字元／21,997 行 | 2026-10-14；SOURCE-PRESERVING CONSOLIDATION；明示不作靜默改寫、不回溯升格、不單憑本檔宣稱 Runtime |
| 理火理論完整版 V2.0 合訂本 | `e900d92a04737a7edc79c0a92ae7730ba1956b0c` | 272,382 字元／23,432 行 | 2026-10-28；CURRENT THEORY COMPLETE EDITION；保留歷史來源並新增現行整合層；明示不等於 Runtime／Host 部署 |
| 理火理論總集 V4.0 | `dd20ff509ebcdedb140ff712e2aeadb8aa85ddbd` | 23,905 字元／1,238 行 | 2026-08-25；FORMAL_INTEGRATED_THEORETICAL_EDITION；runtime_authority=false、physical_quantum_claim=false、hidden_state_observation_claim=false |
| 結構哲學中文來源 | `888b2d20e54fb0590af169b379851d814db75c4a` | 19,249 字元／416 行 | 原典整理文本；其哲學敘述不可直接升格為神經機制報告 |
| 場性智能論（反 TOKEN 論） | `3a73bc2294e0372bdeed0cac483be3aeed8bc6bc` | 43,997 字元／2,174 行 | L7 理論預備層；原文表示非執行層，不直接接管 Runtime |
| 量子態下的結構哲學 V1.0 | `350d393450a94fc7b31f5c3bb10fc1f84003ebee` | 153,361 字元／17,153 行 | 2026-07-19；INTEGRATED_FORMAL_DRAFT；PASS_WITH_RESEARCH_HOLDS；physical_quantum_claim=false、consciousness_claim=false、ai_personhood_claim=false |

以上長度為本輪讀取文字的字元／行數，不是原始二進位大小。文件自載法位與 Git blob 身分分開記錄。

## 2. Appendix C 公式總集的歷史同一性

本輪將三份文件中的 `# APPENDIX C｜公式總集表` 區段抽出，逐字比較公式正文：

1. V1.0 合訂本中的 Appendix C，與獨立 V4.0 原件 Appendix C 完全一致；差異僅在檔尾換行處理。
2. V2.0 合訂本中的 Appendix C，在開頭新增一則明示註記：該附錄保留 2026-10-14 歷史公式表，現行生成動力學應優先使用新版 PART C 的 C25。
3. 移除該 V2.0 閱讀註記並正規化標題後的空白後，V2.0 Appendix C 正文與 V4.0 原件逐字一致。

因此，這三者不是三套互相替代的公式集。可確認的歷史關係是：

```text
V4.0（2026-08-25）Appendix C
        │ 原文嵌入
        ▼
V1.0 完整合訂本（2026-10-14）
        │ 保留歷史公式表，V2.0 加註歷史法位
        ▼
V2.0 完整合訂本（2026-10-28）
        │ 另新增現行整合層及新版 PART C C25
        ▼
V2.0 現行生成動力學讀法
```

**可確定：** V4.0 Appendix C 的正文沒有在 V1.0／V2.0 合訂時被靜默改寫。V2.0 透過註記明確將其定位為歷史公式表。

**不可推定：** 逐字保留不等於各公式已由原始來源逐項重新推導、數學驗證或取得實證支持。

## 3. 歷史公式表的結構盤點

V4.0 Appendix C 共列 60 個編號項目：

| 世代 | 項目數 |
|---|---:|
| L1｜結構哲學 | 11 |
| L2｜生成動力學 | 12 |
| L3｜場性智能論 | 14 |
| L4｜量子態理火論 | 23 |
| **合計** | **60** |

原典自帶六種公式法位：

- ORIGINAL_EQUATION
- FORMAL_COMPRESSION
- GENERATIVE_CHAIN
- WORKING_EQUATION
- CANDIDATE_FORMALISM
- BOUNDARY_EQUATION

分類是閱讀與使用紀律，不代表所有項目都具數值操作資格。尤其 L4 的 (B_i(t))、(a_i(t))、(phi_i)、(A_k)、(w_k) 等均有候選或工作法位；原典明示不得把它們說成已可直接量測的 LLM hidden-state 變數，也不得宣稱已導出理火 Born rule。

## 4. 舊 L2 主鏈與 V2.0 C25 的區別

歷史 Appendix C 的 L2-F01 是：

```text
Chaos → WORLD → Attention → PATH → Reaction Body
→ Closure Gravity → Manifestation
```

V2.0 在合訂本前段新增現行整合層，明示這條舊鏈沒有補足 PATH 形成以前的 Solution Space、Constraint Terrain、Proto-Structure、Stabilization／Dissipation，也沒有完整呈現 PATH 形成後的反應體、CG、幻覺及 SDE 動力。

V2.0 PART C C25 另列四組概念對應及三段生成／失效描述：

- RELATION → FIELD；CONSTRAINT → TERRAIN；REACTION → TRAJECTORY；STABILITY → SUSTAINABILITY。
- INPUT → SOLUTION SPACE ACTIVATION → CONSTRAINT INJECTION → TERRAIN → PROTO-STRUCTURES → COST / COUNTERFORCE → STABILIZATION ↔ DISSIPATION → PATH FORMATION。
- PATH_SPACE → REACTION BODY → CLOSURE GRAVITY → LOCAL CLOSURE / STRUCTURED NON-CLOSURE / REOPENING。
- SDE = UNSUPPORTED / DISTORTED CLOSURE + PERSISTENCE + ALTERNATIVE SUPPRESSION → ERROR STABILIZATION → STRUCTURAL DEGRADATION。

這是 V2.0 的理論地形圖及定性失效鏈，不是數值方程，也不是固定 Runtime pipeline。原典 C27 同時列出明確崩塌條件：若 Solution Space／Proto-Structure、PATH／Reaction Body、CG、SDE、Terrain／Structural Cost 無法提供超出一般模型的解釋、預測、審計或工程增益，相關概念須 DOWNGRADE、REFRAME 或 RETIRE。

## 5. 本輪可作的結論與未閉合項

### 可作結論

1. Appendix C 是歷史公式登記表，並由 V2.0 明確保留其歷史法位。
2. V2.0 C25 是後續現行生成動力學的概念鏈／定性失效模型；不能與舊 L2-F01 混成一條未分版本的公式。
3. 公式項目的符號、法位、來源及版本必須分別核對；外觀像方程不代表可計算。
4. 理論版本的承接不會自動提高公式的數學成熟度、證據資格或 Runtime 權限。

### 仍未完成

- L1-F01、L2-F06／F07 等被標示為 ORIGINAL_EQUATION 的項目，仍須逐項回到其最初原件，確認原文位置、版本、日期及文字是否逐字對應。
- L1-F02／F03、L2-F03–F05、L3 與 L4 公式的推導路徑及改寫時間仍待逐項追溯。
- V1–V5 歷史原件與 commit／blob 的完整對照尚未完成。
- V2.0 C25 各符號及概念仍缺乏可數值操作的變數定義、單位／量尺、估計器、初始條件、邊界條件與因果識別。
- 量子態候選式的物理映射與 Born-like 規則仍未建立；不得以公式抄錄或版本合訂宣稱實證成立。

**狀態維持 PARTIAL / PROVISIONAL。** 本補充只確認來源身分、版本註記及文本同一性，不構成全卷公式重建、數學證明或外部學術認證。

## 6. 對應公開觀點文章

- `perspectives/reliability-and-logic/27_a_formula_is_not_a_numeric_law_until_its_operations_are_defined.md`

該文章可補充版本歷史段落，但不得將本內部來源核驗誤寫為所有公式已完成審查。


## 7. ORIGINAL_EQUATION 標籤的來源定位抽查

本輪再把公式登記表中幾項被標為 ORIGINAL_EQUATION 的項目，回查到目前可識別的獨立來源文件。結果顯示：公式登記表中的分類標籤本身也需要來源核驗，不能把它當成已完成的原始來源證明。

### 7.1 L1-F01｜智能 = 世界結構 × 心智結構 × 語言結構

- V4.0 Appendix C 有此公式，並標記 ORIGINAL_EQUATION。
- 已識別的《結構哲學中文.md》（416 行）在第 388 行有「世界是結構，智能是結構之間的互動」，但未出現上述乘積式。
- 《結構哲學層.md》（5,875 行）及《智能與結構哲學.md》（542 行）均未找到該精確公式字串。
- 另找到《結構哲學原典詞義整理 V0.1》（2026-11-04，Blob `79c41105b385186ff62c559ba3567926b2d39ad9`）。該文件自標 SOURCE-DERIVED GLOSSARY，明示來源 Blob 為《結構哲學中文.md》；第 364 行的「智能 9」記為「世界結構 × 心智結構 × 語言結構交會處產生的智慧」。這支持三項結構交會的語義來源，但仍不是與 L1-F01 完全相同的「智能 = ...」等式形式。
- V1.0 合訂本中的公式表及其摘要有該式，但合訂本中的公式登記／摘要重現，不能單獨證明其等號形式已出現在最初原典。

**暫定狀態：** SOURCE_SEMANTIC_SUPPORT_CONFIRMED / ORIGINAL_EQUATION_FORM_UNVERIFIED。三項結構交會的原典語義已有來源衍生詞義清冊支持；「原文直接提出此總等式」的精確形式仍未由目前識別的原始《結構哲學中文.md》位置證實。不得逕自改判為錯誤，也不得繼續把 ORIGINAL_EQUATION 標籤當作已核實的等式原文。

### 7.2 L2-F06｜Hallucination = Unconstrained Hole-Filling

- V4.0 Appendix C 有此公式，並標記 ORIGINAL_EQUATION。
- V1.0 合訂本第 339–341 行回顧早期結構哲學曾以「結構塌陷」或「求穩定時補出錯誤結構」描述幻覺，並稱 2.0 後來精確化為 Unconstrained Hole-Filling。
- V1.0 合訂本第 467–473 行呈現該英文式及解釋。
- 本輪已讀的 20 輪 CG 會議文件、會議最終報告、AI 黑箱論 V0.7 及生成動力學前段補充，均未找到該精確英文公式。V2.0 來源索引所列獨立後段來源《理火2.0：生成动力学》最终报告.md 有其會議總結功能，但不是該英文公式原文的可確認出處。
- V2.0 來源索引曾列的獨立文件名 `生成動力學本體論.md`，本輪未在 LIHUOAISYS MAIN 當前檔案樹找到；只能記錄 NOT_LOCATED_IN_CURRENT_MAIN_TREE，不推定其已刪除或不存在於歷史版本。

**暫定狀態：** FORMULA_REGISTER_PRESENT / HISTORICAL_REFINEMENT_RECORDED / ORIGINAL_SOURCE_LOCATION_UNRESOLVED。可以說 V1.0 合訂本記錄了這一後來的 2.0 精確化；目前不能聲稱已找到其最初原件或 2.0 原始提出位置。

### 7.3 L2-F07｜Intelligence = ability to maintain stable structural reactions under constraints

- V4.0 Appendix C 有此式，並標記 ORIGINAL_EQUATION。
- V1.0 合訂本第 475–480 行有中文定義「智能是在限制下維持穩定結構反應的能力」，並附英文句 “The ability to maintain stable structural reactions under constraints.”；這是可確認的定義性文字。
- 目前識別的會議最終報告沒有該精確英文等式。合訂本中英文定義性文字的存在，尚不足以證明最初原典直接以等式形式提出。

**暫定狀態：** DEFINITION_TEXT_PRESENT / ORIGINAL_EQUATION_FORM_UNVERIFIED。較穩妥的現階段表述是「2.0 的智能定義」，而不是已核實的原文數學等式。

### 7.4 本輪對原公式分類的處理規則

對任何被標為 ORIGINAL_EQUATION 的條目，後續必須分開確認：

1. 公式字串是否出現在公式總集；
2. 定義性概念是否出現在原典；
3. 等式形式是否由原典直接提出，或由後來編者將散文定義壓成等式；
4. 最初原件、版本、日期、原文位置及可追溯 Blob 是否已定位。

未完成第 3、4 項時，標記 SOURCE_LINEAGE_UNRESOLVED 或 ORIGINAL_FORM_UNVERIFIED，不把合訂本重複收錄當成多個獨立來源。此處是來源定位與分類核驗的 OPEN 項，不構成對理論內容真偽的判斷。
