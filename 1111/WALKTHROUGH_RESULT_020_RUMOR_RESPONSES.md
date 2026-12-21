# 《AI殺很大！》V0.4.0｜Walkthrough 020
# 人物對更正與撤回的獨立反應

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED NOTICE RESPONSE / ACTOR-LOCAL STANCE / APPEND-ONLY HISTORY  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

收到更正不等於相信更正。每個人物必須獨立決定接受、懷疑、拒絕或暫緩；不同人物可以對同一份更正形成不同態度。

## 2｜實作

新增 `rumor_responses.py`：
- NoticeStance：ACCEPT／DOUBT／REJECT／DEFER。
- 回應必須由實際收到該 notice 的人物提出。
- 回應保留理由、信心、目標 rumor 與 notice ID。
- 同一人物可 append-only 修訂自己的回應，但必須接續最新版本。
- 回應不刪除原始 rumor、不改寫 verified fact、不替其他人物作決定。

## 3｜驗證結果

- GitHub Actions：[Run 50811060260](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50811060260) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- npc-companion 對更正選擇 ACCEPT（confidence 0.8）；player 選擇 DEFER（confidence 0.3）。
- 收件不自動建立接受回應；未收件人物不能回應。
- 回應修訂 append-only，過期版本遭拒。
- 拒絕或接受更正均不刪除原始傳聞。
- World Runtime 與 Knowledge／Notice 帳本唯讀。 

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 021：人物是否因更正而改變行動。把 notice stance 與後續社交行動分開；接受更正不必然道歉或改變態度，拒絕更正也不必然採取敵對行動。只有人物另行選擇並經 Runtime 裁定，才形成世界後果。
