# 《AI殺很大！》V0.4.0｜Walkthrough 032
# 關係記憶、時間與重新協商

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

## 研究結論

歷史事件、人物記憶、當前承諾與時間效力必須分離。同一事件可以在不同人物心中留下不同記憶；記憶不是世界真相。時間經過可以觸發重新檢視，但不能默默讓承諾失效。重新協商須由一方提出、另一方接受，並保留舊條款。

## 實作

新增 `relationship_time_032.py`：
- RelationshipHistory 指向不可變 World Runtime event。
- Memory 由各人物獨立持有，保留個別敘述與信心程度。
- Commitment 必須經 counterparty 接受才成為 ACTIVE。
- review_after 只觸發檢視，不自動到期。
- expires_at 必須明確設定，且世界版本到期後才可 expire。
- Renegotiation 雙方同意後才 SUPERSEDE 舊承諾並建立新承諾。
- 舊條款永久保留於歷史記錄。
- 關係記憶操作不改變 Runtime。

## 驗證

預定 compileall、10 項單元測試及 clean-process walkthrough。未取得 Runner 結果前不宣稱 PASS。

## 下一步

Walkthrough 033：人物記憶更新、遺忘與錯誤記憶修正。記憶修訂必須保留修訂歷史，不得反向改寫原始世界事件。
