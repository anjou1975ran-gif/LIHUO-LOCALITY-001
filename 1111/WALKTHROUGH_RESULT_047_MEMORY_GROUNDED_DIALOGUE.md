# 《AI殺很大！》V0.4.0｜Walkthrough 047
# 上海飯局：記憶來源約束對話

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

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

## 驗證

預定 compileall、12 項單元測試與 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 限制

這不是自然語言生成模型整合；reply seed 是保守模板，尚未測試 LLM 是否在長篇自由生成中遵守來源限制。
