# 《AI殺很大！》V0.4.0｜Walkthrough 021
# 更正通知後的人物行動

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED BEHAVIOR PLANNING / EXPLICIT ACTION SELECTION / RUNTIME ADJUDICATION  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / MAIN NOT MODIFIED / NOT DEPLOYED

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

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- ACCEPT／REJECT／DEFER 的候選差異；
- 不自動行動；
- 明確選擇後 Runtime 才提交；
- 接收者獨立回應；
- 唯讀規劃與 Runtime 交易驗證。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 022：行動後的關係與情報雙重後果。把行動者意圖、對方反應、Runtime 事件、各人物觀察與關係評估更新分開，避免一筆事件直接替所有人物寫入相同的關係結論。
