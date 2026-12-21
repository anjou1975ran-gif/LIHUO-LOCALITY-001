# 《AI殺很大！》V0.4.0｜Walkthrough 019
# 傳聞更正、撤回與下游通知

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED RUMOR CORRECTION / RETRACTION / DOWNSTREAM NOTICE  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

更正與撤回不能抹除人物曾經聽過的內容。每一份通知都必須指向具體 rumor ID，並保留通知傳遞路徑。只有實際收到通知的人，才算已被通知。

## 2｜實作

擴充 `character_knowledge.py`：
- RumorNoticeType：CORRECT／RETRACT。
- RumorNotice 保留 target rumor、issuer、corrected claim、explanation、source、parent notice 與通知鏈。
- 初始更正要求發出者持有同一來源的 verified observation，並依來源政策授權。
- 下游轉送要求收件者持有該 rumor 的直接子傳聞，且每一跳都授權。
- notices_for(actor) 查詢實際收到的通知。
- 原始 rumor 不刪除、不覆寫；更正和撤回均為 append-only 通知。

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- 更正／撤回格式約束；
- 來源證據與授權；
- 下游直接子傳聞匹配；
- 通知實際送達追蹤；
- 原始 rumor 保留與 Runtime 唯讀。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 020：人物對更正的接受、懷疑、拒絕與延遲反應。收到更正不等於相信更正；每個人物必須獨立形成自己的 belief revision，並保留其原有資訊與信心狀態。
