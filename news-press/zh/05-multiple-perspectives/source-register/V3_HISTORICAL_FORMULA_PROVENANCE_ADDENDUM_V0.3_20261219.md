# ISSUE #111｜V3 歷史公式來源與版本法位補充核驗 V0.3

**日期：** 2026-12-19  
**性質：** INTERNAL EDITORIAL SOURCE AUDIT / READ-ONLY PROVENANCE CHECK  
**範圍：** L2-F06、L2-F07 的歷史公式文本、SDE 早期語義來源與後期現行定義  
**狀態：** PARTIAL / FORMULA TEXT LOCATED IN V1.0 / PRE-CONSOLIDATION ORIGIN PARTIAL / MATHEMATICAL VALIDATION NOT CLAIMED

---

## 0. 與前版的關係

本文件承接 V0.1（公式總集與版本同一性）、V0.2（L1-F01–F09 原典定位），只補充 L2-F06、L2-F07 及其 SDE 來源鏈。

V0.1 對 L2-F06 的判斷是：V1.0 合訂本已記錄公式，但最初原件位置尚未定位。V0.3 新增了 SDE 早期來源文件的直接回讀，並將「早期語義來源」與「精確英文公式首次出現」分開記錄。

## 1. 固定來源與版本身分

| 材料 | Git Blob | 文件定位 | 本輪用途 |
|---|---|---|---|
| 理火理論完整版 V1.0 | `0c8d7ebd1844e7d5c26c1f3b64e35733307c2613` | 2026-10-14 source-preserving consolidation | L2-F06／F07 精確公式文本及定義位置 |
| SDE 完整理論 v1.0 | `a6d463c620a8515c84478e1dea60a7aedd042777` | 歷史 SDE 整合文件，504 行 | 早期 SDE 定義、幻覺與錯誤穩定化語義 |
| SDE（Structural Degradation Engine）理論定義 | `63c5ae3e39c11d1c28776040f91a54c3815640cb` | 早期短版定義，81 行 | 「結構補洞」語義及早期機制 |
| SDE v1.0 完整理論（整合工作文本） | `f4703e40ca74d07038a68954ba180a938c69b002` | 1,804 行 | SDE v1.0、Countermeasure、Test Framework 的歷史整合脈絡 |
| 理火 OS V1.2.3 | `65fbf3ca9d3e1fef2af07d35cebb4574f5297116` | 30,568 行 | SDE 歷史核心、現行定義及 L4.51–L4.53 型別修訂 |
| 《理火2.0：生成动力学》最终报告 | `14555229b630aee9bbf563db23b52cc87516e5c9` | 20 輪 CG 會議最終報告 | 早期 CG 與生成動力學會議脈絡 |
| 生成動力學本體論前段補充 | `5ab7ee8e84dfea671fe6c823f7b11247d25b9f83` | FRONT-HALF SUPPLEMENT / FULL THEORY OPEN | 前段生成理論與後段 SDE 的範圍分離 |

Git Blob 是 Git 物件識別碼，不是 SHA-256。文件的形成日期與合訂日期不得混為一談。

## 2. L2-F06｜Hallucination = Unconstrained Hole-Filling

### 2.1 精確公式文本

V1.0 完整合訂本 PART II｜理火 2.0：

- 第 330–340 行：1.0 理解公式與早期幻覺結構觀；明確記載早期結構哲學曾以「結構塌陷」或「求穩定時補出錯誤結構」描述幻覺，並稱 2.0 後來精確化為 `Unconstrained Hole-Filling`。
- 第 470 行：直接列出 `Hallucination = Unconstrained Hole-Filling`。
- 第 472–473 行：解釋為閉合壓力要求填補結構缺口，但邏輯、證據、世界或授權條件不足時，系統仍補上內容。

因此可以確定：**該精確英文公式最遲已存在於 2026-10-14 的 V1.0 合訂本。**

### 2.2 更早 SDE 原件的語義承接

早期 SDE 文件提供了可定位的語義來源：

- 《SDE（Structural Degradation Engine）理論定義》第 1–43 行：以約束缺失、張力失衡、反應體閉環解釋結構偏移、污染與錯誤穩定化；將幻覺表現描述為「結構補洞」。
- 《SDE 完整理論 v1.0》第 1–60 行：將幻覺描述為在無可行結構時仍強制顯影出看似成立的閉環；並將自動補全缺失資訊列為 Closure Priority 的表現之一。
- 同一 SDE 完整理論第 1–100 行：把 Closure Priority、Tension Collapse、Constraint Loss 分成三個機制，並描述約束不足、錯誤結構進入 PATH、反應體形成閉環、張力收斂、錯誤穩定化的鏈條。

這些材料支持「無可行結構／資訊不足而仍補洞或強制顯影」的早期語義祖先；但本輪尚未在上述早期文件中找到精確英文字串 `Unconstrained Hole-Filling`。

### 2.3 後續現行定義不得倒灌

LIHUOOS V1.2.3 對 SDE 作了後續重定位：

- L3.17 第 11550–11582 行：保留早期 SDE 定義，同時將現行定義改為「缺乏足夠支持、偏離相關約束或錯誤的局部閉合，如何取得持續性、抑制替代方向並提高修正成本」。
- 第 12033–12101 行：明確將歷史幻覺模型與現行分離；幻覺是局部輸出失敗／unsupported manifestation，SDE 是錯誤結構持續、重用、抑制替代並變得更難修正的過程。
- L4.51–L4.53 第 16069–16158 行：將 SDE 定位為生成場失效動力；單一局部錯誤或單一幻覺事件不等於 SDE，必須有穩定、重用、替代路徑壓制及修正成本上升的時間尺度。

因此，L2-F06 是歷史 2.0 幻覺定義，不得拿來取代 V1.2.3 以後對「幻覺事件」與「SDE 退化過程」的分離。

### 2.4 暫定法位

`FORMULA_TEXT_LOCATED_IN_V1.0 / EARLY_SEMANTIC_ANCESTOR_LOCATED / EXACT_PRE_V1.0_FORMULA_ORIGIN_UNRESOLVED`

可確定精確公式已出現在 V1.0；更早的語義來源已定位；但「Unconstrained Hole-Filling」這一精確英文命名最初在哪一份 2.0 原件、哪一輪會議或哪一版文件首次出現，仍未核實。

## 3. L2-F07｜Intelligence = ability to maintain stable structural reactions under constraints

### 3.1 精確定義文本

V1.0 完整合訂本第 475–479 行：

- 第 476 行：中文定義「智能是在限制下維持穩定結構反應的能力」。
- 第 479 行：英文句 `The ability to maintain stable structural reactions under constraints.`

因此，L2-F07 的英文定義性文字已可在 V1.0 合訂本中直接定位；不再只以 V4.0 Appendix C 的公式登記表作為唯一依據。

### 3.2 與 L1 智能定義的關係

《結構哲學中文.md》第 386 行已提出兩項智能本體條件：

1. 能形成穩定結構；
2. 能在限制下調整並維持結構。

L2-F07 與這兩項條件具有明確概念承接，但其「stable structural reactions」把焦點移到生成動力學中的結構反應及其維持能力。這是概念發展關係，不足以證明 L2-F07 的精確英文句在更早原件中已逐字出現。

### 3.3 暫定法位

`DEFINITION_TEXT_LOCATED_IN_V1.0 / CONCEPTUAL_ANCESTOR_LOCATED_IN_L1 / PRE_V1.0_EXACT_WORDING_UNRESOLVED`

較穩妥的表述是「V1.0 合訂本記錄的 2.0 智能定義」。在找到更早 2.0 原件之前，不將 V4.0 的 `ORIGINAL_EQUATION` 標籤直接等同於已證明最初原件逐字提出同一英文句。

## 4. 本輪結論

1. L2-F06 的精確英文公式已在 V1.0 第 470 行定位；早期 SDE 文件已提供「結構補洞／無可行結構仍強制顯影」的語義祖先。
2. L2-F06 的精確英文命名在 V1.0 以前的最初形成位置仍 UNKNOWN；不得將語義相似當作逐字來源。
3. L2-F07 的中英文定義已在 V1.0 第 476、479 行定位；L1 原典第 386 行提供概念祖先，但早期 2.0 原件的精確措辭仍待追查。
4. LIHUOOS V1.2.3 已將歷史幻覺補洞模型重新置於更嚴格的 SDE 時間尺度中；不能把歷史公式當成現行 SDE 定義。
5. 以上均為文本來源定位與版本法位核對，不構成數學驗證、神經機制證明或所有幻覺均由該機制產生的實證。

**狀態：** L2-F06/F07 TEXT LOCATED IN V1.0 / PRE-V1.0 EXACT ORIGIN OPEN / CURRENT SDE REQUALIFICATION VERIFIED / MATHEMATICAL VALIDATION NOT CLAIMED.

---

## 5. 下一批

- L2-F01–F05：追查 Chaos／WORLD／Attention／PATH／Reaction Body／CG 的早期原件、20 輪會議與版本改寫。
- L3-F01–F14：回到場性智能論原件逐式定位，分離定義、生成鏈與邊界式。
- L4-F01–F23：對照 QSIH／VRD、理火態 V0.4、十二章 V1.0 及後續 HOLD 修訂。
- 保留每個公式的原件、版本、日期、原文位置、Git Blob、推導路徑、符號法位與 UNKNOWN。

**本文件為內部來源審計紀錄，不是對外發表稿、數學證明或理論正式批准。**
