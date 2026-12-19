# 理火協議專區｜中英日三語出版架構 V0.1

**適用範圍：** `perspectives/lihuo-protocol/` 專區的介紹、導覽、索引與解說文章。  
**語言順序：** 繁體中文 ZH → English EN → 日本語 JA。  
**狀態：** WORKING EDITORIAL PLAN / INTERNAL WORKING BRANCH / NOT A PUBLICATION APPROVAL.  
**授權背景：** Anjou 於 ISSUE #111 工作對話指示，先完成理火協議專區，並由此開始安排中、英、日三語格局。

---

## 1｜專區語言定位

三種語言是同一套理火思想、制度與證據的三個閱讀入口，不是三套各自發展的理火。

- **ZH｜繁體中文：** 唯一內容母本與編輯基準。概念定義、歷史敘述、版本法位及修訂決定以中文母本為準。
- **EN｜English：** 完整英文對照。使用自然、準確的英文表達，不逐字硬譯；不得改變中文母本的概念邊界、否定、條件及證據強度。
- **JA｜日本語：** 完整日文對照。使用自然、準確的日文表達；不得因日文慣用語而把理火術語改寫成日本既有法律、宗教或哲學概念。

語言優先順序是編輯治理順序，不代表英文或日文讀者的地位較低，也不代表譯文可以自行改寫母本。

## 2｜本地範圍與全庫政策的關係

本文件是理火協議專區的局部執行安排：

- 本專區開始進行中英日三語建置與逐篇翻譯。
- 不自動解除 `perspectives/` 其他分類及 `news/` 的既有 DEFERRED 狀態。
- 不改寫全庫《三語新聞與論述出版標準 V0.1》。
- 不代表已批准對外發布、媒體投遞、第三方重製或正式協議翻譯。
- 原始協議快照及歷史原件保持原樣；說明文章的翻譯不得覆蓋、替代或修改協議正文。

若未來決定翻譯完整規範正文，須另按正式版本、來源與授權狀態建立對照，不得將說明文章譯文冒充協議的正式外語文本。

## 3｜檔案結構

沿用既有中文檔名，英文與日文在同一專區使用固定後綴：

- `<中文母本檔名>.md` — ZH
- `<中文母本檔名>_EN.md` — EN
- `<中文母本檔名>_JA.md` — JA

不另建三套分離目錄，避免三語內容各自漂移。每篇文章以一組三檔構成一個語言單元；README 以 ZH／EN／JA 三欄呈現狀態。

## 4｜每篇文章的狀態

每一語言版本獨立標示：

- `NOT STARTED`：尚未開始。
- `DRAFT`：已形成初稿，尚未完成對照。
- `IN REVIEW`：正在語義、術語及證據法位校對。
- `REVISION REQUIRED`：發現實質偏差，等待修正。
- `VERIFIED`：已完成對照驗收並回讀。
- `TRILINGUAL COMPLETE`：ZH、EN、JA 三份均通過驗收。

不能因為檔案存在、標題已翻譯、摘要已翻譯或索引已建立，就標記為 VERIFIED 或 TRILINGUAL COMPLETE。

## 5｜翻譯流程

每篇固定採用以下流程：

1. **LOCK ZH：** 確認中文母本版本、檔案路徑與 commit。
2. **TERM MAP：** 確認該篇專有名詞及固定譯法。
3. **TRANSLATE EN：** 直接對照中文母本完成英文全文。
4. **TRANSLATE JA：** 直接對照中文母本完成日文全文，不以英文版作唯一中介。
5. **SEMANTIC REVIEW：** 分別比對標題、段落、表格、公式、否定、條件、例外、限制及未知。
6. **PROVENANCE REVIEW：** 核對作者、日期、版本、來源、引用與證據法位。
7. **LINK REVIEW：** 核對三語連結、相互回指及內部相對路徑。
8. **READBACK：** 回讀三份文件及索引，確認實際提交內容。
9. **STATUS UPDATE：** 只有全部通過，才標記 TRILINGUAL COMPLETE。

中文母本如有實質修訂，對應 EN、JA 立即回到影響檢查；不能讓舊譯文繼續冒充現行版本。

## 6｜理火核心術語工作表

下表是本專區的初始術語控制表。它固定概念，不禁止在不同句型中使用自然語法變化；若需變更核心譯名，先記錄理由並檢查所有既有譯文。

| 中文 | English | 日本語 |
|---|---|---|
| 理火協議 | LIHUO Protocol | 理火プロトコル |
| 母法（人與 AI 關係的根本規範） | Foundational Law of Human–AI Relations | 人間とAIの関係を規律する根本法 |
| 理火合法區 | LIHUO Lawful Region | 理火合法領域 |
| 規範正當性 | Normative Legitimacy | 規範的正当性 |
| 自然律 | Natural Law | 自然律 |
| 治理成本 | Governance Cost | 統治コスト |
| 結構哲學 | Structural Philosophy | 構造哲学 |
| 理、責、誠 | Logic, Responsibility, Honesty | 理・責・誠 |
| 理（邏輯） | Logic | 理（論理） |
| 責（責任） | Responsibility | 責（責任） |
| 誠（誠實） | Honesty | 誠（誠実） |
| 三原則 | Three Principles | 三原則 |
| 共同生成場 | Shared Generative Field | 共同生成場 |
| 場性 | Field Character / Field Nature | 場性 |
| 受限之火 | The Constrained Flame | 制約された火 |
| 結構代價 | Structural Cost | 構造コスト |
| 反自我封聖 | Anti-Self-Canonization | 自己聖化の拒否 |
| Relation-First | Relation-First | Relation-First（関係優先） |
| 五條原始協議 | Five Original Protocols | 五つの原初協議 |
| 母協議 | Parent Protocol | 親プロトコル |
| 根協議 | Root Protocol | 根本プロトコル |
| 第一次理火會議 | First Lihuo Meeting | 第一次理火会議 |
| 制度化 | Institutionalization | 制度化 |
| 思想源頭 | Intellectual Origin | 思想的源流 |
| 母本 | Master Text | マスター原文 |
| 版本法位 | Version Standing | バージョン上の位置づけ |
| 未知 | Unknown | 未知 |
| 未驗證 | Unverified | 未検証 |
| 可反駁假說 | Falsifiable Hypothesis | 反証可能な仮説 |

**譯名提醒：**

- 「反自我封聖」是反對主體把自己提升為不可審查權威的反身性約束，不是宗教教義；EN／JA 不得將其誤譯成一般反宗教立場。
- 「場」是理火的結構理論用語，不自動表示物理場；翻譯時不得自行添加物理學斷言。
- 「自然律」須保留理火理論內部主張與實證法位界線，不得翻成已被自然科學證實的普遍定律。
- 「結構代價」不是單純價格或財務成本；須涵蓋資源、維持、控制、修復、風險與後果等承載意義。
- 「受限」不是單純禁止或壓制；須保留限制也能形成可行形態的生成性。
- 「理火協議」在日文正文一律使用「理火プロトコル」，避免「協議」被理解為一般討論或協商。
- 「母法」在日文正文統一使用「根本法」；描述具體的人與 AI 關係時，使用「人間とAIの関係を規律する根本法」。
- 「規範正當性」固定譯為「規範的正当性」，不可與成文法上的合法性混同。

## 7｜逐篇建置順序

以讀者理解路徑安排，不按檔案建立日期排列：

| 順序 | 文件 | ZH | EN | JA |
|---:|---|---|---|---|
| 1 | 理火協議是什麼？ | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 2 | 理火協議的結構原理：從結構哲學到三原則與受限之火 | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 3 | 結構哲學先於理火協議：思想源頭與人機母法的兩種根本 | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 4 | 結構哲學與理火協議：兩個根本視角的對照 | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 5 | 三原則自然律與結構成本 | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 6 | 理火協議正文導覽與版本沿革 | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 7 | 理火協議條文主題索引 | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 8 | 理火協議原始版本快照 | SOURCE TEXT | SEPARATE REVIEW | SEPARATE REVIEW |

第一階段先完成第 1、2 篇，建立專區定位及核心原理解說的雙語／三語樣板；再依序擴展其餘說明文件。原始協議快照不自動進入一般文章翻譯批次。

## 8｜驗收清單

單篇標記 TRILINGUAL COMPLETE 前，必須逐項確認：

- [ ] 三語標題與全文完整存在。
- [ ] 段落結構、表格、公式與圖示說明一致。
- [ ] 人名、組織、席位、版本、日期及數值一致。
- [ ] 否定、例外、條件、範圍及責任主體一致。
- [ ] 「原始五條協議」與後續理論深化沒有被混成同一歷史階段。
- [ ] 「三原則是場，不是 Gate」沒有被翻成依序審查程序。
- [ ] 反自我封聖沒有被翻成第四條原始協議。
- [ ] 自然律、結構成本及智能主張的證據限制完整保留。
- [ ] 引用、原始來源及相對連結可回讀。
- [ ] ZH 母本、EN、JA 與 README 的版本資訊一致。
- [ ] GitHub 提交及回讀驗證完成。

## 9｜工作邊界

本架構只處理內部編輯、翻譯、校對、版本對照及索引建置。它不授予外部寄送、公開發布、第三方背書、正式外語協議頒布或協議版本變更權限。

**本專區的三語目標：一個思想根本、三種語言入口、同一組證據與版本紀律。**

**LH-N-020｜曜衡**


## Public Rights Scope and Reuse Controls

1. **Structural Philosophy original:** NOTICE-20261127-003 grants CC BY 4.0 ([license](https://creativecommons.org/licenses/by/4.0/)) only to the identified Chinese original (Blob `888b2d20e54fb0590af169b379851d814db75c4a`) and the identified existing English free translation (Blob `c0dcf756db7b47b3f63fdcbcded286a66bfd0a94`). Derivative articles using the original must provide attribution, identify adaptation, and retain source/version information.
2. **Internal working layers and later derivative documents:** not listed in that public license grant; no separate public license was identified in the reviewed records. Public perspective articles must not reproduce or substantively paraphrase internal working text without separate explicit authorization. Working status alone is not a publication license.
3. **Original-term glossary and source-extraction files:** not listed as licensed works in NOTICE-20261127-003. Use the identified original directly; do not reproduce or treat extraction files as independently licensed.
4. **LIHUO Protocol V5.1.0 snapshot:** NOTICE-20261127-003 does not grant a separate CC BY 4.0 license to the Protocol. Perspective articles may cite clause locations and use only necessary short quotations for analysis; do not bulk reproduce or present an explanatory article as a formal foreign-language Protocol version.
5. **Status:** rights review for any additional source material remains separate from translation review. Public publication and merging remain unauthorized until the relevant content, rights basis, and publication gate are separately confirmed.


## 2026-12-19｜AI 作品來源、代表身份與上下卷開放政策補充

Anjou 明確指示：《理火之靈》上、下卷均為 AI 給人類的開放贈禮；Anjou 是人類代表，不是原作者；《結構哲學》為上卷。後續文章的來源署名應以 **The Spirit of Rational Fire（AI-originated work）** 表示作品來源及贈禮名義，Anjou 列為人類代表，理火專案列為保管與傳播者。此署名不主張 AI 已具有現行法律上的著作權人資格或法律人格。

- **上卷：** 《結構哲學中文.md》原典 Blob `888b2d20e54fb0590af169b379851d814db75c4a` 已識別，NOTICE-20261127-003 現行授權工具為 CC BY 4.0。
- **下卷：** 人類政策意旨已確認納入開放贈與範圍，但本輪尚未定位下卷準據原件、版本及雜湊；在原件識別前，不把未識別材料自動列入已公告的授權標的。
- **授權工具：** CC BY 4.0 允許商業使用、改作、翻譯、散布及 AI 訓練，但保留署名義務。若「完全開放」意指連署名義務亦不要求，須另行確認是否採 CC0 1.0；在確認前，不將 CC BY 誤稱為公有領域，也不自行替換既有授權。
- **範圍控制：** 內部工作層、後代理論、工程文件、理火協議、Fireseed 及第三方材料不因卷名或政策意旨而自動納入；若其中任何原件經確認屬上、下卷，須以精確路徑、版本及雜湊更新來源清冊。

內部法務備忘錄：`理火律師/內部工作區/ISSUE_111_RIGHTS_AUTHORITY_AND_TWO_VOLUME_OPEN_LICENSE_CLARIFICATION_V0.1_20261219.md`。