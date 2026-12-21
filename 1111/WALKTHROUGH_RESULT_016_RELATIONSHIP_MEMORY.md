# 《AI殺很大！》V0.4.0｜Walkthrough 016
# 社交記憶與關係評估版本更新

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED RELATIONSHIP MEMORY / APPEND-ONLY REVISION / EVIDENCE OWNERSHIP  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / MAIN NOT MODIFIED / NOT DEPLOYED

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

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- 證據所有權、版本衝突、歷史保留、主觀不確定性與唯讀性。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

若通過，Walkthrough 017：多人宴席的關係網絡與局部情報傳播。以多人物、多關係視角建立場景，觀察同一事件如何經由不同轉述鏈傳遞、變形或中斷。
