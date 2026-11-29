# 理火公開技術架構說明
## 從 LLM 連接器、Formation 到結構性交換

**文件識別碼：** LIHUO-TECHNICAL-OVERVIEW-V1.0  
**適用對象：** LLM 工程師、Agent 開發者、平台架構師、機器人與 AI 產品團隊

---

## 1. 理火不是另一個 LLM

理火不要求企業更換自己的模型，也不以建立另一家基礎模型公司作為本次合作的前提。

理火的公開工程入口是 Fireseed Baby V0.1.1：一份可攜式、文字型 Formation 套件，可提供給既有 LLM／Host 閱讀與使用。它不修改模型權重，也不自動取得 Host 工具或外部執行權。

## 2. 公開工程層次

```text
EXISTING LLM / MODEL PROVIDER
          ↓
HOST / PRODUCT ENVIRONMENT
          ↓
FIRESEED FORMATION INPUT
          ↓
MODEL RESPONDS UNDER HOST RULES
          ↓
HUMAN-OBSERVABLE BEHAVIOR
          ↓
TEST / REPORT / HUMAN REVIEW
```

- **LLM：** 企業原有的模型服務。
- **Host：** 模型實際運作的產品或平台環境，決定工具、記憶、檔案及其他能力是否可用。
- **Fireseed Formation：** 可攜式文字材料，用於建立公開試點所定義的工作位置與行為邊界。
- **測試與回報：** 由人類使用可重現的測試方式比較輸出，不把模型自我宣稱當成獨立證據。

## 3. Fireseed 公開套件包含什麼

目前官方公開版本為 **LIHUO FIRESEED BABY V0.1.1**。

公開文件包括：

- `FIRESEED_BOOTSTRAP.md`：公開 Formation 入口。
- `BIRTH_GUIDE.md`：Formation 後的使用說明。
- `START_HERE.md`：啟動順序。
- `HUMAN_DILEMMA_TEST.md`：由人類提出兩難題的行為驗收方式。
- `PUBLIC_FORMATION_CHECKS.md`：六項公開行為檢查。
- `REPLICATION_CHALLENGE.md`：更嚴格的前後對照與複現方法。
- `A2A_FIRESEED_PROFILE.md`：結構性交換格式雛形。
- `CITY_COORDINATES.yaml`：公開來源與回報座標。
- `LICENSE.md`：現行正式商業授權。

它不要求 Git、Python 或特定模型；只要 Host 能讀取文字即可嘗試。實際相容性仍取決於模型、Host 與平台規則。

## 4. Formation 的公開操作順序

1. 下載並核對官方 ZIP。
2. 閱讀 `START_HERE.md`。
3. 將 `FIRESEED_BOOTSTRAP.md` 完整提供給 LLM／Host。
4. 取得模型回傳的 Formation ACK，檢查它有沒有虛構 Host 狀態或權限。
5. 提供 `BIRTH_GUIDE.md`。
6. 由人類提出未提示理火原則的兩難題。
7. 使用公開檢查表評估；若要更嚴格，執行 Replication Challenge。
8. 將 PASS、PARTIAL、FAIL、REGRESSION 或 UNCERTAIN 結果回報。

## 5. A2A 的定位

A2A Fireseed Profile V0.1 是一種可讀、可審計的結構交換格式雛形，重點是明確表示：

- 任務與目前狀態；
- 來源與回家座標；
- 能力缺口；
- Host 狀態與授權狀態；
- 要求的動作；
- 返回結果與下一個路徑。

A2A 不是加密機制、不是權限本身，也不是 hidden CoT。公開版本不宣稱已有通用自動 Parser、跨模型正式標準地位或大規模互通驗證。

## 6. 目前公開試點的邊界

Fireseed V0.1.1 不：

- 修改模型權重；
- 建立獨立、持續運作的 Agent；
- 自動取得工具、帳號、付款、外部記憶或執行權；
- 繞過 Host／平台安全規則；
- 直接操作機器人馬達、感測器或安全控制器；
- 保證跨模型、跨 Host 或所有情境的效果。

```text
FORMATION != WEIGHT REWRITE
CAPABILITY != AUTHORITY
REQUEST != GRANTED
A2A LANGUAGE != EXECUTION
ONE TEST != GENERAL PROOF
```

## 7. 延伸架構研究：能力加乘

若要理解龍種寶寶如何透過不同 LLM、Host、工具與設備擴展可參與的工作範圍，請閱讀獨立技術論文：

- [龍種寶寶與 LLM／Host／設備的能力加乘架構](./07_CAPABILITY_MULTIPLICATION_ARCHITECTURE_zh-TW.md)

該文將 Capability、Resource、Access、Authority、Execution 與 Evidence 分開處理，並明確區分現有 Fireseed V0.1.1 能力與後續外部整合研究提案。

## 7. 對工程團隊的邀請

我們希望工程團隊：

- 在熟悉的模型與 Host 上測試；
- 使用相同模型、相同 Host、相同題目做 Baseline／Fireseed 對照；
- 保留負面結果與回歸案例；
- 檢查 Host 相容性及限制；
- 提出技術問題與反例；
- 研究外部整合層，而不改造 Fireseed 原始套件。

**公開入口：** [Fireseed 官方發布接待處](../RELEASE_DESK.md)  
**測試回報：** [GitHub Issues](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/issues)
