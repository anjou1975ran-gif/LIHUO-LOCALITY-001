"""SQLite-backed append-only event store and verified backup prototype.

WorldRuntime can use this store as its durable commit boundary. The store
independently checks sequence, world identity, transaction identity, event
hashes, and idempotency indexes before atomic append. Backup authentication
is pluggable and requires an externally managed signer and trust store.
"""
from __future__ import annotations

from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass
from enum import Enum
import hashlib
import json
import os
import sqlite3
import tempfile
from typing import Any, Mapping, Sequence

from world_runtime import WorldEvent
from backup_auth import BackupSigner, BackupTrustStore, backup_scope


class StoreStatus(str, Enum):
    APPENDED = "APPENDED"
    IDEMPOTENT_REPLAY = "IDEMPOTENT_REPLAY"
    HOLD = "HOLD"
    REJECTED = "REJECTED"


@dataclass(frozen=True)
class StoreResult:
    status: StoreStatus
    version: int
    event_ids: tuple[str, ...]
    reasons: tuple[str, ...]


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


class SQLiteLedgerStore:
    """Small SQLite persistence boundary with atomic append and replay checks."""

    SCHEMA_VERSION = 1

    def __init__(self, database_path: str):
        if not database_path.strip():
            raise ValueError("database_path is required")
        self.database_path = database_path
        with self._connection_scope() as connection:
            connection.executescript("""
                PRAGMA journal_mode=WAL;
                PRAGMA synchronous=FULL;
                CREATE TABLE IF NOT EXISTS schema_meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS worlds (
                    world_id TEXT PRIMARY KEY,
                    initial_state_json TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS events (
                    world_id TEXT NOT NULL,
                    sequence INTEGER NOT NULL,
                    event_id TEXT NOT NULL,
                    transaction_id TEXT NOT NULL,
                    event_json TEXT NOT NULL,
                    PRIMARY KEY (world_id, sequence),
                    UNIQUE (world_id, event_id),
                    FOREIGN KEY (world_id) REFERENCES worlds(world_id)
                );
                CREATE TABLE IF NOT EXISTS idempotency (
                    world_id TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL,
                    transaction_id TEXT NOT NULL,
                    event_ids_json TEXT NOT NULL,
                    PRIMARY KEY (world_id, idempotency_key),
                    UNIQUE (world_id, transaction_id),
                    FOREIGN KEY (world_id) REFERENCES worlds(world_id)
                );
            """)
            version_row = connection.execute(
                "SELECT value FROM schema_meta WHERE key='schema_version'"
            ).fetchone()
            if version_row is None:
                connection.execute(
                    "INSERT INTO schema_meta(key, value) VALUES ('schema_version', ?)",
                    (str(self.SCHEMA_VERSION),),
                )
            elif int(version_row[0]) != self.SCHEMA_VERSION:
                raise RuntimeError(f"UNSUPPORTED_SCHEMA_VERSION:{version_row[0]}")

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=10.0)
        connection.execute("PRAGMA foreign_keys=ON")
        return connection

    @contextmanager
    def _connection_scope(self):
        """Commit/rollback a connection scope and always close its handle."""
        connection = self._connect()
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    @staticmethod
    def _seal_snapshot(database_path: str) -> None:
        """Checkpoint WAL data and leave a self-contained database file."""
        with closing(sqlite3.connect(database_path)) as connection:
            checkpoint = connection.execute(
                "PRAGMA wal_checkpoint(TRUNCATE)"
            ).fetchone()
            if checkpoint is not None and checkpoint[0] != 0:
                raise RuntimeError("SNAPSHOT_WAL_CHECKPOINT_BUSY")
            mode = connection.execute("PRAGMA journal_mode=DELETE").fetchone()
            if mode is None or str(mode[0]).lower() != "delete":
                raise RuntimeError("SNAPSHOT_JOURNAL_MODE_NOT_SEALED")


    @staticmethod
    def _schema_validation_errors(
        connection: sqlite3.Connection, *, require_backup_manifest: bool = False
    ) -> tuple[str, ...]:
        """Reject unknown SQLite objects and schema drift before trusting a snapshot."""
        base_tables = {"schema_meta", "worlds", "events", "idempotency"}
        allowed_tables = base_tables | {"backup_manifest"}
        expected_columns = {
            "schema_meta": ("key", "value"),
            "worlds": ("world_id", "initial_state_json"),
            "events": ("world_id", "sequence", "event_id", "transaction_id", "event_json"),
            "idempotency": ("world_id", "idempotency_key", "transaction_id", "event_ids_json"),
            "backup_manifest": ("world_id", "manifest_json"),
        }
        expected_types = {
            "schema_meta": ("TEXT", "TEXT"),
            "worlds": ("TEXT", "TEXT"),
            "events": ("TEXT", "INTEGER", "TEXT", "TEXT", "TEXT"),
            "idempotency": ("TEXT", "TEXT", "TEXT", "TEXT"),
            "backup_manifest": ("TEXT", "TEXT"),
        }
        expected_primary_keys = {
            "schema_meta": ("key",),
            "worlds": ("world_id",),
            "events": ("world_id", "sequence"),
            "idempotency": ("world_id", "idempotency_key"),
            "backup_manifest": ("world_id",),
        }
        expected_unique_indexes = {
            "schema_meta": {("key",)},
            "worlds": {("world_id",)},
            "events": {("world_id", "sequence"), ("world_id", "event_id")},
            "idempotency": {
                ("world_id", "idempotency_key"),
                ("world_id", "transaction_id"),
            },
            "backup_manifest": {("world_id",)},
        }
        expected_foreign_keys = {
            "schema_meta": set(),
            "worlds": set(),
            "events": {("worlds", "world_id", "world_id")},
            "idempotency": {("worlds", "world_id", "world_id")},
            "backup_manifest": set(),
        }
        expected_not_null = {
            "schema_meta": {"value"},
            "worlds": {"initial_state_json"},
            "events": {"world_id", "sequence", "event_id", "transaction_id", "event_json"},
            "idempotency": {
                "world_id", "idempotency_key", "transaction_id", "event_ids_json"
            },
            "backup_manifest": {"manifest_json"},
        }

        objects = connection.execute(
            "SELECT type, name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' "
            "ORDER BY type, name"
        ).fetchall()
        errors = []
        actual_tables = {name for object_type, name in objects if object_type == "table"}
        unexpected = [
            f"{object_type}:{name}"
            for object_type, name in objects
            if object_type != "table" or name not in allowed_tables
        ]
        if unexpected:
            errors.append("SCHEMA_UNEXPECTED_OBJECTS:" + ",".join(unexpected))
        if not base_tables.issubset(actual_tables):
            missing = sorted(base_tables - actual_tables)
            errors.append("SCHEMA_REQUIRED_TABLES_MISSING:" + ",".join(missing))
        if actual_tables - allowed_tables:
            errors.append(
                "SCHEMA_UNEXPECTED_TABLES:" + ",".join(sorted(actual_tables - allowed_tables))
            )
        if require_backup_manifest and "backup_manifest" not in actual_tables:
            errors.append("SCHEMA_BACKUP_MANIFEST_REQUIRED")

        for table in sorted(actual_tables & allowed_tables):
            info = connection.execute(f"PRAGMA table_info({table})").fetchall()
            columns = tuple(row[1] for row in info)
            if columns != expected_columns[table]:
                errors.append(f"SCHEMA_COLUMNS_MISMATCH:{table}")
                continue
            types = tuple(str(row[2]).upper() for row in info)
            if types != expected_types[table]:
                errors.append(f"SCHEMA_COLUMN_TYPES_MISMATCH:{table}")
            primary_key = tuple(
                row[1] for row in sorted(info, key=lambda item: item[5]) if row[5]
            )
            if primary_key != expected_primary_keys[table]:
                errors.append(f"SCHEMA_PRIMARY_KEY_MISMATCH:{table}")
            not_null = {row[1] for row in info if row[3]}
            if not_null != expected_not_null[table]:
                errors.append(f"SCHEMA_NOT_NULL_MISMATCH:{table}")

            unique_indexes = set()
            for index in connection.execute(f"PRAGMA index_list({table})").fetchall():
                if index[2]:
                    index_name = index[1].replace("'", "''")
                    index_columns = connection.execute(
                        f"PRAGMA index_info('{index_name}')"
                    ).fetchall()
                    unique_indexes.add(tuple(row[2] for row in index_columns))
            if unique_indexes != expected_unique_indexes[table]:
                errors.append(f"SCHEMA_UNIQUE_INDEX_MISMATCH:{table}")

            foreign_keys = {
                (row[2], row[3], row[4])
                for row in connection.execute(f"PRAGMA foreign_key_list({table})").fetchall()
            }
            if foreign_keys != expected_foreign_keys[table]:
                errors.append(f"SCHEMA_FOREIGN_KEY_MISMATCH:{table}")

        return tuple(errors)

    def initialize_world(
        self, world_id: str, initial_state: Mapping[str, Mapping[str, Any]] | None = None
    ) -> StoreResult:
        if not world_id.strip():
            return StoreResult(StoreStatus.REJECTED, 0, (), ("WORLD_ID_REQUIRED",))
        state = {key: dict(value) for key, value in (initial_state or {}).items()}
        payload = _canonical(state)
        with self._connection_scope() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT initial_state_json FROM worlds WHERE world_id=?", (world_id,)
            ).fetchone()
            if row is None:
                connection.execute(
                    "INSERT INTO worlds(world_id, initial_state_json) VALUES (?, ?)",
                    (world_id, payload),
                )
                return StoreResult(StoreStatus.APPENDED, 0, (), ())
            if row[0] != payload:
                return StoreResult(
                    StoreStatus.REJECTED, 0, (), ("INITIAL_STATE_MISMATCH",)
                )
            version = connection.execute(
                "SELECT COUNT(*) FROM events WHERE world_id=?", (world_id,)
            ).fetchone()[0]
            return StoreResult(StoreStatus.IDEMPOTENT_REPLAY, version, (), ())

    def append_batch(
        self,
        world_id: str,
        expected_version: int,
        transaction_id: str,
        idempotency_key: str,
        events: Sequence[WorldEvent],
    ) -> StoreResult:
        if not transaction_id.strip() or not idempotency_key.strip():
            return StoreResult(StoreStatus.REJECTED, 0, (), ("TRANSACTION_ID_REQUIRED",))
        if not events:
            return StoreResult(StoreStatus.REJECTED, 0, (), ("EMPTY_EVENT_BATCH",))

        with self._connection_scope() as connection:
            connection.execute("BEGIN IMMEDIATE")
            world = connection.execute(
                "SELECT initial_state_json FROM worlds WHERE world_id=?", (world_id,)
            ).fetchone()
            if world is None:
                return StoreResult(StoreStatus.HOLD, 0, (), ("WORLD_NOT_INITIALIZED",))

            rows = connection.execute(
                "SELECT sequence, event_json FROM events WHERE world_id=? ORDER BY sequence",
                (world_id,),
            ).fetchall()
            version = len(rows)
            # Never extend a persisted chain that already fails verification.
            initial_state = json.loads(world[0])
            prior_hash = _digest({"world_id": world_id, "initial_state": initial_state})
            for expected_sequence, row in enumerate(rows, start=1):
                stored_event = json.loads(row[1])
                if stored_event.get("sequence") != expected_sequence:
                    return StoreResult(
                        StoreStatus.REJECTED, version, (),
                        (f"PERSISTED_SEQUENCE_GAP:{stored_event.get('event_id', 'UNKNOWN')}",),
                    )
                if stored_event.get("previous_hash") != prior_hash:
                    return StoreResult(
                        StoreStatus.REJECTED, version, (),
                        (f"PERSISTED_PREVIOUS_HASH_MISMATCH:{stored_event.get('event_id', 'UNKNOWN')}",),
                    )
                stored_body = dict(stored_event)
                stored_hash = stored_body.pop("event_hash", None)
                if _digest(stored_body) != stored_hash:
                    return StoreResult(
                        StoreStatus.REJECTED, version, (),
                        (f"PERSISTED_EVENT_HASH_MISMATCH:{stored_event.get('event_id', 'UNKNOWN')}",),
                    )
                prior_hash = stored_hash

            grouped_ids: dict[str, list[str]] = {}
            for row in rows:
                stored_event = json.loads(row[1])
                grouped_ids.setdefault(stored_event["transaction_id"], []).append(
                    stored_event["event_id"]
                )
            expected_index = {
                key: tuple(value) for key, value in grouped_ids.items()
            }
            index_rows = connection.execute(
                "SELECT transaction_id, event_ids_json FROM idempotency WHERE world_id=?",
                (world_id,),
            ).fetchall()
            actual_index = {
                row[0]: tuple(json.loads(row[1])) for row in index_rows
            }
            if expected_index != actual_index:
                return StoreResult(
                    StoreStatus.REJECTED, version, (),
                    ("PERSISTED_IDEMPOTENCY_INDEX_MISMATCH",),
                )

            prior = connection.execute(
                "SELECT transaction_id, event_ids_json FROM idempotency "
                "WHERE world_id=? AND idempotency_key=?",
                (world_id, idempotency_key),
            ).fetchone()
            if prior is not None:
                prior_ids = tuple(json.loads(prior[1]))
                requested_ids = tuple(event.event_id for event in events)
                if prior[0] == transaction_id and prior_ids == requested_ids:
                    stored = {
                        json.loads(row[1])["event_id"]: json.loads(row[1]) for row in rows
                    }
                    if all(
                        event.event_id in stored
                        and stored[event.event_id] == asdict(event)
                        for event in events
                    ):
                        return StoreResult(
                            StoreStatus.IDEMPOTENT_REPLAY, version, prior_ids, ()
                        )
                return StoreResult(
                    StoreStatus.REJECTED, version, (), ("IDEMPOTENCY_KEY_COLLISION",)
                )

            if version != expected_version:
                return StoreResult(StoreStatus.HOLD, version, (), ("WORLD_VERSION_CONFLICT",))
            if connection.execute(
                "SELECT 1 FROM idempotency WHERE world_id=? AND transaction_id=?",
                (world_id, transaction_id),
            ).fetchone():
                return StoreResult(
                    StoreStatus.REJECTED, version, (), ("TRANSACTION_ID_COLLISION",)
                )

            initial_state = json.loads(world[0])
            previous_hash = (
                json.loads(rows[-1][1])["event_hash"]
                if rows else _digest({"world_id": world_id, "initial_state": initial_state})
            )
            for offset, event in enumerate(events, start=1):
                if event.world_id != world_id or event.transaction_id != transaction_id:
                    return StoreResult(
                        StoreStatus.REJECTED, version, (),
                        ("EVENT_WORLD_OR_TRANSACTION_MISMATCH",),
                    )
                if event.sequence != expected_version + offset:
                    return StoreResult(
                        StoreStatus.REJECTED, version, (), ("EVENT_SEQUENCE_MISMATCH",)
                    )
                if event.previous_hash != previous_hash:
                    return StoreResult(
                        StoreStatus.REJECTED, version, (), ("EVENT_PREVIOUS_HASH_MISMATCH",)
                    )
                body = asdict(event)
                recorded_hash = body.pop("event_hash")
                if _digest(body) != recorded_hash:
                    return StoreResult(
                        StoreStatus.REJECTED, version, (), ("EVENT_HASH_MISMATCH",)
                    )
                previous_hash = recorded_hash

            for event in events:
                connection.execute(
                    "INSERT INTO events(world_id, sequence, event_id, transaction_id, event_json) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (world_id, event.sequence, event.event_id, transaction_id,
                     _canonical(asdict(event))),
                )
            event_ids = tuple(event.event_id for event in events)
            connection.execute(
                "INSERT INTO idempotency(world_id, idempotency_key, transaction_id, event_ids_json) "
                "VALUES (?, ?, ?, ?)",
                (world_id, idempotency_key, transaction_id, _canonical(event_ids)),
            )
            return StoreResult(StoreStatus.APPENDED, version + len(events), event_ids, ())

    def load_ledger(self, world_id: str) -> Mapping[str, Any] | None:
        with self._connection_scope() as connection:
            world = connection.execute(
                "SELECT initial_state_json FROM worlds WHERE world_id=?", (world_id,)
            ).fetchone()
            if world is None:
                return None
            rows = connection.execute(
                "SELECT event_json FROM events WHERE world_id=? ORDER BY sequence",
                (world_id,),
            ).fetchall()
            idempotency = connection.execute(
                "SELECT idempotency_key, transaction_id, event_ids_json "
                "FROM idempotency WHERE world_id=? ORDER BY idempotency_key",
                (world_id,),
            ).fetchall()
        return {
            "world_id": world_id,
            "initial_state": json.loads(world[0]),
            "events": [json.loads(row[0]) for row in rows],
            "idempotency": [
                {"key": row[0], "transaction_id": row[1], "event_ids": json.loads(row[2])}
                for row in idempotency
            ],
        }



    @staticmethod
    def _backup_manifest_for(ledger: Mapping[str, Any], schema_version: int) -> dict[str, Any]:
        events = ledger["events"]
        index = [
            {
                "key": item["key"],
                "transaction_id": item["transaction_id"],
                "event_ids": list(item["event_ids"]),
            }
            for item in ledger["idempotency"]
        ]
        manifest = {
            "format": "LIHUO_SQLITE_BACKUP_V1",
            "schema_version": schema_version,
            "world_id": ledger["world_id"],
            "event_count": len(events),
            "terminal_event_hash": (
                events[-1]["event_hash"]
                if events else _digest({
                    "world_id": ledger["world_id"],
                    "initial_state": ledger["initial_state"],
                })
            ),
            "initial_state_sha256": _digest(ledger["initial_state"]),
            "idempotency_index_sha256": _digest(index),
        }
        manifest["manifest_sha256"] = _digest(manifest)
        return manifest

    def create_backup(
        self, destination_path: str, world_id: str,
        signer: BackupSigner | None = None,
    ) -> tuple[bool, Mapping[str, Any] | None, tuple[str, ...]]:
        """Create and verify a single consistent snapshot before publication."""
        if not destination_path.strip():
            return False, None, ("BACKUP_PATH_REQUIRED",)
        if os.path.abspath(destination_path) == os.path.abspath(self.database_path):
            return False, None, ("BACKUP_PATH_EQUALS_SOURCE",)
        if os.path.exists(destination_path):
            return False, None, ("BACKUP_DESTINATION_ALREADY_EXISTS",)

        staging_path = None
        try:
            descriptor, staging_path = tempfile.mkstemp(
                prefix=".1111-backup-", suffix=".sqlite",
                dir=os.path.dirname(os.path.abspath(destination_path)),
            )
            os.close(descriptor)
            # SQLite's backup API captures one consistent source snapshot.
            with closing(self._connect()) as source, closing(
                sqlite3.connect(staging_path)
            ) as target:
                source.backup(target)
                target.commit()

            with closing(sqlite3.connect(staging_path)) as snapshot_connection:
                schema_errors = self._schema_validation_errors(snapshot_connection)
            if schema_errors:
                os.remove(staging_path)
                return False, None, tuple(
                    f"SOURCE_SCHEMA_INVALID:{error}" for error in schema_errors
                )
            snapshot = SQLiteLedgerStore(staging_path)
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
            connection = snapshot._connect()
            try:
                version_row = connection.execute(
                    "SELECT value FROM schema_meta WHERE key='schema_version'"
                ).fetchone()
            finally:
                connection.close()
            if version_row is None:
                os.remove(staging_path)
                return False, None, ("SCHEMA_VERSION_MISSING",)
            manifest = self._backup_manifest_for(ledger, int(version_row[0]))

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

            connection = snapshot._connect()
            try:
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS backup_manifest (
                        world_id TEXT PRIMARY KEY,
                        manifest_json TEXT NOT NULL
                    )
                """)
                connection.execute(
                    "INSERT INTO backup_manifest(world_id, manifest_json) VALUES (?, ?)",
                    (world_id, _canonical(manifest)),
                )
                connection.commit()
            finally:
                connection.close()
            # Seal sidecar state, then publish without overwriting a raced destination.
            self._seal_snapshot(staging_path)
            os.link(staging_path, destination_path)
            os.remove(staging_path)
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
    ) -> tuple["SQLiteLedgerStore | None", tuple[str, ...]]:
        """Stage a private snapshot, verify it, then atomically publish the restore."""
        if not backup_path.strip() or not destination_path.strip():
            return None, ("BACKUP_AND_DESTINATION_PATH_REQUIRED",)
        if not expected_world_id.strip():
            return None, ("EXPECTED_WORLD_ID_REQUIRED",)
        if os.path.abspath(backup_path) == os.path.abspath(destination_path):
            return None, ("RESTORE_PATH_EQUALS_BACKUP",)
        if os.path.exists(destination_path):
            return None, ("RESTORE_DESTINATION_ALREADY_EXISTS",)

        staging_path = None

        def reject(reason: str):
            if staging_path and os.path.exists(staging_path):
                os.remove(staging_path)
            return None, (reason,)

        try:
            descriptor, staging_path = tempfile.mkstemp(
                prefix=".1111-restore-", suffix=".sqlite",
                dir=os.path.dirname(os.path.abspath(destination_path)),
            )
            os.close(descriptor)
            # Copy first; all subsequent checks operate on this exact private snapshot.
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
            expected_manifest = cls._backup_manifest_for(
                ledger, cls.SCHEMA_VERSION
            )
            core_manifest = {
                key: value for key, value in manifest.items()
                if key != "authentication"
            }
            if core_manifest != expected_manifest:
                return reject("BACKUP_MANIFEST_CONTENT_MISMATCH")

            # Seal sidecar state, then publish without overwriting a raced destination.
            cls._seal_snapshot(staging_path)
            os.link(staging_path, destination_path)
            os.remove(staging_path)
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
            if os.path.exists(destination_path):
                os.remove(destination_path)
            return None, ("BACKUP_RESTORE_FAILED:" + type(exc).__name__,)

    def verify_and_replay(self, world_id: str) -> tuple[bool, Mapping[str, Any] | None, tuple[str, ...]]:
        with closing(self._connect()) as connection:
            schema_errors = self._schema_validation_errors(connection)
        if schema_errors:
            return False, None, tuple(
                f"SCHEMA_INVALID:{error}" for error in schema_errors
            )
        ledger = self.load_ledger(world_id)
        if ledger is None:
            return False, None, ("WORLD_NOT_FOUND",)
        previous_hash = _digest({
            "world_id": world_id, "initial_state": ledger["initial_state"]
        })
        projection = {
            entity: dict(attrs) for entity, attrs in ledger["initial_state"].items()
        }
        errors: list[str] = []
        grouped: dict[str, list[str]] = {}
        for event in ledger["events"]:
            grouped.setdefault(event["transaction_id"], []).append(event["event_id"])
        expected_index = {key: tuple(value) for key, value in grouped.items()}
        actual_index = {
            item["transaction_id"]: tuple(item["event_ids"])
            for item in ledger["idempotency"]
        }
        if expected_index != actual_index:
            errors.append("IDEMPOTENCY_INDEX_MISMATCH")
        for expected_sequence, event in enumerate(ledger["events"], start=1):
            if event["sequence"] != expected_sequence:
                errors.append(f"SEQUENCE_GAP:{event['event_id']}")
            if event["previous_hash"] != previous_hash:
                errors.append(f"PREVIOUS_HASH_MISMATCH:{event['event_id']}")
            body = dict(event)
            recorded_hash = body.pop("event_hash")
            if _digest(body) != recorded_hash:
                errors.append(f"EVENT_HASH_MISMATCH:{event['event_id']}")
            previous_hash = recorded_hash
            projection.setdefault(event["entity_id"], {})[event["attribute"]] = event["value"]
        return not errors, projection if not errors else None, tuple(errors)
