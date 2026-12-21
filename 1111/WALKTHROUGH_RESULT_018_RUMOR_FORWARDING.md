# 《AI殺很大！》V0.4.0｜Walkthrough 018
# 受控傳聞轉傳與來源鏈保真

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED RUMOR RELAY / PROVENANCE CHAIN / AUTHORIZATION / UNCERTAINTY  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

傳聞可以轉傳，但每一跳都必須保留它是傳聞的身份。重複次數不會把未證實內容變成事實。

## 2｜實作

擴充 `InformationRumor`：
- parent_rumor_id：上一跳傳聞；
- relay_chain：完整轉傳人物鏈；
- hop_count：傳播跳數；
- transformation_chain：每一跳的轉換紀錄。

新增 `CharacterKnowledgeLedger.relay_rumor`：
- 只能轉傳自己實際收到的 rumor；
- 每一跳依原始來源 policy 檢查 relay pair 授權；
- exact forwarding 必須保留原文與不確定性；
- paraphrase／distorted 必須提供新的不確定性標籤；
- 保留原始 source event 與 parent observation；
- 阻止循環轉傳；
- 不建立 KnowledgeObservation，不升格為 fact。

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- 原始來源、父傳聞、轉傳鏈與跳數；
- 每跳授權；
- 不確定性與轉換歷史；
- 循環轉傳阻擋；
- World Runtime 唯讀。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 019：傳聞更正、撤回與下游通知。研究來源更正如何沿已知傳播鏈傳遞，並保留更正前內容，不得假裝下游每個收件者都已收到或相信更正。
