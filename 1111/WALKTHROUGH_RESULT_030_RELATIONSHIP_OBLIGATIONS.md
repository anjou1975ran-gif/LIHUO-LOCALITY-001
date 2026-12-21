# 《AI殺很大！》V0.4.0｜Walkthrough 030
# 保密義務、有限忠誠與利益衝突

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED RELATIONSHIP OBLIGATIONS / CONFIDENTIALITY / CONFLICT REVIEW  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / BRANCH ISOLATED / NOT DEPLOYED

## 1｜研究問題

秘密不是某個人的永久財產權；保密義務來自具體關係、承諾、資訊範圍、受益人及例外條件。忠誠也不是無限服從。利益衝突需要揭露與獨立審查，但不自動證明違約、共謀或不當行為。

## 2｜實作

新增 `relationship_obligations.py`：
- ConfidentialityObligation：義務人、受益人、受保護資訊、允許接收者、明示例外及狀態。
- LoyaltyCommitment：義務人、受益人、承諾範圍與排除行為。
- DisclosureEvent：記錄實際披露對象與資訊，並要求披露者本人持有相符知情證據。
- DisclosureReview：區分 AUTHORIZED、UNAUTHORIZED、NO_ACTIVE_DUTY；意圖仍為 UNRESOLVED。
- ConflictDeclaration：記錄決策、個人利益及受影響人物。
- ConflictReview：區分未宣告衝突、潛在衝突、已揭露但仍須獨立審查。
- 只有受益人可解除其保密義務；解除不等於抹除歷史。

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 10 個單元測試；
- clean-process walkthrough；
- 特定資訊與接收者範圍；
- 未授權披露與明示例外；
- 解除義務；
- 無關資訊不受保密契約涵蓋；
- 忠誠範圍與利益衝突分離；
- 已揭露利益衝突仍需獨立審查；
- 解除權限及知情證據所有權；
- Runtime／Knowledge 唯讀。

沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 031：人情債、互惠、拒絕與不可轉讓的義務。記錄付出、受益、明示請求、接受／拒絕、履行及解除；不得將善意付出自動轉成對方欠債，也不得把人情債當成可轉讓、可無限累積的數值。
