"""Isolated SQLite durable replay registry prototype.

Test-only design experiment. The monotonic epoch anchor is an injected fixture,
not hardware-backed trust, a production anti-rollback mechanism, or a KMS.
This module is not connected to RANACE, Runtime Bridge, or World Runtime.
"""
from __future__ import annotations

from dataclasses import dataclass
import os
import shutil
import sqlite3
import tempfile
from typing import Any


@dataclass(frozen=True)
class NonceScope:
    issuer_id: str
    key_id: str
    audience: str
    purpose: str
    trust_epoch: int
    nonce: str


@dataclass(frozen=True)
class RegistryResult:
    status: str
    reasons: tuple[str, ...] = ()


@dataclass
class MonotonicEpochAnchor:
    """Test fixture deliberately kept outside the SQLite backup."""
    value: int


class DurableReplayRegistry:
    def __init__(self, database_path: str):
        self.database_path = database_path
        os.makedirs(os.path.dirname(os.path.abspath(database_path)), exist_ok=True)
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(
            self.database_path, timeout=15, isolation_level=None
        )
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self):
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS registry_meta (
                    singleton_id INTEGER PRIMARY KEY CHECK(singleton_id = 1),
                    trust_epoch INTEGER NOT NULL
                )
            """)
            db.execute("""
                INSERT OR IGNORE INTO registry_meta(singleton_id, trust_epoch)
                VALUES (1, 1)
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS nonce_receipts (
                    issuer_id TEXT NOT NULL,
                    key_id TEXT NOT NULL,
                    audience TEXT NOT NULL,
                    purpose TEXT NOT NULL,
                    trust_epoch INTEGER NOT NULL,
                    nonce TEXT NOT NULL,
                    expires_at INTEGER NOT NULL,
                    state TEXT NOT NULL CHECK(state IN ('PENDING','CONSUMED','EXPIRED')),
                    receipt_id TEXT,
                    payload_digest TEXT,
                    proposal_id TEXT,
                    consumed_at INTEGER,
                    PRIMARY KEY (
                        issuer_id, key_id, audience, purpose, trust_epoch, nonce
                    )
                )
            """)
            db.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS nonce_receipt_identity
                ON nonce_receipts(issuer_id, key_id, audience, purpose, trust_epoch, receipt_id)
                WHERE receipt_id IS NOT NULL
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS bridge_proposals (
                    proposal_id TEXT PRIMARY KEY,
                    receipt_id TEXT NOT NULL UNIQUE,
                    payload_digest TEXT NOT NULL,
                    state TEXT NOT NULL CHECK(state IN ('ACCEPTED','COMMITTED','HELD','REJECTED')),
                    created_at INTEGER NOT NULL,
                    runtime_status TEXT,
                    runtime_version INTEGER,
                    runtime_reasons TEXT
                )
            """)

    def current_epoch(self) -> int:
        with self._connect() as db:
            row = db.execute(
                "SELECT trust_epoch FROM registry_meta WHERE singleton_id = 1"
            ).fetchone()
            return int(row["trust_epoch"])

    def verify_epoch(self, anchor: MonotonicEpochAnchor) -> RegistryResult:
        epoch = self.current_epoch()
        if epoch < anchor.value:
            return RegistryResult("REJECTED", ("TRUST_EPOCH_ROLLBACK",))
        if epoch > anchor.value:
            anchor.value = epoch
        return RegistryResult("VERIFIED")

    def advance_epoch(self, new_epoch: int, anchor: MonotonicEpochAnchor) -> RegistryResult:
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            current = int(db.execute(
                "SELECT trust_epoch FROM registry_meta WHERE singleton_id = 1"
            ).fetchone()["trust_epoch"])
            if new_epoch <= current or new_epoch <= anchor.value:
                db.rollback()
                return RegistryResult("REJECTED", ("TRUST_EPOCH_NOT_MONOTONIC",))
            db.execute(
                "UPDATE registry_meta SET trust_epoch = ? WHERE singleton_id = 1",
                (new_epoch,),
            )
            db.commit()
        anchor.value = new_epoch
        return RegistryResult("ADVANCED")

    def register_pending(self, scope: NonceScope, *, expires_at: int) -> RegistryResult:
        if not all((scope.issuer_id, scope.key_id, scope.audience, scope.purpose, scope.nonce)):
            return RegistryResult("REJECTED", ("NONCE_SCOPE_INCOMPLETE",))
        if expires_at <= 0:
            return RegistryResult("REJECTED", ("NONCE_EXPIRY_INVALID",))
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            epoch = int(db.execute(
                "SELECT trust_epoch FROM registry_meta WHERE singleton_id = 1"
            ).fetchone()["trust_epoch"])
            if scope.trust_epoch != epoch:
                db.rollback()
                return RegistryResult("REJECTED", ("TRUST_EPOCH_MISMATCH",))
            try:
                db.execute("""
                    INSERT INTO nonce_receipts(
                        issuer_id,key_id,audience,purpose,trust_epoch,nonce,
                        expires_at,state
                    ) VALUES (?,?,?,?,?,?,?,'PENDING')
                """, (
                    scope.issuer_id, scope.key_id, scope.audience, scope.purpose,
                    scope.trust_epoch, scope.nonce, expires_at,
                ))
            except sqlite3.IntegrityError:
                db.rollback()
                return RegistryResult("REJECTED", ("NONCE_ALREADY_REGISTERED",))
            db.commit()
        return RegistryResult("REGISTERED")

    def consume(
        self, scope: NonceScope, *, receipt_id: str, payload_digest: str,
        proposal_id: str, now: int,
    ) -> RegistryResult:
        if not receipt_id or not payload_digest or not proposal_id:
            return RegistryResult("REJECTED", ("RECEIPT_BINDING_INCOMPLETE",))
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            epoch = int(db.execute(
                "SELECT trust_epoch FROM registry_meta WHERE singleton_id = 1"
            ).fetchone()["trust_epoch"])
            if scope.trust_epoch != epoch:
                db.rollback()
                return RegistryResult("REJECTED", ("TRUST_EPOCH_MISMATCH",))
            row = db.execute("""
                SELECT * FROM nonce_receipts
                WHERE issuer_id=? AND key_id=? AND audience=? AND purpose=?
                  AND trust_epoch=? AND nonce=?
            """, (
                scope.issuer_id, scope.key_id, scope.audience, scope.purpose,
                scope.trust_epoch, scope.nonce,
            )).fetchone()
            if row is None:
                db.rollback()
                return RegistryResult("REJECTED", ("UNKNOWN_NONCE",))
            if now >= int(row["expires_at"]):
                if row["state"] == "PENDING":
                    db.execute("""
                        UPDATE nonce_receipts SET state='EXPIRED'
                        WHERE issuer_id=? AND key_id=? AND audience=? AND purpose=?
                          AND trust_epoch=? AND nonce=? AND state='PENDING'
                    """, (
                        scope.issuer_id, scope.key_id, scope.audience, scope.purpose,
                        scope.trust_epoch, scope.nonce,
                    ))
                    db.commit()
                else:
                    db.rollback()
                return RegistryResult("REJECTED", ("NONCE_EXPIRED",))
            if row["state"] == "CONSUMED":
                same = (
                    row["receipt_id"] == receipt_id
                    and row["payload_digest"] == payload_digest
                    and row["proposal_id"] == proposal_id
                )
                proposal = db.execute(
                    "SELECT proposal_id, receipt_id, payload_digest FROM bridge_proposals WHERE proposal_id=?",
                    (proposal_id,),
                ).fetchone() if same else None
                if same and (
                    proposal is None
                    or proposal["receipt_id"] != receipt_id
                    or proposal["payload_digest"] != payload_digest
                ):
                    db.rollback()
                    return RegistryResult("HOLD", ("CONSUMED_PROPOSAL_RECORD_MISSING_OR_MISMATCH",))
                db.rollback()
                return RegistryResult(
                    "IDEMPOTENT_REPLAY" if same else "REJECTED",
                    ("SAME_RECEIPT_ALREADY_CONSUMED",) if same
                    else ("NONCE_REUSE_CONTENT_MISMATCH",),
                )
            if row["state"] != "PENDING":
                db.rollback()
                return RegistryResult("REJECTED", ("NONCE_NOT_PENDING",))
            try:
                db.execute("""
                    UPDATE nonce_receipts
                    SET state='CONSUMED', receipt_id=?, payload_digest=?,
                        proposal_id=?, consumed_at=?
                    WHERE issuer_id=? AND key_id=? AND audience=? AND purpose=?
                      AND trust_epoch=? AND nonce=? AND state='PENDING'
                """, (
                    receipt_id, payload_digest, proposal_id, now,
                    scope.issuer_id, scope.key_id, scope.audience, scope.purpose,
                    scope.trust_epoch, scope.nonce,
                ))
                db.execute("""
                    INSERT INTO bridge_proposals(
                        proposal_id, receipt_id, payload_digest, state, created_at
                    ) VALUES (?,?,?,'ACCEPTED',?)
                """, (proposal_id, receipt_id, payload_digest, now))
                db.commit()
            except sqlite3.Error:
                db.rollback()
                return RegistryResult("HOLD", ("DURABLE_CONSUME_OR_PROPOSAL_PERSISTENCE_FAILED",))
        return RegistryResult("CONSUMED")



    def record_runtime_outcome(
        self, proposal_id: str, *, runtime_status: str,
        world_version: int, reasons: tuple[str, ...] = (),
    ) -> RegistryResult:
        state_map = {
            "COMMITTED": "COMMITTED",
            "IDEMPOTENT_REPLAY": "COMMITTED",
            "HOLD": "HELD",
            "REJECTED": "REJECTED",
        }
        target_state = state_map.get(runtime_status)
        if target_state is None:
            return RegistryResult("REJECTED", ("RUNTIME_STATUS_UNKNOWN",))
        encoded_reasons = "|".join(reasons)
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT * FROM bridge_proposals WHERE proposal_id=?",
                (proposal_id,),
            ).fetchone()
            if row is None:
                db.rollback()
                return RegistryResult("REJECTED", ("PROPOSAL_NOT_FOUND",))
            if row["state"] != "ACCEPTED":
                same = (
                    row["state"] == target_state
                    and row["runtime_status"] == runtime_status
                    and row["runtime_version"] == world_version
                    and row["runtime_reasons"] == encoded_reasons
                )
                db.rollback()
                return RegistryResult(
                    "IDEMPOTENT_REPLAY" if same else "REJECTED",
                    ("RUNTIME_OUTCOME_ALREADY_RECORDED",) if same
                    else ("PROPOSAL_OUTCOME_CONFLICT",),
                )
            db.execute("""
                UPDATE bridge_proposals
                SET state=?, runtime_status=?, runtime_version=?, runtime_reasons=?
                WHERE proposal_id=? AND state='ACCEPTED'
            """, (target_state, runtime_status, world_version, encoded_reasons, proposal_id))
            db.commit()
        return RegistryResult("RECORDED")

    def proposal_state(self, proposal_id: str) -> str | None:
        with self._connect() as db:
            row = db.execute(
                "SELECT state FROM bridge_proposals WHERE proposal_id=?",
                (proposal_id,),
            ).fetchone()
            return None if row is None else str(row["state"])

    def proposal_count(self) -> int:
        with self._connect() as db:
            row = db.execute("SELECT COUNT(*) AS n FROM bridge_proposals").fetchone()
            return int(row["n"])

    def nonce_state(self, scope: NonceScope) -> str | None:
        with self._connect() as db:
            row = db.execute("""
                SELECT state FROM nonce_receipts
                WHERE issuer_id=? AND key_id=? AND audience=? AND purpose=?
                  AND trust_epoch=? AND nonce=?
            """, (
                scope.issuer_id, scope.key_id, scope.audience, scope.purpose,
                scope.trust_epoch, scope.nonce,
            )).fetchone()
            return None if row is None else str(row["state"])

    @staticmethod
    def create_backup(source_path: str, backup_path: str) -> None:
        if os.path.exists(backup_path):
            raise FileExistsError("BACKUP_DESTINATION_EXISTS")
        source = sqlite3.connect(source_path)
        target = sqlite3.connect(backup_path)
        try:
            source.backup(target)
        finally:
            target.close()
            source.close()

    @staticmethod
    def restore_backup(
        backup_path: str, destination_path: str, *,
        anchor: MonotonicEpochAnchor,
    ) -> tuple["DurableReplayRegistry | None", RegistryResult]:
        if os.path.exists(destination_path):
            return None, RegistryResult("REJECTED", ("RESTORE_DESTINATION_EXISTS",))
        os.makedirs(os.path.dirname(os.path.abspath(destination_path)), exist_ok=True)
        fd, temporary_path = tempfile.mkstemp(
            prefix="replay-restore-", suffix=".sqlite",
            dir=os.path.dirname(os.path.abspath(destination_path)),
        )
        os.close(fd)
        try:
            shutil.copyfile(backup_path, temporary_path)
            candidate = DurableReplayRegistry(temporary_path)
            result = candidate.verify_epoch(anchor)
            if result.status != "VERIFIED":
                os.remove(temporary_path)
                return None, result
            os.replace(temporary_path, destination_path)
            return DurableReplayRegistry(destination_path), RegistryResult("RESTORED")
        except Exception:
            if os.path.exists(temporary_path):
                os.remove(temporary_path)
            raise
