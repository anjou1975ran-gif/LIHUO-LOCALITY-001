# 《AI殺很大！》V0.4.0｜Walkthrough 027
# 傳聞來源鏈完整性、偽造與循環檢查

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED PROVENANCE INTEGRITY / RELAY AUTHORIZATION / HOLD-UNKNOWN  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / BRANCH ISOLATED / NOT DEPLOYED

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

## 3｜驗證結果

- GitHub Actions：[Run 50882706200](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50882706200) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- 合法兩跳來源鏈：VERIFIED。
- root observation 缺失：UNKNOWN，不自動補造。
- relay chain 缺失：UNKNOWN。
- 重複 actor／循環路徑、hop count 錯誤、parent 缺失或鏈斷裂：HOLD。
- 未授權 relay edge：HOLD。
- audit 不修補、不升格、不改寫 Runtime／Knowledge。

**倉庫操作異常：** 本輪一次 create_file 呼叫漏傳 branch 參數，短暫把 `rumor_provenance_audit.py` 寫入預設分支；已立即刪除，並在本隔離分支重建。預設分支目前查證該檔不存在，但建立／刪除提交仍留在 Git 歷史。不得宣稱預設分支歷史未變。

沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 028：對抗性訊息與策略性謊言。區分錯誤、誤解、刻意隱瞞、蓄意欺騙與證據不足；系統不能只因人物有利益衝突便判定其說謊，必須保留意圖 UNKNOWN，並等待可驗證的矛盾證據。
