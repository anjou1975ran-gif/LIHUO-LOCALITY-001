# Transformer 的 Attention，不是人類心理注意力的直接測量

Transformer 架構中的 Attention 是一種計算機制，用來根據輸入表示之間的關係，形成資訊加權與更新。它的名稱借用了「注意力」這個日常語彙，但不能因此把數學運算直接等同於人類心理學中的注意、意識或主觀感受。

理火生成動力學在討論注意力分配時，試圖分析哪些輸入關係或概念在生成過程中取得較高影響力。這可以作為功能性分析語言，但不能把模型的 attention weights 直接解讀成「模型正在想什麼」或「它真正關注什麼」。

## 三個不同層次

- **Transformer Attention：** 模型架構中的計算操作，有其數學定義與實作方式；
- **功能性注意力分析：** 研究某些輸入、概念或關係如何影響輸出；
- **人類心理注意：** 涉及人的認知、主觀經驗與心理機制，需要獨立的理論與證據。

這三者可以互相啟發，但不能僅憑同名就視為同一個機制。

## 避免把可視化當成內部真相

即使某種工具能顯示 attention weights 或其他中間資料，也不代表它完整揭露了模型生成過程。可視化結果需要與任務、模型版本、層、頭、資料、干預實驗及替代解釋一起檢查。

如果理火提出的功能性注意力或 PATH 模型無法與既有 Transformer 機制區分，就應縮小主張，而不是把既有數學操作重新命名成已被證明的心理機制。

**模型有 Attention 計算，不等於它具有人的注意經驗；理論比喻也不能取代機制證據。**

## 立場與證據界線

本文整理理火生成動力學與 Transformer Attention 的法位界線，不宣稱 attention weights 無用，也不判定 AI 是否具有主觀經驗。

## 原始來源

- `press/theory/V3/LIHUO_THEORY_V3_ZH_OFFICIAL.md`，PART C 第二十二節。
- Vaswani et al. (2017), [*Attention Is All You Need*](https://arxiv.org/abs/1706.03762).
- `perspectives/ai-ontology/07_compute_and_communication_are_distinct_but_interdependent.md`

*本文為計算機制與心理概念的區分，不是對 AI 意識的判定。*