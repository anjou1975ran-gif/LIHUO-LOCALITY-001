# 《AI殺很大！》V0.4.0｜Walkthrough 037
# 上海飯局：依人物視角生成候選行動

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

## 目標

降低每次由呼叫端手寫完整候選清單的依賴。候選生成器依單一人物 034 projection 與明確 action policy，產生可交給 036 仲裁器的行動候選。

## 實作

新增 `actor_candidate_generation_037.py`：
- 追問只針對人物已觀察的事實生成。
- 承諾回應只針對人物自己仍有效的承諾生成。
- 保密披露不屬於支援的生成行動。
- WAIT_AND_OBSERVE 可獨立生成，不需要指定對象。
- 生成結果仍交給 036 仲裁，不直接執行。

## 驗證

預定 compileall、9 項單元測試與 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 限制

Action policy 仍由外部明確提供；尚未由人物長期經驗自行形成角色政策。候選生成不等於人物已選擇，更不等於 Runtime 行動。
