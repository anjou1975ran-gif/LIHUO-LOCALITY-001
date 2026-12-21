# 《AI殺很大！》V0.4.0｜Walkthrough 021
# 更正通知後的人物行動

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED BEHAVIOR PLANNING / EXPLICIT ACTION SELECTION / RUNTIME ADJUDICATION  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / BRANCH ISOLATED / NOT DEPLOYED

## 1｜結構決定

人物對更正通知的態度，不等於人物必然採取某個行動：
- ACCEPT 不強制道歉或致謝；
- DOUBT 不強制追問；
- REJECT 不強制敵對；
- DEFER 不強制沉默。

行動選擇與世界後果必須分開。Planner 提供候選；人物明確選擇後，才將 SocialActionProposal 交給 Runtime。

## 2｜實作

新增 `notice_behavior.py`：
- 依人物自己的 NoticeStance 提供候選行動。
- 只接受本人實際收到且已回應的 notice。
- 驗證所選行動必須屬於候選集合。
- Planner 與 selection validation 都不提交 Runtime 事件。

擴充 `social_actions.py`：
- ACKNOWLEDGE_CORRECTION
- ASK_FOLLOW_UP
- VERIFY_INDEPENDENTLY
- STATE_DISAGREEMENT
- WAIT_AND_OBSERVE

這些行動只有在明確建立 SocialActionProposal 並通過 Runtime 授權、版本及前置條件檢查後才形成世界事件。

## 3｜驗證結果

- GitHub Actions：[Run 50811419708](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50811419708) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- DEFER 產生 WAIT_AND_OBSERVE／ASK_FOLLOW_UP／CHANGE_TOPIC／SILENCE 候選。
- Planner 不自動執行；明確選擇 WAIT_AND_OBSERVE 後才提交 Runtime transaction。
- Runtime version 2 → 4；對方回應 IGNORE，事件仍如實保留。
- 接受更正不強制道歉；拒絕更正不強制敵對。

**倉庫操作異常紀錄：** 本輪曾因一次 create_file 呼叫漏傳 branch 參數，短暫將 notice_behavior.py 寫入預設分支；隨即以 delete_file 刪除。該檔目前只存在於本工作分支。預設分支的建立與刪除提交仍留在 Git 歷史中，故不能宣稱 MAIN 歷史完全未變。

沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 022：行動後的關係與情報雙重後果。把行動者意圖、對方反應、Runtime 事件、各人物觀察與關係評估更新分開，避免一筆事件直接替所有人物寫入相同的關係結論。
