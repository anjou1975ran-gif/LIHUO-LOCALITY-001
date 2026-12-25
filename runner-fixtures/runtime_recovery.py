"""RANACE runtime recovery orchestration candidate.

TEST_FIXTURE_ONLY integration layer. It validates durable continuity artifacts
and reconstructs a quarantined task descriptor. It never dispatches work and
never restores grants, credentials, host identity, or authority.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import tempfile
import os
import stat
from pathlib import Path
from typing import Any

from beta1_contracts import (
    ContractError,
    consume_receipt,
    digest,
    resolve_work_index_entry,
    validate_checkpoint,
)
from beta1_portable import inspect_portable_save
from ranace_runtime import EvidenceLedger, GateError


class RuntimeRecoveryError(RuntimeError):
    """Fail-closed recovery error with a stable machine-readable reason."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code
        self.state = "UNKNOWN"
        self.dispatch = False
        self.auto_resume = False


class RuntimeRecovery:
    """Validate a durable SAVE set and return a quarantined task descriptor.

    All expected pins are caller-supplied trust anchors. A manifest cannot
    authenticate itself: expected_manifest_digest and the receipt pins must
    come from an independent trusted source.
    """

    REQUIRED_FILES = (
        "checkpoint.json",
        "portable_save.json",
        "work_index.json",
        "receipt.json",
        "ledger.sqlite3",
    )

    @classmethod
    def restore(cls, root, **pins):
        # Validate and interpret the same private bytes. Never open source DB.
        try:
            root = Path(root)
            with tempfile.TemporaryDirectory(prefix="ranace-recovery-") as tmp:
                target = Path(tmp)
                for suffix in ("-wal", "-shm", "-journal"):
                    if os.path.lexists(root / ("ledger.sqlite3"+suffix)):
                        raise RuntimeRecoveryError("LEDGER_SIDECAR_PRESENT")
                for name in ("manifest.json", *cls.REQUIRED_FILES):
                    try:
                        fd = os.open(root / name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                        with os.fdopen(fd, "rb") as src:
                            if not stat.S_ISREG(os.fstat(src.fileno()).st_mode):
                                raise OSError("not regular")
                            (target / name).write_bytes(src.read())
                    except OSError as exc:
                        code = "MANIFEST_UNREADABLE" if name == "manifest.json" else "PERSISTED_FILE_MISSING_OR_UNSAFE:"+name
                        raise RuntimeRecoveryError(code) from exc
                for suffix in ("-wal", "-shm", "-journal"):
                    if os.path.lexists(root / ("ledger.sqlite3"+suffix)):
                        raise RuntimeRecoveryError("LEDGER_SIDECAR_PRESENT")
                return cls._restore_snapshot(target, **pins)
        except RuntimeRecoveryError:
            raise
        except Exception as exc:
            raise RuntimeRecoveryError("SNAPSHOT_CAPTURE_FAILED") from exc

    @classmethod
    def _restore_snapshot(
        cls,
        root: Path,
        *,
        expected_owner: str,
        expected_actor_id: str,
        expected_namespace: str,
        expected_manifest_digest: str,
        expected_receipt_digest: str,
        expected_request_digest: str,
        expected_contract_digest: str,
    ) -> dict[str, Any]:
        root = Path(root).resolve()
        if not all(isinstance(v, str) and v.strip() for v in (
            expected_owner, expected_actor_id, expected_namespace,
            expected_manifest_digest, expected_receipt_digest,
            expected_request_digest, expected_contract_digest,
        )):
            raise RuntimeRecoveryError("TRUST_ANCHOR_REQUIRED")
        try:
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        except Exception as exc:
            raise RuntimeRecoveryError("MANIFEST_UNREADABLE") from exc
        if not isinstance(manifest, dict) or set(manifest) != set(cls.REQUIRED_FILES):
            raise RuntimeRecoveryError("MANIFEST_SCHEMA")
        if digest(manifest) != expected_manifest_digest:
            raise RuntimeRecoveryError("MANIFEST_TRUST_PIN_MISMATCH")

        for name in cls.REQUIRED_FILES:
            path = root / name
            if not path.is_file() or path.is_symlink():
                raise RuntimeRecoveryError("PERSISTED_FILE_MISSING_OR_UNSAFE:" + name)
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            if actual != manifest[name]:
                raise RuntimeRecoveryError("PERSISTED_FILE_DIGEST_MISMATCH:" + name)

        try:
            checkpoint = json.loads((root / "checkpoint.json").read_text(encoding="utf-8"))
            portable = json.loads((root / "portable_save.json").read_text(encoding="utf-8"))
            index = json.loads((root / "work_index.json").read_text(encoding="utf-8"))
            receipt = json.loads((root / "receipt.json").read_text(encoding="utf-8"))
        except Exception as exc:
            raise RuntimeRecoveryError("CONTINUITY_OBJECT_UNREADABLE") from exc

        try:
            checkpoint = validate_checkpoint(
                checkpoint, expected_owner=expected_owner,
                expected_namespace=expected_namespace,
            )
            portable_result = inspect_portable_save(
                portable, expected_owner=expected_owner,
                expected_namespace=expected_namespace,
            )
            if portable_result["checkpoint"] != checkpoint:
                raise RuntimeRecoveryError("PORTABLE_CHECKPOINT_DIVERGENCE")
            index_result = resolve_work_index_entry(
                index, {checkpoint["checkpoint_id"]: checkpoint},
                expected_owner=expected_owner,
                expected_namespace=expected_namespace,
            )
            receipt_result = consume_receipt(
                receipt,
                expected_receipt_digest=expected_receipt_digest,
                expected_request_digest=expected_request_digest,
                expected_contract_digest=expected_contract_digest,
            )
        except RuntimeRecoveryError:
            raise
        except ContractError as exc:
            raise RuntimeRecoveryError("CONTINUITY_CONTRACT_INVALID:" + str(exc)) from exc

        if receipt_result["state"] != "CONFIRMED":
            raise RuntimeRecoveryError("RECEIPT_NOT_CONFIRMED")
        body = receipt_result["body"]
        if body.get("checkpoint_id") != checkpoint["checkpoint_id"]:
            raise RuntimeRecoveryError("RECEIPT_CHECKPOINT_MISMATCH")

        ledger_path = root / "ledger.sqlite3"
        try:
            with sqlite3.connect(ledger_path) as db:
                integrity = db.execute("PRAGMA integrity_check").fetchone()[0]
                rows = db.execute(
                    "SELECT event_hash FROM events ORDER BY seq"
                ).fetchall()
                event_count = len(rows)
                tail_hash = rows[-1][0] if rows else "0" * 64
            if integrity != "ok":
                raise RuntimeRecoveryError("LEDGER_SQLITE_INTEGRITY_FAILURE")
            ledger = EvidenceLedger(ledger_path)
            if ledger.verify_chain() is not True:
                raise RuntimeRecoveryError("LEDGER_HASH_CHAIN_INVALID")
            # An admitted operation without a durable FINISHED event is
            # ambiguous: it may have crossed an external-effect boundary.
            # Never infer retry safety from a valid hash chain.
            with sqlite3.connect(ledger_path) as db:
                operation_rows = db.execute(
                    "SELECT request_id, event_type FROM events ORDER BY seq"
                ).fetchall()
            operation_states: dict[str, set[str]] = {}
            for request_id, event_type in operation_rows:
                operation_states.setdefault(request_id, set()).add(event_type)
            incomplete = sorted(
                request_id for request_id, states in operation_states.items()
                if "ADMITTED" in states and "FINISHED" not in states
            )
            if incomplete:
                raise RuntimeRecoveryError(
                    "LEDGER_INCOMPLETE_OPERATION:" + incomplete[0]
                )
            if body.get("ledger_event_count") != event_count:
                raise RuntimeRecoveryError("RECEIPT_LEDGER_COUNT_MISMATCH")
            if body.get("ledger_tail_event_hash") != tail_hash:
                raise RuntimeRecoveryError("RECEIPT_LEDGER_TAIL_MISMATCH")
            work_id = index_result["entry"]["work_id"]
            task = ledger.task_record(work_id)
            if task is None:
                raise RuntimeRecoveryError("TASK_NOT_FOUND_IN_LEDGER")
            if task.get("owner_actor") != expected_actor_id:
                raise RuntimeRecoveryError("TASK_ACTOR_OWNER_MISMATCH")
            checkpoint_tasks = checkpoint["payload"].get("tasks")
            if not isinstance(checkpoint_tasks, list):
                raise RuntimeRecoveryError("CHECKPOINT_TASK_LIST_INVALID")
            matches = [t for t in checkpoint_tasks if isinstance(t, dict) and t.get("id") == work_id]
            if len(matches) != 1 or matches[0].get("task_digest") != task.get("task_digest"):
                raise RuntimeRecoveryError("CHECKPOINT_TASK_LEDGER_DIVERGENCE")
            stopped = ledger.task_stopped(work_id)
        except RuntimeRecoveryError:
            raise
        except Exception as exc:
            raise RuntimeRecoveryError("LEDGER_RECOVERY_FAILURE") from exc

        # Return only a quarantined descriptor. A caller must construct a fresh
        # runtime with fresh host identity and an independent grant provider.
        return {
            "state": "STOPPED" if stopped else "RECOVERED_QUARANTINED",
            "owner_id": expected_owner,
            "actor_id": expected_actor_id,
            "namespace": expected_namespace,
            "checkpoint_id": checkpoint["checkpoint_id"],
            "work_id": work_id,
            "task_digest": task["task_digest"],
            "task_state_at_checkpoint": matches[0].get("state", "UNKNOWN"),
            "ledger_event_count": event_count,
            "ledger_tail_event_hash": tail_hash,
            "ledger_chain_valid": True,
            "portable_save_standing": portable_result["standing"],
            "work_index_resolved": True,
            "receipt_consumed": True,
            "stopped": stopped,
            "authority_status": "NOT_CARRIED_RECHECK_REQUIRED",
            "grant": None,
            "host_verified": False,
            "dispatch": False,
            "auto_resume": False,
            "next_action": "RECHECK_FRESH_HOST_IDENTITY_AND_CURRENT_GRANTS",
        }
