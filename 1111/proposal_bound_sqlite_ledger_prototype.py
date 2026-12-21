"""Isolated single-ledger proposal cross-reference prototype.

Extends the actual SQLiteLedgerStore in a test-only subclass. A SQLite trigger
inserts proposal_links inside the same SQLite transaction that appends events
and the idempotency row. This is NOT the canonical store schema, not wired to
production Runtime/Bridge, and not a distributed transaction with the separate
DurableReplayRegistry database.
"""
from __future__ import annotations

import json
import sqlite3
from typing import Sequence

from durable_replay_registry_prototype import DurableReplayRegistry
from proposal_runtime_handoff_prototype import (
    ProposalBinding, fixture_digest, operation_manifest,
)
from sqlite_ledger_store import SQLiteLedgerStore, StoreResult, StoreStatus
from world_runtime import WorldEvent


def _binding_payload_digest(binding: ProposalBinding) -> str:
    return fixture_digest({
        "proposal_id": binding.proposal_id,
        "receipt_id": binding.receipt_id,
        "receipt_digest": binding.receipt_digest,
        "contract_digest": binding.contract_digest,
        "operation_manifest_digest": binding.operation_manifest_digest,
        "world_id": binding.world_id,
        "transaction_id": binding.transaction_id,
        "idempotency_key": binding.idempotency_key,
        "actor_id": binding.actor_id,
        "expected_world_version": binding.expected_world_version,
    })


class ProposalBoundSQLiteLedgerStore(SQLiteLedgerStore):
    """Test-only extension: event append and proposal link share one DB commit."""

    def __init__(self, database_path: str):
        super().__init__(database_path)
        self._initialize_proposal_schema()

    def _connect(self):
        connection = super()._connect()
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize_proposal_schema(self) -> None:
        with self._connection_scope() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS proposal_binding_intents (
                    world_id TEXT NOT NULL,
                    transaction_id TEXT NOT NULL,
                    proposal_id TEXT NOT NULL UNIQUE,
                    receipt_id TEXT NOT NULL UNIQUE,
                    receipt_digest TEXT NOT NULL,
                    payload_digest TEXT NOT NULL,
                    contract_digest TEXT NOT NULL,
                    operation_manifest_digest TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL,
                    actor_id TEXT NOT NULL,
                    expected_world_version INTEGER NOT NULL,
                    PRIMARY KEY (world_id, transaction_id),
                    FOREIGN KEY (world_id) REFERENCES worlds(world_id)
                );
                CREATE TABLE IF NOT EXISTS proposal_links (
                    world_id TEXT NOT NULL,
                    transaction_id TEXT NOT NULL,
                    proposal_id TEXT NOT NULL UNIQUE,
                    receipt_id TEXT NOT NULL UNIQUE,
                    receipt_digest TEXT NOT NULL,
                    payload_digest TEXT NOT NULL,
                    contract_digest TEXT NOT NULL,
                    operation_manifest_digest TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL,
                    actor_id TEXT NOT NULL,
                    expected_world_version INTEGER NOT NULL,
                    committed_world_version INTEGER NOT NULL,
                    event_ids_json TEXT NOT NULL,
                    PRIMARY KEY (world_id, transaction_id),
                    FOREIGN KEY (world_id, idempotency_key)
                        REFERENCES idempotency(world_id, idempotency_key)
                );
                CREATE TRIGGER IF NOT EXISTS proposal_link_after_idempotency_insert
                AFTER INSERT ON idempotency
                BEGIN
                    INSERT INTO proposal_links(
                        world_id, transaction_id, proposal_id, receipt_id,
                        receipt_digest, payload_digest, contract_digest,
                        operation_manifest_digest, idempotency_key, actor_id,
                        expected_world_version, committed_world_version, event_ids_json
                    )
                    SELECT
                        intent.world_id, intent.transaction_id, intent.proposal_id,
                        intent.receipt_id, intent.receipt_digest, intent.payload_digest,
                        intent.contract_digest, intent.operation_manifest_digest,
                        intent.idempotency_key, intent.actor_id,
                        intent.expected_world_version,
                        (SELECT MAX(sequence) FROM events
                         WHERE world_id=NEW.world_id AND transaction_id=NEW.transaction_id),
                        NEW.event_ids_json
                    FROM proposal_binding_intents AS intent
                    WHERE intent.world_id=NEW.world_id
                      AND intent.transaction_id=NEW.transaction_id
                      AND intent.idempotency_key=NEW.idempotency_key;
                END;
            """)

    @staticmethod
    def _schema_validation_errors(connection, *, require_backup_manifest=False):
        errors = SQLiteLedgerStore._schema_validation_errors(
            connection, require_backup_manifest=require_backup_manifest
        )
        # The two extension tables and their trigger are validated below by
        # verify_and_replay; keep the canonical base schema checks unchanged.
        return tuple(
            error for error in errors
            if not error.startswith("SCHEMA_UNEXPECTED_OBJECTS:")
            and not error.startswith("SCHEMA_UNEXPECTED_TABLES:")
        )

    def register_proposal_binding(self, binding: ProposalBinding) -> StoreResult:
        if not all((
            binding.proposal_id, binding.receipt_id, binding.receipt_digest,
            binding.contract_digest, binding.operation_manifest_digest,
            binding.payload_digest, binding.world_id, binding.transaction_id,
            binding.idempotency_key, binding.actor_id,
        )):
            return StoreResult(StoreStatus.REJECTED, 0, (), ("PROPOSAL_BINDING_INCOMPLETE",))
        if _binding_payload_digest(binding) != binding.payload_digest:
            return StoreResult(StoreStatus.REJECTED, 0, (), ("PROPOSAL_BINDING_DIGEST_INVALID",))

        values = (
            binding.world_id, binding.transaction_id, binding.proposal_id,
            binding.receipt_id, binding.receipt_digest, binding.payload_digest,
            binding.contract_digest, binding.operation_manifest_digest,
            binding.idempotency_key, binding.actor_id, binding.expected_world_version,
        )
        with self._connection_scope() as db:
            existing_link = db.execute(
                "SELECT * FROM proposal_links WHERE proposal_id=? OR receipt_id=? "
                "OR (world_id=? AND transaction_id=?)",
                (binding.proposal_id, binding.receipt_id,
                 binding.world_id, binding.transaction_id),
            ).fetchone()
            if existing_link is not None:
                same = (
                    existing_link["world_id"] == binding.world_id
                    and existing_link["transaction_id"] == binding.transaction_id
                    and existing_link["proposal_id"] == binding.proposal_id
                    and existing_link["receipt_id"] == binding.receipt_id
                    and existing_link["payload_digest"] == binding.payload_digest
                )
                return StoreResult(
                    StoreStatus.IDEMPOTENT_REPLAY if same else StoreStatus.REJECTED,
                    0, (), ("PROPOSAL_LINK_ALREADY_EXISTS",) if same
                    else ("PROPOSAL_OR_TRANSACTION_ALREADY_BOUND",),
                )
            existing_intent = db.execute(
                "SELECT * FROM proposal_binding_intents WHERE proposal_id=? OR receipt_id=? "
                "OR (world_id=? AND transaction_id=?)",
                (binding.proposal_id, binding.receipt_id,
                 binding.world_id, binding.transaction_id),
            ).fetchone()
            if existing_intent is not None:
                same = tuple(existing_intent[key] for key in (
                    "world_id", "transaction_id", "proposal_id", "receipt_id",
                    "receipt_digest", "payload_digest", "contract_digest",
                    "operation_manifest_digest", "idempotency_key", "actor_id",
                    "expected_world_version",
                )) == values
                return StoreResult(
                    StoreStatus.IDEMPOTENT_REPLAY if same else StoreStatus.REJECTED,
                    0, (), ("PROPOSAL_INTENT_ALREADY_REGISTERED",) if same
                    else ("PROPOSAL_OR_TRANSACTION_ALREADY_BOUND",),
                )
            try:
                db.execute("""
                    INSERT INTO proposal_binding_intents(
                        world_id, transaction_id, proposal_id, receipt_id,
                        receipt_digest, payload_digest, contract_digest,
                        operation_manifest_digest, idempotency_key, actor_id,
                        expected_world_version
                    ) VALUES (?,?,?,?,?,?,?,?,?,?,?)
                """, values)
            except sqlite3.IntegrityError:
                return StoreResult(StoreStatus.REJECTED, 0, (), ("PROPOSAL_INTENT_COLLISION",))
        return StoreResult(StoreStatus.APPENDED, 0, (), ())

    def append_batch(
        self, world_id: str, expected_version: int, transaction_id: str,
        idempotency_key: str, events: Sequence[WorldEvent],
    ) -> StoreResult:
        if not events:
            return StoreResult(StoreStatus.REJECTED, 0, (), ("EMPTY_EVENT_BATCH",))
        with self._connection_scope() as db:
            intent = db.execute(
                "SELECT * FROM proposal_binding_intents "
                "WHERE world_id=? AND transaction_id=?",
                (world_id, transaction_id),
            ).fetchone()
        if intent is None:
            return StoreResult(StoreStatus.REJECTED, 0, (), ("PROPOSAL_BINDING_REQUIRED",))

        if intent["idempotency_key"] != idempotency_key:
            return StoreResult(StoreStatus.REJECTED, 0, (), ("PROPOSAL_IDEMPOTENCY_MISMATCH",))
        if int(intent["expected_world_version"]) != expected_version:
            return StoreResult(StoreStatus.REJECTED, 0, (), ("PROPOSAL_EXPECTED_VERSION_MISMATCH",))
        if any(e.world_id != world_id or e.transaction_id != transaction_id
               or e.actor_id != intent["actor_id"] for e in events):
            return StoreResult(StoreStatus.REJECTED, 0, (), ("PROPOSAL_EVENT_IDENTITY_MISMATCH",))
        actual_operation_digest = fixture_digest(operation_manifest([
            {
                "entity_id": e.entity_id, "attribute": e.attribute,
                "event_type": e.event_type, "value": e.value,
            }
            for e in events
        ]))
        if actual_operation_digest != intent["operation_manifest_digest"]:
            return StoreResult(StoreStatus.REJECTED, 0, (), ("PROPOSAL_OPERATION_DIGEST_MISMATCH",))
        expected_payload = fixture_digest({
            "proposal_id": intent["proposal_id"],
            "receipt_id": intent["receipt_id"],
            "receipt_digest": intent["receipt_digest"],
            "contract_digest": intent["contract_digest"],
            "operation_manifest_digest": intent["operation_manifest_digest"],
            "world_id": intent["world_id"],
            "transaction_id": intent["transaction_id"],
            "idempotency_key": intent["idempotency_key"],
            "actor_id": intent["actor_id"],
            "expected_world_version": int(intent["expected_world_version"]),
        })
        if expected_payload != intent["payload_digest"]:
            return StoreResult(StoreStatus.REJECTED, 0, (), ("PROPOSAL_PAYLOAD_DIGEST_INVALID",))

        result = super().append_batch(
            world_id, expected_version, transaction_id, idempotency_key, events
        )
        if result.status not in (StoreStatus.APPENDED, StoreStatus.IDEMPOTENT_REPLAY):
            return result

        with self._connection_scope() as db:
            link = db.execute(
                "SELECT * FROM proposal_links WHERE world_id=? AND transaction_id=?",
                (world_id, transaction_id),
            ).fetchone()
            if link is None or link["payload_digest"] != intent["payload_digest"]:
                return StoreResult(
                    StoreStatus.HOLD, result.world_version, (),
                    ("DURABLE_PROPOSAL_CROSS_REFERENCE_MISSING_OR_MISMATCH",),
                )
            self._clear_binding_intent(db, world_id, transaction_id)
        return result

    def _clear_binding_intent(self, db, world_id: str, transaction_id: str) -> None:
        db.execute(
            "DELETE FROM proposal_binding_intents WHERE world_id=? AND transaction_id=?",
            (world_id, transaction_id),
        )

    def proposal_link(self, proposal_id: str):
        with self._connection_scope() as db:
            row = db.execute(
                "SELECT * FROM proposal_links WHERE proposal_id=?", (proposal_id,)
            ).fetchone()
            return None if row is None else dict(row)

    def verify_and_replay(self, world_id: str):
        ok, projection, errors = super().verify_and_replay(world_id)
        if not ok:
            return ok, projection, errors
        failures: list[str] = []
        with self._connection_scope() as db:
            index_rows = db.execute(
                "SELECT transaction_id, idempotency_key, event_ids_json "
                "FROM idempotency WHERE world_id=?", (world_id,)
            ).fetchall()
            links = db.execute(
                "SELECT * FROM proposal_links WHERE world_id=?", (world_id,)
            ).fetchall()
            if len(index_rows) != len(links):
                failures.append("PROPOSAL_LINK_COUNT_MISMATCH")
            links_by_tx = {row["transaction_id"]: row for row in links}
            for index in index_rows:
                link = links_by_tx.get(index["transaction_id"])
                if link is None:
                    failures.append("PROPOSAL_LINK_MISSING:" + index["transaction_id"])
                    continue
                if link["idempotency_key"] != index["idempotency_key"]:
                    failures.append("PROPOSAL_IDEMPOTENCY_MISMATCH:" + index["transaction_id"])
                if tuple(json.loads(link["event_ids_json"])) != tuple(json.loads(index["event_ids_json"])):
                    failures.append("PROPOSAL_EVENT_IDS_MISMATCH:" + index["transaction_id"])
                event_rows = db.execute(
                    "SELECT event_json FROM events WHERE world_id=? AND transaction_id=? ORDER BY sequence",
                    (world_id, index["transaction_id"]),
                ).fetchall()
                event_data = [json.loads(row["event_json"]) for row in event_rows]
                actual_operations = [
                    {
                        "entity_id": event["entity_id"],
                        "attribute": event["attribute"],
                        "event_type": event["event_type"],
                        "value": event["value"],
                    }
                    for event in event_data
                ]
                if fixture_digest(actual_operations) != link["operation_manifest_digest"]:
                    failures.append("PROPOSAL_OPERATION_DIGEST_MISMATCH:" + index["transaction_id"])
                if fixture_digest({
                    "proposal_id": link["proposal_id"],
                    "receipt_id": link["receipt_id"],
                    "receipt_digest": link["receipt_digest"],
                    "contract_digest": link["contract_digest"],
                    "operation_manifest_digest": link["operation_manifest_digest"],
                    "world_id": link["world_id"],
                    "transaction_id": link["transaction_id"],
                    "idempotency_key": link["idempotency_key"],
                    "actor_id": link["actor_id"],
                    "expected_world_version": int(link["expected_world_version"]),
                }) != link["payload_digest"]:
                    failures.append("PROPOSAL_PAYLOAD_DIGEST_MISMATCH:" + index["transaction_id"])
                if not event_data or max(event["sequence"] for event in event_data) != link["committed_world_version"]:
                    failures.append("PROPOSAL_COMMITTED_VERSION_MISMATCH:" + index["transaction_id"])
        if failures:
            return False, None, tuple(failures)
        return True, projection, ()


