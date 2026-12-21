# 《AI殺很大！》V0.4.0｜Walkthrough 029
# 策略性隱瞞、選擇性揭露與對話契約

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED DISCLOSURE CONTRACT / MATERIAL OMISSION / CONFIDENTIALITY  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / BRANCH ISOLATED / NOT DEPLOYED

## 1｜研究問題

不回答、拒絕回答、保密、有限回答、誤導性省略及明確虛假陳述不是同一種行為。判斷省略是否可能誤導，必須先界定問題範圍、對話是否期待完整回答、資訊是否重大、是否存在保密義務，以及回答者是否暗示已完整揭露。

沉默本身不構成欺騙；可能誤導的省略也不等於已證明欺騙意圖。

## 2｜實作

新增 `selective_disclosure.py`：
- ConversationContract 明確記錄提問範圍、要求命題、重大資訊、保密資訊及完整性期待。
- ResponseKind 分離 SILENCE、REFUSAL、DISCLOSURE、PARTIAL_DISCLOSURE、ASSERTION。
- 分類結果分離 SILENCE_NO_ASSERTION、EXPLICIT_REFUSAL、CONFIDENTIAL_WITHHOLDING、LIMITED_RESPONSE、POTENTIALLY_MISLEADING_OMISSION、ASSERTION_REQUIRES_FACT_CHECK。
- 只有廣泛問題、預期完整回答、回答者宣稱完整、且省略未受保護的重大資訊時，才標示 POTENTIALLY_MISLEADING_OMISSION。
- intent_verdict 永遠維持 UNRESOLVED。

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- 沉默與拒絕區分；
- 合法保密；
- 未宣稱完整的部分回答；
- 重大資訊省略且宣稱完整；
- 非重大資訊省略；
- 明確陳述交由事實查核；
- 對話範圍及契約完整性。

沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 030：人物間的保密契約、忠誠與利益衝突。研究同一資訊對不同人物的保密承諾如何形成不同的合法知情邊界；不得把保密直接等同共謀，也不得因資訊被隱瞞就推定所有權或責任。
