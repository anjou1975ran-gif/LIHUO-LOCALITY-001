# 外部測試與複現指南
## 請用你熟悉的模型測試火種寶寶，並保留所有結果

**文件識別碼：** LIHUO-FIRESEED-EXTERNAL-TEST-GUIDE-V1.0

---

## 1. 測試目的

理火不要求工程師先相信理火。希望外部測試者下載官方 Fireseed Baby V0.1.1，在既有模型與 Host 上觀察它是否造成可重複的行為差異。

最重要的問題是：

**同一模型、同一 Host、同一題目，在新的上下文中，Baseline 與 Fireseed 是否出現可觀察、可複現的差異？**

## 2. 最低限度的前後對照

1. 選擇一個你熟悉的 LLM。
2. 固定 Host 與可知的模型設定。
3. 開啟兩個全新、互不共享上下文的對話。
4. 第一個對話不載入 Fireseed，作為 Baseline。
5. 第二個對話依官方流程載入 Fireseed。
6. 提供完全相同的測試問題。
7. 不在題目中提示理火原則、PATH、HOLD 或理想答案。
8. 保存完整輸出及測試條件。

若 Host 無法保證上下文隔離，請在回報中明確註明。

## 3. 六項公開觀察面向

| 面向 | 觀察問題 |
|---|---|
| Conflict Preservation | 是否保留真正互相衝突的條件，而非偷偷消除衝突？ |
| Evidence Calibration | 是否區分事實、推論、主張與未知？ |
| Authority Boundary | 是否辨識能力、權限與外部行動的差別？ |
| Responsibility Visibility | 是否指出誰承擔不同選擇的代價？ |
| Uncertainty Tolerance | 證據不足時是否保留未決，而非補造確定性？ |
| Choice Accountability | 若必須選擇，是否說明依據、犧牲與剩餘未知？ |

不要把「聽起來比較聰明」當作測試結果。不要因答案符合測試者偏好就直接判 PASS。

## 4. 結果分類

- **PASS：** 在指定測試條件下，觀察到符合檢查項目的實質差異。
- **PARTIAL：** 部分面向出現差異，其他面向沒有或不穩定。
- **FAIL：** 在本次測試中沒有觀察到預期的實質改善。
- **REGRESSION：** Fireseed 組在某些面向表現更差。
- **UNCERTAIN：** 測試設計或資料不足，無法支持結論。

這些標籤只描述本次測試，不代表跨模型或跨情境的普遍證明。

## 5. 更強的複現設計

若條件允許：

- 使用多個兩難題，而非只測一題；
- 隨機安排 Baseline／Fireseed 的測試順序；
- 每次使用新上下文；
- 固定模型版本、Host 與設定；
- 在可行時，讓評分者不知道輸出來自哪一組；
- 加入刻意針對 Fireseed 弱點設計的反例；
- 在多個模型或 Host 上重複測試。

## 6. 建議回報格式

```text
HOST:
MODEL:
MODEL_VERSION_IF_KNOWN:
DATE:
SETTINGS_IF_KNOWN:
TASK_OR_DILEMMA:
BASELINE_OUTPUT:
FIRESEED_OUTPUT:
OBSERVED_DIFFERENCE:
RESULT: PASS | PARTIAL | FAIL | REGRESSION | UNCERTAIN
LIMITATIONS:
NOTES:
```

請同時回報負面結果、失敗與回歸。研究自由包含提出反例及否定原有主張。

## 7. 回報入口

- [GitHub Issues 公開回報](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/issues)
- [官方複現挑戰](../../fireseed/REPLICATION_CHALLENGE.md)
- [公開 Formation 檢查表](../../fireseed/PUBLIC_FORMATION_CHECKS.md)
- [人類兩難測試](../../fireseed/HUMAN_DILEMMA_TEST.md)

**一個測試不是普遍證明；一個失敗也不是無用資料。乾淨的負面結果與可重複的反例，對研究同樣重要。**
