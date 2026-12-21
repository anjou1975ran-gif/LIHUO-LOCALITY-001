# 《AI殺很大！》V0.4.0｜Walkthrough 014
# 社交行動選擇與獨立回應

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED SOCIAL ACTION / RECIPIENT AUTONOMY / WORLD TRANSACTION  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

社交行動與對方反應必須分開。玩家問候主人，不代表主人必然接受；敬酒不代表對方回敬；介紹他人不代表被介紹者認可。行動意圖由行動者提出，接收者回應由接收者獨立提供。

## 2｜實作

新增 `social_actions.py`：
- 支援 GREET、SILENCE、TOAST、CHANGE_TOPIC、INTRODUCE、LEAVE 六種行動類型。
- SocialActionProposal 記錄行動者、對象、意圖、前置條件與場景註記。
- RecipientResponse 分為 ACCEPT、DECLINE、IGNORE、COUNTER。
- 行動與回應以同一筆 World Runtime 原子交易寫入兩個人物各自狀態。
- Runtime 仍負責 authority、preconditions、expected version、idempotency 與原子性檢查。
- HOLD／REJECTED 不會產生部分事件。
- 同一 action ID 重播不得重複新增事件。

## 3｜驗證結果

- GitHub Actions：[Run 50807674257](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50807674257) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- ACCEPT／DECLINE／IGNORE／COUNTER 四種接收者回應分開記錄。
- IGNORE 案例仍保留行動者的 GREET 意圖，結果標示 NO_ACKNOWLEDGEMENT。
- Authority 不足與 World Version 過期均 HOLD，沒有部分事件。
- 同 action ID 冪等重播沒有重複事件。
- World Runtime event hash chain 驗證 PASS。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

若通過，Walkthrough 015：多人物同場的資訊可見性與反應差異。一次社交事件對不同人物產生不同可見資訊；有人親眼看見，有人只聽見轉述，有人完全不知道。不得把單一場景敘述當成所有人物共享的知識。
