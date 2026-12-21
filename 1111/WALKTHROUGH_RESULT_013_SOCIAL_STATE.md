# 《AI殺很大！》V0.4.0｜Walkthrough 013
# 人物社交狀態與互動負荷

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED SOCIAL STATE / RELATIONSHIP OWNERSHIP / CONTEXTUAL INTERACTION LOAD  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

宴席與酒店文化不是一組普遍固定的座位規則。人物的互動負荷來自當下關係、角色責任、座位情境、公開程度與尚未履行的社交義務。

必須分清：
- 關係不是世界全知事實，而是某個人物對另一人物的局部評估。
- 熟悉、信任、尊重與關係利害是不同維度。
- 座位標籤本身不自動代表尊卑或利益；意義由場景配置提供。
- 禮節義務是當前場景的待辦，不是所有文化場合都適用的規則。
- 不知道的關係不能被默認為低關係或高關係。

## 2｜實作

新增 `social_state.py`：
- RelationshipAssessment 以 actor 為所有者，保留 counterpart、熟悉、信任、尊重、關係利害、信心、證據與不確定性。
- 證據必須是該人物已知事實、自己的 perception 或已收到 rumor。
- SocialInteractionContext 描述當下角色、座位、互動對象、角色壓力、座位顯著性、公開程度及社交義務。
- 只計入 pending obligation；fulfilled／declined 不增加待履行負荷。
- 互動負荷權重：關係利害 25%、角色壓力 25%、座位顯著性 15%、公開程度 15%、待履行義務 20%。
- 缺乏關係評估時，relationship component 保持 0，並回傳空 evidence；不推測。
- 輸出明確標示文化解釋邊界。

## 3｜驗證結果

- GitHub Actions：[Run 50807413258](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50807413258) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- 情境輸入：新受邀客人、靠近主人座位、兩位互動對象、兩項待履行義務。
- 互動負荷計算：0.75。
- 私人事實不能作為玩家關係證據；人物評估只保留自身可取得的來源。
- partial perception 的不確定性標籤保留。
- 未提供關係證據時不虛構關係。
- 評估唯讀；World Runtime version 維持 2，事件帳本未變。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

若通過，Walkthrough 014：社交互動的行動選擇與後果。人物可在不同義務、關係與注意力負荷之間選擇問候、沉默、敬酒、轉話題、介紹他人或離席；選擇本身不保證對方接受，後果必須由 Runtime 事件及各人物各自可觀察的資訊形成。
