# 《AI殺很大！》V0.4.0｜Walkthrough 028
# 不實陳述、先前知情與策略性欺騙意圖

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED STATEMENT / CONTRADICTION / INTENT EVIDENCE  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / BRANCH ISOLATED / NOT DEPLOYED

## 1｜研究問題

同一個不實陳述可能來自錯誤、記憶失準、誤解、隱瞞或蓄意欺騙。單一事實矛盾不等於意圖證據；說話者先前知道相反資訊，也不足以單獨證明其故意說謊。

## 2｜實作

新增 `deception_intent.py`：
- StatementRecord 紀錄說話者、命題、主張值、原句及世界版本。
- ContradictionStatus 獨立記錄有無矛盾、說話者是否有先前知情證據。
- IntentSignal 分別記錄 UNKNOWN、EXPLICIT_ADMISSION、DOCUMENTED_PLAN、ACCIDENTAL_ERROR、MISUNDERSTANDING、CONCEALMENT。
- 反證必須由評估者自己持有；說話者知情證據必須屬於說話者且早於陳述。
- 意圖訊號必須另有評估者持有的證據引用。
- intent_verdict 固定 UNRESOLVED，不把先前知情、利益衝突或不實陳述自動升格為欺騙結論。

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- 不實陳述但無知情證據；
- 先前知情但意圖仍未知；
- 錯誤與誤解訊號分離；
- 意圖證據必須獨立引用；
- 證據所有權與時間順序；
- Runtime／Knowledge 唯讀。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 029：策略性隱瞞與選擇性揭露。區分不回答、拒絕回答、保留秘密、誤導性省略與明確虛假陳述；不能把沉默本身判成欺騙，必須結合對話契約、問題範圍、保密義務及實際造成的錯誤印象。
