"""SQLite-backed append-only event store prototype.

This is a durable storage primitive, not yet wired into WorldRuntime.commit.
It accepts already-constructed WorldEvent batches and independently checks
sequence, world identity, transaction identity, and the SHA-256 chain before
an atomic SQLite commit.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
import hashlib
import json
import sqlite3
from typing import Any, Mapping, Sequence

from world_runtime import WorldEvent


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
        with self._connect() as connection:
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

    def initialize_world(
        self, world_id: str, initial_state: Mapping[str, Mapping[str, Any]] | None = None
    ) -> StoreResult:
        if not world_id.strip():
            return StoreResult(StoreStatus.REJECTED, 0, (), ("WORLD_ID_REQUIRED",))
        state = {key: dict(value) for key, value in (initial_state or {}).items()}
        payload = _canonical(state)
        with self._connect() as connection:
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

        with self._connect() as connection:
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
        with self._connect() as connection:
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

    def verify_and_replay(self, world_id: str) -> tuple[bool, Mapping[str, Any] | None, tuple[str, ...]]:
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
