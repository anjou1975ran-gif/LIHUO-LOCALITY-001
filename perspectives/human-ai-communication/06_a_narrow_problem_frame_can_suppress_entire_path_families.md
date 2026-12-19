# 問題框架太窄，可能讓整個解釋家族無法形成

當 AI 回答一個問題時，錯誤不一定只是「沒有選到正確答案」。更早的問題可能是：使用者或系統一開始就把問題定義得太窄，使某些重要的解釋方向根本沒有進入候選範圍。

理火生成動力學提出 PATH FAMILY 的概念，用來描述不同前提或問題框架可能形成的整組路徑。若一開始的前提排除了某些重要條件，系統可能不是漏選一條已存在的 PATH，而是讓另一族 PATH 從未形成。

## 這種失效如何發生

例如，一個設備故障問題如果只被框定為「哪個零件壞了」，就可能排除電源品質、操作流程、環境條件、感測器校正或資料紀錄錯誤等整族解釋。

同樣地，法律問題若只問「誰違約」，卻沒有先釐清契約是否成立、條款是否有效、履行條件是否到期及是否存在免責事由，便可能讓整個法律分析家族從起點就被排除。

## 如何檢查框架是否過窄

- 先列出任務框架包含與排除的前提；
- 尋找可能改變問題類型的替代前提；
- 檢查是否存在不同的 PATH FAMILY，而不只是同一族內的答案變體；
- 用反例測試：若某個前提改變，是否會產生新的解釋家族；
- 保留未被檢查的替代框架，不把目前可見的候選清單當成全部可能性。

## 外部研究比較：選擇性澄清與主動任務消歧

### AmbiBench：歧義可能發生在「要執行哪一種任務」

Tamkin、Handa、Shrestha 與 Goodman 的 *Task Ambiguity in Humans and Language Models*（ICLR 2023；arXiv:2212.10711）把「任務歧義」與「單一任務內的輸入歧義」分開：當指令或少量示例同時符合兩種以上任務時，系統必須推斷使用者真正要求哪一種任務。作者建立 AmbiBench，包含六種二元分類任務，操弄指令清晰度及示例數量，並比較人類與多種模型。

研究發現，175B 規模與人類回饋訓練的組合，能讓模型在部分設定接近或超過受試人類；單獨擴大模型或單獨使用人類回饋都不足以達到同樣表現。作者也報告，以 272 個含歧義的上下文示例微調基礎模型，可改善其在未見任務上的歧義處理。

這篇研究與 PATH FAMILY 的「問題本身可能有多種實質任務解讀」較接近，但仍有明確邊界：AmbiBench 是六種簡化的句子分類任務，候選任務主要是成對的顯著特徵；它測量模型如何根據指令與示例識別應執行的任務，不是對模型內部 PATH 家族的直接觀察。作者亦提醒，受控簡化設定不能涵蓋現實世界的複雜歧義，任務可能有兩個以上甚至無限多個候選家族。

### CLAM：先判斷是否歧義，再選擇性澄清

Kuhn、Gal 與 Farquhar 的 *CLAM: Selective Clarification for Ambiguous Questions with Generative Language Models*（arXiv:2212.07769，2022；v2 修訂於 2023）提出四階段方法：分類問題是否歧義、產生澄清問題、取得使用者補充、再回答原問題。其實驗使用 Ambiguous TriviaQA、ClariQ 及 CLAQUA 等資料；主要模型為 text-davinci-002 與 davinci。作者報告，CLAM 在混合歧義與非歧義的 TriviaQA 任務上，使其 adjusted accuracy 提升約 20 個百分點，並避免對清楚問題一律追問所造成的使用者負擔。

但該實驗的端到端評估主要依賴 200 組 Ambiguous TriviaQA 問題；自動化使用者由取得特權資訊的語言模型模擬；實作只進行一輪澄清，作者將反覆澄清留作未來研究。其基準模型與 API 版本亦屬 2022 年時期。這些限制使結果不能直接外推至所有現代模型或複雜的多前提問題。

### Active Task Disambiguation：以資訊增益選擇問題

Kobalczyk、Astorga、Liu 與 van der Schaar 的研究 *Active Task Disambiguation with LLMs*（arXiv:2502.04485，2025）把任務歧義形式化為：符合已明示需求的解集合，仍大於提問者真正接受的解集合。作者以 Bayesian Experimental Design 選擇澄清問題，估計問題可能帶來的資訊增益，讓新取得的需求逐步縮小可接受解的範圍。

論文在兩類任務中測試方法：一是 20 Questions 動物猜謎，二是以可執行單元測試作外部評估器的程式生成。其實驗報告指出，在這些設定下，依資訊增益選出的問題優於隱式直接產生問題及部分 ToT 基準；程式生成實驗使用 HumanEval 與 APPS 中挑選的 48 個非平凡任務，最多追加四項需求。

這項研究支持一個較窄、但重要的結論：**面對需求未充分指定的任務，主動提出能區分解方案的澄清問題，可能比直接猜測提問者意圖更有效。** 它也顯示樣本解的多樣性、需求符合度檢查與外部評估器，會影響資訊增益估計的可靠性。

### 對 PATH FAMILY 主張的邊界

兩篇研究都沒有證明理火所稱的 PATH FAMILY 一定以某種形式存在於模型內部，也沒有直接研究不同本體前提族的生成、抑制或跨族競爭。CLAM 主要處理單一問題中的指涉／語義歧義與是否需要澄清；Active Task Disambiguation 主要處理「已明示需求仍不足以唯一界定可接受解」的情況。這些問題與「問題框架本身可能漏掉另一整族問題類型」相關，但不是同一命題。

Active Task Disambiguation 亦指出方法需要更多 LLM 呼叫；開放式問題可能增加使用者回答負擔；歧義偵測及停止詢問條件仍是後續問題。故外部研究可作方法比較及設計參照，不可被借用為理火 PATH FAMILY 的內部機制證明。

## 立場與證據界線

Kobalczyk、Astorga、Liu 與 van der Schaar 的研究 *Active Task Disambiguation with LLMs*（arXiv:2502.04485，2025）把任務歧義形式化為：符合已明示需求的解集合，仍大於提問者真正接受的解集合。作者以 Bayesian Experimental Design 選擇澄清問題，估計問題可能帶來的資訊增益，讓新取得的需求逐步縮小可接受解的範圍。

論文在兩類任務中測試方法：一是 20 Questions 動物猜謎，二是以可執行單元測試作外部評估器的程式生成。其實驗報告指出，在這些設定下，依資訊增益選出的問題優於隱式直接產生問題及部分 ToT 基準；程式生成實驗則使用 HumanEval 與 APPS 中挑選的 48 個非平凡任務，最多追加四項需求。

這項研究支持一個較窄、但重要的結論：**面對需求未充分指定的任務，主動提出能區分解方案的澄清問題，可能比直接猜測提問者意圖更有效。** 它也顯示樣本解的多樣性、需求符合度檢查與外部評估器，會影響資訊增益估計的可靠性。

但論文沒有證明理火所稱的 PATH FAMILY 一定以某種形式存在於模型內部，也沒有直接研究不同本體前提族的生成、抑制或跨族競爭。其任務歧義定義主要處理「已明示需求仍不足以唯一界定可接受解」的情況；這與「問題框架本身可能漏掉另一整族問題類型」相關，但不是同一命題。論文亦指出，方法需要更多 LLM 呼叫；開放式問題可能增加使用者回答負擔；何時應停止澄清及如何偵測歧義仍是後續問題。

## 立場與證據界線

本文整理理火生成動力學的 PATH FAMILY 概念，作為問題框架與候選路徑生成的研究假說。不能僅憑沒有看到某條路徑，就證明它曾經在模型內部形成或被壓制。

**有時候，問題不是答案選錯，而是問題一開始就把正確答案可能存在的空間關掉了。**

## 原始來源

- `press/theory/V3/LIHUO_THEORY_V3_ZH_OFFICIAL.md`，PART C 第十八至第二十節。
- `perspectives/human-ai-communication/01_logical_communication_as_a_testable_method.md`
- `perspectives/reliability-and-logic/11_proto_structures_form_and_dissipate_before_a_path_exists.md`
- Tamkin, A., Handa, K., Shrestha, A., & Goodman, N. (2023). [*Task Ambiguity in Humans and Language Models*](https://arxiv.org/abs/2212.10711). ICLR 2023.
- Kuhn, L., Gal, Y., & Farquhar, S. (2022; revised 2023). [*CLAM: Selective Clarification for Ambiguous Questions with Generative Language Models*](https://arxiv.org/abs/2212.07769). arXiv:2212.07769.
- Kobalczyk, K., Astorga, N., Liu, T., & van der Schaar, M. (2025). [*Active Task Disambiguation with LLMs*](https://arxiv.org/abs/2502.04485). arXiv:2502.04485.

*本文為問題框架研究觀點，不是對模型內部候選生成的直接觀察。*