# 《AI殺很大！》V0.4.0｜Walkthrough 046
# 上海飯局：人物選擇性回憶與情境檢索

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** ISOLATED CANDIDATE PASS / 12 TESTS PASS / NOT DEPLOYED

## 目標

人物再次見到某人時，只能檢索自己對該人物的既有觀察與關係歷史；再依目前場合關鍵詞挑選相關記憶。不得讀取對方的私有記憶。

## 實作

新增 `selective_contextual_recall_046.py`：
- 查詢必須指定 actor 與 counterpart。
- 只搜尋 actor 自己的 ActionObservation 與有向關係歷史。
- 可按關鍵詞、事件類型、最低信心值及最大筆數篩選。
- 保留 source ID、action ID、時間版本、confidence、uncertainty 與原始解讀。
- 關係修訂保留 basis observation ID 與關係分數。
- 結果按時間順序排列；超過上限時保留最新相關紀錄。
- 關鍵詞使用可解釋的詞面重疊，不宣稱語義理解或心理推理。
- 檢索不改變 Runtime 或記憶。

## 驗證結果

- GitHub Actions：[Run 50899290310](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50899290310) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：12/12 PASS。
- Clean-process walkthrough：PASS。
- Business/introduction context retrieved only matching guest-owned observation and its relationship revision (2 records).
- All returned records actor-owned and counterpart-scoped.
- Source IDs, confidence, uncertainty and chronological order preserved.
- Runtime ledger valid; SAVE：NONE；MAIN modification：NONE；deployment：NONE。

首輪測試暴露 fixture keyword 不符 Runtime API；第二輪暴露 RelationshipState043 沒有直接 action/time 欄位。修正為沿 basis observation 讀取來源 action/time，並讓 event-type filter 同時作用於關係修訂。最終 Runner 全部通過。

## 限制

尚未連接 LLM 語義排序、人物主動回憶、跨程序 durable SAVE 或實際對話生成。
