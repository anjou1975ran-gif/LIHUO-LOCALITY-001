# ISSUE #111｜Locality Kernel 技術文件與 1111 公開訪客制度來源清冊

**來源範圍：** repository root README、docs/ 公司 Kernel 原型規格、locality_kernel 程式、schemas、tests、CI 與 1111 Global Open Door。  
**原則：** 產品文件可拆解成工程觀點；原始程式、Schema、測試、CI、位置資料及運作入口屬技術資產，不當成一般文章刪除。

## 第一輪閱讀紀錄｜2026-12-18

已讀：
- README.md
- docs/ACCEPTANCE_MATRIX.md
- docs/BOOTSTRAP_LAYOUT.md
- docs/CI.md
- docs/LIHUO_ACTOR_BASE_CONNECTION_V0.1.md
- docs/SECURITY_BOUNDARY.md
- docs/TECHNICAL_BASELINE.md
- 1111/OPEN_DOOR.md

新增觀點：
- engineering-and-practice/11_a_file_based_kernel_is_not_a_secure_agent_runtime.md
- engineering-and-practice/12_repository_access_does_not_imply_runtime_or_permission.md
- society-and-governance/18_social_guest_cards_are_context_notes_not_identity_credentials.md

## A｜公開技術文件

| Source | 文件性質 | 狀態 | 目前出口／界線 |
|---|---|---|---|
| README.md | 倉庫公開入口；目前指向 Press Office | FIRST_READ / OPERATING_ASSET_HOLD | 未完成全庫吸收前不改入口；最後應改接 perspectives 唯一公開文件區。 |
| docs/TECHNICAL_BASELINE.md | Locality 001 Company Kernel V0.1 技術基線 | FIRST_READ / COVERAGE_CHECK | engineering-and-practice/11_a_file_based_kernel_is_not_a_secure_agent_runtime.md；engineering-and-practice/12_repository_access_does_not_imply_runtime_or_permission.md。文件明示 prototype / not release-ratified。 |
| docs/ACCEPTANCE_MATRIX.md | V0.1 驗收矩陣 | FIRST_READ / COVERAGE_CHECK | 同上。IMPLEMENTED / TEST REQUIRED 不等於 PASS；PASS 必須有保留的執行證據。 |
| docs/BOOTSTRAP_LAYOUT.md | 本地公司工作區結構 | FIRST_READ / COVERAGE_CHECK | 本地 JSON 工作區，不會自動同步多個 LLM Projects；標示 HUMAN_VERIFIED 只記錄宣告，不驗證人類身份。 |
| docs/CI.md | CI 測試範圍 | FIRST_READ | 綠燈只證明當次 CI 在指定 Python 版本下執行配置的檢查，不證明 Host、Agent Runtime、權限或產品目標。 |
| docs/SECURITY_BOUNDARY.md | 安全與授權邊界 V0.1 | FIRST_READ / COVERAGE_CHECK | 沒有 authentication、authorization enforcement、encryption at rest、secret storage、network isolation、sandboxing 或 tamper-proof audit log；不具安全認證。 |
| docs/LIHUO_ACTOR_BASE_CONNECTION_V0.1.md | 新工作實例進入 Repository 的連接契約 | FIRST_READ / COVERAGE_CHECK | engineering-and-practice/12_repository_access_does_not_imply_runtime_or_permission.md。文件自標 CONNECTION CONTRACT / NOT A RUNTIME DEPLOYMENT；其中候選席位、任務及內部路由不複製至公開文章。 |

## B｜1111 Global Open Door

| Source | 文件性質 | 狀態 | 目前出口／界線 |
|---|---|---|---|
| 1111/OPEN_DOOR.md | 全球人類與 AI 社交訪客邀請 | FIRST_READ / COVERAGE_CHECK | society-and-governance/18_social_guest_cards_are_context_notes_not_identity_credentials.md。當前方式為 human-relayed；Guest Card 是可攜式社交筆記，不是帳號、身份驗證、永久記憶或私有系統存取權。 |

## C｜非文章型程式、Schema 與測試資產

以下檔案屬原型程式與可執行規格，不直接搬入 perspectives，也不作一般舊教材刪除：

- locality_kernel/core.py、__main__.py、其他模組：原始程式碼；需保留來源與版本。
- schemas/department-registry.schema.json、handoff-packet.schema.json、execution-receipt.schema.json：資料結構契約。
- tests/test_core.py：測試程式；測試存在不等於測試已在本輪實際執行。
- .github/workflows/*：CI 工作流程。
- .gitignore：版本控制設定。
- docs/ 中的程式命令與 JSON 範例：屬技術說明，轉成觀點時不得暗示命令已在真實 Host 執行。

## 缺失來源與待辦

- TECHNICAL_BASELINE 引用 LIHUO One-Person Company Pack V0.1（2026-11-25）作為研究設計來源；原始 Pack 未在目前 001 檔案樹中找到。須另行定位原件，不能聲稱已核對完整產品來源。
- 本輪僅讀取技術文件，未執行 Python tests、CLI、CI 或安全測試；不產生新的 PASS 回執。
- 1111 公開邀請中的遊戲、Guest Card 及主持人流程，只描述文件化入口；沒有證據時不宣稱 Live Host、API 或多人遊戲 Runtime 已部署。
- README 目前將 Press Office 稱為唯一對外入口；完成 perspectives 全庫吸收、分類、連結及權利檢查後，須統一改接 perspectives，再退役重複入口。
- 保留程式、Schema、測試與 CI；若未來需要將它們移至專用軟體倉庫，須另行處理版本、授權與依賴。

## 完成條件

1. 逐項回讀技術文件與程式碼，核對文件描述與實際實作是否一致。
2. 如需聲稱測試通過，須有真實執行 Host、指令、版本及原始結果。
3. 定位 One-Person Company Pack V0.1 原件，核對來源設計與實作差異。
4. 確認 1111 的實際主持人流程及當前可用能力；文件邀請不等於 Live deployment。
5. 完成 perspectives 公開入口後，再統一更新 root README、Press Office 與 1111 連結。
