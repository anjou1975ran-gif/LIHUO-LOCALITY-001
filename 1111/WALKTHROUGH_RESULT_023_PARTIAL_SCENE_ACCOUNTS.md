# 《AI殺很大！》V0.4.0｜Walkthrough 023
# 部分場景可見性與未裁決的資訊衝突

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED PARTIAL SCENE ACCOUNT / OBSERVER-OWNED EVIDENCE / UNRESOLVED DIFFERENCE  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / BRANCH ISOLATED / NOT DEPLOYED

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

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- action-only／response-only 部分視角；
- observation ownership；
- 未觀察內容維持 UNKNOWN；
- 不同解讀並存且不自動裁決；
- Runtime ledger 與知識帳本唯讀。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 024：資訊來源可信度與人物自身利害。不同人物可對同一來源給予不同可信度，但可信度必須有各自的證據、利益位置與不確定性；不可把角色立場直接當成真假裁決。
