# 《AI殺很大！》V0.4.0｜Walkthrough 015
# 多人物資訊不對稱與獨立反應

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED PER-CHARACTER KNOWLEDGE / RUMOR PROVENANCE / REACTION PLANNING  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

同一事件不等於所有人物共享同一份知識。每個人物依自己實際觀察、授權轉述與資訊來源形成不同反應：
- 親眼或直接觀察者：可以依已知事實考慮回應。
- 只收到謠言者：只能驗證、尋找來源或保持沉默，不得把謠言當作已證實事實。
- 沒有接觸資訊者：不得出現事件專屬反應選項。

## 2｜實作

新增 `social_reactions.py`：
- 依 actor 自己的 knowledge ledger 建立 ReactionPlan。
- 分為 KNOWN_FACT、RUMOR_ONLY、NO_ACCESS。
- 不同資訊狀態提供不同候選反應。
- 謠言的不確定性標籤完整保留。
- Planner 只提出候選，不執行社交行動、不修改 World Runtime。

## 3｜驗證結果

- GitHub Actions：[Run 50807877667](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50807877667) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- npc-host：KNOWN_FACT，可選擇 ACKNOWLEDGE／ASK_FOLLOW_UP／STAY_SILENT。
- npc-companion：RUMOR_ONLY，只能 VERIFY_DISCREETLY／SEEK_SOURCE／STAY_SILENT，並保留不確定性。
- npc-senior-guest：NO_ACCESS，沒有事件專屬反應選項。
- Rumor 未升格為 fact；Planner 唯讀；World Runtime 未改變。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

若通過，Walkthrough 016：社交記憶與關係更新。一次互動的結果可以改變人物對關係的主觀評估，但必須保留更新前後版本、依據、時間與不確定性，不得直接把一次接受或拒絕變成永久信任／敵意。
