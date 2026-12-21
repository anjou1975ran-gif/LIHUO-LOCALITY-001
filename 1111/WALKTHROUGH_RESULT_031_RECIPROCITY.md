# 《AI殺很大！》V0.4.0｜Walkthrough 031
# 人情往來、互惠、拒絕與不可轉讓義務

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED RECIPROCITY / CONSENT / REFUSAL  
**狀態：** ISOLATED CANDIDATE PASS / 10 TESTS PASS / BRANCH ISOLATED / NOT DEPLOYED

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

## 3｜驗證結果

- GitHub Actions：[Run 50886204361](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50886204361) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：10/10 PASS。
- Clean-process walkthrough：PASS。
- 自願贈與不建立回報義務。
- 互惠條款必須明示，且接受後才建立義務。
- 拒絕是有效狀態，不產生債務。
- 回報義務不可轉讓。
- 履行與解除權限分別受義務人及受益人控制。
- Runtime 唯讀。

本輪僅隔離分支；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 032：人情關係的時間衰減、記憶差異與重新協商。不能把多年以前的一次幫助當成永久債務；要區分歷史事件、當事人記憶、當前承諾、履行狀態與重新協商。
