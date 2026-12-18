"""Minimal invocation-scoped RANA P001 evidence orchestrator.

The orchestrator reads only caller-requested route keys from an explicit
allowlist. It does not parse commands, grant authority, persist state, or
execute tasks. A complete read means evidence is available, not RESUME_ALLOWED.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Sequence

from .issue_reader import GitHubIssueReader


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


class InvocationOrchestrator:
    def __init__(self, reader: GitHubIssueReader) -> None:
        self.reader = reader

    def run(self, requested_routes: Sequence[str]) -> dict[str, Any]:
        invocation_id = "inv-" + uuid.uuid4().hex
        started_at = _utc_now()

        if not requested_routes:
            return {
                "invocation_id": invocation_id,
                "status": "HOLD",
                "decision": "COMMAND_STREAM_UNRESOLVED",
                "started_at_utc": started_at,
                "completed_at_utc": _utc_now(),
                "routes": [],
                "tasks_executed": 0,
                "authorization_performed": False,
            }

        if any(not isinstance(key, str) or not key.strip() for key in requested_routes):
            return {
                "invocation_id": invocation_id,
                "status": "HOLD",
                "decision": "INVALID_ROUTE_REQUEST",
                "started_at_utc": started_at,
                "completed_at_utc": _utc_now(),
                "routes": [],
                "tasks_executed": 0,
                "authorization_performed": False,
            }

        if len(set(requested_routes)) != len(requested_routes):
            return {
                "invocation_id": invocation_id,
                "status": "HOLD",
                "decision": "DUPLICATE_ROUTE_REQUEST",
                "started_at_utc": started_at,
                "completed_at_utc": _utc_now(),
                "routes": [],
                "tasks_executed": 0,
                "authorization_performed": False,
            }

        route_results = [self.reader.read_route(key) for key in requested_routes]
        all_complete = all(item["status"] == "EVIDENCE_COMPLETE" for item in route_results)
        return {
            "invocation_id": invocation_id,
            "status": "EVIDENCE_COMPLETE" if all_complete else "HOLD",
            "decision": (
                "EVIDENCE_READY_FOR_CORE_REVIEW"
                if all_complete
                else "SOURCE_EVIDENCE_UNRESOLVED"
            ),
            "started_at_utc": started_at,
            "completed_at_utc": _utc_now(),
            "routes": route_results,
            "tasks_executed": 0,
            "authorization_performed": False,
            "persistence": "NOT_PROVIDED",
        }


__all__ = ["InvocationOrchestrator"]
