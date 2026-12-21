# 《AI殺很大！》V0.4.0｜Walkthrough 051
# 上海飯局：人物視角與關係感知對話回合組裝

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

## 目標

將 050 的已審計子句與 HOLD 子句組成單一 NPC 回合。回合必須使用發話者自己的定向關係視角，保留人物語氣，已接受主張必須帶來源，HOLD 內容只能以追問呈現。

## 實作

新增 `actor_perspective_turn_assembly_051.py`：
- 發話者／對話對象與 Runtime world membership 核驗。
- 關係資料必須是 speaker → addressee 的定向視角；反向關係不可代用。
- 熟悉度、信任、尊重只調整語域，不構成事實主張。
- 形式、溫度、直接程度由明確 voice profile 控制。
- 只承認 SUPPORTED_ACCEPTED 子句，且每項必須有 source IDs。
- HOLD 子句以單一聚焦問題處理，不說成已發生事實。
- 來源 ID 留在內部 metadata，不在對話中洩漏。
- 不暴露 counterpart 私人記憶。
- Runtime version/event/state hash 前後一致，不寫入 SAVE。

## 驗證

預定 compileall、12 項單元測試與 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 限制

這是受控回合組裝器，不是自由生成 LLM。Voice profile 與 directed relationship context 由上游授權提供；尚未整合上海飯局正式 Runtime 或角色對話生成器。
