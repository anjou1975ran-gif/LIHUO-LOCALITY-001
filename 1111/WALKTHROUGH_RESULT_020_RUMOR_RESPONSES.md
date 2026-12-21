# 《AI殺很大！》V0.4.0｜Walkthrough 020
# 人物對更正與撤回的獨立反應

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED NOTICE RESPONSE / ACTOR-LOCAL STANCE / APPEND-ONLY HISTORY  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

收到更正不等於相信更正。每個人物必須獨立決定接受、懷疑、拒絕或暫緩；不同人物可以對同一份更正形成不同態度。

## 2｜實作

新增 `rumor_responses.py`：
- NoticeStance：ACCEPT／DOUBT／REJECT／DEFER。
- 回應必須由實際收到該 notice 的人物提出。
- 回應保留理由、信心、目標 rumor 與 notice ID。
- 同一人物可 append-only 修訂自己的回應，但必須接續最新版本。
- 回應不刪除原始 rumor、不改寫 verified fact、不替其他人物作決定。

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- 收件權限；
- 不同人物不同態度；
- 回應修訂版本；
- 原始傳聞保留；
- Runtime／Knowledge 唯讀。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 021：人物是否因更正而改變行動。把 notice stance 與後續社交行動分開；接受更正不必然道歉或改變態度，拒絕更正也不必然採取敵對行動。只有人物另行選擇並經 Runtime 裁定，才形成世界後果。
