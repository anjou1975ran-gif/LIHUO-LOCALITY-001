# 《AI殺很大！》V0.4.0｜Walkthrough 042
# 上海飯局：人物獨立信念修正

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** ISOLATED CANDIDATE PASS / 10 TESTS PASS / NOT DEPLOYED

## 目標

收到傳聞修正或撤回通知後，接收者可自行接受、拒絕或暫緩判斷。信念修正必須由接收者本人持有的 rumor/notice 支持，且不可改寫 verified observation 或 Runtime 事實。

## 實作

新增 `actor_belief_revision_042.py`：
- 三種評估：ACCEPT_CORRECTION、REJECT_CORRECTION、SUSPEND_JUDGMENT。
- 每筆 revision 綁定 actor、rumor、notice 與不確定性標籤。
- 只有通知接收者本人可修正自己持有的 rumor。
- 接受修正要求 CORRECT notice；撤回通知不能當作更正內容。
- 歷史採 append-only，透過 supersedes_revision_id 防止 stale update。
- 不寫入 canonical knowledge observations 或 World Runtime。

## 驗證結果

- GitHub Actions：[Run 50896987524](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50896987524) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：10/10 PASS。
- Clean-process walkthrough：PASS。
- Recipient revisions：SUSPEND_JUDGMENT → ACCEPT_CORRECTION，append-only history 2 entries。
- Original rumor retained; verified observations unchanged.
- Runtime events/version/hash unchanged.
- SAVE：NONE；MAIN modification：NONE；deployment：NONE。

首輪測試暴露 rumor fixture ID 由來源觀察唯一決定、以及接收者持有權檢查順序的測試假設問題；補足不同來源觀察與真實通知轉傳後，Runner 通過。

## 限制

此處理的是 actor-owned explicit assessment，不代表自動推斷真假、改變其他人物信念，或學習長期人格。
