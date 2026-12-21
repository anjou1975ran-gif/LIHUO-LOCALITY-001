# 《AI殺很大！》V0.4.0｜Walkthrough 022
# 社交行動後的觀察與關係雙重後果

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED SOCIAL AFTERMATH / ACTOR-OWNED OBSERVATION / RELATIONSHIP REVISION  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / BRANCH ISOLATED / NOT DEPLOYED

## 1｜結構決定

一筆社交事件至少包含不同層次：
1. 行動者的意圖；
2. 對方實際回應；
3. Runtime 已提交的世界事件；
4. 各觀察者實際獲准看到的事件；
5. 各人物依自己觀察形成的關係評估。

這些資料不可互相代替。觀察者的解讀不會反向改寫 Runtime 事實，也不會自動成為其他人的認知。

## 2｜實作

新增 `social_action_aftermath.py`：
- ActionObservationPolicy 明確指定某事件可被哪些人物觀察。
- ActionObservation 保存 Runtime event、action ID、原始 event value、觀察者自己的解讀、信心及不確定性。
- 每個人物只能讀取自己持有的觀察紀錄。
- RelationshipRevision 必須引用該人物自己的觀察。
- 關係評估依 actor/counterpart 分開保存，並以 append-only 版本鏈修訂。
- 不自動寫入 Runtime，不改寫原始行動或回應事件。

## 3｜驗證結果

- GitHub Actions：[Run 50880793050](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50880793050) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- 行動與回應分別保留為兩筆 Runtime events，action_id 關聯一致。
- player、npc-host、npc-senior-guest 對同一個 IGNORE response 各自形成不同解讀。
- 未授權觀察者無法建立 observation。
- 關係修訂只能引用該人物自己的 observation；不同方向的關係評估分開保存。
- 關係版本採 append-only；過期 supersedes 版本遭拒。
- Runtime ledger 驗證有效；Runtime version 4；觀察與評估不改寫世界事件。

本輪僅隔離分支；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 023：觀察可見性與資訊衝突。研究不同人物只看到部分事件時，如何形成互相矛盾但各自有根據的認知；當兩份觀察衝突時，不得由全知敘事者自動裁決人物相信哪一份。
