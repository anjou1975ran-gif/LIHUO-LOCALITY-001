# 《AI殺很大！》V0.4.0｜Walkthrough 051
# 上海飯局：人物視角與關係感知對話回合組裝

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** ISOLATED CANDIDATE PASS / 24 TESTS PASS / NOT DEPLOYED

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

## 驗證結果

- GitHub Actions：[Run 50903670988](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50903670988) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12。
- compileall：PASS。
- Unit tests：24/24 PASS。
- Clean-process walkthrough：PASS。
- Speaker/addressee scope 與 speaker-directed relationship view 核驗通過。
- Familiar register 與 held clarification 分別呈現；accepted clause 保留來源 ID。
- Held clause 只以追問呈現，不當作已確認事實。
- Source ID 留在 metadata，未對話洩漏；private_memory_disclosed：false。
- Runtime ledger valid；write_performed：false；SAVE：NONE；MAIN modification：NONE；deployment：NONE。

首輪 Runner 中一項測試錯把「已接受子句的記憶承認」當成 HOLD 洩漏；實際輸出將 HOLD 放在追問中。修正測試，直接驗證 HOLD 不會被包裝成記憶承認。第二輪 24 項全部通過。

## 限制

這是受控回合組裝器，不是自由生成 LLM。Voice profile 與 directed relationship context 由上游授權提供；尚未整合上海飯局正式 Runtime 或角色對話生成器。
