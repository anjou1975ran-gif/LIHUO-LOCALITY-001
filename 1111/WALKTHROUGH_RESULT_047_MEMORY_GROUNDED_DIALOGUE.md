# 《AI殺很大！》V0.4.0｜Walkthrough 047
# 上海飯局：記憶來源約束對話

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** ISOLATED CANDIDATE PASS / 12 TESTS PASS / NOT DEPLOYED

## 目標

把人物自己的選擇性回憶轉成受來源約束的對話上下文。每一項記憶主張必須可追溯至該人物自己的 observation 或 relationship revision。無相關記憶時，使用誠實的不記得回應。

## 實作

新增 `memory_grounded_dialogue_047.py`：
- 重新核驗 RecallItem 的 actor、counterpart、source ID 與 source kind。
- 關係修訂必須回鏈 actor-owned basis observation。
- 每項 claim 保留來源 ID、action ID、時間、confidence 與 uncertainty。
- 高信心記憶使用一般回憶語氣；低信心記憶明確保留不確定性。
- 無相關記憶時回覆「這件事我現在想不起來，你再提醒我一下？」
- 明列不得捏造共同經歷、不得把推測說成事實、不得洩漏對方私有記憶。
- 只產生 context packet/reply seed，不呼叫 LLM，不寫入 Runtime 或 SAVE。

## 驗證結果

- GitHub Actions：[Run 50900400938](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50900400938) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：12/12 PASS。
- Clean-process walkthrough：PASS。
- Business/introduction context：2 個來源 claim；grounding mode：GROUNDED_MEMORY。
- Reply seed 引用 actor-owned source `private-business-guest-memory`，明示來源 ID。
- 無記憶、低信心、跨人物來源偽造、未知來源及 Runtime 不變性測試通過。
- World ledger valid；SAVE：NONE；MAIN modification：NONE；deployment：NONE。

首輪測試指出低信心測試同時檢索到較高信心觀察，故測試情境收窄為只檢索「relationship estimate」這項低信心記憶；未降低信心門檻或放寬來源驗證。第二輪 Runner 全部通過。

## 限制

這不是自然語言生成模型整合；reply seed 是保守模板，尚未測試 LLM 是否在長篇自由生成中遵守來源限制。
