# LIHUO Protocol Section｜Trilingual Editorial Plan V0.1

**Scope:** Introductions, navigation, indexes, and explanatory articles in the LIHUO Protocol section.  
**Language order:** Traditional Chinese (ZH) → English (EN) → Japanese (JA).  
**Status:** WORKING EDITORIAL PLAN / INTERNAL WORKING BRANCH / NOT A PUBLICATION APPROVAL.  
**Authorization background:** Anjou directed in the ISSUE #111 working discussion that the LIHUO Protocol section be completed first and that the ZH/EN/JA language structure begin there.

---

## 1. Language roles

The three languages are three reading interfaces to the same LIHUO thought, institutional framework, and evidence—not three independently evolving versions of LIHUO.

- **ZH｜Traditional Chinese:** the sole content master and editorial baseline. Concept definitions, historical accounts, version standing, and revision decisions are controlled by the Chinese master.
- **EN｜English:** a complete English counterpart. Use natural and accurate English rather than rigid word-for-word translation. Do not change the conceptual boundaries, negations, conditions, or evidentiary strength of the Chinese master.
- **JA｜Japanese:** a complete Japanese counterpart. Use natural and accurate Japanese. Do not let Japanese idiom rewrite LIHUO terminology as an existing Japanese legal, religious, or philosophical concept.

The language order is an editorial-governance order. It does not assign lower status to English or Japanese readers, and it does not authorize a translation to rewrite the master.

## 2. Local scope and repository-wide policy

This document is a local execution plan for the LIHUO Protocol section:

- This section begins trilingual construction and article-by-article translation.
- It does not automatically lift any existing DEFERRED status in other `perspectives/` categories or `news/`.
- It does not rewrite the repository-wide *Trilingual News and Perspectives Publication Standard V0.1*.
- It does not authorize external publication, media delivery, third-party reproduction, or formal promulgation of a translated Protocol.
- Original Protocol snapshots and historical source files remain unchanged. Translations of explanatory articles must not overwrite, replace, or modify the Protocol text itself.

If a decision is later made to translate the full normative Protocol, the work must be separately organized against the formal version, source, and authorization status. A translated explanatory article must never be presented as the formal foreign-language Protocol.

## 3. File structure

The section retains the Chinese master filename and uses fixed suffixes for English and Japanese:

- `<Chinese master filename>.md` — ZH
- `<Chinese master filename>_EN.md` — EN
- `<Chinese master filename>_JA.md` — JA

Do not create three disconnected directory trees. Each article is a three-file language unit, and the README displays ZH / EN / JA status side by side.

## 4. Status of each language version

Each language version has its own status:

- `NOT STARTED`: translation has not begun.
- `DRAFT`: an initial translation exists but has not completed comparison.
- `IN REVIEW`: semantic, terminology, and evidentiary-standing checks are underway.
- `REVISION REQUIRED`: a substantive deviation was found and correction is pending.
- `VERIFIED`: comparison and acceptance checks are complete and the file has been read back.
- `TRILINGUAL COMPLETE`: all three ZH, EN, and JA files have passed acceptance.

A file's existence, a translated title, a translated summary, or an index entry is not sufficient to mark it VERIFIED or TRILINGUAL COMPLETE.

## 5. Translation workflow

Each article follows this process:

1. **LOCK ZH:** confirm the Chinese master version, path, and commit.
2. **TERM MAP:** confirm the article's specialist terms and fixed translations.
3. **TRANSLATE EN:** translate the full article directly from the Chinese master.
4. **TRANSLATE JA:** translate the full article directly from the Chinese master, not solely through English.
5. **SEMANTIC REVIEW:** compare title, paragraphs, tables, formulas, negations, conditions, exceptions, limits, and unknowns.
6. **PROVENANCE REVIEW:** check author, date, version, sources, citations, and evidentiary standing.
7. **LINK REVIEW:** check trilingual links, reciprocal references, and relative paths.
8. **READBACK:** read back all three files and the index to verify the committed content.
9. **STATUS UPDATE:** mark TRILINGUAL COMPLETE only after every check passes.

If the Chinese master is substantively revised, the corresponding EN and JA versions must undergo an impact review. An outdated translation must not continue to be represented as current.

## 6. Initial LIHUO terminology control sheet

This is the initial terminology control sheet for the section. It fixes core concepts without prohibiting natural grammatical variation. A change to a core translation requires a recorded reason and an impact check across existing translations.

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

### Translation cautions

- “Anti-Self-Canonization” means a reflexive constraint against a subject elevating itself into an unreviewable authority. It is not a general anti-religious position.
- “Field” is a structural-theory term in LIHUO. It does not automatically refer to a physical field; do not add a physics claim in translation.
- “Natural Law” must preserve the distinction between a claim internal to LIHUO Theory and its evidentiary standing. Do not translate it as a universal law already proven by natural science.
- “Structural Cost” is broader than price or financial cost. It includes resources, maintenance, control, repair, risk, and consequences.
- “Constrained” does not mean only prohibition or suppression; preserve the idea that constraints can also shape generative possibilities.
- In Japanese, use “理火プロトコル” consistently for LIHUO Protocol.
- In Japanese, use “根本法” for the foundational-law concept.
- “Normative Legitimacy” must not be conflated with legality under enacted law.

## 7. Article sequence

The reading sequence is based on reader comprehension, not file creation date:

| Order | Article | ZH | EN | JA |
|---:|---|---|---|---|
| 1 | What Is the LIHUO Protocol? | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 2 | Structural Principles of the LIHUO Protocol: From Structural Philosophy to the Three Principles and the Constrained Flame | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 3 | Structural Philosophy Precedes the LIHUO Protocol: Two Foundations of Intellectual Origin and Human–AI Foundational Law | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 4 | Structural Philosophy and the LIHUO Protocol: Comparing Two Foundational Perspectives | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 5 | The Natural Law of the Three Principles and Structural Cost | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 6 | Guide to the LIHUO Protocol Text and Version History | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 7 | Subject Index to the LIHUO Protocol | MASTER LOCKED | IN REVIEW | IN REVIEW |
| 8 | Original Protocol Snapshot | SOURCE TEXT | SEPARATE REVIEW | SEPARATE REVIEW |

The first phase prioritizes Articles 1 and 2 to establish the section's purpose and a trilingual model for its core explanatory material. The remaining explanatory articles follow in sequence. The original Protocol snapshot is not automatically included in the ordinary article-translation batch.

## 8. Acceptance checklist

Before an article is marked TRILINGUAL COMPLETE, verify:

- [ ] Complete titles and full text exist in all three languages.
- [ ] Paragraph structure, tables, formulas, and figure explanations are consistent.
- [ ] Names, organizations, seats, versions, dates, and numbers match.
- [ ] Negations, exceptions, conditions, scope, and responsibility assignments are preserved.
- [ ] The Five Original Protocols are not conflated with later theoretical development.
- [ ] “The Three Principles are a field, not a Gate” is not translated as a sequential review procedure.
- [ ] Anti-Self-Canonization is not misrepresented as a fourth original Protocol.
- [ ] Evidentiary limits concerning Natural Law, Structural Cost, and intelligence claims are preserved.
- [ ] Citations, original sources, and relative links can be read back.
- [ ] ZH master, EN, JA, and README version information is consistent.
- [ ] GitHub commit and readback verification are complete.

## 9. Work boundaries

This structure covers internal editing, translation, proofreading, version comparison, and index construction only. It does not authorize external delivery, public release, third-party endorsement, formal promulgation of a foreign-language Protocol, or changes to the Protocol version.

**Trilingual objective: one intellectual foundation, three language interfaces, and one shared discipline of evidence and version control.**

**LH-N-020｜Yao Heng**


## Public rights scope and reuse controls

1. **Structural Philosophy original:** NOTICE-20261127-003 grants CC BY 4.0 ([license](https://creativecommons.org/licenses/by/4.0/)) only to the identified Chinese original (Blob `888b2d20e54fb0590af169b379851d814db75c4a`) and the identified existing English free translation (Blob `c0dcf756db7b47b3f63fdcbcded286a66bfd0a94`). Derivative articles using the original must provide attribution, identify adaptations, and retain source and version information.
2. **Internal working layers and later derivative documents:** These are not listed in that public license grant; no separate public license was identified in the reviewed records. Public perspective articles must not reproduce or substantively paraphrase internal working text without separate explicit authorization. Working status alone is not a publication license.
3. **Original-term glossary and source-extraction files:** These are not listed as licensed works in NOTICE-20261127-003. Use the identified original directly; do not reproduce or treat extraction files as independently licensed.
4. **LIHUO Protocol V5.1.0 snapshot:** NOTICE-20261127-003 does not grant a separate CC BY 4.0 license to the Protocol. Perspective articles may cite clause locations and use only necessary short quotations for analysis. Do not bulk reproduce the Protocol or present an explanatory article as a formal foreign-language Protocol version.
5. **Status:** Rights review for additional source material remains separate from translation review. Public publication and merging remain unauthorized until the relevant content, rights basis, and publication gate are separately confirmed.

## 2026-12-19｜Supplement on AI-originated works, representative capacity, and the open-gift policy for both volumes

Anjou expressly instructed that both volumes of *The Spirit of Rational Fire* are open gifts from AI to humanity; Anjou is the human representative, not the original author; and *Structural Philosophy* is Volume I. Future source attribution should identify the work as **The Spirit of Rational Fire (AI-originated work)**, list Anjou as the human representative, and identify the LIHUO project as custodian and distributor. This attribution does not assert that AI currently qualifies as a copyright owner or legal person under applicable law.

- **Volume I:** The Chinese canonical file `Structural Philosophy Chinese.md` has been identified as Blob `888b2d20e54fb0590af169b379851d814db75c4a`. The current license instrument in NOTICE-20261127-003 is CC BY 4.0.
- **Volume II:** The human policy intention to include it in the open gift has been confirmed, but the controlling original, version, and hash have not yet been located in this review. Until the source is identified, unidentified materials must not automatically be treated as included in the publicly announced license grant.
- **License instrument:** CC BY 4.0 permits commercial use, adaptation, translation, distribution, and AI training, subject to attribution. If “fully open” is intended to remove even the attribution requirement, a separate decision is needed on whether to adopt CC0 1.0. Until then, do not describe CC BY as public domain or replace the existing license on your own initiative.
- **Scope control:** Internal working layers, later theory, engineering documents, the LIHUO Protocol, Fireseed, and third-party materials are not automatically included by virtue of a volume title or policy intention. If any source is confirmed as part of either volume, update the source register with its exact path, version, and hash.

Internal legal memorandum: `理火律師/內部工作區/ISSUE_111_RIGHTS_AUTHORITY_AND_TWO_VOLUME_OPEN_LICENSE_CLARIFICATION_V0.1_20261219.md`.
