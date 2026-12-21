# 《AI殺很大！》V0.4.0｜Walkthrough 012
# 注意力轉移、中斷與恢復成本

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED FOCUS SWITCHING / SUSPENDED TASK / RECOVERY COST  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

人物被打斷時，原本的任務不應消失，也不應在插曲結束後瞬間無成本恢復。必須保存：
- 中斷前的任務與上下文；
- 插入的新任務；
- 中斷原因；
- 中斷時間；
- 恢復成本。

多重中斷採堆疊方式保存，按後進先出順序恢復。當前任務未完成前，不可直接恢復更早的任務。

## 2｜實作

新增 `attention_switching.py`：
- 每個人物有獨立 active focus 與 suspended focus stack。
- Interrupt 將原任務完整保存，並切換至新任務。
- Complete 明確結束當前任務。
- Resume 恢復最近一次被中斷的任務，並記錄 recovery_cost_paid。
- 所有轉換寫入 append-only transition history。
- 禁止跨人物中斷、無 active task 中斷及任務狀態非法切換。

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- 原任務保存、恢復成本、巢狀中斷、歷史保留、跨人物隔離。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

若通過，Walkthrough 013：人物社交狀態與互動負荷。把注意力壓力與關係、地位、席位、禮節及當前互動責任連接起來，但不得把文化規則寫成僵硬的單一腳本。
