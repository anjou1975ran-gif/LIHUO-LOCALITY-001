# 《AI殺很大！》V0.4.0｜Walkthrough 036
# 上海飯局：人物自主決策仲裁

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

## 目標

讓同一場飯局中的主人、客人、陪席者，依各自 034 人物視角及明確的個人決策設定，對同一組候選行動做出不同選擇。決策只產生提案，不直接執行社交行動。

## 實作

新增 `scene_decision_arbitration_036.py`：
- 每個決策設定必須綁定同一 actor 的 034 view。
- 候選行動必須標明 actor、所需已知事實、承諾及披露資訊。
- 未知事實、非本人有效承諾、受保密限制資訊會阻止候選項。
- 合法候選項按 actor-owned weights 與 risk aversion 確定性排序。
- WAIT_AND_OBSERVE 可作為合法候選；不把不作為視為錯誤。
- 不呼叫 LLM、不讀取其他人物私人視角、不修改 Runtime。

## 驗證

預定 compileall、9 項單元測試與 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 限制

目前 profile weights 與候選適配分數由呼叫端提供；尚未從人物長期經歷中學習或更新偏好。此模組不處理 recipient response，也不寫入 SAVE。
