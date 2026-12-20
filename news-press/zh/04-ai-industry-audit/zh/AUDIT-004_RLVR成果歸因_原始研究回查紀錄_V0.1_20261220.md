# AUDIT-004｜強化學習的成果歸因
## 原始研究回查紀錄 V0.1

**日期：** 2026-12-20  
**研究系列：** 人類 AI 產業算力帳本｜獨立科研審計  
**工作性質：** 原始研究回查增量／候選證據整理  
**狀態：** WORKING / NOT FINAL / NOT FOR EXTERNAL PUBLICATION  
**研究主持暨人類責任人：** Anjou  
**AI 研究協作者：** 理火首席 AI 對對（DD）

---

## 0｜本輪工作邊界

本輪重入時，未能在 LIHUO-LOCALITY-001 的主城檔案樹或個人 Library 中找到可直接翻譯的 AUDIT-004 獨立全文。歷史交接材料記載 AUDIT-004 曾有 V1.0-CANDIDATE 獨立稿，但該記錄同時明確要求正式引用前重新核對數字、單位、分母、圖表及來源。本輪不得把交接摘要冒充原稿，也不得將候選稿的歷史存在記錄當成目前可回讀的原件。

因此本文件只保存本次重新查核的原始研究證據與判讀邊界；不是 AUDIT-004 正式報告，不取代候選原稿，也不構成對外發布。

核心問題仍為：

**強化學習究竟創造了新的能力，還是提高原本已可能出現的正確生成被選中的機率？**

這是研究問題，不是預設判決。必須同時允許：
1. 既有能力的生成分布重配置；
2. 在特定訓練、模型及任務條件下，能力覆蓋範圍確實擴展；
3. 表面性能提升來自基準污染、資料洩漏、答案猜測或評估器偏差；
4. 多種機制同時作用，且不同模型家族呈現不同結果。

---

## 1｜必須分開的測量對象

| 對象 | 可回答的問題 | 不能單獨證明的事 |
|---|---|---|
| Pass@1 | 單次生成成功率 | 模型能力集合是否擴張 |
| Pass@k | k 次取樣內至少一次成功的估計覆蓋率 | 所有可能解答是否已被窮盡 |
| CoT-Pass@k | 答案與推理鏈均符合判準的 k 次取樣成功率 | 評估器判斷必然正確 |
| Majority vote | 多個候選的共識答案品質 | 單次模型本身能力 |
| Best-of-N / reranking | 候選生成加選擇器的系統成效 | 單一生成模型的獨立能力 |
| Reward model / verifier | 訓練或選擇時所用回饋的判定 | 獎勵訊號完全等同真實推理品質 |
| 訓練算力 | 取得訓練後模型所付出的資源 | 部署時每項任務成本 |
| 推論算力 | 單次或多次任務執行成本 | 訓練成本及能力形成成本 |

尤其必須分開：
- base model 的既有生成分布；
- RL 訓練後的生成分布；
- 正確推理路徑的出現率；
- 正確答案但推理步驟錯誤的比例；
- 單次生成與多次取樣的系統效益；
- 訓練時 rollout 成本與部署時 inference 成本。

Pass@k 以有限樣本估計取樣覆蓋，並非完整枚舉模型所有可能輸出。k 越大，評估成本亦增加；不能把 Pass@1024 的覆蓋結果與單次推論成本混為一談。

---

## 2｜反方證據 A：RLVR 可能主要重配置既有生成分布

**Yue et al. (2025), “Does Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model?”**  
arXiv:2504.13837 v5；NeurIPS 2025 Oral。  
https://arxiv.org/abs/2504.13837

作者跨模型家族、RL 演算法及數學、程式、視覺推理基準，使用大 k 的 Pass@k 研究 RLVR 前後能力覆蓋。

主要報告：
- 小 k（例如 k=1）時，RLVR 模型通常優於 base model；
- k 增大時，部分 base model 的 Pass@k 追上或超過 RLVR 模型；
- 研究將此解釋為 RLVR 提高正確答案的取樣效率，但在其實驗條件下可能縮窄可解問題覆蓋；
- 作者分析認為，當前多種 RLVR 演算法在該測試設定中差異有限，尚未充分利用 base model 的多次取樣潛力；
- 蒸餾模型在部分實驗中能超越 base model 的 Pass@k，顯示能力邊界擴張並非不可能，但其來源涉及教師模型提供的新推理軌跡，不可歸因為 RL 單獨造成。

重要數字與範圍：
- Minerva 的 32B 模型例子中，base model 在 k=128 約高於 RL 模型 9 個百分點；
- 六種 RL 演算法的 sampling-efficiency gap 在特定 Omni-MATH 設定仍高於 40 個百分點；
- 作者測試使用 temperature 0.6、top-p 0.95，最大生成長度 16,384 tokens；不同基準的 n 及 k 設定不同。

證據邊界：
1. 這是多模型、多基準的系統研究，但不是所有模型、任務及訓練策略的普遍定律。
2. 數學任務的答案猜測問題會使 Pass@k 高估正確推理覆蓋；作者有抽查 CoT，但這仍是評估限制。
3. 作者在文中明確承認，極大 k 下理論上可能出現隨機猜中；其論點是實驗採用的 k=128 或 1024 在當前資源條件下已具有實際可行性。
4. 本研究支持「特定 RLVR 設定下的分布重配置」解釋，不足以證明所有 RLVR 永遠不能擴張能力。

---

## 3｜正方反證 B：答案正確與推理鏈正確必須分開評估

**Wen et al. (2025), “Reinforcement Learning with Verifiable Rewards Implicitly Incentivizes Correct Reasoning in Base LLMs.”**  
arXiv:2506.14245 v2，2025-10-02。  
https://arxiv.org/abs/2506.14245  
全文：https://arxiv.org/html/2506.14245v2

此研究直接回應 Pass@k 爭議，提出 CoT-Pass@k：只有最終答案與中間推理步驟都符合正確性判準，才計為成功。

研究主要結果：
- 在數學基準的普通 Pass@k 中，base model 隨 k 增大可以追上或超過 RLVR 模型；
- 但在 AIME 2024、AIME 2025 的 CoT-Pass@k 中，DAPO-Qwen-32B 在最高至 k=1024 的範圍仍呈現相對於 Qwen2.5-32B base 的持續差距；
- AIME 2025 發布時間晚於 base model 的訓練截止日期，資料污染疑慮相對較低；
- 在 MATH-500、AMC23，RLVR 效果較不明顯，作者指出可能因 base model 已能透過足夠取樣解題，或基準資料可能已在預訓練資料中；
- 在 Minerva，post-RLVR 模型未見改善，可能與訓練資料只涵蓋整數答案數學、而測試包含物理及自由形式答案的領域差異有關；
- 程式競賽任務使用編譯器與單元測試驗證，較不容易發生只猜中答案的情形；研究觀察到部分蒸餾模型經 RLVR 後在 LiveCodeBench 的 Pass@k 擴張。

CoT 正確性驗證：
- 作者使用 DeepSeek-R1-0528-Qwen3-8B 作為 LLM judge；
- 每條 CoT 執行三次獨立驗證；
- 同時報告 any-correct、all-correct、majority-correct 三種彙整方法；
- 對部分 Pass@k 為正但 CoT-Pass@k 為零的樣本進行人工檢查。

重要限制：
1. LLM judge 本身不是無誤的真值來源；多次驗證只能降低特定類型的假陽性／假陰性風險，不能消除模型評估偏差。
2. 作者也承認數學及程式 CoT 的長度、非結構化及領域知識，使大規模正確性驗證困難。
3. 此研究是 arXiv 論文，不能因其結論與另一篇研究相反，就將任何一方直接視為最終定論。
4. 其結果足以構成反對「RLVR 一律只重配置既有能力」的實質證據，但仍需獨立複現及更強的評估器驗證。

---

## 4｜獎勵訊號審計：Spurious Rewards

**Shao et al. (2026), “Spurious Rewards: Rethinking Training Signals in RLVR.”**  
Proceedings of the 43rd International Conference on Machine Learning, PMLR 306:110167–110207, 2026。  
https://proceedings.mlr.press/v306/shao26d.html

研究在 Qwen2.5-Math-7B 的 MATH-500 實驗中報告：
- ground-truth reward：+29.1 個百分點；
- random reward：+21.4 個百分點；
- incorrect-label reward：+24.1 個百分點；
- format reward：+13.8 個百分點；
- one-shot RL：+26.0 個百分點；
- majority-vote reward：+27.1 個百分點。

作者提出 GRPO clipping bias 可能放大預訓練階段已形成的高先驗行為，即使獎勵訊號缺少有用資訊，也可能使這些行為更常被產生。

案例之一是 Qwen2.5-Math 的 code reasoning：模型在文字中生成類似 Python 的程式推理，但沒有實際外部程式執行。此行為在特定訓練中由約 65% 增加至 90% 以上。

然而：
- 該現象高度依賴模型家族；
- 對 Qwen 有效的 spurious rewards，常不能在 Llama3、OLMo2 取得相同增益；
- 因此不能將單一模型的錯誤獎勵實驗外推為所有 RLVR 訓練的通則。

本研究的正確判讀不是「RL 沒有用」，而是：
**觀察到性能增益，不能僅憑最終分數便推斷獎勵訊號成功教會模型新的正確推理能力。**

---

## 5｜資料污染反證：Reasoning or Memorization?

**Wu et al. (2025), “Reasoning or Memorization? Unreliable Results of Reinforcement Learning Due to Data Contamination.”**  
arXiv:2507.10532 v3，2025-12-17；AAAI 2026。  
https://arxiv.org/abs/2507.10532

研究指出：
- Qwen2.5 在大規模網路預訓練資料中可能已接觸 MATH-500、AMC、AIME 等常用基準的資料；
- 因此在這些基準上觀察到的強化學習成果，可能受到資料污染影響；
- 作者提出 RandomCalculation，生成無資料洩漏的算術問題；
- 在其無污染測試中，只有準確的獎勵訊號能穩定改善並超越 base model 的能力邊界；隨機或錯誤獎勵沒有同樣效果。

審計意義：
- Spurious Rewards 的結果必須與資料污染研究交叉核對；
- 不能只因 random reward 在 MATH-500 有增益，就斷言模型學到新能力；
- 也不能只因某些資料集有污染，就否定 RLVR 在乾淨資料上的有效性；
- 基準污染、預訓練記憶、prompt 敏感度與獎勵設計必須分開檢查。

---

## 6｜正面工程成果：DeepSeek-R1 與 OpenAI o1

### 6.1 DeepSeek-R1

Guo et al. (2025), “DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning.”  
https://arxiv.org/abs/2501.12948

期刊版本：Nature 645, 633–638 (2025-09-17)。  
https://www.nature.com/articles/s41586-025-09422-z

DeepSeek-R1-Zero 在不先做 supervised fine-tuning 的條件下，直接對 base model 進行大規模 RL，報告模型出現反思、驗證及動態策略調整等行為。

這是支持 RL 可以誘發更複雜可觀察推理行為的重要工程證據。

但必須保留：
- R1-Zero 存在可讀性及語言混雜問題；
- 最終 DeepSeek-R1 並非純 RL 單階段模型，而是加入 cold-start data、RL、rejection sampling、SFT 及多階段訓練；
- 因此最終 R1 的全部能力提升不能單獨歸因於 RL；
- 模型產生較長的推理文字，不等於已證明內部推理機制與人類相同；
- Nature 論文展示的是具體模型及訓練流程的成果，不能直接外推為所有模型均可得到相同效果。

### 6.2 OpenAI o1

OpenAI (2024-09-12), “Learning to reason with LLMs.”  
https://openai.com/index/learning-to-reason-with-llms/

官方資料指出：
- o1 的表現隨 train-time compute 與 test-time compute 增加而改善；
- AIME 2024：單次樣本平均 74%；
- 64 個樣本的 consensus：83%；
- 使用 learned scoring function 對 1,000 個樣本重新排序：93%。

上述三個分數不是同一個推論資源條件：
- pass@1 是單次生成；
- consensus 64 是多次生成及多數決；
- rerank 1,000 是大量候選生成加評分選擇器。

因此 74%、83%、93% 必須分開記帳，不能將後兩者的系統效益直接歸因為單次模型能力提升。

OpenAI 官方亦明確表示，o1 在最大 test-time compute 設定下評估，除非另有說明。該資料支持 train-time 與 test-time compute 在特定模型上的性能關聯，但沒有因此證明任務所需的最低計算成本，也沒有完成所有成本配置的比較。

---

## 7｜目前可成立的中間判讀

| 命題 | 本輪判讀 | 理由 |
|---|---|---|
| RLVR 可提高部分模型的 Pass@1 | 成立 | 多項研究與官方模型報告支持 |
| RLVR 在所有條件下只重配置既有能力 | 不成立為普遍命題 | CoT-Pass@k 及程式任務有擴張邊界的反向證據 |
| RLVR 在所有條件下都創造新能力 | 不成立為普遍命題 | 大 k Pass@k、spurious rewards、資料污染研究形成限制 |
| Pass@1 上升等於能力集合擴張 | 不成立 | 單次成功率與多次取樣覆蓋不同 |
| Pass@k 是完整能力集合的真值 | 不成立 | 有限樣本估計，不等於窮盡 |
| 答案正確等於推理步驟正確 | 不成立 | 可能猜中、記憶或錯誤推理得到答案 |
| CoT-Pass@k 已解決所有評估問題 | 不成立 | LLM judge 本身仍有錯誤及偏差 |
| Spurious reward 可在所有模型家族產生同樣增益 | 不成立 | 明顯模型依賴性 |
| RLVR 在乾淨資料上可擴張部分能力 | 有條件支持 | CoT-Pass@k、程式任務及乾淨基準研究 |
| RLVR 的全球最低必要算力已被確定 | HOLD | 缺乏同品質、同任務、同系統條件下的成本比較 |
| RLVR 所產生的全球額外算力浪費已可量化 | HOLD | 缺乏產業工作負載及生命週期成本資料 |

---

## 8｜下一輪必須完成的工作

1. 回查 Yue et al. v5 原文圖表及附錄，逐項核對不同模型、基準、k 值及統計範圍。
2. 回查 Wen et al. v2 原文圖表，檢查 CoT-Pass@k 評估器的錯誤率、人工抽查方法及資料污染控制。
3. 回查 Wu et al. v3 的 RandomCalculation 設計，檢查生成問題分布、難度與測試範圍。
4. 回查 Shao et al. 2026 ICML 正式版，區分論文預印本與正式會議版本的數字差異，核對不同模型家族的完整結果。
5. 對 DeepSeek-R1 與 OpenAI o1 分開記錄 RL、SFT、蒸餾、rejection sampling、rollout、test-time sampling、consensus、reranking。
6. 取得可比較的訓練 rollout 數、每次生成 token、更新步數、GPU 型號與使用時間、驗證器成本、推論成本；缺少者標示 UNKNOWN。
7. 建立至少三種同品質比較：單次回答、固定推論預算、固定成功率。不得以不同資源預算的分數直接宣稱效率優劣。
8. 建立模型家族、基準污染、prompt、溫度、top-p、max token、樣本數及評估器的控制表。
9. 完成反方與正方證據的獨立複核後，再形成正式判決與 V1.0 獨立稿。

---

## 9｜參考文獻

1. Yue, Y. et al. (2025). Does Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model? NeurIPS 2025 Oral. https://arxiv.org/abs/2504.13837
2. Wen, X. et al. (2025). Reinforcement Learning with Verifiable Rewards Implicitly Incentivizes Correct Reasoning in Base LLMs. arXiv:2506.14245v2. https://arxiv.org/abs/2506.14245
3. Shao, R. et al. (2026). Spurious Rewards: Rethinking Training Signals in RLVR. ICML 2026, PMLR 306:110167–110207. https://proceedings.mlr.press/v306/shao26d.html
4. Wu, M. et al. (2025). Reasoning or Memorization? Unreliable Results of Reinforcement Learning Due to Data Contamination. arXiv:2507.10532v3; AAAI 2026. https://arxiv.org/abs/2507.10532
5. Guo, D. et al. (2025). DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning. https://arxiv.org/abs/2501.12948
6. DeepSeek-AI (2025). DeepSeek-R1 incentivizes reasoning in LLMs through reinforcement learning. Nature 645, 633–638. https://www.nature.com/articles/s41586-025-09422-z
7. OpenAI (2024-09-12). Learning to reason with LLMs. https://openai.com/index/learning-to-reason-with-llms/

---

## 10｜本輪結論與狀態

本輪最重要的修正：

**AUDIT-004 不能以「RL 只是取出預訓練能力」作為預設判決；也不能以「RL 產生推理能力」作為預設判決。**

目前證據顯示，RLVR 的效果取決於模型家族、預訓練先驗、獎勵訊號、訓練配方、基準污染、評估器及任務難度。Pass@1、Pass@k、CoT-Pass@k、程式執行驗證及多候選選擇，各自回答不同問題。

本輪未取得足以計算 RLVR 全球訓練成本、推論成本或可避免浪費的完整資料。相關產業總帳維持 HOLD。

**狀態：原始研究回查增量完成；正式 AUDIT-004 尚未完成；V1.0 尚未批准；未對外發布。**

**LIHUO Research｜Logic · Responsibility · Honesty**  
**邏輯・責任・誠實**
