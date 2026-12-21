# 《AI殺很大！》V0.4.0｜Walkthrough 009
# 人物記憶生命週期、衰退與修正

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED MEMORY LIFECYCLE / RECALL DECAY / APPEND-ONLY CORRECTION  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

事件史、人物知情、人物觀察與人物可回想的記憶不是同一層：
- World Runtime event ledger：不可由記憶衰退或遺忘改寫。
- Character Knowledge：人物取得的事實。
- Perception：人物當時看到、聽到或推論的內容。
- Character Memory：人物在特定時間仍可提取的記憶。

記憶衰退只影響可提取性，不刪除歷史。修正記憶新增版本並保留舊版本及修正理由。

## 2｜實作

新增 `character_memory.py`：
- FACT／PERCEPTION／RUMOR 記憶來源必須屬於該人物自己的知情或觀察視圖。
- 每筆記憶包含初始強度、逐 tick 衰退係數與 recall threshold。
- Retrieval strength 以 deterministic decay 計算；低於 threshold 時標示不可提取，但記錄仍保留。
- Explicit forgetting 寫入 ForgetEvent，不刪除記憶記錄。
- Correction 新增 memory entry，標示 supersedes 與 correction reason；舊版本標記為 superseded，完整歷史可查。
- 時間 tick 不允許倒退。
- 記憶層不寫入 World Runtime。

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- ownership、decay、explicit forget、correction chain、event immutability。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

若通過，Walkthrough 010：記憶檢索、注意力與情境相關性。檢索不是把所有記憶全部灌入 LLM，而是根據當前場景與人物目標選出可用記憶，並保留 UNKNOWN 與低信心標記。
