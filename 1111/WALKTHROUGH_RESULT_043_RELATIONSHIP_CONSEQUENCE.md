# 《AI殺很大！》V0.4.0｜Walkthrough 043
# 上海飯局：人物各自的關係後果

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

## 目標

讓人物根據自己實際觀察到的社交事件，形成自己的熟悉度、信任與尊重變化。不得將別人的觀察、私下情報或未證實傳聞當成自己的證據。

## 實作

新增 `relationship_consequence_043.py`：
- 每筆關係變化必須引用 actor 自己的 ActionObservation。
- Observation 必須涉及指定 counterpart。
- 熟悉度、信任、尊重以 append-only revision 保存。
- 每筆保留 confidence、uncertainty、interpretation 與 supersession。
- Rumor 本身不能作為關係變化證據。
- 不修改 World Runtime。

## 驗證

預定 compileall、9 項單元測試與 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 限制

初始分數與變化量仍由呼叫端提供；這不是自動心理學模型，也不代表客觀關係真相。
