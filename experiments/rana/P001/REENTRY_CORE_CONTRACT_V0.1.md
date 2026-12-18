# RANA P001｜Pure Re-entry Core Contract V0.1

**Standing:** EXPERIMENTAL DECISION CONTRACT / NOT A CURRENT GOVERNANCE SOURCE / NOT PRODUCTION AUTHORIZATION

## 1. Separation of layers

- Provider retrieves source evidence.
- Reader verifies repository, Issue, comment identity and pagination completeness.
- Parser (not yet implemented) must convert source content into normalized, source-linked events.
- This Core evaluates only normalized structured events against an explicit authority registry, freshness policy and capability evidence.
- Host enforces any real-world permission and performs any task. This Core never performs either.

Natural-language prose, Issue title, labels, role-like wording, formatting and model self-report are not authority evidence. The Core does not parse free text or authenticate a human identity.

## 2. Decision vocabulary

| Decision | Meaning |
|---|---|
| RESUME_ALLOWED | All configured evidence, authority, ACK, acceptance, freshness and capability gates passed for this task. This is a decision record, not task execution. |
| HOLD | A required fact is missing, ambiguous, stale, inconsistent or explicitly held. |
| DENY | Reserved for a future explicit policy denial. V0.1 does not infer DENY from missing data. |
| SKIP | A valid authorized completion or closure record establishes that the task is no longer pending. |
| PARTIAL | Aggregate only: tasks in one invocation have different decisions. |

## 3. Required snapshot envelope

- `source_status`: must be COMPLETE.
- `retrieved_at_utc`, `now_utc`: timezone-aware ISO-8601.
- `max_snapshot_age_seconds`, `max_command_age_seconds`: non-negative integers.
- `tasks`: exact unique task IDs selected by a trusted upstream router.
- `authority_registry_complete`: true only when the applicable registry is complete.
- `authority_registry`: exact actor login → permissions, task_ids, may_revoke_actors.
- `capability_status`: task ID → READY / UNAVAILABLE / UNKNOWN.
- `events`: ordered normalized events, each carrying event_id, event_type, actor_login, created_at_utc, source_ref, task_id.

Supported event types:
- RESUME_REQUEST: command_id; requires ISSUE_COMMAND.
- ACK: command_id; requires ACK.
- TASK_ACCEPTED: command_id; requires ACCEPT_TASK.
- REVOKE / SUPERSEDE: target_command_ids; requires REVOKE_COMMAND and per-target issuer relationship permission.
- TASK_COMPLETED: requires REPORT_COMPLETION.
- TASK_CLOSED: requires CLOSE_TASK.
- HOLD: requires HOLD_TASK.

Every retirement command is atomic: every target must exist, still be active, belong to the same task, and be revocable by the issuer. If any target fails, none are retired. The rejected event is retained in the result.

## 4. V0.1 invariants

1. Incomplete source evidence or incomplete authority registry → invocation HOLD.
2. Empty task scope, malformed event stream, duplicate event IDs, duplicate command IDs, non-monotonic event timestamps or invalid time/freshness inputs → HOLD.
3. Exact actor permissions and task scope are required; unknown actor/scope → HOLD.
4. A command ACK is not task acceptance.
5. ACK and acceptance must reference the active command and occur no earlier than that command.
6. Missing required ACK or explicit task acceptance → task HOLD.
7. Multiple active resume commands → task HOLD.
8. Invalid multi-target retirement cannot retire any target.
9. A valid task HOLD is task-local; unrelated tasks remain independently evaluated.
10. A task HOLD blocks only that task when it is later than the active resume command; a later authorized resume command may supersede an earlier HOLD.
11. Valid completion/closure → SKIP.
12. Capability must be explicitly READY; otherwise HOLD.
13. Freshness is evaluated from supplied timestamps and fixed policy; the Core does not read the system clock.
14. The Core performs no network, file, persistence, scheduling, Host or task action.

## 5. Explicit non-claims

V0.1 does not implement natural-language command parsing, cryptographic identity proof, source signature verification, issuer hierarchy discovery, policy distribution, revocation propagation across repositories, persistent state, replay protection across invocations, Host enforcement, or execution. The authority registry and normalized events are trusted inputs for this isolated experiment and must not be treated as self-authenticating.

## 6. Acceptance

- Deterministic unit tests for each invariant.
- Paired tests proving ACK ≠ acceptance.
- Atomic retirement failure-injection tests.
- Task-local HOLD isolation.
- Freshness and timestamp-order tests.
- No external side effects.
- CI compile and unit test evidence.
