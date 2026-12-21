# 《AI殺很大！》V0.4.0｜Walkthrough 030
# 保密義務、有限忠誠與利益衝突

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED RELATIONSHIP OBLIGATIONS / CONFIDENTIALITY / CONFLICT REVIEW  
**狀態：** ISOLATED CANDIDATE PASS / 10 TESTS PASS / BRANCH ISOLATED / NOT DEPLOYED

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

## 3｜驗證結果

- GitHub Actions：[Run 50885980614](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50885980614) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：10/10 PASS。
- Clean-process walkthrough：PASS。
- 保密義務依特定資訊、義務人、受益人及允許接收者判斷。
- 明示例外與解除後的義務狀態正確區分。
- 無關資訊不會被錯誤納入保密範圍。
- 披露者必須持有自己對該資訊的知情證據。
- 未授權披露記錄義務範圍違反，但意圖仍為 UNRESOLVED。
- 已揭露利益衝突仍標記為需要獨立審查，不直接判定不當行為。
- 只有受益人可解除相應義務。
- Runtime／Knowledge 唯讀。

本輪僅隔離分支；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 031：人情債、互惠、拒絕與不可轉讓的義務。記錄付出、受益、明示請求、接受／拒絕、履行及解除；不得將善意付出自動轉成對方欠債，也不得把人情債當成可轉讓、可無限累積的數值。
