"""Isolated single-ledger proposal cross-reference prototype.

Extends the actual SQLiteLedgerStore in a test-only subclass. A SQLite trigger
inserts proposal_links inside the same SQLite transaction that appends events
and the idempotency row. This is NOT the canonical store schema, not wired to
production Runtime/Bridge, and not a distributed transaction with the separate
DurableReplayRegistry database.
"""
from __future__ import annotations

from contextlib import closing
import json
import os
import sqlite3
import tempfile
from typing import Sequence

from durable_replay_registry_prototype import DurableReplayRegistry
from proposal_runtime_handoff_prototype import (
    ProposalBinding, fixture_digest, operation_manifest,
)
from sqlite_ledger_store import (
    SQLiteLedgerStore, StoreResult, StoreStatus, _canonical, _digest,
)
from backup_auth import BackupSigner, BackupTrustStore, backup_scope
from filesystem_durability_prototype import file_digest, publish_file_durable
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
        errors = [
            error for error in SQLiteLedgerStore._schema_validation_errors(
                connection, require_backup_manifest=require_backup_manifest
            )
            if not error.startswith("SCHEMA_UNEXPECTED_OBJECTS:")
            and not error.startswith("SCHEMA_UNEXPECTED_TABLES:")
        ]
        objects = connection.execute(
            "SELECT type, name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'"
        ).fetchall()
        allowed = {
            "schema_meta", "worlds", "events", "idempotency", "backup_manifest",
            "proposal_binding_intents", "proposal_links",
            "proposal_link_after_idempotency_insert",
        }
        unexpected = sorted(
            f"{row[0]}:{row[1]}" for row in objects if row[1] not in allowed
        )
        if unexpected:
            errors.append("PROPOSAL_SCHEMA_UNEXPECTED_OBJECTS:" + ",".join(unexpected))
        actual_tables = {row[1] for row in objects if row[0] == "table"}
        required = {"proposal_binding_intents", "proposal_links"}
        if not required.issubset(actual_tables):
            errors.append(
                "PROPOSAL_SCHEMA_TABLES_MISSING:"
                + ",".join(sorted(required - actual_tables))
            )
        expected_columns = {
            "proposal_binding_intents": (
                "world_id", "transaction_id", "proposal_id", "receipt_id",
                "receipt_digest", "payload_digest", "contract_digest",
                "operation_manifest_digest", "idempotency_key", "actor_id",
                "expected_world_version",
            ),
            "proposal_links": (
                "world_id", "transaction_id", "proposal_id", "receipt_id",
                "receipt_digest", "payload_digest", "contract_digest",
                "operation_manifest_digest", "idempotency_key", "actor_id",
                "expected_world_version", "committed_world_version", "event_ids_json",
            ),
        }
        for table, expected in expected_columns.items():
            if table in actual_tables:
                columns = tuple(
                    row[1] for row in connection.execute(f"PRAGMA table_info({table})")
                )
                if columns != expected:
                    errors.append("PROPOSAL_SCHEMA_COLUMNS_MISMATCH:" + table)
        if not any(
            row[0] == "trigger" and row[1] == "proposal_link_after_idempotency_insert"
            for row in objects
        ):
            errors.append("PROPOSAL_SCHEMA_COMMIT_TRIGGER_MISSING")
        return tuple(errors)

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
            intents = db.execute(
                "SELECT * FROM proposal_binding_intents WHERE world_id=?", (world_id,)
            ).fetchall()
            if len(index_rows) != len(links):
                failures.append("PROPOSAL_LINK_COUNT_MISMATCH")
            links_by_tx = {row["transaction_id"]: row for row in links}
            for intent in intents:
                expected_intent_payload = fixture_digest({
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
                if expected_intent_payload != intent["payload_digest"]:
                    failures.append("PROPOSAL_INTENT_PAYLOAD_DIGEST_MISMATCH:" + intent["transaction_id"])
                linked = links_by_tx.get(intent["transaction_id"])
                if linked is not None and linked["payload_digest"] != intent["payload_digest"]:
                    failures.append("PROPOSAL_INTENT_LINK_MISMATCH:" + intent["transaction_id"])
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




    def _proposal_extension_manifest(
        self, db, *, backup_epoch: int = 0, snapshot_id: str = "",
        registry_epoch: int = 0, registry_snapshot_digest: str = "",
    ) -> dict:
        links = [
            dict(row) for row in db.execute(
                "SELECT * FROM proposal_links ORDER BY world_id, transaction_id"
            ).fetchall()
        ]
        intents = [
            dict(row) for row in db.execute(
                "SELECT * FROM proposal_binding_intents ORDER BY world_id, transaction_id"
            ).fetchall()
        ]
        return {
            "schema_version": 1,
            "backup_epoch": int(backup_epoch),
            "snapshot_id": snapshot_id,
            "registry_epoch": int(registry_epoch),
            "registry_snapshot_digest": registry_snapshot_digest,
            "proposal_link_count": len(links),
            "proposal_links_sha256": fixture_digest(links),
            "pending_intent_count": len(intents),
            "pending_intents_sha256": fixture_digest(intents),
        }

    def _backup_manifest_with_proposal_extension(
        self, ledger, schema_version: int, *, backup_epoch: int = 0,
        snapshot_id: str = "", registry_epoch: int = 0,
        registry_snapshot_digest: str = "",
    ):
        manifest = SQLiteLedgerStore._backup_manifest_for(ledger, schema_version)
        manifest.pop("manifest_sha256", None)
        with self._connection_scope() as db:
            manifest["proposal_extension"] = self._proposal_extension_manifest(
                db, backup_epoch=backup_epoch, snapshot_id=snapshot_id,
                registry_epoch=registry_epoch,
                registry_snapshot_digest=registry_snapshot_digest,
            )
        manifest["manifest_sha256"] = _digest(manifest)
        return manifest

    def create_backup(
        self, destination_path: str, world_id: str,
        signer: BackupSigner | None = None, *, epoch_anchor=None,
        snapshot_id: str = "", registry_epoch: int = 0,
        registry_snapshot_digest: str = "",
    ):
        if not destination_path.strip():
            return False, None, ("BACKUP_PATH_REQUIRED",)
        if os.path.abspath(destination_path) == os.path.abspath(self.database_path):
            return False, None, ("BACKUP_PATH_EQUALS_SOURCE",)
        staging_path = None
        try:
            descriptor, staging_path = tempfile.mkstemp(
                prefix=".1111-proposal-backup-", suffix=".sqlite",
                dir=os.path.dirname(os.path.abspath(destination_path)),
            )
            os.close(descriptor)
            with closing(self._connect()) as source, closing(
                sqlite3.connect(staging_path)
            ) as target:
                source.backup(target)
                target.commit()

            snapshot = ProposalBoundSQLiteLedgerStore(staging_path)
            ok, _projection, errors = snapshot.verify_and_replay(world_id)
            if not ok:
                os.remove(staging_path)
                return False, None, tuple(
                    f"SOURCE_LEDGER_INVALID:{error}" for error in errors
                )
            ledger = snapshot.load_ledger(world_id)
            if ledger is None:
                os.remove(staging_path)
                return False, None, ("WORLD_NOT_FOUND",)
            with snapshot._connection_scope() as db:
                version_row = db.execute(
                    "SELECT value FROM schema_meta WHERE key='schema_version'"
                ).fetchone()
                if version_row is None:
                    os.remove(staging_path)
                    return False, None, ("SCHEMA_VERSION_MISSING",)
                backup_epoch = int(epoch_anchor.value) if epoch_anchor is not None else 0
                if backup_epoch < 0:
                    os.remove(staging_path)
                    return False, None, ("BACKUP_EPOCH_INVALID",)
                if snapshot_id:
                    if registry_epoch <= 0 or len(registry_snapshot_digest) != 64:
                        os.remove(staging_path)
                        return False, None, ("MATCHED_SNAPSHOT_METADATA_INVALID",)
                elif registry_epoch != 0 or registry_snapshot_digest:
                    os.remove(staging_path)
                    return False, None, ("MATCHED_SNAPSHOT_METADATA_INCOMPLETE",)
                manifest = snapshot._backup_manifest_with_proposal_extension(
                    ledger, int(version_row["value"]), backup_epoch=backup_epoch,
                    snapshot_id=snapshot_id, registry_epoch=registry_epoch,
                    registry_snapshot_digest=registry_snapshot_digest,
                )

            if signer is not None:
                scope = backup_scope(world_id)
                if (
                    not signer.signer_id.strip()
                    or not signer.key_id.strip()
                    or scope not in signer.scopes
                ):
                    os.remove(staging_path)
                    return False, None, ("SIGNER_SCOPE_OR_IDENTITY_INVALID",)
                try:
                    signature = signer.sign(_canonical(manifest).encode("utf-8"))
                except Exception as exc:
                    os.remove(staging_path)
                    return False, None, ("BACKUP_SIGNING_FAILED:" + type(exc).__name__,)
                if not isinstance(signature, bytes) or not signature:
                    os.remove(staging_path)
                    return False, None, ("BACKUP_SIGNATURE_EMPTY",)
                manifest["authentication"] = {
                    "signer_id": signer.signer_id,
                    "key_id": signer.key_id,
                    "scope": scope,
                    "signature_hex": signature.hex(),
                }

            with snapshot._connection_scope() as db:
                db.execute("""
                    CREATE TABLE IF NOT EXISTS backup_manifest (
                        world_id TEXT PRIMARY KEY,
                        manifest_json TEXT NOT NULL
                    )
                """)
                db.execute(
                    "INSERT INTO backup_manifest(world_id, manifest_json) VALUES (?, ?)",
                    (world_id, _canonical(manifest)),
                )
            self._seal_snapshot(staging_path)
            publication = publish_file_durable(
                staging_path, destination_path, file_digest(staging_path)
            )
            if publication.status not in ("PUBLISHED", "ALREADY_PUBLISHED"):
                if publication.status == "REJECTED" or not os.path.exists(destination_path):
                    if os.path.exists(staging_path):
                        os.remove(staging_path)
                    staging_path = None
                return False, None, (
                    "BACKUP_PUBLICATION_" + publication.status,
                ) + tuple(publication.reasons)
            staging_path = None
            return True, manifest, ()
        except Exception as exc:
            if staging_path and os.path.exists(staging_path):
                os.remove(staging_path)
            return False, None, ("BACKUP_CREATE_FAILED:" + type(exc).__name__,)

    @classmethod
    def restore_backup(
        cls,
        backup_path: str,
        destination_path: str,
        expected_world_id: str,
        *,
        trust_store: BackupTrustStore | None = None,
        require_authenticated: bool = False,
        epoch_anchor=None,
    ):
        if not backup_path.strip() or not destination_path.strip():
            return None, ("BACKUP_AND_DESTINATION_PATH_REQUIRED",)
        if not expected_world_id.strip():
            return None, ("EXPECTED_WORLD_ID_REQUIRED",)
        if os.path.abspath(backup_path) == os.path.abspath(destination_path):
            return None, ("RESTORE_PATH_EQUALS_BACKUP",)
        staging_path = None

        def reject(reason: str, *, preserve_staging: bool = False):
            if not preserve_staging and staging_path and os.path.exists(staging_path):
                os.remove(staging_path)
            return None, (reason,)

        try:
            descriptor, staging_path = tempfile.mkstemp(
                prefix=".1111-proposal-restore-", suffix=".sqlite",
                dir=os.path.dirname(os.path.abspath(destination_path)),
            )
            os.close(descriptor)
            with closing(sqlite3.connect(backup_path)) as source, closing(
                sqlite3.connect(staging_path)
            ) as target:
                source.backup(target)
                target.commit()

            backup = sqlite3.connect(staging_path)
            try:
                schema_errors = cls._schema_validation_errors(
                    backup, require_backup_manifest=True
                )
                if schema_errors:
                    return reject("BACKUP_SCHEMA_INVALID:" + ",".join(schema_errors))
                row = backup.execute(
                    "SELECT manifest_json FROM backup_manifest WHERE world_id=?",
                    (expected_world_id,),
                ).fetchone()
                if row is None:
                    any_manifest = backup.execute(
                        "SELECT world_id FROM backup_manifest LIMIT 1"
                    ).fetchone()
                    if any_manifest is not None:
                        return reject("BACKUP_WORLD_MISMATCH")
                    return reject("BACKUP_MANIFEST_NOT_FOUND")
                manifest = json.loads(row[0])
            finally:
                backup.close()

            authentication = manifest.pop("authentication", None)
            recorded_digest = manifest.pop("manifest_sha256", None)
            if recorded_digest != _digest(manifest):
                return reject("BACKUP_MANIFEST_HASH_MISMATCH")
            manifest["manifest_sha256"] = recorded_digest
            if manifest.get("format") != "LIHUO_SQLITE_BACKUP_V1":
                return reject("BACKUP_FORMAT_UNSUPPORTED")
            if manifest.get("world_id") != expected_world_id:
                return reject("BACKUP_WORLD_MISMATCH")
            if manifest.get("schema_version") != cls.SCHEMA_VERSION:
                return reject("BACKUP_SCHEMA_VERSION_UNSUPPORTED")
            extension = manifest.get("proposal_extension")
            if not isinstance(extension, dict) or extension.get("schema_version") != 1:
                return reject("BACKUP_PROPOSAL_EXTENSION_REQUIRED")
            if epoch_anchor is not None:
                backup_epoch = extension.get("backup_epoch")
                if not isinstance(backup_epoch, int) or isinstance(backup_epoch, bool):
                    return reject("BACKUP_EPOCH_INVALID")
                if backup_epoch < int(epoch_anchor.value):
                    return reject("BACKUP_ROLLBACK_DETECTED")
                if backup_epoch > int(epoch_anchor.value):
                    return reject("BACKUP_EPOCH_AHEAD_OF_ANCHOR")

            if authentication is None:
                if require_authenticated:
                    return reject("BACKUP_SIGNATURE_REQUIRED")
            else:
                if trust_store is None:
                    return reject("BACKUP_TRUST_STORE_UNAVAILABLE")
                try:
                    signature = bytes.fromhex(authentication["signature_hex"])
                except (KeyError, TypeError, ValueError):
                    return reject("BACKUP_SIGNATURE_MALFORMED")
                expected_scope = backup_scope(expected_world_id)
                if authentication.get("scope") != expected_scope:
                    return reject("BACKUP_SIGNER_SCOPE_MISMATCH")
                try:
                    verified, verification_reason = trust_store.verify(
                        authentication.get("signer_id", ""),
                        authentication.get("key_id", ""),
                        expected_scope,
                        _canonical(manifest).encode("utf-8"),
                        signature,
                    )
                except Exception:
                    return reject("BACKUP_SIGNATURE_VERIFICATION_ERROR")
                if not verified:
                    allowed = {
                        "INVALID_SIGNATURE", "UNKNOWN_KEY", "UNKNOWN_SIGNER",
                        "SIGNER_SCOPE_MISMATCH", "REVOKED_KEY",
                        "KEY_EXPIRED", "KEY_NOT_YET_VALID",
                    }
                    reason = (
                        verification_reason
                        if verification_reason in allowed else "INVALID_SIGNATURE"
                    )
                    return reject("BACKUP_" + reason)
                manifest["authentication"] = authentication

            verifier = cls(staging_path)
            ok, _projection, errors = verifier.verify_and_replay(expected_world_id)
            if not ok:
                return reject("BACKUP_LEDGER_INVALID:" + ",".join(errors))
            ledger = verifier.load_ledger(expected_world_id)
            if ledger is None:
                return reject("BACKUP_WORLD_NOT_FOUND")
            expected_manifest = verifier._backup_manifest_with_proposal_extension(
                ledger, cls.SCHEMA_VERSION,
                backup_epoch=int(extension["backup_epoch"]),
                snapshot_id=str(extension.get("snapshot_id", "")),
                registry_epoch=int(extension.get("registry_epoch", 0)),
                registry_snapshot_digest=str(extension.get("registry_snapshot_digest", "")),
            )
            core_manifest = {
                key: value for key, value in manifest.items()
                if key != "authentication"
            }
            if core_manifest != expected_manifest:
                return reject("BACKUP_MANIFEST_CONTENT_MISMATCH")

            cls._seal_snapshot(staging_path)
            publication = publish_file_durable(
                staging_path, destination_path, file_digest(staging_path)
            )
            if publication.status not in ("PUBLISHED", "ALREADY_PUBLISHED"):
                preserve = (
                    publication.status == "HOLD"
                    and os.path.exists(destination_path)
                    and os.path.exists(staging_path)
                )
                return reject(
                    "RESTORE_PUBLICATION_" + publication.status + ":"
                    + ",".join(publication.reasons),
                    preserve_staging=preserve,
                )
            staging_path = None
            restored = cls(destination_path)
            restored_ok, _projection, restored_errors = restored.verify_and_replay(
                expected_world_id
            )
            if not restored_ok:
                os.remove(destination_path)
                return None, tuple(
                    f"RESTORED_LEDGER_INVALID:{error}" for error in restored_errors
                )
            return restored, ()
        except (sqlite3.DatabaseError, OSError, ValueError, TypeError, KeyError) as exc:
            if staging_path and os.path.exists(staging_path):
                os.remove(staging_path)
            return None, ("BACKUP_RESTORE_FAILED:" + type(exc).__name__,)
