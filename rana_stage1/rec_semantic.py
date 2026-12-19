"""Closed REC-L1 task/segment/run semantic snapshot validator.

This module validates snapshot structure and relationships only. It never
authenticates a signer, grants authorization, or authorizes recovery/resume.
"""
from __future__ import annotations

from typing import Any

SEMANTIC_VERSION = "RANA-REC-SEMANTIC/1"
MAX_SNAPSHOT_NODES = 100_000
MAX_SNAPSHOT_DEPTH = 64
MAX_SNAPSHOT_STRING_BYTES = 8 * 1024 * 1024
MIN_SNAPSHOT_INT = -(1 << 63)
MAX_SNAPSHOT_INT = (1 << 63) - 1

TASK_STATES = {"DRAFT", "READY", "ACTIVE", "BLOCKED", "PAUSED",
               "COMPLETED", "FAILED", "CANCELLED", "QUARANTINED"}
SEGMENT_STATES = {"PENDING", "CLAIMED", "IN_PROGRESS", "OUTCOME_RECORDED"}
RUN_STATES = {"CLAIMED", "RUNNING", "SUCCEEDED", "FAILED", "CANCELLED", "EXPIRED", "UNKNOWN"}
AUTH_STATES = {"ALLOW", "DENY", "UNKNOWN"}

TRANSITIONS = {
    "TASK": {
        "DRAFT": {"READY", "BLOCKED", "CANCELLED"},
        "READY": {"ACTIVE", "BLOCKED", "PAUSED", "CANCELLED"},
        "ACTIVE": {"BLOCKED", "PAUSED", "COMPLETED", "FAILED", "CANCELLED", "QUARANTINED"},
        "BLOCKED": {"READY", "PAUSED", "CANCELLED", "QUARANTINED"},
        "PAUSED": {"READY", "CANCELLED", "QUARANTINED"},
    },
    "SEGMENT": {
        "PENDING": {"CLAIMED"},
        "CLAIMED": {"IN_PROGRESS"},
        "IN_PROGRESS": {"OUTCOME_RECORDED"},
    },
    "RUN": {
        "CLAIMED": {"RUNNING", "FAILED", "CANCELLED", "EXPIRED"},
        "RUNNING": {"SUCCEEDED", "FAILED", "CANCELLED", "EXPIRED", "UNKNOWN"},
    },
}


def _bounded_utf8_length(value: str, max_bytes: int) -> int:
    """Count UTF-8 bytes without allocating an encoded copy of the input."""
    total = 0
    for char in value:
        codepoint = ord(char)
        if 0xD800 <= codepoint <= 0xDFFF:
            raise ValueError("snapshot contains a non-UTF-8 string")
        if codepoint <= 0x7F:
            total += 1
        elif codepoint <= 0x7FF:
            total += 2
        elif codepoint <= 0xFFFF:
            total += 3
        else:
            total += 4
        if total > max_bytes:
            raise ValueError("snapshot exceeds aggregate UTF-8 string budget")
    return total


def _validate_exact_snapshot_tree(value: Any) -> None:
    """Reject non-JSON Python objects, subclasses, cycles and excessive trees."""
    active: set[int] = set()
    node_budget = [MAX_SNAPSHOT_NODES]
    string_budget = [MAX_SNAPSHOT_STRING_BYTES]

    def account_string(value: str) -> None:
        string_budget[0] -= _bounded_utf8_length(value, string_budget[0])

    def walk(node: Any, depth: int) -> None:
        node_budget[0] -= 1
        if node_budget[0] < 0:
            raise ValueError("snapshot exceeds node budget")
        if type(node) in (dict, list) and depth >= MAX_SNAPSHOT_DEPTH:
            raise ValueError("snapshot exceeds maximum container depth")
        if type(node) is str:
            account_string(node)
            return
        if node is None or type(node) is bool:
            return
        if type(node) is int:
            if node < MIN_SNAPSHOT_INT or node > MAX_SNAPSHOT_INT:
                raise ValueError("snapshot integer is outside signed 64-bit range")
            return
        if type(node) not in (dict, list):
            raise ValueError("snapshot contains non-exact JSON value")
        identity = id(node)
        if identity in active:
            raise ValueError("snapshot contains a reference cycle")
        active.add(identity)
        try:
            if type(node) is dict:
                for key, child in node.items():
                    if type(key) is not str:
                        raise ValueError("snapshot object key is not an exact string")
                    account_string(key)
                    walk(child, depth + 1)
            else:
                for child in node:
                    walk(child, depth + 1)
        finally:
            active.remove(identity)

    walk(value, 0)


def _fail(code: str, detail: str) -> dict[str, Any]:
    return {"status": "SEMANTIC_INVALID", "code": code, "detail": detail,
            "quarantine_required": True, "resume_authorized": False}


def _group_runs_by_task(runs: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """Build a single-pass Task→Run index for bounded linear-time validation."""
    grouped: dict[str, list[dict[str, Any]]] = {}
    for run in runs:
        grouped.setdefault(run["task_id"], []).append(run)
    return grouped


def validate_snapshot(snapshot: Any) -> dict[str, Any]:
    """Validate closed semantic snapshot; never authorize resumption."""
    if type(snapshot) is not dict:
        return _fail("SNAPSHOT_TYPE", "snapshot must be an object")
    try:
        _validate_exact_snapshot_tree(snapshot)
    except (TypeError, ValueError, RecursionError) as exc:
        return _fail("SNAPSHOT_JSON_TREE", str(exc))
    required = {"schema_version", "tasks", "segments", "runs",
                "transitions", "authorization_assessments", "provider_operations"}
    if set(snapshot) != required:
        return _fail("SNAPSHOT_FIELDS", "snapshot fields do not match semantic contract")
    if snapshot["schema_version"] != SEMANTIC_VERSION:
        return _fail("SCHEMA_VERSION", "unsupported semantic snapshot version")
    for field in ("tasks", "segments", "runs", "transitions",
                  "authorization_assessments", "provider_operations"):
        if type(snapshot[field]) is not list:
            return _fail("COLLECTION_TYPE", f"{field} must be an array")

    tasks, segments, runs = snapshot["tasks"], snapshot["segments"], snapshot["runs"]
    task_map, segment_map, run_map = {}, {}, {}

    def index_records(records, key, label):
        result = {}
        for item in records:
            if type(item) is not dict or not isinstance(item.get(key), str) or not item[key]:
                raise ValueError(f"{label} record has invalid {key}")
            if item[key] in result:
                raise ValueError(f"duplicate {label} identity: {item[key]}")
            result[item[key]] = item
        return result

    try:
        task_map = index_records(tasks, "task_id", "task")
        segment_map = index_records(segments, "segment_id", "segment")
        stable_keys = [segment["stable_idempotency_key"] for segment in segments]
        if len(set(stable_keys)) != len(stable_keys):
            raise ValueError("stable idempotency key reused across distinct segments")
        run_map = index_records(runs, "run_id", "run")

        segment_reference_owners = {}
        for task in tasks:
            if set(task) != {"task_id", "state", "segment_ids", "completion_evidence_id"}:
                raise ValueError("task fields are not closed")
            if task["state"] not in TASK_STATES or type(task["segment_ids"]) is not list:
                raise ValueError("task state or segment_ids invalid")
            if len(task["segment_ids"]) != len(set(task["segment_ids"])):
                raise ValueError("duplicate segment reference in task")
            if any(sid not in segment_map for sid in task["segment_ids"]):
                raise ValueError("task references missing segment")
            for sid in task["segment_ids"]:
                if sid in segment_reference_owners:
                    raise ValueError("segment is referenced by multiple tasks")
                segment_reference_owners[sid] = task["task_id"]
            if task["state"] == "COMPLETED":
                if not task["segment_ids"]:
                    raise ValueError("completed task must reference at least one segment")
                if type(task["completion_evidence_id"]) is not str or not task["completion_evidence_id"]:
                    raise ValueError("completed task lacks completion evidence")
                if any(sid not in segment_map or segment_map[sid]["state"] != "OUTCOME_RECORDED"
                       or segment_map[sid]["outcome"] != "SUCCEEDED"
                       for sid in task["segment_ids"]):
                    raise ValueError("completed task has segment without successful recorded outcome")
            elif task["completion_evidence_id"] is not None:
                raise ValueError("non-completed task carries completion evidence")

        for segment in segments:
            if set(segment) != {"segment_id", "task_id", "state", "run_ids",
                                "stable_idempotency_key", "outcome",
                                "outcome_evidence_id", "reconciliation_required"}:
                raise ValueError("segment fields are not closed")
            if segment["state"] not in SEGMENT_STATES or type(segment["run_ids"]) is not list:
                raise ValueError("segment state or run_ids invalid")
            if not isinstance(segment["stable_idempotency_key"], str) or not segment["stable_idempotency_key"]:
                raise ValueError("segment stable idempotency identity missing")
            task = task_map.get(segment["task_id"])
            if task is None or segment["segment_id"] not in task["segment_ids"]:
                raise ValueError("segment/task relationship mismatch")
            if len(segment["run_ids"]) != len(set(segment["run_ids"])):
                raise ValueError("duplicate run reference in segment")
            if type(segment["reconciliation_required"]) is not bool:
                raise ValueError("segment reconciliation_required must be boolean")
            if segment["state"] == "OUTCOME_RECORDED":
                if segment["outcome"] not in {"SUCCEEDED", "FAILED", "CANCELLED", "UNKNOWN"}:
                    raise ValueError("recorded segment outcome is invalid")
                if type(segment["outcome_evidence_id"]) is not str or not segment["outcome_evidence_id"]:
                    raise ValueError("recorded segment outcome lacks string evidence ID")
                if segment["outcome"] == "UNKNOWN" and segment["reconciliation_required"] is not True:
                    raise ValueError("unknown segment outcome requires reconciliation")
                if segment["outcome"] != "UNKNOWN" and segment["reconciliation_required"] is not False:
                    raise ValueError("known segment outcome cannot require reconciliation")
            elif (segment["outcome"] is not None or segment["outcome_evidence_id"] is not None
                  or segment["reconciliation_required"] is not False):
                raise ValueError("non-terminal segment carries outcome fields")

        runs_by_task = _group_runs_by_task(runs)
        seen_attempts = set()
        for run in runs:
            if set(run) != {"run_id", "task_id", "segment_id", "attempt_id", "state",
                            "idempotency_key", "outcome_evidence_id",
                            "reconciliation_required", "retry_allowed"}:
                raise ValueError("run fields are not closed")
            if run["state"] not in RUN_STATES:
                raise ValueError("unknown run state")
            if type(run["reconciliation_required"]) is not bool or type(run["retry_allowed"]) is not bool:
                raise ValueError("run reconciliation/retry flags must be boolean")
            segment = segment_map.get(run["segment_id"])
            if segment is None or segment["task_id"] != run["task_id"]:
                raise ValueError("run/task/segment relationship mismatch")
            if run["run_id"] not in segment["run_ids"]:
                raise ValueError("run missing from segment run_ids")
            if run["idempotency_key"] != segment["stable_idempotency_key"]:
                raise ValueError("retry changed stable idempotency identity")
            if not isinstance(run["attempt_id"], str) or not run["attempt_id"]:
                raise ValueError("attempt_id missing")
            if run["outcome_evidence_id"] is not None and (
                    type(run["outcome_evidence_id"]) is not str or not run["outcome_evidence_id"]):
                raise ValueError("run outcome_evidence_id must be null or a non-empty string")
            if run["attempt_id"] in seen_attempts:
                raise ValueError("duplicate attempt_id")
            seen_attempts.add(run["attempt_id"])
            if run["state"] == "SUCCEEDED" and (
                    type(run["outcome_evidence_id"]) is not str or not run["outcome_evidence_id"]):
                raise ValueError("successful run lacks string outcome evidence ID")
            if run["state"] in {"CLAIMED", "RUNNING", "SUCCEEDED", "UNKNOWN"}:
                if run["retry_allowed"] is not False:
                    raise ValueError("active, succeeded or unknown run cannot allow retry")
            if run["state"] == "UNKNOWN":
                if run["reconciliation_required"] is not True or run["retry_allowed"] is not False:
                    raise ValueError("ambiguous outcome must require reconciliation and forbid retry")
            if run["state"] != "UNKNOWN" and run["reconciliation_required"] is True:
                raise ValueError("reconciliation_required conflicts with non-UNKNOWN run")

        for segment in segments:
            for rid in segment["run_ids"]:
                if rid not in run_map or run_map[rid]["segment_id"] != segment["segment_id"]:
                    raise ValueError("segment/run relationship mismatch")

        for segment in segments:
            related_runs = [run_map[rid] for rid in segment["run_ids"]]
            active_runs = [run for run in related_runs if run["state"] in {"CLAIMED", "RUNNING"}]
            if len(active_runs) > 1:
                raise ValueError("segment has multiple active run attempts")
            if segment["state"] == "CLAIMED" and (
                    len(active_runs) != 1 or active_runs[0]["state"] != "CLAIMED"):
                raise ValueError("claimed segment requires exactly one CLAIMED run")
            if segment["state"] == "IN_PROGRESS" and (
                    len(active_runs) != 1 or active_runs[0]["state"] != "RUNNING"):
                raise ValueError("in-progress segment requires exactly one RUNNING run")
            if segment["state"] == "PENDING" and related_runs:
                raise ValueError("pending segment cannot already reference run attempts")
            if segment["state"] in {"CLAIMED", "IN_PROGRESS"} and not related_runs:
                raise ValueError("claimed or in-progress segment lacks run attempts")
            if segment["state"] in {"CLAIMED", "IN_PROGRESS"} and any(
                    run["state"] in {"FAILED", "CANCELLED", "EXPIRED"}
                    and run["retry_allowed"] is False for run in related_runs):
                raise ValueError("active Segment cannot follow a non-retryable terminal Run")
            if segment["state"] == "CLAIMED" and any(
                    run["state"] == "RUNNING" for run in related_runs):
                raise ValueError("claimed segment cannot contain a running attempt")
            if segment["state"] == "OUTCOME_RECORDED":
                if any(run["retry_allowed"] for run in related_runs):
                    raise ValueError("outcome-recorded segment cannot retain retryable attempts")
                if active_runs:
                    raise ValueError("outcome-recorded segment cannot have an active run")
                successful_runs = [run for run in related_runs if run["state"] == "SUCCEEDED"]
                if successful_runs and segment["outcome"] != "SUCCEEDED":
                    raise ValueError("successful Run conflicts with non-success Segment outcome")
                if segment["outcome"] == "SUCCEEDED" and len(successful_runs) != 1:
                    raise ValueError("successful Segment outcome requires exactly one SUCCEEDED Run")
                if segment["outcome"] == "UNKNOWN" and sum(
                        run["state"] == "UNKNOWN" for run in related_runs) != 1:
                    raise ValueError("unknown Segment outcome requires exactly one UNKNOWN Run attempt")
                if not any(run["state"] == segment["outcome"] for run in related_runs):
                    raise ValueError("segment outcome lacks a matching terminal run")
        for run in runs:
            segment = segment_map[run["segment_id"]]
            if run["state"] == "RUNNING" and segment["state"] != "IN_PROGRESS":
                raise ValueError("running attempt requires an in-progress segment")
            if run["state"] == "SUCCEEDED" and (
                    segment["state"] != "OUTCOME_RECORDED" or segment["outcome"] != "SUCCEEDED"):
                raise ValueError("successful run requires a successful recorded segment outcome")
            if run["state"] == "UNKNOWN" and (
                    segment["state"] != "OUTCOME_RECORDED" or segment["outcome"] != "UNKNOWN"):
                raise ValueError("unknown run outcome must be reflected by its segment")
        inactive_task_states = {
            "BLOCKED", "PAUSED", "COMPLETED", "FAILED", "CANCELLED", "QUARANTINED"
        }
        for task in tasks:
            task_segments = [segment_map[sid] for sid in task["segment_ids"]]
            task_runs = runs_by_task.get(task["task_id"], [])
            if task["state"] in {"DRAFT", "READY"} and (
                    task_runs or any(segment["state"] != "PENDING" for segment in task_segments)):
                raise ValueError("draft or ready task cannot have started segment/run work")
            if task["state"] in inactive_task_states and any(
                    run["state"] in {"CLAIMED", "RUNNING"} for run in task_runs):
                raise ValueError("inactive task cannot retain an active run attempt")
            if task["state"] in {"FAILED", "CANCELLED"} and any(
                    segment["state"] == "OUTCOME_RECORDED"
                    and segment["outcome"] == "UNKNOWN" for segment in task_segments):
                raise ValueError("failed or cancelled task cannot close with an unknown Segment outcome")

        histories = {}
        for transition in snapshot["transitions"]:
            if set(transition) != {"entity_type", "entity_id", "sequence", "from_state", "to_state"}:
                raise ValueError("transition fields are not closed")
            kind = transition["entity_type"]
            if kind not in TRANSITIONS:
                raise ValueError("unknown transition entity_type")
            if type(transition["sequence"]) is not int or transition["sequence"] < 1:
                raise ValueError("transition sequence invalid")
            allowed = TRANSITIONS[kind].get(transition["from_state"], set())
            if transition["to_state"] not in allowed:
                raise ValueError("illegal or terminal state transition")
            history = histories.setdefault((kind, transition["entity_id"]), [])
            history.append(transition)
        entity_maps = {"TASK": task_map, "SEGMENT": segment_map, "RUN": run_map}
        state_fields = {"TASK": "state", "SEGMENT": "state", "RUN": "state"}
        for kind, records in entity_maps.items():
            initial_states = {
                "TASK": {"DRAFT", "READY"},
                "SEGMENT": {"PENDING"},
                "RUN": {"CLAIMED"},
            }[kind]
            for entity_id, record in records.items():
                if record["state"] not in initial_states and (kind, entity_id) not in histories:
                    raise ValueError("non-initial entity state lacks transition history")
        for (kind, entity_id), history in histories.items():
            if entity_id not in entity_maps[kind]:
                raise ValueError("transition references missing entity")
            history.sort(key=lambda item: item["sequence"])
            if len({item["sequence"] for item in history}) != len(history):
                raise ValueError("duplicate transition sequence")
            initial_states = {
                "TASK": {"DRAFT", "READY"},
                "SEGMENT": {"PENDING"},
                "RUN": {"CLAIMED"},
            }[kind]
            if history[0]["from_state"] not in initial_states:
                raise ValueError("transition history does not begin at an allowed initial state")
            for prior, current in zip(history, history[1:]):
                if current["sequence"] <= prior["sequence"] or current["from_state"] != prior["to_state"]:
                    raise ValueError("transition history is discontinuous")
            if entity_maps[kind][entity_id][state_fields[kind]] != history[-1]["to_state"]:
                raise ValueError("current state differs from transition history")

        assessment_ids = set()
        for assessment in snapshot["authorization_assessments"]:
            if set(assessment) != {"assessment_id", "actor_id", "source", "data_scope",
                                   "action", "destination", "grant_version", "binding",
                                   "evaluated_at", "expires_at", "status"}:
                raise ValueError("authorization assessment fields are not closed")
            if assessment["status"] not in AUTH_STATES:
                raise ValueError("unknown authorization assessment status")
            if not isinstance(assessment["assessment_id"], str) or not assessment["assessment_id"]:
                raise ValueError("authorization assessment identity missing")
            if assessment["assessment_id"] in assessment_ids:
                raise ValueError("duplicate authorization assessment identity")
            assessment_ids.add(assessment["assessment_id"])
            string_binding_fields = (
                "actor_id", "source", "data_scope", "action", "destination", "binding"
            )
            for name in string_binding_fields:
                value = assessment[name]
                if value is not None and (type(value) is not str or not value):
                    raise ValueError(f"authorization {name} must be null or a non-empty string")
            for name in ("grant_version", "evaluated_at", "expires_at"):
                value = assessment[name]
                if value is not None and type(value) is not int:
                    raise ValueError(f"authorization {name} must be null or an exact integer")
            if assessment["grant_version"] is not None and assessment["grant_version"] < 1:
                raise ValueError("authorization grant_version must be positive")
            if assessment["evaluated_at"] is not None and assessment["expires_at"] is not None:
                if assessment["expires_at"] <= assessment["evaluated_at"]:
                    raise ValueError("authorization expiry must follow evaluation time")
            if assessment["status"] == "ALLOW":
                required_allow = ("actor_id", "source", "data_scope", "action",
                                  "destination", "grant_version", "binding",
                                  "evaluated_at", "expires_at")
                if any(assessment[name] is None for name in required_allow):
                    raise ValueError("ALLOW assessment lacks binding fields")

        operation_ids = set()
        for operation in snapshot["provider_operations"]:
            if set(operation) != {"operation_id", "status", "outcome", "receipt_ref"}:
                raise ValueError("provider operation fields are not closed")
            if not isinstance(operation["operation_id"], str) or not operation["operation_id"]:
                raise ValueError("provider operation identity missing")
            if operation["operation_id"] in operation_ids:
                raise ValueError("duplicate provider operation identity")
            operation_ids.add(operation["operation_id"])
            if operation["status"] not in {"PENDING", "DELIVERED", "DELIVERY_UNKNOWN",
                                           "RECONCILIATION_REQUIRED", "BLOCKED"}:
                raise ValueError("unknown provider operation status")
            if operation["outcome"] not in {None, "SUCCEEDED", "FAILED", "CANCELLED", "UNKNOWN"}:
                raise ValueError("unknown provider operation outcome")
            if operation["receipt_ref"] is not None and (
                    type(operation["receipt_ref"]) is not str or not operation["receipt_ref"]):
                raise ValueError("provider receipt_ref must be null or a non-empty string")
            if operation["status"] == "DELIVERED":
                if type(operation["receipt_ref"]) is not str or not operation["receipt_ref"]:
                    raise ValueError("DELIVERED operation lacks receipt reference")
                if operation["outcome"] != "SUCCEEDED":
                    raise ValueError("DELIVERED operation must have SUCCEEDED outcome")
            if operation["status"] in {"DELIVERY_UNKNOWN", "RECONCILIATION_REQUIRED"}:
                if operation["outcome"] != "UNKNOWN":
                    raise ValueError("ambiguous provider operation must retain UNKNOWN outcome")
            if operation["status"] in {"PENDING", "BLOCKED"}:
                if operation["outcome"] is not None:
                    raise ValueError("non-terminal provider operation cannot carry outcome")
                if operation["receipt_ref"] is not None:
                    raise ValueError("non-terminal provider operation cannot carry receipt")

        return {
            "status": "SEMANTIC_VALID",
            "schema_version": SEMANTIC_VERSION,
            "task_count": len(tasks), "segment_count": len(segments),
            "run_count": len(runs),
            "quarantine_required": True,
            "resume_authorized": False,
            "safe_to_resume": False,
        }
    except (KeyError, TypeError, ValueError) as exc:
        return _fail("SEMANTIC_CONSTRAINT", str(exc))
