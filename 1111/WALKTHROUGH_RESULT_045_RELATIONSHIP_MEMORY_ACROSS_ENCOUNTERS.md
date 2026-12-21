# 《AI殺很大！》V0.4.0｜Walkthrough 045
# 上海飯局：跨飯局人物關係記憶

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

## 目標

讓人物在不同飯局之間延續自己的關係記憶。第二次見面不是重新歸零，而是根據新的個人觀察，在自己的前一版關係狀態上追加變化。

## 實作

新增 `relationship_memory_across_encounters_045.py`：
- 以 actor/counterpart 有向 pair 保存獨立歷史。
- 每次關係更新必須引用該 actor 自己持有、且觀察對象正確的 ActionObservation。
- 同一 encounter 不得重複計入；下一版必須來自不同 action_id。
- 新增 delta 累積於上一版熟悉度、信任度、尊重度，不重設未變動維度。
- append-only history 保留每次見面與 supersession。
- 不修改 World Runtime。

## 驗證

預定 compileall、10 項單元測試與 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 限制

目前記憶只在本次 ledger 實例生命週期內保存；尚未實作跨程序 durable SAVE、人物主動回想或自然語言記憶檢索。
