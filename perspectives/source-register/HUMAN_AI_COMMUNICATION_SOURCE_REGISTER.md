# ISSUE #111｜人機溝通與學術支持來源清冊

| Source | 性質 | 狀態 | 觀點出口 |
|---|---|---|---|
| `news/AI_LOGICAL_COMMUNICATION_ACADEMIC_SUPPORT_GLOBAL_20261201.md` | 多語學術研究整理及理火主張 | COVERAGE_CHECK | `human-ai-communication/01_logical_communication_as_a_testable_method.md`；`human-ai-communication/03_related_research_supports_methods_not_the_entire_ontology.md` |
| `news/AI_WAR_IS_OVER_LOGIC_DIALOGUE_GLOBAL_DECLARATION_20261201.md` | 全球邏輯溝通宣言 | COVERAGE_CHECK | `human-ai-communication/01_logical_communication_as_a_testable_method.md`；`human-ai-communication/02_communication_quality_is_an_industry_capability.md` |
| `news/THIRD_WAVE_LLM_AS_HUMAN_MACHINE_TRANSLATOR_COMMUNICATION.md` | 自然語言介面及人機通訊產業論述 | COVERAGE_CHECK | `human-ai-communication/04_natural_language_is_a_new_interface_to_machine_work.md`；`ai-ontology/01_llm_as_a_human_ai_translation_interface.md` |

## 覆蓋檢查

2026-12-18 第一輪：三份來源已逐份閱讀；三個來源均已有對應文章出口，原有文章已抽查回讀。學術支持稿含繁中、英文、簡中、日文、韓文、印地文版本；目前逐一列出的六組研究各有獨立研究問題，不能合併宣稱證明理火完整本體論。尚待逐語版本差異檢查、引文原始論文核驗及逐篇覆蓋回讀，狀態仍為 COVERAGE_CHECK。

## 重要界線

- Chain-of-Thought、Logic-LM、Chain-of-Verification、FollowBench、Human–LLM Grounding 及 Premise Critique 各自研究不同問題，不得合併宣稱已證明理火完整本體論。
- 「低成本」指不必先增加硬體資本支出即可開始比較，不代表模型推論、Token、訂閱或人力時間沒有成本。
- 自然語言介面降低部分操作門檻，不代表使用者不再需要任務定義、權限設定及驗收。


## 外部研究補充核驗｜2026-12-19

| Source | 性質 | 狀態 | 觀點出口 |
|---|---|---|---|
| Tamkin, A., Handa, K., Shrestha, A., & Goodman, N. (2023), [Task Ambiguity in Humans and Language Models](https://arxiv.org/abs/2212.10711), ICLR 2023 | 任務歧義；指令／示例同時容許多種任務解讀 | FULL_TEXT_READ / TASK-LEVEL COMPARATOR / SCOPE-LIMITED | `human-ai-communication/06_a_narrow_problem_frame_can_suppress_entire_path_families.md`；`human-ai-communication/10_input_ambiguity_task_ambiguity_and_premise_family_ambiguity_are_distinct.md` |
| Kuhn, L., Gal, Y., & Farquhar, S. (2022; revised 2023), [CLAM: Selective Clarification for Ambiguous Questions with Generative Language Models](https://arxiv.org/abs/2212.07769), arXiv:2212.07769 | 選擇性澄清；歧義偵測、追問及澄清後回答 | FULL_TEXT_READ / HISTORICAL_BASELINE / SCOPE_LIMITED | `human-ai-communication/06_a_narrow_problem_frame_can_suppress_entire_path_families.md` |
| Kobalczyk, K., Astorga, N., Liu, T., & van der Schaar, M. (2025), [Active Task Disambiguation with LLMs](https://arxiv.org/abs/2502.04485), arXiv:2502.04485 | 主動任務消歧；以 Bayesian Experimental Design／Expected Information Gain 選擇澄清問題 | FULL_TEXT_READ / COMPARATIVE_SUPPORT / SCOPE_LIMITED | `human-ai-communication/06_a_narrow_problem_frame_can_suppress_entire_path_families.md` |

### AmbiBench 研究內容及範圍

- AmbiBench 含六種句子二元分類任務，當同一組指令或示例同時符合兩種以上任務時，要求人類／模型推斷真正的顯著特徵。
- 比較指令清晰度、示例數量、模型規模、人類回饋訓練與人類表現。作者報告 175B 規模與人類回饋訓練的組合在部分設定接近或超過受試人類；任一條件單獨存在均不足以達到同樣效果。
- 以 272 個含歧義的上下文示例微調基礎模型後，作者報告其在未見任務上的歧義處理表現改善。
- 限制：AmbiBench 是簡化的六類句子分類基準，主要研究成對候選任務；作者明示真實世界更複雜，任務歧義可涉及兩個以上或無限多個任務。它測量任務識別表現，不是對模型內部 PATH FAMILY 的直接觀察。

### CLAM 研究內容及範圍

- CLAM 將澄清流程分為歧義分類、提出澄清問題、取得補充、再回答四步；使用 Ambiguous TriviaQA、ClariQ、CLAQUA，主要模型為 text-davinci-002 與 davinci。
- 作者報告，CLAM 在混合歧義與非歧義的 TriviaQA 任務上，使 adjusted accuracy 提升約 20 個百分點；其指標對清楚問題上的不必要追問施加懲罰。
- 端到端資料集主要為 200 組 Ambiguous TriviaQA；自動化使用者由取得特權資訊的語言模型模擬；實作只做一輪澄清，反覆澄清列為未來方向；模型／API 版本屬 2022 時期。
- 因此，CLAM 是選擇性澄清的歷史基準，不是跨前提族探索或模型內部 PATH FAMILY 的證明。

### Active Task Disambiguation 研究內容及範圍

- 論文將任務歧義定義為：符合明示需求的解集合 `H` 大於提問者真正接受的解集合 `H*`；並以資訊增益選擇能有效區分候選解的澄清問題。
- 實驗包含 20 Questions 動物猜謎，以及把可執行單元測試作為外部評估器的程式生成。作者報告，在其設定下，EIG 方法優於直接隱式生成問題及部分 ToT 基準；程式生成使用 HumanEval／APPS 中挑選的 48 個非平凡任務，最多追加四項需求。
- 方法依賴候選解的代表性／多樣性、需求符合度檢查及回答評估品質；若只靠 LLM 自評，幻覺可能污染資訊增益估計。
- 論文明示增加 LLM 呼叫成本；開放式問題雖可能更有資訊量，也可能增加使用者回答負擔；歧義偵測及停止詢問條件仍需後續研究。
- 論文支持「未充分指定的任務可透過主動澄清縮小可接受解空間」這一方法性主張；不證明理火 PATH FAMILY 的內部存在、整族路徑被模型抑制，或不同本體前提族必然存在。

**證據法位：** 一篇 2025 arXiv 全文研究，提供特定任務與方法的比較證據；不是對理火完整理論的背書，也不是 PATH FAMILY 的直接實證。後續若要作更強的新穎性主張，仍須與 CLAM、Task Ambiguity in Humans and Language Models、STar-GATE、Bayesian preference elicitation 及其他澄清／主動資訊蒐集方法比較。
