import copy
import unittest

from experiments.rana.P001.reentry_core import evaluate_reentry


NOW = "2026-12-18T10:00:00Z"
RETRIEVED = "2026-12-18T09:59:30Z"


def event(event_id, kind, actor, task="T1", minute="09:55", **extra):
    return {
        "event_id": event_id,
        "event_type": kind,
        "actor_login": actor,
        "created_at_utc": f"2026-12-18T{minute}:00Z",
        "source_ref": f"issue-comment:{event_id}",
        "task_id": task,
        **extra,
    }


def snapshot(events=None, tasks=None, registry=None, capabilities=None, **overrides):
    value = {
        "source_status": "COMPLETE",
        "retrieved_at_utc": RETRIEVED,
        "now_utc": NOW,
        "max_snapshot_age_seconds": 300,
        "max_command_age_seconds": 3600,
        "tasks": ["T1"] if tasks is None else tasks,
        "events": [] if events is None else events,
        "authority_registry_complete": True,
        "authority_registry": registry or {
            "issuer": {
                "permissions": ["ISSUE_COMMAND", "REVOKE_COMMAND", "HOLD_TASK"],
                "task_ids": ["T1", "T2"],
                "may_revoke_actors": ["issuer"],
            },
            "worker": {
                "permissions": ["ACK", "ACCEPT_TASK", "REPORT_COMPLETION", "CLOSE_TASK"],
                "task_ids": ["T1", "T2"],
                "may_revoke_actors": [],
            },
        },
        "capability_status": capabilities or {"T1": "READY", "T2": "READY"},
        "ack_required": True,
        "acceptance_required": True,
    }
    value.update(overrides)
    return value


def ready_events(task="T1", command_id="C1"):
    return [
        event("e1", "RESUME_REQUEST", "issuer", task, "09:50", command_id=command_id),
        event("e2", "ACK", "worker", task, "09:51", command_id=command_id),
        event("e3", "TASK_ACCEPTED", "worker", task, "09:52", command_id=command_id),
    ]


def task_result(result, task="T1"):
    return next(item for item in result["tasks"] if item["task_id"] == task)


class ReentryCoreTests(unittest.TestCase):
    def test_complete_authorized_chain_allows_resume_without_execution(self):
        result = evaluate_reentry(snapshot(ready_events()))

        self.assertEqual(result["decision"], "RESUME_ALLOWED")
        self.assertEqual(task_result(result)["decision"], "RESUME_ALLOWED")
        self.assertFalse(result["execution_performed"])
        self.assertFalse(task_result(result)["task_execution_performed"])

    def test_empty_command_stream_is_hold_not_no_pending_work(self):
        result = evaluate_reentry(snapshot([]))

        self.assertEqual(task_result(result)["decision"], "HOLD")
        self.assertIn("NO_ACTIVE_RESUME_COMMAND", task_result(result)["reasons"])

    def test_ack_is_not_task_acceptance(self):
        events = ready_events()[:2]
        result = evaluate_reentry(snapshot(events))

        self.assertEqual(task_result(result)["decision"], "HOLD")
        self.assertIn("EXPLICIT_TASK_ACCEPTANCE_MISSING", task_result(result)["reasons"])

    def test_acceptance_is_not_ack(self):
        events = [ready_events()[0], ready_events()[2]]
        result = evaluate_reentry(snapshot(events))

        self.assertEqual(task_result(result)["decision"], "HOLD")
        self.assertIn("REQUIRED_COMMAND_ACK_MISSING", task_result(result)["reasons"])

    def test_incomplete_source_evidence_holds_all_tasks(self):
        result = evaluate_reentry(snapshot(ready_events(), tasks=["T1", "T2"], source_status="INCOMPLETE"))

        self.assertEqual(result["status"], "HOLD")
        self.assertTrue(all(x["decision"] == "HOLD" for x in result["tasks"]))
        self.assertIn("SOURCE_EVIDENCE_INCOMPLETE", result["global_reasons"])

    def test_incomplete_authority_registry_holds(self):
        result = evaluate_reentry(snapshot(ready_events(), authority_registry_complete=False))

        self.assertEqual(task_result(result)["decision"], "HOLD")
        self.assertIn("AUTHORITY_REGISTRY_INCOMPLETE", result["global_reasons"])

    def test_unknown_actor_identity_holds(self):
        events = ready_events()
        events[0]["actor_login"] = "not-registered"
        result = evaluate_reentry(snapshot(events))

        self.assertEqual(task_result(result)["decision"], "HOLD")
        self.assertIn("COMMAND_ISSUER_IDENTITY_OR_SCOPE_UNKNOWN", task_result(result)["reasons"])

    def test_known_actor_without_command_permission_does_not_authorize(self):
        registry = snapshot([])["authority_registry"]
        registry["issuer"]["permissions"].remove("ISSUE_COMMAND")
        result = evaluate_reentry(snapshot(ready_events(), registry=registry))

        self.assertEqual(task_result(result)["decision"], "HOLD")
        self.assertIn("COMMAND_ISSUER_NOT_AUTHORIZED", task_result(result)["reasons"])

    def test_wrong_task_scope_does_not_authorize(self):
        registry = snapshot([])["authority_registry"]
        registry["issuer"]["task_ids"] = ["T2"]
        result = evaluate_reentry(snapshot(ready_events(), registry=registry))

        self.assertEqual(task_result(result)["decision"], "HOLD")
        self.assertIn("COMMAND_ISSUER_NOT_AUTHORIZED", task_result(result)["reasons"])

    def test_invalid_multi_target_retirement_is_atomic(self):
        events = ready_events()
        events.append(event(
            "e4", "REVOKE", "issuer", "T1", "09:53",
            target_command_ids=["C1", "DOES_NOT_EXIST"],
        ))
        result = evaluate_reentry(snapshot(events))

        item = task_result(result)
        self.assertEqual(item["decision"], "RESUME_ALLOWED")
        self.assertEqual(item["active_command_id"], "C1")
        self.assertEqual(item["rejected_events"], [{
            "event_id": "e4", "reason": "RETIREMENT_TARGET_SET_INVALID"
        }])

    def test_valid_retirement_removes_active_command(self):
        events = ready_events()
        events.append(event("e4", "REVOKE", "issuer", "T1", "09:53", target_command_ids=["C1"]))
        result = evaluate_reentry(snapshot(events))

        self.assertEqual(task_result(result)["decision"], "HOLD")
        self.assertIn("NO_ACTIVE_RESUME_COMMAND", task_result(result)["reasons"])

    def test_cross_issuer_retirement_is_rejected(self):
        events = ready_events()
        events.append(event("e4", "REVOKE", "worker", "T1", "09:53", target_command_ids=["C1"]))
        result = evaluate_reentry(snapshot(events))

        item = task_result(result)
        self.assertEqual(item["decision"], "RESUME_ALLOWED")
        self.assertEqual(item["active_command_id"], "C1")
        self.assertEqual(item["rejected_events"][0]["reason"], "RETIREMENT_ACTOR_UNKNOWN_OR_UNAUTHORIZED")

    def test_multiple_active_commands_hold(self):
        events = ready_events() + [
            event("e4", "RESUME_REQUEST", "issuer", "T1", "09:53", command_id="C2")
        ]
        result = evaluate_reentry(snapshot(events))

        self.assertEqual(task_result(result)["decision"], "HOLD")
        self.assertIn("MULTIPLE_ACTIVE_RESUME_COMMANDS", task_result(result)["reasons"])

    def test_task_local_hold_does_not_hold_unrelated_task(self):
        events = [
            event("e1", "RESUME_REQUEST", "issuer", "T1", "09:50", command_id="C1"),
            event("e4", "RESUME_REQUEST", "issuer", "T2", "09:50", command_id="C2"),
            event("e2", "ACK", "worker", "T1", "09:51", command_id="C1"),
            event("e5", "ACK", "worker", "T2", "09:51", command_id="C2"),
            event("e3", "TASK_ACCEPTED", "worker", "T1", "09:52", command_id="C1"),
            event("e6", "TASK_ACCEPTED", "worker", "T2", "09:52", command_id="C2"),
            event("e7", "HOLD", "issuer", "T2", "09:53"),
        ]
        result = evaluate_reentry(snapshot(events, tasks=["T1", "T2"]))

        self.assertEqual(task_result(result, "T1")["decision"], "RESUME_ALLOWED")
        self.assertEqual(task_result(result, "T2")["decision"], "HOLD")
        self.assertEqual(result["decision"], "PARTIAL")

    def test_newer_resume_command_clears_older_task_hold(self):
        events = [
            event("e0", "HOLD", "issuer", "T1", "09:49"),
            *ready_events("T1", "C1"),
        ]
        result = evaluate_reentry(snapshot(events))

        self.assertEqual(task_result(result)["decision"], "RESUME_ALLOWED")

    def test_task_hold_after_resume_command_blocks_that_task(self):
        events = ready_events() + [
            event("e4", "HOLD", "issuer", "T1", "09:53")
        ]
        result = evaluate_reentry(snapshot(events))

        self.assertEqual(task_result(result)["decision"], "HOLD")
        self.assertIn("EXPLICIT_TASK_HOLD_AFTER_COMMAND", task_result(result)["reasons"])

    def test_capability_unknown_holds_only_affected_task(self):
        result = evaluate_reentry(snapshot(ready_events(), capabilities={"T1": "UNKNOWN"}))

        self.assertEqual(task_result(result)["decision"], "HOLD")
        self.assertIn("CAPABILITY_NOT_READY:UNKNOWN", task_result(result)["reasons"])

    def test_stale_source_snapshot_holds(self):
        result = evaluate_reentry(snapshot(ready_events(), retrieved_at_utc="2026-12-18T09:00:00Z"))

        self.assertEqual(task_result(result)["decision"], "HOLD")
        self.assertIn("SOURCE_SNAPSHOT_STALE", result["global_reasons"])

    def test_stale_command_holds(self):
        events = [
            event("e1", "RESUME_REQUEST", "issuer", "T1", "08:00", command_id="C1"),
            event("e2", "ACK", "worker", "T1", "08:01", command_id="C1"),
            event("e3", "TASK_ACCEPTED", "worker", "T1", "08:02", command_id="C1"),
        ]
        result = evaluate_reentry(snapshot(events))

        self.assertEqual(task_result(result)["decision"], "HOLD")
        self.assertIn("COMMAND_STALE_OR_TIME_UNRESOLVED", task_result(result)["reasons"])

    def test_non_monotonic_event_time_holds_globally(self):
        events = ready_events()
        events[2]["created_at_utc"] = "2026-12-18T09:40:00Z"
        result = evaluate_reentry(snapshot(events))

        self.assertEqual(result["status"], "HOLD")
        self.assertIn("EVENT_ORDER_NOT_MONOTONIC", result["global_reasons"])

    def test_duplicate_command_id_holds_globally(self):
        events = ready_events() + [
            event("e4", "RESUME_REQUEST", "issuer", "T1", "09:53", command_id="C1")
        ]
        result = evaluate_reentry(snapshot(events))

        self.assertEqual(result["status"], "HOLD")
        self.assertIn("DUPLICATE_COMMAND_ID", result["global_reasons"])

    def test_authorized_completion_means_skip(self):
        events = ready_events() + [event("e4", "TASK_COMPLETED", "worker", "T1", "09:53")]
        result = evaluate_reentry(snapshot(events))

        self.assertEqual(task_result(result)["decision"], "SKIP")

    def test_unknown_event_type_holds_globally(self):
        events = ready_events()
        events.append(event("e4", "MAGIC_COMPLETE", "issuer", "T1", "09:53"))
        result = evaluate_reentry(snapshot(events))

        self.assertEqual(result["status"], "HOLD")
        self.assertTrue(any(x.startswith("UNKNOWN_EVENT_TYPE") for x in result["global_reasons"]))

    def test_missing_task_scope_holds(self):
        result = evaluate_reentry(snapshot([], tasks=[]))

        self.assertEqual(result["decision"], "TASK_SCOPE_UNRESOLVED")

    def test_decisions_are_deterministic_for_same_snapshot(self):
        value = snapshot(ready_events())
        self.assertEqual(evaluate_reentry(value), evaluate_reentry(copy.deepcopy(value)))


if __name__ == "__main__":
    unittest.main()
