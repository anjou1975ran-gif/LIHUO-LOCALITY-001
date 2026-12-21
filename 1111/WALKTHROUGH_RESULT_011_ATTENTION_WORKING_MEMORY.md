# 《AI殺很大！》V0.4.0｜Walkthrough 011
# 注意力競爭與有限工作記憶

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED ATTENTION / WORKING-MEMORY CAPACITY / EVIDENCE OWNERSHIP  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

人物同時面對多個線索時，不代表所有線索都進入意識或工作記憶。注意力必須受容量限制，並由人物目標、緊迫度、顯著性及社交壓力競爭決定。

未被選中的線索只能標示為未注意／延後，不能被敘事層寫成「人物已經看見或知道」。

## 2｜實作

新增 `attention_controller.py`：
- 線索來源必須是人物自己的 known fact、perception 或 received rumor。
- 評分權重：目標相關性 35%、緊迫度 25%、顯著性 20%、社交壓力 20%。
- 每次 evaluate 指定有限 capacity。
- 超出容量的線索標示 CAPACITY_DEFERRED；低於最低分數標示 BELOW_ATTENTION_THRESHOLD。
- 每個 disposition 保留原始來源與 uncertainty label。
- 同分以 cue ID 穩定排序。
- 不允許跨人物線索注入。
- Controller 不修改 knowledge、perception 或 World Runtime。

## 3｜驗證結果

- GitHub Actions：[Run 50806144693](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50806144693) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- 工作記憶容量 2：選中 business、social；noise 標示 CAPACITY_DEFERRED。
- 跨人物線索與未持有的私人事實：BLOCKED。
- partial perception 的 uncertainty label 保留。
- Attention evaluation 唯讀；World Runtime version 維持 2，事件帳本未變。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

若通過，Walkthrough 012：注意力轉移與中斷恢復。場景事件可能打斷當前注意焦點；需要保留中斷前任務狀態、切換理由及恢復成本，避免角色像無狀態程序一樣瞬間切回原任務。
