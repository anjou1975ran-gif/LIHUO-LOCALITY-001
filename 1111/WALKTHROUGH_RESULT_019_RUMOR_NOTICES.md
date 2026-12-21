# 《AI殺很大！》V0.4.0｜Walkthrough 019
# 傳聞更正、撤回與下游通知

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED RUMOR CORRECTION / RETRACTION / DOWNSTREAM NOTICE  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / MAIN NOT MODIFIED / NOT DEPLOYED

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

## 3｜驗證結果

- GitHub Actions：[Run 50810831496](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50810831496) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- CORRECT 通知保留 corrected claim；RETRACT 通知不允許替代 claim。
- 初始通知要求發出者持有來源 verified observation，並檢查授權。
- 下游通知只可送給持有直接子傳聞的收件者，且逐跳檢查授權。
- 通知鏈 npc-host → npc-companion → player；兩位收件者均有各自通知紀錄。
- 原始 rumor 及轉傳 rumor 均未刪除或覆寫。
- World Runtime 未改變。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 020：人物對更正的接受、懷疑、拒絕與延遲反應。收到更正不等於相信更正；每個人物必須獨立形成自己的 belief revision，並保留其原有資訊與信心狀態。
