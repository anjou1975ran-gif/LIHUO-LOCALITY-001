# 《AI殺很大！》V0.4.0｜Walkthrough 016
# 社交記憶與關係評估版本更新

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED RELATIONSHIP MEMORY / APPEND-ONLY REVISION / EVIDENCE OWNERSHIP  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

一次互動不會自動把人物關係永久改寫成信任或敵意。人物只能依自己實際取得的證據，修訂自己對另一人物的主觀評估。

每次修訂必須保留：
- 前一版本與新版本；
- 修訂理由；
- 證據種類與來源；
- 信心與不確定性；
- 版本先後與 World Runtime 當前版本。

## 2｜實作

新增 `relationship_memory.py`：
- 每個 actor 對每個 counterpart 有獨立評估歷史。
- 熟悉、信任、尊重、關係利害、信心分開保存。
- 證據只接受 actor 自己已知的 fact、perception 或 rumor。
- 修訂必須指向最新版本，過期版本寫入遭拒。
- 新版本 append-only，不覆蓋舊版本。
- 不確定性不得省略。
- 單次互動不會自動改寫關係分數。

## 3｜驗證結果

- GitHub Actions：[Run 50808151420](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50808151420) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- 關係評估 v1 → v2 append-only 保存，舊版本未覆蓋。
- 版本衝突遭拒；私人或人物未知證據不能用於修訂。
- 信任評估由 0.50 修訂為 0.45，confidence 降至 0.30，並保留「ambiguous; do not infer hostility」。
- 對方人物無法讀取玩家的私人關係評估歷史。
- World Runtime 未修改；沒有自動把單次互動變成永久關係狀態。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

若通過，Walkthrough 017：多人宴席的關係網絡與局部情報傳播。以多人物、多關係視角建立場景，觀察同一事件如何經由不同轉述鏈傳遞、變形或中斷。
