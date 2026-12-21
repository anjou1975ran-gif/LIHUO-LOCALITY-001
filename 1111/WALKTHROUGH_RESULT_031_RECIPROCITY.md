# 《AI殺很大！》V0.4.0｜Walkthrough 031
# 人情往來、互惠、拒絕與不可轉讓義務

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED RECIPROCITY / CONSENT / REFUSAL  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / BRANCH ISOLATED / NOT DEPLOYED

## 1｜研究問題

人情不能用單一欠債數值表示。主動贈與或善意幫助不自動產生債務；只有明確提出互惠條件，並由對方知情接受後，才形成有範圍的回報義務。拒絕必須是有效選項，不應自動扣除好感、忠誠或施加懲罰。

## 2｜實作

新增 `reciprocity.py`：
- VOLUNTARY_GIFT：自願贈與，不可附帶隱性回報條件。
- REQUESTED_HELP：明確請求的協助。
- RECIPROCAL_EXCHANGE：必須有明確回報條款。
- OFFERED、ACCEPTED、DECLINED、FULFILLED、RELEASED 狀態。
- 回報義務只在接受後建立。
- 義務綁定原義務人及受益人，不可轉讓。
- 只有義務人履行，只有受益人解除。
- 不建立可任意累積的數值化人情債。

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 10 個單元測試；
- clean-process walkthrough；
- 自願贈與不形成債務；
- 贈與不可藏匿回報條款；
- 明示互惠必須接受才生效；
- 拒絕不產生債務；
- 回報義務不可轉讓；
- 履行及解除權限；
- 回報條件必須明確；
- Runtime 唯讀。

沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 032：人情關係的時間衰減、記憶差異與重新協商。不能把多年以前的一次幫助當成永久債務；要區分歷史事件、當事人記憶、當前承諾、履行狀態與重新協商。
