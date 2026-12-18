# RANA P001｜GitHub Provider Contract V0.1｜Draft

**狀態：** PROTOTYPE IMPLEMENTED / LIVE READ PROBE PARTIALLY VERIFIED / NOT ACCEPTANCE-RATIFIED  
**範圍：** GitHub REST API read-only adapter

## 1. Responsibilities

Provider 只負責從指定 repository 取得原始 GitHub evidence，不能替 Reader 判斷命令是否合法，也不能替 Re-entry Core 授權恢復工作。

Required operations:

- `fetch_issue(issue_number)` — 取得單一 Issue 的原始欄位。
- `fetch_all_comments(issue_number)` — 取得該 Issue 全部分頁留言，並回報 pagination evidence。
- `fetch_repository_metadata()` — 確認 repository identity、visibility、default branch。
- `fetch_rate_limit_metadata()` — 可選；只讀取 rate-limit metadata。

每筆資料保留 GitHub 原始識別資訊：repository full name / immutable repository ID、Issue number / node ID、comment ID / node ID、author login / author association、created_at、updated_at、body、state、HTTP response status、retrieval time。

## 2. Pagination contract

`fetch_all_comments` 不得只取第一頁。Provider 必須：

1. 從第一頁開始，逐頁跟隨 GitHub API 的 Link header `rel="next"`。
2. 記錄每頁 URL、HTTP status、取得時間、回傳筆數及是否存在下一頁。
3. 只有在成功抵達沒有 `rel="next"` 的最後一頁時，才回報 `all_pages_fetched=true`。
4. 任一頁 timeout、HTTP error、JSON parse error、重複頁面、pagination loop、repository/Issue mismatch 時，整次結果標記 incomplete，不得交給 Reader 當作完整留言集合。
5. 不以「回傳筆數少於 page size」作為唯一完整性證據；以 Link header 的 next relation 為準。
6. 避免 API 分頁期間資料變動造成假完整：記錄每頁取得時間及 comment IDs；若偵測到重複 ID、順序異常或來源在讀取期間更新，標記 snapshot consistency UNKNOWN，要求重新讀取或 HOLD。

## 3. Authentication

- Stage A 不需要憑證。
- Stage B/C 對公開資料可先使用匿名 GitHub REST API；若使用 token，只能透過 CI secret / environment variable 注入。
- Stage D 私有倉庫測試必須使用專用 fine-grained token 或 GitHub App installation token，僅授予指定 repository 的 Issues: read（及必要的 metadata read）。
- 不要求 Contents write、Issues write、Pull requests write、Actions write 或 Administration 權限。
- 禁止把 token 放入 source、fixture、command line、URL、commit、Issue body 或 logs。
- HTTP request headers 及 exception messages 必須遮蔽 Authorization 值。

## 4. Repository and route binding

Provider 建立時固定 repository identity（immutable repository ID + full name），每次回應都要核對 repository identity 及 exact Issue number。不得讓 caller 以 title、label 或搜尋結果替換 exact route。

跨 repository 讀取必須逐一明確列入 allowlist；不得接受任意 caller-supplied URL，避免 SSRF 或意外讀取其他服務。

## 5. Read-only guarantee

Provider 公開介面只提供 GET。不得暴露通用 request(method, url, body) 給上層。不得包含 create/update/delete/comment/close/merge 等方法。

測試需使用 fake transport 證明所有 request method 均為 GET，並驗證錯誤路徑不會重試成寫入。

## 6. Error model

至少區分：

- AUTHENTICATION_FAILED
- REPOSITORY_NOT_ALLOWED
- ISSUE_NOT_FOUND
- ISSUE_IDENTITY_MISMATCH
- COMMENT_PAGE_FETCH_FAILED
- COMMENT_PAGINATION_INCOMPLETE
- RATE_LIMITED
- SECONDARY_RATE_LIMITED
- NETWORK_TIMEOUT
- INVALID_JSON
- SNAPSHOT_CONSISTENCY_UNKNOWN
- PROVIDER_INTERNAL_ERROR

失敗不得轉換成空留言清單。空資料與讀取失敗是不同狀態。

## 7. Evidence envelope

每次 provider call 回傳：

- `status`: COMPLETE / INCOMPLETE / FAILED
- `repository_id`, `repository_full_name`
- `issue_number`, `issue_node_id`
- `retrieved_at_utc`
- `pages_fetched`, `comment_count`
- `page_evidence[]`: page URL (query token-free), status, count, has_next, retrieved_at_utc
- `all_pages_fetched`
- `snapshot_consistency`: CONSISTENT / UNKNOWN
- `error_code`: nullable
- `comments[]`: raw normalized comment records

不得在公開紀錄中包含 Authorization header、secret、private repository content 或私有留言 body。

## 8. Acceptance boundary

Contract implementation is not complete until:
- fake transport tests pass;
- live public-repository read confirms exact repository and Issue identity;
- multi-page fixture proves Link-header traversal;
- injected page failure produces INCOMPLETE, never an empty successful snapshot;
- request log proves GET-only;
- no secret is present in repository history or CI logs.

This contract does not itself implement the provider or prove any live read.


## 9. Implementation and evidence status

Implemented components:
- `rana_github_provider.py` — stdlib-only, repository-bound, GET-only provider; exact comments endpoint pagination; redirect rejection.
- `issue_reader.py` — explicit route-key to exact Issue-number mapping; no title/label/body inference; validates repository/Issue identity, pagination completeness, snapshot consistency, comment count and duplicate IDs.
- `invocation_orchestrator.py` — invocation-scoped, ordered evidence collection; empty, duplicate or malformed route requests fail closed; any incomplete route holds the invocation.
- `tests/test_rana_github_provider.py` — deterministic provider tests.
- `tests/test_rana_issue_reader.py` — reader/orchestrator tests.
- `.github/workflows/rana-p001-provider.yml` — compile, deterministic tests and a live public read through all three layers.

Important semantic boundary:
- `EVIDENCE_COMPLETE` means only that configured source evidence passed the Reader checks.
- It is not a command validity decision, authority decision, task acceptance, `RESUME_ALLOWED`, execution, or completion.
- The orchestrator reports `tasks_executed=0` and `authorization_performed=false`.
- This adapter is opt-in and separate from the Offline-first Company Kernel.

Outstanding:
- Pure re-entry Core and formal command/ACK/retirement semantics.
- Live multi-page comment data (multi-page traversal currently synthetic-fixture tested).
- Cross-repository allowlist probe.
- Private headquarters read, which remains disabled and requires separate authorization and minimum-scope credentials.
- Persistent invocation recovery and production Host integration are not implemented.
