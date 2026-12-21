# 《AI殺很大！》V0.4.0｜Walkthrough 041
# 上海飯局：謠言傳遞、修正與撤回

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** ISOLATED CANDIDATE PASS / 10 TESTS PASS / NOT DEPLOYED

## 目標

驗證一則未經證實的飯局傳聞如何跨人物傳播，保留來源、轉述鏈與不確定性，並由具備來源證據者發出修正或撤回通知。

## 實作

新增 `banquet_rumor_chain_041.py`：
- Rumor 可跨多跳轉傳，保留 original source、parent rumor、relay chain、hop count、transformation chain。
- exact rumor-forward 仍然是 rumor，不升格為 verified observation。
- 只有持有來源 verified observation 且具備授權 relay edge 的人物可發出修正/撤回。
- 修正通知可沿直接 rumor descendant 傳遞。
- Correction/retraction 不刪除原 rumor，不改寫 World Runtime。

## 驗證結果

- GitHub Actions：[Run 50896468346](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50896468346) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：10/10 PASS。
- Clean-process walkthrough：PASS。
- Rumor chain：2 hops，保留 original source、parent rumor 與 uncertainty。
- Rumor 未轉成 verified observation。
- Correction notice 成功沿直接 rumor descendant 傳遞。
- 原 rumor 保留；retraction 也是通知，不是刪除。
- World Runtime 與 canonical event ledger 未改變。
- SAVE：NONE；MAIN modification：NONE；deployment：NONE。

第一輪測試的錯誤來自測試對驗證順序與循環路徑的錯誤假設；修正成真實授權路徑後，第二輪 Runner 通過。

## 限制

目前只驗證固定來源事件與兩跳傳聞鏈；尚未模擬人物主動查證、自然語言語義比對或長期信任變化。
