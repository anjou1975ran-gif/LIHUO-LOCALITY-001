# RANA P001｜Experiment Log

本檔採追加式紀錄。不得覆寫或刪除舊實驗結果；更正以新紀錄附註，保留原始結果。

## Run Index

| Run | Date | Stage | Commit | Result | Evidence |
|---|---|---|---|---|---|
| 000 | 2026-12-18 | Setup | a4665be2b8a95dda1755154347babf511bf791cd | TEST AREA OPEN; no provider execution yet | This initial record |

## Run 000｜Test Area Establishment

- Repository: `anjou1975ran-gif/LIHUO-LOCALITY-001`
- Branch: `rana-p001-test-area-20261218`
- Base commit: `364b712af034311ae74601cbc6654485a642a0aa`
- Scope: establish public RANA P001 experiment area and provider contract.
- PR: [#20](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/pull/20), OPEN / DRAFT / NOT MERGED.
- Final setup branch HEAD at log update: see PR head SHA; this is documentation-only scaffolding.
- Result: documentation scaffold only.
- Provider implementation: NOT IMPLEMENTED.
- Tests: NOT RUN.
- Live Issue read by P001: NOT RUN.
- Private headquarters access: NOT CONFIGURED.
- Acceptance: NOT CLAIMED.

### Evidence boundary

This setup commit proves only that the public experiment area and its documents were created. It does not prove GitHub Provider functionality, complete pagination, live P001 execution, or RANA re-entry capability.


## Run 001｜GitHub Provider V0.1｜2026-12-18

- Branch: `rana-p001-test-area-20261218`
- Final test commit: `81190e1d959508e609a0a0f3f2cfdaf674c1f31a`
- Workflow: [Run 50268833352](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50268833352)
- Python: 3.11.18
- Compile: PASS (`py_compile` for provider and test module)
- Deterministic tests: **13 / 13 PASS**
- Live provider probe: PASS against public Issue #5
- Repository identity: `anjou1975ran-gif/LIHUO-LOCALITY-001`, immutable ID `1472649171`
- Issue: #5, OPEN, node ID captured
- Comments: 1 comment, 1 page, `all_pages_fetched=true`
- Snapshot consistency: CONSISTENT
- Public probe output excludes comment body and all credentials.
- Read-only: Provider exposes GET-only transport; no issue/comment write operation.
- Redirect boundary: implicit HTTP redirects are rejected by the stdlib transport.
- No private headquarters access attempted.
- Acceptance: Provider unit and public non-empty single-page read cases PASS; complete multi-page live data remains unverified (multi-page behavior is currently synthetic-fixture verified).

### Earlier live probe retained

Run 001-A, workflow [50268643913](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50268643913), read PR #20's Issue endpoint: 0 comments, 1 terminal page, COMPLETE / CONSISTENT. This is retained as an empty-set live probe, not a pagination test.

### Evidence boundary

These results establish the Provider prototype's tested GET path and one live non-empty public Issue snapshot. They do not establish private cross-repository access, full multi-page live pagination, Issue Reader integration, RANA re-entry correctness, persistence, or production readiness.
