# 《AI殺很大！》V0.4.0｜Walkthrough 044
# 上海飯局：雙向關係評估不對稱

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

## 目標

同一組飯局事件，客人與主人依自己的觀察形成不同的信任、尊重與熟悉度評估。任何一方都不能代寫或讀取對方的私有關係紀錄。

## 實作

新增 `reciprocal_relationship_asymmetry_044.py`：
- 同一 action_id 對應兩個人物各自的 observation。
- 每方只可使用自己的 observation 建立關係評估。
- 關係歷史以 actor/counterpart 有向 pair 隔離。
- 不要求雙方對同一事件有相同評價。
- 不修改 World Runtime。

## 驗證

預定 compileall、9 項單元測試與 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 限制

評估分數仍是明確輸入，不代表心理真值；尚未連接長期人物記憶與跨場景演化。
