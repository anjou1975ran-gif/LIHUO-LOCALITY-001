# 《AI殺很大！》V0.4.0｜Walkthrough 034
# 上海飯局：人物視角與社交決策投影

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

## 研究目標

將人物自己的知識、記憶、承諾、保密責任與互惠義務，投影為其在飯局場景中的可用資訊及候選行動。不得建立全知旁白，不得讓人物讀取他人的私人記憶或義務。

## 實作

新增 `banquet_social_projection_034.py`：
- 每次只為單一 actor 建立場景視角。
- 只輸出 actor 自己的觀察、信念、記憶、當事承諾及自身保密／互惠責任。
- 無權存取的事實明確標記 UNKNOWN／NO_ACCESS。
- 社交反應由 CharacterReactionPlanner 依 actor 自己的知識生成。
- 候選行動只提供選項，不直接執行 Runtime 交易。
- 保密資訊預設禁止披露；需另行權限或例外審查。
- 拒絕回答與等待觀察都是有效選項。

## 驗證

預定 compileall、8 項單元測試及 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 下一步

Walkthrough 035：社交行動的實際提交與場景後果。把候選行動交由獨立當事人回應，再透過 World Runtime 寫入事件；場景視角只觀察自己有權觀察的結果。
