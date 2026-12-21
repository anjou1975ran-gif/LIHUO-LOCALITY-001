# 《AI殺很大！》V0.4.0｜Walkthrough 027
# 傳聞來源鏈完整性、偽造與循環檢查

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED PROVENANCE INTEGRITY / RELAY AUTHORIZATION / HOLD-UNKNOWN  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / BRANCH ISOLATED / NOT DEPLOYED

## 1｜結構決定

來源鏈缺失不能當成新來源；來源鏈矛盾不能靠猜測修補：
- root observation 缺失 → UNKNOWN；
- relay chain 缺失 → UNKNOWN；
- actor 重複、hop count 錯誤、parent 不連續 → HOLD；
- parent rumor 找不到 → HOLD；
- 任一跳未授權 → HOLD；
- 只有完整且逐跳驗證的來源鏈才標記 VERIFIED。

## 2｜實作

新增 `rumor_provenance_audit.py`：
- 驗證 root observation 唯一性、來源人物、source event 與 fact ID。
- 驗證 relay chain、recipient、immediate relay actor、hop count、transformation history。
- 驗證每一跳均符合原始來源政策授權。
- 遞迴檢查 parent rumor 與 parent chain continuity。
- 狀態只輸出 VERIFIED／HOLD／UNKNOWN，不自動修復或升格。

CharacterKnowledgeLedger 新增 `relay_is_authorized`，供審計器檢查單一 relay edge。

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- 合法兩跳鏈；
- root 缺失；
- relay cycle；
- parent 缺失與鏈斷裂；
- 未授權 relay edge；
- audit 唯讀。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 028：對抗性訊息與策略性謊言。區分錯誤、誤解、刻意隱瞞、蓄意欺騙與證據不足；系統不能只因人物有利益衝突便判定其說謊，必須保留意圖 UNKNOWN，並等待可驗證的矛盾證據。
