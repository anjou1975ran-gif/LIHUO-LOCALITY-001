# 《AI殺很大！》V0.4.0｜Walkthrough 037
# 上海飯局：依人物視角生成候選行動

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** ISOLATED CANDIDATE PASS / 9 TESTS PASS / NOT DEPLOYED

## 目標

降低每次由呼叫端手寫完整候選清單的依賴。候選生成器依單一人物 034 projection 與明確 action policy，產生可交給 036 仲裁器的行動候選。

## 實作

新增 `actor_candidate_generation_037.py`：
- 追問只針對人物已觀察的事實生成。
- 承諾回應只針對人物自己仍有效的承諾生成。
- 保密披露不屬於支援的生成行動。
- WAIT_AND_OBSERVE 可獨立生成，不需要指定對象。
- 生成結果仍交給 036 仲裁，不直接執行。

## 驗證結果

- GitHub Actions：[Run 50893866590](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50893866590) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：9/9 PASS。
- Clean-process walkthrough：PASS。
- Guest：4 candidates，選擇 ask about observed deal-terms。
- Host：3 candidates，選擇 greet。
- Companion：2 candidates，選擇 decline-to-answer。
- All generated follow-up questions reference actor-observed facts only。
- Protected disclosure generation：NONE；Runtime mutation：NONE；SAVE：NONE；MAIN modification：NONE；deployment：NONE。

第一輪測試發現 WAIT_AND_OBSERVE 被錯誤綁定到每個 recipient；修正為獨立、無 recipient 的單一候選後，第二輪 Runner 全數通過。

## 限制

Action policy 仍由外部明確提供；尚未由人物長期經驗自行形成角色政策。候選生成不等於人物已選擇，更不等於 Runtime 行動。
