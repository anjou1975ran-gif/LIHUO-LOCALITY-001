# 《AI殺很大！》V0.4.0｜Walkthrough 041
# 上海飯局：謠言傳遞、修正與撤回

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

## 目標

驗證一則未經證實的飯局傳聞如何跨人物傳播，保留來源、轉述鏈與不確定性，並由具備來源證據者發出修正或撤回通知。

## 實作

新增 `banquet_rumor_chain_041.py`：
- Rumor 可跨多跳轉傳，保留 original source、parent rumor、relay chain、hop count、transformation chain。
- exact rumor-forward 仍然是 rumor，不升格為 verified observation。
- 只有持有來源 verified observation 且具備授權 relay edge 的人物可發出修正/撤回。
- 修正通知可沿直接 rumor descendant 傳遞。
- Correction/retraction 不刪除原 rumor，不改寫 World Runtime。

## 驗證

預定 compileall、10 項單元測試與 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 限制

目前只驗證固定來源事件與兩跳傳聞鏈；尚未模擬人物主動查證、自然語言語義比對或長期信任變化。
