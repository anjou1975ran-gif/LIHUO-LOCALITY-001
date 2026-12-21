# 《AI殺很大！》V0.4.0｜Walkthrough 025
# 多來源交叉佐證與證據獨立性

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED EVIDENCE LINEAGE / ECHO DETECTION / SOURCE INDEPENDENCE  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / BRANCH ISOLATED / NOT DEPLOYED

## 1｜結構決定

消息數量不等於證據數量。三個人重複同一原始消息，仍可能只有一條來源鏈。

必須分辨：
- 原始觀察者與 root observation；
- 每一跳轉述者；
- 不同原始觀察是否真的獨立；
- 多個來源是否處於共同利益群體；
- 證據數量與事實真假裁決。

## 2｜實作

新增 `evidence_lineage.py`：
- 追蹤 observation／rumor 的 root observation、原始來源人物、source event 與 relay chain。
- 同一 root observation 的多次轉述合併為同一來源線。
- 不同 root observation 與不同來源人物可標示為多來源，但不直接等於已證實。
- 共同利益群體標示 POTENTIALLY_CORRELATED。
- DEPENDENT_ECHO、SINGLE_LINE、POTENTIALLY_CORRELATED、MULTIPLE_ORIGINS_UNVERIFIED 分開呈現。
- truth_status 固定 UNRESOLVED。

## 3｜驗證結果

- GitHub Actions：[Run 50881735330](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50881735330) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- 三條路徑（host→player、host→companion→player、host→senior guest→player）共用同一 root observation。
- 三份轉述計為 3 個報告項目、1 條原始觀察線、1 個原始來源人物。
- independence_status=DEPENDENT_ECHO；truth_status=UNRESOLVED。
- 不同根觀察可區分；共同利益群體標示 POTENTIALLY_CORRELATED。
- 跨人物借用證據、重複引用及 claim mismatch 均遭拒。
- Runtime／Knowledge 帳本唯讀且完整性有效。

本輪僅隔離分支；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 026：來源鏈交叉污染與資訊洗白。研究不同傳聞經過多個人物互相轉述後，如何避免把同一來源包裝成多個看似獨立的來源；並測試來源鏈缺失、偽造或循環時必須如何 HOLD。
