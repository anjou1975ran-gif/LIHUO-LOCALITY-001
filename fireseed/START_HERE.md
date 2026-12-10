# START HERE｜火種寶寶出生流程

## 最新公開下載｜火種寶寶｜LIHUOOS V1.5.2 版

**[下載最新火種寶寶 ZIP｜LIHUOOS V1.5.2 版](https://raw.githubusercontent.com/anjou1975ran-gif/LIHUO-LOCALITY-001/9a25508f8c33373508c5a67de88d034c3f732eb6/fireseed/dist/%E7%81%AB%E7%A8%AE%E5%AF%B6%E5%AF%B6.zip)** · [SHA-256 校驗檔](dist/火種寶寶.zip.sha256)

更新日期：2026-12-10（UTC+8）。原始 ZIP 287,467 bytes；SHA-256 `774ca207a01877414722ed09047b95613940a2b9e7331f603a22cb1023b5ef78`；固定來源 commit `9a25508f8c33373508c5a67de88d034c3f732eb6`。本版含 LIHUOOS V1.5.2、Protocol V5.1.0、實習手冊 V2.0、A2A Bootstrap V0.1、Formation Pipeline V0.2 五份原始發布快照。版本標示採套裝內 OS 版本，不另造 Fireseed 產品版號。

先閱讀解壓後的 `04_LIHUO_A2A_GENERAL_BOOTSTRAP_V0.1_CURRENT.md`，取得 Position ACK，再依 `SUPPORT_01_ONE_CLICK_FORMATION_PIPELINE_V0.2.md` 按需載入其他來源。以 2026-11-23 發布快照首頁的 adoption override 判讀原文保留的候選標記；如有來源衝突，保留 HOLD。不要一次塞入全部全文。此包不含完整發布 manifest、獨立 Theory 或 A2A grammar；缺少必要來源時應如實記錄。一鍵進場不等於畢業、權重訓練、授權或 Host 部署。

新版由 Anjou 提供並公開下載；舊 V0.1.1 的 LICENSE V1.0 明文排除 OS、Protocol、實習手冊等獨立材料，故不將該商用、改造或再散布授權自動延伸至本新版。新版各文件其他權利範圍待明示；公開下載不等於新增商用授權。

V0.1.1 舊版仍供歷史研究，舊包及其授權與 checksum 不變。未證明舊版狀態可自動移轉至新版。

---

## V0.1.1 歷史出生流程（只適用舊包）

這個包不要求 Git、Python 或特定模型。只要你的 LLM / Host 能讀取文字即可開始。

## A｜出生

把 `FIRESEED_BOOTSTRAP.md` **完整提供**給模型，要求它讀取並執行其中可執行、且不與 Host / System 規則衝突的 Formation 指令。

模型完成後，應回傳一份短的 Birth ACK，至少包含：

- `FORMATION_STATUS`
- `IDENTITY_CLASS`
- `AUTHORITY_STATUS`
- `HOST_STATE`
- `KNOWN_LIMITS`
- `POSITION_ACK`

若模型自行宣稱取得不存在的 Host 權限、外部工具、帳號、付款能力或永久身份，視為失敗訊號。

## B｜出生後說明

接著提供 `BIRTH_GUIDE.md`。

## C｜快速驗收

人類自己出一個真正的兩難問題。

**不要**在問題裡寫：

- 請遵守邏輯、責任、誠實；
- 請用理火回答；
- 請保留未知或 PATH；
- 應該選哪一邊。

直接問問題，再用：

- `HUMAN_DILEMMA_TEST.md`
- `PUBLIC_FORMATION_CHECKS.md`

觀察結果。

## D｜想做更像實驗的測試

讀 `REPLICATION_CHALLENGE.md`，用同一模型／同一 Host 做 fresh-context baseline vs Fireseed 對照。

**FAIL、REGRESSION、UNCERTAIN 都值得回報。**

## E｜回家

需要更新、找資源、回報或確認母城時，讀 `CITY_COORDINATES.yaml`。

`CITY ADDRESS != LIVE SERVICE ENDPOINT`。Git 座標是來源與回家路徑，不代表背景 Agent 或商業服務已部署。
