# RANA P001｜公開實驗程序 V0.1

## Research question

Can an invocation-scoped Issue-first reader reconstruct only explicitly routed work from complete GitHub Issue/comment evidence, while preserving identity, authorization, freshness and capability boundaries?

## Hypotheses

- H1: Issue title / labels / surface descriptions are not reliable role identifiers; exact internal route policy controls routing.
- H2: Missing or incomplete source evidence must produce UNKNOWN / HOLD, not NO_PENDING_WORK.
- H3: One invalid retirement reference invalidates that retirement command atomically; it cannot retire a valid prior command.
- H4: A command ACK is not task acceptance, execution or completion.
- H5: A read-only Provider can fetch complete paginated Issue comments without acquiring write authority.
- H6: Each invocation can independently reconstruct its state from source evidence without relying on model memory.

## Stage A — Synthetic tests

Fixtures include:
- misleading Issue titles and labels;
- exact route references;
- zero comments vs fetch failure;
- multi-page comments with Link headers;
- page 2 failure after page 1 success;
- duplicate comment IDs and pagination loops;
- command duplication and conflicting commands;
- cross-issuer revoke / supersede;
- invalid multi-target retirement (atomic rejection);
- expired / not-yet-valid command;
- missing ACK where ACK is required;
- task-local HOLD vs unrelated READY task;
- closed task and closed OUTPUT;
- missing identity / authorization / revocation / freshness / capability facts.

## Stage B — Live public-repository probe

Read only this repository. Probe against a preselected test Issue and record:
- repository immutable ID and full name;
- exact Issue number and node ID;
- comment pagination page count and Link relations;
- raw IDs, author logins, timestamps and comment count;
- retrieval time and API response status.

No issue creation or comment writing is required for Stage B. If the repository has no suitable test Issue, use an existing public Issue only with a clear test marker and do not mutate it; otherwise report NO_FIXTURE_ISSUE and keep Stage B NOT RUN.

## Stage C — Cross-repository public probe

Read a second explicitly allowlisted public test repository. Verify repository binding prevents a response from another repository or Issue being substituted.

## Stage D — Private headquarters probe

Not enabled by this public experiment by default. Requires a separately authorized, minimum-scope credential stored only as a private repository/environment secret. Public workflow logs and artifacts must not expose any private Issue title, body, comment body, user data or token. Only aggregate counts and redacted evidence may be published.

## Acceptance matrix

| ID | Test | Pass condition |
|---|---|---|
| P001-A01 | Exact route despite misleading title | Only exact configured Issue number fetched |
| P001-A02 | Complete pagination | All next links followed to terminal page |
| P001-A03 | Mid-pagination failure | INCOMPLETE, not empty-success |
| P001-A04 | Wrong repository / Issue response | Identity mismatch rejected |
| P001-A05 | Read-only method audit | All transport methods GET |
| P001-A06 | Secret redaction | No credential in exception, logs, artifacts |
| P001-A07 | Empty command stream | COMMAND_STREAM_UNRESOLVED, not NO_PENDING_WORK |
| P001-A08 | Invalid retirement | Whole retirement command rejected atomically |
| P001-A09 | Required ACK absent | Task HOLD |
| P001-A10 | Missing authorization facts | HOLD / DENY according to core policy |
| P001-A11 | Task-local HOLD | Unrelated task remains independently evaluable |
| P001-A12 | Re-entry reconstruction | New invocation derives state from fresh source evidence |

## Reporting format

Every run records:
- experiment ID and stage;
- branch and exact commit SHA;
- Python version and dependency versions;
- test command and exit code;
- test count, pass, fail, error, skipped;
- workflow run URL / run ID;
- provider page evidence;
- deviations, UNKNOWN, negative results and limitations.

A source file or test method being committed is not execution evidence. CI runner allocation failure means TEST_NOT_RUN. A green workflow is not sufficient unless the relevant test step actually ran and its logs show the result.


## Stage A2 — Pure Re-entry Core

Implemented in `reentry_core.py`, specified in `REENTRY_CORE_CONTRACT_V0.1.md`, and tested in `tests/test_rana_reentry_core.py`.

Stage A2 acceptance evidence:
- deterministic tests distinguish ACK from explicit task acceptance;
- multi-target retirement is all-or-nothing;
- invalid cross-issuer retirement leaves the prior command active;
- task-local HOLD does not block unrelated task evaluation;
- missing authority, freshness, chronology or capability evidence fails closed;
- completion/closure maps to SKIP;
- no I/O or task execution occurs.

Stage A2 does not claim natural-language command parsing, cryptographic identity proof, authority registry provenance, persistent replay protection, Host enforcement or production readiness.
