from __future__ import annotations

import json
from pathlib import Path
from typing import Any


AUDIT_REQUIRED = ("event_id", "timestamp", "event_type", "details", "evidence_level")
RECEIPT_REQUIRED = (
    "receipt_id",
    "timestamp",
    "actor",
    "action",
    "status",
    "summary",
    "evidence_refs",
    "execution_basis",
    "verified_by",
)


def _require_workspace(root: Path) -> Path:
    root = root.expanduser().resolve()
    if not (root / "manifest.json").is_file():
        raise FileNotFoundError(f"No LIHUO company workspace found at {root}")
    return root


def _require_fields(record: Any, required: tuple[str, ...], source: str) -> dict[str, Any]:
    if not isinstance(record, dict):
        raise ValueError(f"{source}: record must be a JSON object")
    missing = [key for key in required if key not in record]
    if missing:
        raise ValueError(f"{source}: missing required fields: {', '.join(missing)}")
    return record


def _read_audit_events(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                raise ValueError(f"audit/events.jsonl#L{line_number}: blank record")
            try:
                payload = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"audit/events.jsonl#L{line_number}: invalid JSON: {exc}") from exc
            source_ref = f"audit/events.jsonl#L{line_number}"
            record = _require_fields(payload, AUDIT_REQUIRED, source_ref)
            if not isinstance(record["details"], dict):
                raise ValueError(f"{source_ref}: details must remain a JSON object")
            records.append(
                {
                    "source_type": "NATIVE_KERNEL_AUDIT_EVENT",
                    "source_record_id": record["event_id"],
                    "source_ref": source_ref,
                    "occurred_at": record["timestamp"],
                    "evidence_level": record["evidence_level"],
                    "payload": record,
                }
            )
    return records


def _read_work_receipts(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    try:
        ledger = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"receipts/ledger.json: invalid JSON: {exc}") from exc
    if not isinstance(ledger, dict) or not isinstance(ledger.get("receipts"), list):
        raise ValueError("receipts/ledger.json: receipts must be a JSON array")
    records: list[dict[str, Any]] = []
    for index, payload in enumerate(ledger["receipts"]):
        source_ref = f"receipts/ledger.json#/receipts/{index}"
        record = _require_fields(payload, RECEIPT_REQUIRED, source_ref)
        if not isinstance(record["evidence_refs"], list):
            raise ValueError(f"{source_ref}: evidence_refs must be an array")
        records.append(
            {
                "source_type": "NATIVE_WORK_RECEIPT",
                "source_record_id": record["receipt_id"],
                "source_ref": source_ref,
                "occurred_at": record["timestamp"],
                "execution_basis": record["execution_basis"],
                "payload": record,
            }
        )
    return records


def read_monitor_sources(root: Path) -> dict[str, Any]:
    """Read native Kernel audit events and work receipts without merging or rewriting them."""
    root = _require_workspace(root)
    audit_path = root / "audit" / "events.jsonl"
    receipt_path = root / "receipts" / "ledger.json"
    audit_events = _read_audit_events(audit_path)
    work_receipts = _read_work_receipts(receipt_path)
    return {
        "projection_version": "0.1.0",
        "read_only": True,
        "source_status": {
            "audit_events": "READ_OK" if audit_path.exists() else "MISSING",
            "work_receipts": "READ_OK" if receipt_path.exists() else "MISSING",
        },
        "audit_events": audit_events,
        "work_receipts": work_receipts,
    }
