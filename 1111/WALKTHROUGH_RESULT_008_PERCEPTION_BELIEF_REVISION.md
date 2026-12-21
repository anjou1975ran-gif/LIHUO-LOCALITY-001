# 《AI殺很大！》V0.4.0｜Walkthrough 008
# 觀察、傳聞、推論與信念修正

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED PERCEPTION / EVIDENCE OWNERSHIP / APPEND-ONLY BELIEF HISTORY  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

人物的認知輸入至少需要區分：
- DIRECT：直接觀察到的來源事件。
- PARTIAL：對來源事件的局部觀察，不等於完整事實。
- HEARSAY：接收到的轉述／謠言，保留轉述來源。
- INFERENCE：人物根據自己已取得的事實或觀察形成的推論。

信念不是事實，也不是一次形成後永不改變。修正必須新增版本、標示被取代版本與修正理由，不得覆寫舊判斷。

## 2｜實作

新增 `perception_ledger.py`：
- Direct／partial perception 必須有可存取的 World Runtime event source。
- Hearsay 必須引用該人物實際收到的 InformationRumor。
- Inference 的 basis 只能引用該人物自己的 known facts 或 perception records。
- 每筆 perception 記錄 reliability label、uncertainty label 與 source provenance。
- BeliefVersion 以 append-only 歷史保存；revision 必須指向最新版本，拒絕 stale overwrite。
- Perception 與 belief revision 不修改 World Runtime。

## 3｜預定驗收

- 直接觀察的來源權限。
- 部分觀察不自動升格成 canonical fact。
- 未收到的 rumor 不可冒充 hearsay。
- 推論不可引用別人的私人觀察。
- 新判斷可修正舊判斷，但舊版本仍完整保留。
- stale revision、未授權 source 與跨人物 basis 均拒絕。

## 4｜驗證結果

- GitHub Actions：[Run 50803241677](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50803241677) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- Direct／partial／hearsay／inference 模式區分均通過測試。
- 未授權直接觀察、未收到的 hearsay、跨人物 perception basis、stale belief revision 均遭拒絕。
- Belief revision 保留舊版本並以 supersedes_version_id 指向前版。
- World Runtime version 維持 2；沒有正式 SAVE、沒有 MAIN 修改、沒有部署。

## 5｜下一步

若通過，Walkthrough 009：人物長期記憶與遺忘／記憶衰退策略。需區分事件史不可改寫、人物可用記憶可衰退、錯誤信念可保留歷史但被標記為 superseded。
