# 《AI殺很大！》V0.4.0｜Walkthrough 045
# 上海飯局：跨飯局人物關係記憶

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** ISOLATED CANDIDATE PASS / 10 TESTS PASS / NOT DEPLOYED

## 目標

讓人物在不同飯局之間延續自己的關係記憶。第二次見面不是重新歸零，而是根據新的個人觀察，在自己的前一版關係狀態上追加變化。

## 實作

新增 `relationship_memory_across_encounters_045.py`：
- 以 actor/counterpart 有向 pair 保存獨立歷史。
- 每次關係更新必須引用該 actor 自己持有、且觀察對象正確的 ActionObservation。
- 同一 encounter 不得重複計入；下一版必須來自不同 action_id。
- 新增 delta 累積於上一版熟悉度、信任度、尊重度，不重設未變動維度。
- append-only history 保留每次見面與 supersession。
- 不修改 World Runtime。

## 驗證結果

- GitHub Actions：[Run 50898593156](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50898593156) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：10/10 PASS。
- Clean-process walkthrough：PASS。
- 第一次飯局後客人信任度：0.42；第二次飯局後：0.54。
- 第二次評估保留第一次版本，history 共 2 筆，未變動維度沿用前值。
- 主人獨立信任度：0.65；雙方關係記憶分開保存。
- 同一 encounter 重複計算、跨人物借用 observation 均被拒絕。
- Runtime ledger valid；SAVE：NONE；MAIN modification：NONE；deployment：NONE。

首兩次 Runner 分別暴露測試 fixture 未先註冊 observation policy，以及測試檔漏匯入驗證錯誤型別；修正測試環境後第三次 Runner 通過，未放寬業務授權規則。

## 限制

目前記憶只在本次 ledger 實例生命週期內保存；尚未實作跨程序 durable SAVE、人物主動回想或自然語言記憶檢索。
