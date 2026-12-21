# 《AI殺很大！》V0.4.0｜Walkthrough 022
# 社交行動後的觀察與關係雙重後果

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED SOCIAL AFTERMATH / ACTOR-OWNED OBSERVATION / RELATIONSHIP REVISION  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / BRANCH ISOLATED / NOT DEPLOYED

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

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- 行動意圖與對方回應分離；
- 不同觀察者可有不同解讀；
- 未授權觀察者遭拒；
- 關係評估必須引用 actor-owned observation；
- 關係版本 append-only；
- Runtime ledger 完整性及唯讀。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 023：觀察可見性與資訊衝突。研究不同人物只看到部分事件時，如何形成互相矛盾但各自有根據的認知；當兩份觀察衝突時，不得由全知敘事者自動裁決人物相信哪一份。
