"""Pure, deterministic RANA re-entry decision core.

This module performs no I/O, parsing, scheduling, persistence, or task execution.
It evaluates a normalized evidence snapshot supplied by an outer adapter.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping, Sequence


EVENT_TYPES = {
    "RESUME_REQUEST", "ACK", "TASK_ACCEPTED", "REVOKE", "SUPERSEDE",
    "TASK_COMPLETED", "TASK_CLOSED", "HOLD",
}


def _parse_utc(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field}: timestamp required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field}: invalid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}: timezone offset required")
    return parsed.astimezone(timezone.utc)


def _result(task_id: str, decision: str, reasons: list[str],
            active_command_id: str | None = None,
            rejected_events: list[dict[str, str]] | None = None) -> dict[str, Any]:
    return {
        "task_id": task_id,
        "decision": decision,
        "reasons": reasons,
        "active_command_id": active_command_id,
        "rejected_events": rejected_events or [],
        "task_execution_performed": False,
    }


def evaluate_reentry(snapshot: Mapping[str, Any]) -> dict[str, Any]:
    """Evaluate all requested tasks independently; never execute or persist work.

    Required snapshot fields:
      source_status, retrieved_at_utc, now_utc, tasks, events,
      authority_registry_complete, authority_registry, capability_status,
      max_snapshot_age_seconds, max_command_age_seconds.

    Event semantics are intentionally structured. Natural-language parsing and
    identity authentication are upstream responsibilities and are not inferred.
    """
    if not isinstance(snapshot, Mapping):
        raise TypeError("snapshot must be a mapping")

    tasks = snapshot.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        return {
            "status": "HOLD", "decision": "TASK_SCOPE_UNRESOLVED",
            "tasks": [], "execution_performed": False,
            "authorization_decision_only": True,
        }
    if any(not isinstance(t, str) or not t.strip() for t in tasks) or len(set(tasks)) != len(tasks):
        return {
            "status": "HOLD", "decision": "INVALID_TASK_SCOPE",
            "tasks": [], "execution_performed": False,
            "authorization_decision_only": True,
        }

    global_holds: list[str] = []
    if snapshot.get("source_status") != "COMPLETE":
        global_holds.append("SOURCE_EVIDENCE_INCOMPLETE")
    if snapshot.get("authority_registry_complete") is not True:
        global_holds.append("AUTHORITY_REGISTRY_INCOMPLETE")

    registry = snapshot.get("authority_registry")
    capabilities = snapshot.get("capability_status")
    events = snapshot.get("events")
    if not isinstance(registry, Mapping):
        global_holds.append("AUTHORITY_REGISTRY_MISSING")
        registry = {}
    if not isinstance(capabilities, Mapping):
        global_holds.append("CAPABILITY_EVIDENCE_MISSING")
        capabilities = {}
    if not isinstance(events, list):
        global_holds.append("EVENT_STREAM_MISSING")
        events = []

    try:
        now = _parse_utc(snapshot.get("now_utc"), "now_utc")
        retrieved = _parse_utc(snapshot.get("retrieved_at_utc"), "retrieved_at_utc")
        max_snapshot_age = snapshot.get("max_snapshot_age_seconds")
        max_command_age = snapshot.get("max_command_age_seconds")
        if not isinstance(max_snapshot_age, int) or isinstance(max_snapshot_age, bool) or max_snapshot_age < 0:
            raise ValueError("max_snapshot_age_seconds: non-negative integer required")
        if not isinstance(max_command_age, int) or isinstance(max_command_age, bool) or max_command_age < 0:
            raise ValueError("max_command_age_seconds: non-negative integer required")
        if retrieved > now:
            raise ValueError("retrieved_at_utc: future retrieval timestamp")
        if (now - retrieved).total_seconds() > max_snapshot_age:
            global_holds.append("SOURCE_SNAPSHOT_STALE")
    except ValueError as exc:
        global_holds.append("TIME_OR_FRESHNESS_INVALID:" + str(exc))
        now = None
        max_command_age = 0

    normalized: list[dict[str, Any]] = []
    event_ids: set[str] = set()
    command_ids: set[str] = set()
    previous_time: datetime | None = None
    for index, raw in enumerate(events):
        if not isinstance(raw, Mapping):
            global_holds.append(f"EVENT_{index}_MALFORMED")
            continue
        event = dict(raw)
        required = ("event_id", "event_type", "actor_login", "created_at_utc", "source_ref", "task_id")
        if any(not isinstance(event.get(k), str) or not event.get(k).strip() for k in required):
            global_holds.append(f"EVENT_{index}_REQUIRED_FIELD_MISSING")
            continue
        if event["event_id"] in event_ids:
            global_holds.append("DUPLICATE_EVENT_ID")
            continue
        event_ids.add(event["event_id"])
        if event["event_type"] not in EVENT_TYPES:
            global_holds.append(f"UNKNOWN_EVENT_TYPE:{event['event_type']}")
            continue
        try:
            event_time = _parse_utc(event["created_at_utc"], f"event[{index}].created_at_utc")
        except ValueError as exc:
            global_holds.append("EVENT_TIME_INVALID:" + str(exc))
            continue
        if previous_time is not None and event_time < previous_time:
            global_holds.append("EVENT_ORDER_NOT_MONOTONIC")
        previous_time = event_time
        if event_time > now if now is not None else True:
            global_holds.append("EVENT_FROM_FUTURE")
        event["_time"] = event_time
        if event["event_type"] == "RESUME_REQUEST":
            command_id = event.get("command_id")
            if not isinstance(command_id, str) or not command_id.strip():
                global_holds.append("RESUME_COMMAND_ID_MISSING")
                continue
            if command_id in command_ids:
                global_holds.append("DUPLICATE_COMMAND_ID")
                continue
            command_ids.add(command_id)
        normalized.append(event)

    if global_holds:
        return {
            "status": "HOLD",
            "decision": "GLOBAL_EVIDENCE_OR_SCHEMA_HOLD",
            "global_reasons": sorted(set(global_holds)),
            "tasks": [_result(task, "HOLD", sorted(set(global_holds))) for task in tasks],
            "execution_performed": False,
            "authorization_decision_only": True,
        }

    def actor_record(event: Mapping[str, Any]) -> Mapping[str, Any] | None:
        record = registry.get(event["actor_login"])
        return record if isinstance(record, Mapping) else None

    def permitted(event: Mapping[str, Any], permission: str) -> bool | None:
        record = actor_record(event)
        if record is None:
            return None
        permissions = record.get("permissions")
        task_scope = record.get("task_ids")
        if not isinstance(permissions, list) or not isinstance(task_scope, list):
            return None
        return permission in permissions and event["task_id"] in task_scope

    task_results: list[dict[str, Any]] = []
    for task_id in tasks:
        task_events = [e for e in normalized if e["task_id"] == task_id]
        rejected: list[dict[str, str]] = []
        valid_commands: dict[str, dict[str, Any]] = {}
        retired: set[str] = set()
        acknowledgements: set[str] = set()
        acceptances: set[str] = set()
        terminal: str | None = None
        explicit_hold_time = None
        task_holds: list[str] = []

        for event in task_events:
            kind = event["event_type"]
            if kind == "RESUME_REQUEST":
                auth = permitted(event, "ISSUE_COMMAND")
                if auth is None:
                    task_holds.append("COMMAND_ISSUER_IDENTITY_OR_SCOPE_UNKNOWN")
                elif not auth:
                    task_holds.append("COMMAND_ISSUER_NOT_AUTHORIZED")
                else:
                    valid_commands[event["command_id"]] = event

            elif kind in ("REVOKE", "SUPERSEDE"):
                targets = event.get("target_command_ids")
                auth = permitted(event, "REVOKE_COMMAND")
                valid = (
                    auth is True
                    and isinstance(targets, list)
                    and len(targets) > 0
                    and all(isinstance(x, str) and x for x in targets)
                    and len(set(targets)) == len(targets)
                    and all(x in valid_commands and x not in retired for x in targets)
                )
                if valid:
                    actor = actor_record(event) or {}
                    may_revoke = actor.get("may_revoke_actors")
                    valid = isinstance(may_revoke, list) and all(
                        valid_commands[x]["actor_login"] in may_revoke for x in targets
                    )
                if valid:
                    # Atomic commit: no target is retired until every target validates.
                    retired.update(targets)
                else:
                    reason = (
                        "RETIREMENT_ACTOR_UNKNOWN_OR_UNAUTHORIZED" if auth is not True
                        else "RETIREMENT_TARGET_SET_INVALID"
                    )
                    rejected.append({"event_id": event["event_id"], "reason": reason})

            elif kind == "ACK":
                auth = permitted(event, "ACK")
                if auth is None:
                    task_holds.append("ACK_ACTOR_IDENTITY_OR_SCOPE_UNKNOWN")
                elif auth:
                    ref = event.get("command_id")
                    if isinstance(ref, str) and ref in valid_commands and event["_time"] >= valid_commands[ref]["_time"]:
                        acknowledgements.add(ref)

            elif kind == "TASK_ACCEPTED":
                auth = permitted(event, "ACCEPT_TASK")
                if auth is None:
                    task_holds.append("ACCEPTOR_IDENTITY_OR_SCOPE_UNKNOWN")
                elif auth:
                    ref = event.get("command_id")
                    if isinstance(ref, str) and ref in valid_commands and event["_time"] >= valid_commands[ref]["_time"]:
                        acceptances.add(ref)

            elif kind == "TASK_COMPLETED":
                auth = permitted(event, "REPORT_COMPLETION")
                if auth is None:
                    task_holds.append("COMPLETION_REPORTER_IDENTITY_OR_SCOPE_UNKNOWN")
                elif auth:
                    terminal = "COMPLETED"

            elif kind == "TASK_CLOSED":
                auth = permitted(event, "CLOSE_TASK")
                if auth is None:
                    task_holds.append("CLOSER_IDENTITY_OR_SCOPE_UNKNOWN")
                elif auth:
                    terminal = "CLOSED"

            elif kind == "HOLD":
                auth = permitted(event, "HOLD_TASK")
                if auth is None:
                    task_holds.append("HOLD_ACTOR_IDENTITY_OR_SCOPE_UNKNOWN")
                elif auth:
                    explicit_hold_time = event["_time"]

        if terminal:
            task_results.append(_result(task_id, "SKIP", [f"TASK_{terminal}"], rejected_events=rejected))
            continue
        active = [cid for cid in valid_commands if cid not in retired]
        if len(active) == 0:
            task_holds.append("NO_ACTIVE_RESUME_COMMAND")
        elif len(active) > 1:
            task_holds.append("MULTIPLE_ACTIVE_RESUME_COMMANDS")
        if task_holds:
            task_results.append(_result(task_id, "HOLD", sorted(set(task_holds)), rejected_events=rejected))
            continue

        command_id = active[0]
        command = valid_commands[command_id]
        if explicit_hold_time is not None and explicit_hold_time > command["_time"]:
            task_results.append(_result(task_id, "HOLD", ["EXPLICIT_TASK_HOLD_AFTER_COMMAND"], command_id, rejected))
            continue
        if now is None or (now - command["_time"]).total_seconds() > max_command_age:
            task_results.append(_result(task_id, "HOLD", ["COMMAND_STALE_OR_TIME_UNRESOLVED"], command_id, rejected))
            continue
        if snapshot.get("ack_required", True) is True and command_id not in acknowledgements:
            task_results.append(_result(task_id, "HOLD", ["REQUIRED_COMMAND_ACK_MISSING"], command_id, rejected))
            continue
        if snapshot.get("acceptance_required", True) is True and command_id not in acceptances:
            task_results.append(_result(task_id, "HOLD", ["EXPLICIT_TASK_ACCEPTANCE_MISSING"], command_id, rejected))
            continue
        capability = capabilities.get(task_id)
        if capability != "READY":
            task_results.append(_result(task_id, "HOLD", [f"CAPABILITY_NOT_READY:{capability or 'UNKNOWN'}"], command_id, rejected))
            continue

        task_results.append(_result(task_id, "RESUME_ALLOWED", ["ALL_CONFIGURED_GATES_SATISFIED"], command_id, rejected))

    decisions = [item["decision"] for item in task_results]
    if all(d == "RESUME_ALLOWED" for d in decisions):
        overall = "RESUME_ALLOWED"
    elif all(d == "SKIP" for d in decisions):
        overall = "SKIP"
    elif all(d == "DENY" for d in decisions):
        overall = "DENY"
    else:
        overall = "PARTIAL"
    return {
        "status": "EVALUATED",
        "decision": overall,
        "tasks": task_results,
        "execution_performed": False,
        "authorization_decision_only": True,
    }


__all__ = ["evaluate_reentry", "EVENT_TYPES"]
