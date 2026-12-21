# 《AI殺很大！》V0.4.0｜Walkthrough 023
# 部分場景可見性與未裁決的資訊衝突

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED PARTIAL SCENE ACCOUNT / OBSERVER-OWNED EVIDENCE / UNRESOLVED DIFFERENCE  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / BRANCH ISOLATED / NOT DEPLOYED

## 1｜結構決定

人物只知道自己實際觀察到的部分：
- 只看到敬酒行動的人，不得自動知道主人如何回應；
- 只看到主人反應的人，不得自動知道完整行動意圖；
- 對同一反應的不同解讀可以並存；
- 外部審計可以標示差異，但不能替人物選擇相信哪一份。

## 2｜實作

新增 `partial_scene_accounts.py`：
- ActorSceneAccount 只由該人物自己的 observations 建立。
- 未觀察到的 action 或 response 明確標記 UNKNOWN。
- SceneAccountAuditor 比較不同人物對同一 action 的局部帳本。
- 不同解讀以 UNRESOLVED_DIFFERENCE 保留。
- 比較結果不寫入 CharacterKnowledge、Belief、Relationship 或 Runtime。

## 3｜驗證結果

- GitHub Actions：[Run 50881068551](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50881068551) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- player 只觀察到敬酒行動，recipient_response 保持 UNKNOWN。
- npc-senior-guest 只觀察到主人反應，actor_action 保持 UNKNOWN。
- npc-host 與 npc-senior-guest 對同一回應形成不同解讀。
- Auditor 標示 UNRESOLVED_DIFFERENCE，automatic_winner=null。
- Runtime ledger 完整性有效，version 4；比較未改寫 Runtime、Knowledge 或角色信念。

本輪僅隔離分支；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 024：資訊來源可信度與人物自身利害。不同人物可對同一來源給予不同可信度，但可信度必須有各自的證據、利益位置與不確定性；不可把角色立場直接當成真假裁決。
