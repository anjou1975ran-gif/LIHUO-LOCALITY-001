"""SQLite-backed persistent disclosure grant registry (052-H prototype).

Uses SQLite transactions so independent registry instances serialize revocation
against final emission. The database path must be on a filesystem with reliable
SQLite locking semantics; network filesystems are not assumed safe.
"""
from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from datetime import datetime
from threading import RLock
from typing import Callable, Optional, Sequence, Tuple

from social_disclosure_052 import (
    Decision, DisclosureGrant, DisclosurePolicy, DisclosureRequest, DisclosureResult,
    SceneScope,
)


def _encode_grant(grant: DisclosureGrant) -> str:
    payload = {
        "grant_id": grant.grant_id,
        "grant_evidence_id": grant.grant_evidence_id,
        "grant_verified": grant.grant_verified,
        "item_id": grant.item_id,
        "source_id": grant.source_id,
        "runtime_id": grant.runtime_id,
        "scene_id": grant.scene_id,
        "grantor_ids": sorted(grant.grantor_ids),
        "speaker_ids": sorted(grant.speaker_ids),
        "recipient_ids": sorted(grant.recipient_ids),
        "scene_scope": grant.scene_scope.value,
        "purpose": grant.purpose,
        "issued_at": grant.issued_at.isoformat(),
        "expires_at": grant.expires_at.isoformat() if grant.expires_at else None,
        "revoked": grant.revoked,
        "version": grant.version,
    }
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _decode_grant(payload: str) -> DisclosureGrant:
    data = json.loads(payload)
    return DisclosureGrant(
        grant_id=data["grant_id"],
        grant_evidence_id=data["grant_evidence_id"],
        grant_verified=data["grant_verified"],
        item_id=data["item_id"],
        source_id=data["source_id"],
        runtime_id=data["runtime_id"],
        scene_id=data["scene_id"],
        grantor_ids=frozenset(data["grantor_ids"]),
        speaker_ids=frozenset(data["speaker_ids"]),
        recipient_ids=frozenset(data["recipient_ids"]),
        scene_scope=SceneScope(data["scene_scope"]),
        purpose=data["purpose"],
        issued_at=datetime.fromisoformat(data["issued_at"]),
        expires_at=datetime.fromisoformat(data["expires_at"]) if data["expires_at"] else None,
        revoked=data["revoked"],
        version=data["version"],
    )


class SQLiteGrantRegistry052:
    """Durable grant registry; independent instances share one authoritative DB."""

    def __init__(self, database_path: str, *, timeout_seconds: float = 10.0):
        self.database_path = database_path
        self._lock = RLock()
        self._conn = sqlite3.connect(
            database_path, timeout=timeout_seconds, isolation_level=None,
            check_same_thread=False,
        )
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA synchronous=FULL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._conn.execute(f"PRAGMA busy_timeout={int(timeout_seconds * 1000)}")
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS disclosure_grants ("
            "grant_id TEXT PRIMARY KEY, version INTEGER NOT NULL, "
            "revoked INTEGER NOT NULL, payload TEXT NOT NULL)"
        )

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def register(self, grant: DisclosureGrant) -> None:
        if not isinstance(grant, DisclosureGrant):
            raise ValueError("grant must be a DisclosureGrant record")
        if not grant.grant_id or isinstance(grant.version, bool) or not isinstance(grant.version, int) or grant.version < 1:
            raise ValueError("grant identity and positive integer version are required")
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                row = self._conn.execute(
                    "SELECT payload FROM disclosure_grants WHERE grant_id=?",
                    (grant.grant_id,),
                ).fetchone()
                if row:
                    old = _decode_grant(row[0])
                    if old.revoked is True:
                        raise ValueError("revoked grant IDs are terminal; issue a new grant ID")
                    if grant.version <= old.version:
                        raise ValueError("grant version must increase")
                    if grant != old and grant.grant_evidence_id == old.grant_evidence_id:
                        raise ValueError("grant mutation requires new authorization evidence")
                self._conn.execute(
                    "INSERT INTO disclosure_grants(grant_id,version,revoked,payload) "
                    "VALUES(?,?,?,?) ON CONFLICT(grant_id) DO UPDATE SET "
                    "version=excluded.version, revoked=excluded.revoked, payload=excluded.payload",
                    (grant.grant_id, grant.version, int(grant.revoked), _encode_grant(grant)),
                )
                self._conn.execute("COMMIT")
            except Exception:
                self._conn.execute("ROLLBACK")
                raise

    def revoke(self, grant_id: str, next_version: int) -> DisclosureGrant:
        if isinstance(next_version, bool) or not isinstance(next_version, int) or next_version < 1:
            raise ValueError("revocation version must be a positive integer")
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                row = self._conn.execute(
                    "SELECT payload FROM disclosure_grants WHERE grant_id=?",
                    (grant_id,),
                ).fetchone()
                if row is None:
                    raise KeyError(grant_id)
                old = _decode_grant(row[0])
                if next_version <= old.version:
                    raise ValueError("revocation version must increase")
                from dataclasses import replace
                updated = replace(old, revoked=True, version=next_version)
                self._conn.execute(
                    "UPDATE disclosure_grants SET version=?, revoked=1, payload=? WHERE grant_id=?",
                    (updated.version, _encode_grant(updated), grant_id),
                )
                self._conn.execute("COMMIT")
                return updated
            except Exception:
                self._conn.execute("ROLLBACK")
                raise

    def current(self, grant_id: str) -> Optional[DisclosureGrant]:
        with self._lock:
            row = self._conn.execute(
                "SELECT payload FROM disclosure_grants WHERE grant_id=?",
                (grant_id,),
            ).fetchone()
            return _decode_grant(row[0]) if row else None

    def _load_all(self) -> Tuple[DisclosureGrant, ...]:
        rows = self._conn.execute(
            "SELECT payload FROM disclosure_grants ORDER BY grant_id"
        ).fetchall()
        return tuple(_decode_grant(row[0]) for row in rows)

    def evaluate(self, request: DisclosureRequest) -> DisclosureResult:
        with self._lock:
            return DisclosurePolicy(self._load_all()).evaluate(request)

    def emit_if_authorized(
        self, requests: Sequence[DisclosureRequest],
        expected_texts: Sequence[str], dialogue: str,
        sink: Callable[[str], object],
    ) -> Tuple[bool, Tuple[str, ...]]:
        """Hold a SQLite write reservation through final check and synchronous sink."""
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                if len(requests) != len(expected_texts):
                    self._conn.execute("ROLLBACK")
                    return False, ("REQUEST_TEXT_CARDINALITY_MISMATCH",)
                policy = DisclosurePolicy(self._load_all())
                for request, expected in zip(requests, expected_texts):
                    result = policy.evaluate(request)
                    if result.decision is not Decision.ALLOW:
                        self._conn.execute("ROLLBACK")
                        return False, (result.reason_code,)
                    if result.speakable_text != expected:
                        self._conn.execute("ROLLBACK")
                        return False, ("EMISSION_TEXT_NOT_AUTHORIZED",)
                sink(dialogue)
                self._conn.execute("COMMIT")
                return True, ()
            except Exception:
                self._conn.execute("ROLLBACK")
                raise
