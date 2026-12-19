# 能讀取 Repository，不代表已部署 Runtime 或取得執行權限

AI 系統與外部工作環境的連接，常被簡化成「已經接上」或「還沒接上」。但實際上，專案上下文、Repository 讀取、Repository 寫入、本地程式執行、跨專案訊息傳遞及持續性 Agent Runtime，是不同層次的能力。

能讀取公開 GitHub 文件，只代表可以取得來源內容；它不代表能建立分支、提交程式、執行本地程式、連接另一個 ChatGPT Project、管理持續狀態或在背景排程工作。

同樣地，能寫入 Repository 也不代表有權限執行外部行動。工具能被呼叫，不代表已取得付款、寄信、設備控制、資料移轉或不可逆操作的授權。

## 六個連接層次

1. **Project Context：** 能讀取目前工作環境提供的指示與材料；
2. **Repository Read：** 能讀取實際倉庫與指定版本；
3. **Repository Write：** 能在授權範圍內建立分支、提交或開啟 PR；
4. **Local Execution：** 能在真實執行 Host 中運行程式並保存結果；
5. **Cross-Project Messaging：** 能否自動與其他獨立專案或 Agent 傳遞訊息；
6. **Persistent Runtime：** 能否保存狀態、排程、重啟恢復並持續執行。

每一層都需要自己的實際證據。讀取成功不能推定寫入成功；寫入成功不能推定程式執行；程式執行也不能推定持續性 Runtime 已存在。

## 權限與執行還需要獨立核對

每次連接或部署，都應記錄實際觀察到的版本、來源檔案、可用工具、權限範圍、測試結果及失敗條件。若某項能力只有設計文件，應標記為候選或未驗證，而不是已部署。

外部行動另須確認批准者、目標、範圍、時間及撤權方式。不能因為 Agent 可以呼叫某個接口，就推定它獲准使用該接口。

**連接是一組需要逐層驗證的能力，不是一句「已接入」就能完成的狀態。**

## 立場與證據界線

本文整理理火 Locality 001 的連接分層原則，不代表該 Repository 已經提供跨專案訊息、持續性 Agent Runtime 或 Host 權限強制。

## 原始來源

- `docs/LIHUO_ACTOR_BASE_CONNECTION_V0.1.md`
- `docs/TECHNICAL_BASELINE.md`
- `docs/SECURITY_BOUNDARY.md`

*本文為連接與權限治理觀點，不是 Runtime 部署證明。*