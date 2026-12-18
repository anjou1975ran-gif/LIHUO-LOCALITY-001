# RANA P001｜原型測試區

**位置：** LIHUO-LOCALITY-001 / Public Research City  
**狀態：** PROVIDER + READER + ORCHESTRATOR + PURE RE-ENTRY CORE IMPLEMENTED / 52 TESTS PASS / LIVE THREE-ROUTE READ PASS / NOT ACCEPTANCE-RATIFIED  
**建立日期：** 2026-12-18  
**實驗分支：** `rana-p001-test-area-20261218`

這個目錄是獨立的公開相容性沙盒，用來保存 Issue-first 讀取與純判定核心的測試模型、失敗、修正及可重現證據。它不是 LIHUOAISYS 私有 RANA V2.0 的權威實作，也不取代 #109、PR #114／#115 的設計、法位與驗收。兩邊的程式與測試不得因名稱相似就視為等價或互相驗收。

這裡不是 LIHUOAISYS 內部主倉庫，也不承接內部行政權限。公開實驗不等於公開私人命令、私有資料、憑證或未授權內容。

## 實驗目標

驗證一個離散工作實例能否只依有效內部路由規則，唯讀完成：

1. 讀取 INPUT Issue（#13 是基地內部路由示例，不在本公開實驗區自動存取）。
2. 依有效命令中的 exact Issue number 讀取 TASK。
3. 讀取 OUTPUT Issue（#97 是基地內部路由示例，不在本公開實驗區自動存取）。
4. 驗證留言分頁完整性、留言 ID、作者與時間。
5. 區分命令、ACK、任務接受、執行、完成及審核。
6. 將當次身份、授權、撤權、來源新鮮度與能力證據交給純重入核心。
7. 回傳 EVIDENCE_COMPLETE / HOLD；EVIDENCE_COMPLETE 僅代表來源材料可供後續 Core 審查，不等於 RESUME_ALLOWED；本測試區不執行任務副作用。

## 目錄

- [Provider Contract](PROVIDER_CONTRACT_V0.1.md) — GitHub 唯讀 Provider 的介面及安全要求。
- [Provider implementation](rana_github_provider.py) — stdlib-only GitHub REST GET adapter。
- [Issue Reader](issue_reader.py) — exact configured Issue route reader; validates source identity and completeness.
- [Invocation Orchestrator](invocation_orchestrator.py) — invocation-scoped evidence collection; never authorizes or executes tasks.
- [Pure Re-entry Core](reentry_core.py) — deterministic evaluation of normalized events, explicit authority registry, freshness and capability evidence.
- [Re-entry Core Contract](REENTRY_CORE_CONTRACT_V0.1.md) — event semantics, invariants, acceptance and non-claims.
- [Provider tests](../../../tests/test_rana_github_provider.py) — fake transport、pagination、failure injection tests。
- [Reader / Orchestrator tests](../../../tests/test_rana_issue_reader.py) — exact route, evidence integrity, fail-closed HOLD and invocation isolation.
- [Re-entry Core tests](../../../tests/test_rana_reentry_core.py) — ACK/acceptance separation, atomic retirement, task-local HOLD, freshness and decision reconstruction.
- [Provider CI](../../../.github/workflows/rana-p001-provider.yml) — compile、unit tests、live public read probe。
- [Experiment Protocol](EXPERIMENT_PROTOCOL_V0.1.md) — 測試階段、測試案例與通過門檻。
- [Experiment Log](EXPERIMENT_LOG.md) — 每次實驗的實際執行紀錄。

## 測試階段

| Stage | 內容 | 目標 |
|---|---|---|
| A | Synthetic fixtures | 不連網驗證 parser、路由、分頁失敗及安全拒絕 |
| B | 本公開倉庫 live read | 使用 GitHub API 唯讀讀取本倉庫 Issues / comments |
| C | 跨倉公開讀取 | 讀取其他公開測試倉庫，核對來源及完整分頁 |
| D | 私有基地跨倉讀取 | 只有在另行配置最小權限 secret 並獲授權後才測試；不把私有資料複製到本公開倉庫 |

## 不可越過的邊界

- 只使用 GitHub API read operations；不建立、修改、關閉或留言於 Issues。
- 不寫入 INPUT；不以標題、label、Issue body 的表面描述推斷職能。
- Token、私有命令、私有留言、個人資料及內部資料不得進入 Git、CI log 或公開 artifact。
- 公開倉庫的 GITHUB_TOKEN 只授予所需的 `issues: read`；跨倉私有讀取另行設定最小權限 secret。
- 不使用 `pull_request_target` 執行不可信 PR 程式碼並暴露 secrets。
- 不接 Host、Host Bridge、host-owned adapter，不建立 daemon、resident process 或常駐 Agent。
- 測試方法已撰寫不等於測試已執行；CI runner 未分配、無 steps 或無 logs 時，記錄 TEST_NOT_RUN。
- 單次測試成功不等於 RANA V2.0 已批准、部署或具備 production readiness。

## 原始研究原則

**公開實驗紀錄必須同時保存成功、失敗、UNKNOWN、負結果、修正與證據缺口。** 不刪除失敗歷史來製造成功敘事。

開始閱讀：[Provider Contract](PROVIDER_CONTRACT_V0.1.md)。
