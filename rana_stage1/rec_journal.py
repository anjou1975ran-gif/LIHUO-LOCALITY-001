"""REC-L1 append-only local journal and conservative semantic validator.

This module does not authenticate actors, authorize recovery, establish trust,
provide anti-rollback, or enforce Provider-side effects. Mutations require an
injected audit adapter that appends through the SAME SQLite connection and
transaction supplied by the journal. No RanaCore private API is called here.
"""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Any, Protocol

from rec_l1 import (
    GENESIS_HASH, MAX_EVENT_BYTES, MAX_BUNDLE_BYTES, MAX_EVENTS,
    canonical_json_bytes, create_bundle, verify_event, verify_bundle,
)
from rec_semantic import SEMANTIC_VERSION, validate_snapshot


JOURNAL_SCHEMA_VERSION = "REC-JOURNAL/1"


class JournalError(RuntimeError):
    """Journal mutation or verification failed closed."""


class _AuditCursorView:
    """Narrow cursor facade; does not expose the underlying connection."""

    __slots__ = ("__cursor",)

    def __init__(self, cursor: sqlite3.Cursor):
        self.__cursor = cursor

    @property
    def rowcount(self) -> int:
        return self.__cursor.rowcount

    @property
    def lastrowid(self) -> int | None:
        return self.__cursor.lastrowid

    def fetchone(self):
        return self.__cursor.fetchone()

    def fetchall(self):
        return self.__cursor.fetchall()


class _AuditConnectionView:
    """Capability-limited view over the Journal-owned transaction connection."""

    __slots__ = ("__connection",)

    def __init__(self, connection: sqlite3.Connection):
        self.__connection = connection

    def execute(self, sql: str, parameters=()) -> _AuditCursorView:
        return _AuditCursorView(self.__connection.execute(sql, parameters))

    def executemany(self, sql: str, parameters) -> _AuditCursorView:
        return _AuditCursorView(self.__connection.executemany(sql, parameters))


class AuditCursor(Protocol):
    @property
    def rowcount(self) -> int: ...
    @property
    def lastrowid(self) -> int | None: ...
    def fetchone(self): ...
    def fetchall(self): ...


class AuditConnection(Protocol):
    def execute(self, sql: str, parameters=()) -> AuditCursor: ...
    def executemany(self, sql: str, parameters) -> AuditCursor: ...


class AuditAdapter(Protocol):
    def append(self, db: AuditConnection, record: dict[str, Any]) -> None:
        """Append through the limited view of the Journal-owned transaction."""
        ...


class RECJournal:
    def __init__(self, db_path: str | Path, *, audit_adapter: AuditAdapter | None = None,
                 audit_table: str = "audit"):
        raw_db_path = str(db_path)
        if raw_db_path == ":memory:":
            raise JournalError("IN_MEMORY_DATABASE_UNSUPPORTED: journal requires a persistent file")
        self.db_path = str(Path(raw_db_path).expanduser().resolve())
        if (type(audit_table) is not str
                or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", audit_table)
                or audit_table.startswith("sqlite_")
                or audit_table in {"rec_journal_meta", "rec_events", "rec_stream_heads"}):
            raise JournalError("AUDIT_TABLE_NAME_INVALID")
        self.audit_adapter = audit_adapter
        self.audit_table = audit_table
        db = sqlite3.connect(self.db_path, timeout=10, isolation_level=None)
        db.row_factory = sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA busy_timeout=10000")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA recursive_triggers=ON")
            journal_mode = db.execute("PRAGMA journal_mode=WAL").fetchone()[0]
            actual_pragmas = {
                "foreign_keys": db.execute("PRAGMA foreign_keys").fetchone()[0],
                "busy_timeout": db.execute("PRAGMA busy_timeout").fetchone()[0],
                "synchronous": db.execute("PRAGMA synchronous").fetchone()[0],
                "recursive_triggers": db.execute("PRAGMA recursive_triggers").fetchone()[0],
                "journal_mode": str(journal_mode).lower(),
            }
            expected_pragmas = {
                "foreign_keys": 1, "busy_timeout": 10000, "synchronous": 2,
                "recursive_triggers": 1, "journal_mode": "wal",
            }
            if actual_pragmas != expected_pragmas:
                raise JournalError(f"JOURNAL_BOOTSTRAP_PRAGMA_MISMATCH: {actual_pragmas}")
            db.execute("BEGIN IMMEDIATE")
            if str(db.execute("PRAGMA journal_mode").fetchone()[0]).lower() != "wal":
                raise JournalError("JOURNAL_MODE_CHANGED_DURING_BOOTSTRAP")
            expected_journal_tables = {
                "rec_journal_meta", "rec_stream_heads", "rec_events"
            }
            existing_journal_tables = {
                row[0] for row in db.execute(
                    """SELECT name FROM sqlite_master WHERE type='table'
                       AND name IN (?,?,?)""",
                    tuple(sorted(expected_journal_tables)),
                )
            }
            if existing_journal_tables and existing_journal_tables != expected_journal_tables:
                if "rec_journal_meta" in existing_journal_tables:
                    try:
                        prior_version = db.execute(
                            "SELECT meta_value FROM rec_journal_meta WHERE meta_key='schema_version'"
                        ).fetchone()
                    except sqlite3.DatabaseError as exc:
                        raise JournalError("JOURNAL_SCHEMA_INCOMPATIBLE: rec_journal_meta") from exc
                    if prior_version is None:
                        raise JournalError("JOURNAL_SCHEMA_VERSION_MISSING")
                raise JournalError("JOURNAL_SCHEMA_INCOMPLETE")
            has_prior_journal_schema = bool(existing_journal_tables)
            db.execute("""
                CREATE TABLE IF NOT EXISTS rec_journal_meta (
                  meta_key TEXT NOT NULL PRIMARY KEY,
                  meta_value TEXT NOT NULL
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS rec_stream_heads (
                  stream_id TEXT NOT NULL PRIMARY KEY,
                  last_sequence INTEGER NOT NULL CHECK(last_sequence >= 1),
                  head_hash TEXT NOT NULL CHECK(length(head_hash) = 64)
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS rec_events (
                  stream_id TEXT NOT NULL,
                  sequence INTEGER NOT NULL CHECK(sequence >= 1),
                  event_id TEXT NOT NULL,
                  event_type TEXT NOT NULL,
                  task_id TEXT NOT NULL,
                  segment_id TEXT,
                  event_hash TEXT NOT NULL CHECK(length(event_hash) = 64),
                  canonical_event BLOB NOT NULL,
                  PRIMARY KEY(stream_id, sequence),
                  UNIQUE(stream_id, event_id)
                )
            """)
            if not has_prior_journal_schema:
                db.execute("""
                    CREATE TRIGGER rec_events_no_duplicate_insert
                    BEFORE INSERT ON rec_events
                    WHEN EXISTS (
                      SELECT 1 FROM rec_events
                      WHERE rowid=NEW.rowid
                         OR (stream_id=NEW.stream_id
                             AND (sequence=NEW.sequence OR event_id=NEW.event_id))
                    )
                    BEGIN SELECT RAISE(ABORT, 'REC_EVENT_APPEND_ONLY'); END
                """)
                db.execute("""
                    CREATE TRIGGER rec_events_no_update
                    BEFORE UPDATE ON rec_events
                    BEGIN SELECT RAISE(ABORT, 'REC_EVENT_APPEND_ONLY'); END
                """)
                db.execute("""
                    CREATE TRIGGER rec_events_no_delete
                    BEFORE DELETE ON rec_events
                    BEGIN SELECT RAISE(ABORT, 'REC_EVENT_APPEND_ONLY'); END
                """)
            version = db.execute(
                "SELECT meta_value FROM rec_journal_meta WHERE meta_key='schema_version'"
            ).fetchone()
            if version is None:
                if has_prior_journal_schema:
                    raise JournalError("JOURNAL_SCHEMA_VERSION_MISSING")
                db.execute(
                    "INSERT INTO rec_journal_meta(meta_key,meta_value) VALUES('schema_version',?)",
                    (JOURNAL_SCHEMA_VERSION,),
                )
            elif version["meta_value"] != JOURNAL_SCHEMA_VERSION:
                raise JournalError("JOURNAL_SCHEMA_VERSION_UNSUPPORTED")
            self._validate_schema(db)
            if self.audit_adapter is not None:
                self._validate_audit_sink(db)
            db.commit()
        finally:
            if db.in_transaction:
                db.rollback()
            db.close()

    @staticmethod
    def _validate_schema(db: sqlite3.Connection) -> None:
        meta_rows = db.execute(
            "SELECT meta_key, meta_value FROM rec_journal_meta LIMIT 2"
        ).fetchall()
        if (len(meta_rows) != 1
                or type(meta_rows[0]["meta_key"]) is not str
                or meta_rows[0]["meta_key"] != "schema_version"
                or type(meta_rows[0]["meta_value"]) is not str):
            raise JournalError("JOURNAL_SCHEMA_METADATA_INVALID")
        if meta_rows[0]["meta_value"] != JOURNAL_SCHEMA_VERSION:
            raise JournalError("JOURNAL_SCHEMA_VERSION_UNSUPPORTED")
        expected_columns = {
            "rec_journal_meta": {"meta_key": "TEXT", "meta_value": "TEXT"},
            "rec_stream_heads": {"stream_id": "TEXT", "last_sequence": "INTEGER",
                                 "head_hash": "TEXT"},
            "rec_events": {"stream_id": "TEXT", "sequence": "INTEGER", "event_id": "TEXT",
                           "event_type": "TEXT", "task_id": "TEXT", "segment_id": "TEXT",
                           "event_hash": "TEXT", "canonical_event": "BLOB"},
        }
        required_not_null = {
            "rec_journal_meta": {"meta_key", "meta_value"},
            "rec_stream_heads": {"stream_id", "last_sequence", "head_hash"},
            "rec_events": {"stream_id", "sequence", "event_id", "event_type",
                           "task_id", "event_hash", "canonical_event"},
        }
        for table, expected in expected_columns.items():
            rows = db.execute(f"PRAGMA table_info({table})").fetchall()
            actual = {row["name"]: str(row["type"]).upper() for row in rows}
            not_null = {row["name"] for row in rows if row["notnull"]}
            if (any(actual.get(name) != kind for name, kind in expected.items())
                    or not required_not_null[table] <= not_null):
                raise JournalError(f"JOURNAL_SCHEMA_INCOMPATIBLE: {table}")
            if db.execute(f"PRAGMA foreign_key_list({table})").fetchone() is not None:
                raise JournalError(f"JOURNAL_SCHEMA_CONSTRAINT_INVALID: unexpected foreign key on {table}")
        def primary_key(table: str) -> tuple[str, ...]:
            rows = db.execute(f"PRAGMA table_info({table})").fetchall()
            return tuple(row["name"] for row in sorted(rows, key=lambda row: row["pk"])
                         if row["pk"])
        if (primary_key("rec_journal_meta") != ("meta_key",)
                or primary_key("rec_stream_heads") != ("stream_id",)
                or primary_key("rec_events") != ("stream_id", "sequence")):
            raise JournalError("JOURNAL_SCHEMA_CONSTRAINT_INVALID: primary key")
        expected_unique_indexes = {
            "rec_journal_meta": {("meta_key",)},
            "rec_stream_heads": {("stream_id",)},
            "rec_events": {("stream_id", "sequence"), ("stream_id", "event_id")},
        }
        for table, expected_indexes in expected_unique_indexes.items():
            index_rows = []
            for index in db.execute(f"PRAGMA index_list({table})"):
                index_rows.append(index)
                if len(index_rows) > len(expected_indexes):
                    raise JournalError(
                        f"JOURNAL_SCHEMA_CONSTRAINT_INVALID: unexpected index on {table}"
                    )
            unique_pairs = set()
            for index in index_rows:
                quoted = str(index["name"]).replace('"', '""')
                columns = tuple(row["name"] for row in db.execute(
                    f'PRAGMA index_info("{quoted}")'
                ).fetchall())
                if index["unique"]:
                    unique_pairs.add(columns)
            if (unique_pairs != expected_indexes
                    or len(index_rows) != len(expected_indexes)
                    or any(not index["unique"] or index["partial"] for index in index_rows)):
                raise JournalError(
                    f"JOURNAL_SCHEMA_CONSTRAINT_INVALID: unexpected or missing index on {table}"
                )
        expected_table_sql = {
            "rec_journal_meta": (
                "CREATETABLEREC_JOURNAL_META(META_KEYTEXTNOTNULLPRIMARYKEY,"
                "META_VALUETEXTNOTNULL)"
            ),
            "rec_stream_heads": (
                "CREATETABLEREC_STREAM_HEADS(STREAM_IDTEXTNOTNULLPRIMARYKEY,"
                "LAST_SEQUENCEINTEGERNOTNULLCHECK(LAST_SEQUENCE>=1),"
                "HEAD_HASHTEXTNOTNULLCHECK(LENGTH(HEAD_HASH)=64))"
            ),
            "rec_events": (
                "CREATETABLEREC_EVENTS(STREAM_IDTEXTNOTNULL,"
                "SEQUENCEINTEGERNOTNULLCHECK(SEQUENCE>=1),EVENT_IDTEXTNOTNULL,"
                "EVENT_TYPETEXTNOTNULL,TASK_IDTEXTNOTNULL,SEGMENT_IDTEXT,"
                "EVENT_HASHTEXTNOTNULLCHECK(LENGTH(EVENT_HASH)=64),"
                "CANONICAL_EVENTBLOBNOTNULL,PRIMARYKEY(STREAM_ID,SEQUENCE),"
                "UNIQUE(STREAM_ID,EVENT_ID))"
            ),
        }
        for table, expected_sql in expected_table_sql.items():
            row = db.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)
            ).fetchone()
            actual_sql = re.sub(r"\s+", "", row["sql"]).upper() if row else ""
            if actual_sql != expected_sql:
                raise JournalError(f"JOURNAL_SCHEMA_CONSTRAINT_INVALID: {table} definition")
        trigger_count = db.execute(
            """SELECT COUNT(*) FROM sqlite_master
               WHERE type='trigger' AND tbl_name IN
                 ('rec_journal_meta','rec_stream_heads','rec_events')"""
        ).fetchone()[0]
        if type(trigger_count) is not int or trigger_count != 3:
            raise JournalError("JOURNAL_SCHEMA_TRIGGER_INVALID: unexpected or missing Journal trigger")
        trigger_rows = db.execute(
            """SELECT name, tbl_name, sql FROM sqlite_master
               WHERE type='trigger' AND name IN
                 ('rec_events_no_duplicate_insert','rec_events_no_update','rec_events_no_delete')"""
        ).fetchall()
        triggers = {row["name"]: (row["tbl_name"], re.sub(r"\s+", "", row["sql"]).upper())
                    for row in trigger_rows}
        required_triggers = {
            "rec_events_no_duplicate_insert": (
                "CREATETRIGGERREC_EVENTS_NO_DUPLICATE_INSERTBEFOREINSERTONREC_EVENTS"
                "WHENEXISTS(SELECT1FROMREC_EVENTSWHEREROWID=NEW.ROWIDOR"
                "(STREAM_ID=NEW.STREAM_IDAND(SEQUENCE=NEW.SEQUENCE"
                "OREVENT_ID=NEW.EVENT_ID)))"
                "BEGINSELECTRAISE(ABORT,'REC_EVENT_APPEND_ONLY');END"
            ),
            "rec_events_no_update": (
                "CREATETRIGGERREC_EVENTS_NO_UPDATEBEFOREUPDATEONREC_EVENTS"
                "BEGINSELECTRAISE(ABORT,'REC_EVENT_APPEND_ONLY');END"
            ),
            "rec_events_no_delete": (
                "CREATETRIGGERREC_EVENTS_NO_DELETEBEFOREDELETEONREC_EVENTS"
                "BEGINSELECTRAISE(ABORT,'REC_EVENT_APPEND_ONLY');END"
            ),
        }
        if set(triggers) != set(required_triggers):
            raise JournalError("JOURNAL_SCHEMA_TRIGGER_INVALID: unexpected or missing Journal trigger")
        for name, expected_sql in required_triggers.items():
            if (triggers[name][0] != "rec_events" or triggers[name][1] != expected_sql):
                raise JournalError(f"JOURNAL_SCHEMA_TRIGGER_INVALID: {name}")

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.db_path, timeout=10, isolation_level=None)
        try:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA busy_timeout=10000")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA recursive_triggers=ON")
            actual = {
                "foreign_keys": db.execute("PRAGMA foreign_keys").fetchone()[0],
                "busy_timeout": db.execute("PRAGMA busy_timeout").fetchone()[0],
                "synchronous": db.execute("PRAGMA synchronous").fetchone()[0],
                "recursive_triggers": db.execute("PRAGMA recursive_triggers").fetchone()[0],
                "journal_mode": str(db.execute("PRAGMA journal_mode").fetchone()[0]).lower(),
            }
            expected = {"foreign_keys": 1, "busy_timeout": 10000,
                        "synchronous": 2, "recursive_triggers": 1, "journal_mode": "wal"}
            if actual != expected:
                raise JournalError(f"JOURNAL_PRAGMA_MISMATCH: {actual}")
            return db
        except Exception:
            db.close()
            raise

    def _validate_audit_sink(self, db: sqlite3.Connection) -> None:
        row = db.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
            (self.audit_table,),
        ).fetchone()
        if row is None:
            raise JournalError("AUDIT_TABLE_NOT_FOUND")
        definition = row["sql"]
        if (type(definition) is not str
                or not re.match(r"^CREATE\s+TABLE\b", definition, re.IGNORECASE)):
            raise JournalError("AUDIT_TABLE_MUST_BE_ORDINARY_TABLE")
        triggers = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='trigger' AND tbl_name=? LIMIT 1",
            (self.audit_table,),
        ).fetchone()
        if triggers is not None:
            raise JournalError("AUDIT_TABLE_TRIGGERS_UNSUPPORTED")
        if db.execute(f'PRAGMA foreign_key_list("{self.audit_table}")').fetchone() is not None:
            raise JournalError("AUDIT_TABLE_FOREIGN_KEYS_UNSUPPORTED")
        if re.search(r"\bWITHOUT\s+ROWID\b", definition, re.IGNORECASE):
            raise JournalError("AUDIT_TABLE_ROWID_REQUIRED")
        audit_columns = db.execute(f'PRAGMA table_info("{self.audit_table}")').fetchall()
        column_types = {row["name"]: str(row["type"]).upper() for row in audit_columns}
        not_null = {row["name"] for row in audit_columns if row["notnull"]}
        required_audit_columns = {
            "action": "TEXT", "subject_id": "TEXT",
            "outcome": "TEXT", "detail_json": "TEXT",
        }
        if (any(column_types.get(name) != kind
                for name, kind in required_audit_columns.items())
                or not set(required_audit_columns) <= not_null
                or any(name.lower() in {"rowid", "_rowid_", "oid"} for name in column_types)):
            raise JournalError("AUDIT_TABLE_SCHEMA_INCOMPATIBLE")

    @staticmethod
    def _decode_event_row(row: sqlite3.Row) -> dict[str, Any]:
        stored_size = row["canonical_event_bytes"]
        if type(stored_size) is not int:
            raise JournalError("STORED_EVENT_BYTE_LENGTH_INVALID")
        if stored_size > MAX_EVENT_BYTES:
            raise JournalError("STORED_EVENT_EXCEEDS_MAX_EVENT_BYTES")
        stored_blob = row["canonical_event"]
        if type(stored_blob) is not bytes:
            raise JournalError("STORED_EVENT_BLOB_TYPE_INVALID")
        if len(stored_blob) != stored_size:
            raise JournalError("STORED_EVENT_BYTE_LENGTH_MISMATCH")
        if (type(row["stream_id"]) is not str
                or type(row["sequence"]) is not int
                or type(row["event_id"]) is not str
                or type(row["event_type"]) is not str
                or type(row["task_id"]) is not str
                or (row["segment_id"] is not None and type(row["segment_id"]) is not str)
                or type(row["event_hash"]) is not str):
            raise JournalError("STORED_EVENT_METADATA_TYPE_INVALID")
        raw_event = stored_blob
        event = json.loads(raw_event.decode("utf-8"))
        if canonical_json_bytes(event, max_bytes=MAX_EVENT_BYTES) != raw_event:
            raise JournalError("NON_CANONICAL_STORED_EVENT")
        if (event["stream_id"] != row["stream_id"]
                or event["sequence"] != row["sequence"]
                or event["event_id"] != row["event_id"]
                or event["event_type"] != row["event_type"]
                or event["task_id"] != row["task_id"]
                or event["segment_id"] != row["segment_id"]):
            raise JournalError("STORED_EVENT_METADATA_MISMATCH")
        if verify_event(event) != row["event_hash"]:
            raise JournalError("STORED_EVENT_HASH_COLUMN_MISMATCH")
        return event

    def _verify_committed_prefix(self, db: sqlite3.Connection, stream_id: str,
                                 head: sqlite3.Row) -> None:
        if (type(head["last_sequence"]) is not int or head["last_sequence"] < 1
                or type(head["head_hash"]) is not str
                or not re.fullmatch(r"[0-9a-f]{64}", head["head_hash"])):
            raise JournalError("HEAD_TABLE_METADATA_INVALID")
        expected_sequence = 1
        previous_hash = GENESIS_HASH
        row_count = 0
        cursor = db.execute(
            """SELECT stream_id, sequence, event_id, event_type, task_id, segment_id,
                      event_hash,
                      CASE WHEN length(CAST(canonical_event AS BLOB)) <= ?
                           THEN canonical_event ELSE NULL END AS canonical_event,
                      length(CAST(canonical_event AS BLOB)) AS canonical_event_bytes
               FROM rec_events WHERE stream_id=? ORDER BY sequence""",
            (MAX_EVENT_BYTES, stream_id),
        )
        for row in cursor:
            event = self._decode_event_row(row)
            if event["stream_id"] != stream_id or event["sequence"] != expected_sequence:
                raise JournalError("JOURNAL_GAP_OR_TRUNCATION")
            if event["previous_event_hash"] != previous_hash:
                raise JournalError("JOURNAL_CHAIN_BROKEN")
            previous_hash = event["event_hash"]
            expected_sequence += 1
            row_count += 1
        if row_count != head["last_sequence"] or previous_hash != head["head_hash"]:
            raise JournalError("HEAD_TABLE_MISMATCH: committed prefix differs from stream head")

    def append(self, event: dict[str, Any]) -> dict[str, Any]:
        if self.audit_adapter is None:
            raise JournalError("AUDIT_ADAPTER_UNAVAILABLE: mutation denied")
        try:
            # Freeze the caller's mutable object into canonical bytes first, then
            # validate and use only the parsed snapshot for all persisted fields.
            canonical = canonical_json_bytes(event, max_bytes=MAX_EVENT_BYTES)
            event = json.loads(canonical.decode("utf-8"))
            event_hash = verify_event(event)
            db = self._connect()
            try:
                db.execute("BEGIN IMMEDIATE")
                if str(db.execute("PRAGMA journal_mode").fetchone()[0]).lower() != "wal":
                    raise JournalError("JOURNAL_MODE_CHANGED_AFTER_CONNECT")
                self._validate_schema(db)
                head = db.execute(
                    "SELECT last_sequence, head_hash FROM rec_stream_heads WHERE stream_id=?",
                    (event["stream_id"],),
                ).fetchone()
                if head is None:
                    orphan_count = db.execute(
                        "SELECT COUNT(*) FROM rec_events WHERE stream_id=?",
                        (event["stream_id"],),
                    ).fetchone()[0]
                    if orphan_count:
                        raise JournalError("HEAD_TABLE_MISMATCH: events exist without a stream head")
                    expected_sequence, expected_hash = 1, GENESIS_HASH
                else:
                    # Verify the committed prefix directly in this writer transaction.
                    # Do not route append through Bundle export limits (MAX_EVENTS/MAX_BUNDLE_BYTES).
                    self._verify_committed_prefix(db, event["stream_id"], head)
                    expected_sequence = head["last_sequence"] + 1
                    expected_hash = head["head_hash"]
                if event["sequence"] != expected_sequence:
                    raise JournalError("SEQUENCE_CONFLICT: expected next sequence")
                if event["previous_event_hash"] != expected_hash:
                    raise JournalError("HEAD_CONFLICT: previous hash is not current head")

                if self.audit_adapter is not None:
                    self._validate_audit_sink(db)
                    # SQLite's authorizer does not expose the OR REPLACE conflict
                    # policy as a DELETE action. With recursive triggers enabled,
                    # this TEMP guard turns replacement deletes into an abort.
                    db.execute(
                        f'''CREATE TEMP TRIGGER rec_journal_deny_audit_replace
                            BEFORE DELETE ON main."{self.audit_table}"
                            BEGIN SELECT RAISE(ABORT, 'AUDIT_SINK_APPEND_ONLY'); END'''
                    )
                db.execute(
                    """INSERT INTO rec_events(
                         stream_id,sequence,event_id,event_type,task_id,segment_id,event_hash,canonical_event
                       ) VALUES(?,?,?,?,?,?,?,?)""",
                    (event["stream_id"], event["sequence"], event["event_id"],
                     event["event_type"], event["task_id"], event["segment_id"],
                     event_hash, canonical),
                )
                db.execute(
                    """INSERT INTO rec_stream_heads(stream_id,last_sequence,head_hash)
                       VALUES(?,?,?)
                       ON CONFLICT(stream_id) DO UPDATE SET
                         last_sequence=excluded.last_sequence, head_hash=excluded.head_hash""",
                    (event["stream_id"], event["sequence"], event_hash),
                )
                audit_record = {
                    "action": "REC_L1_EVENT_APPEND",
                    "subject_id": event["event_id"],
                    "outcome": "RECORDED",
                    "stream_id": event["stream_id"],
                    "sequence": event["sequence"],
                    "event_hash": event_hash,
                }
                # Preserve an immutable expected record; never let the injected
                # adapter rewrite the Journal's verification target.
                expected_audit_record = dict(audit_record)
                adapter_record = dict(expected_audit_record)
                # Prevent an adapter from committing, rolling back, or replacing
                # the transaction boundary while its audit write is in progress.
                adapter_active = {"value": True}
                transaction_actions = {sqlite3.SQLITE_TRANSACTION}
                if hasattr(sqlite3, "SQLITE_SAVEPOINT"):
                    transaction_actions.add(sqlite3.SQLITE_SAVEPOINT)
                adapter_forbidden_actions = {
                    getattr(sqlite3, name) for name in (
                        "SQLITE_CREATE_INDEX", "SQLITE_CREATE_TABLE",
                        "SQLITE_CREATE_TEMP_INDEX", "SQLITE_CREATE_TEMP_TABLE",
                        "SQLITE_CREATE_TEMP_TRIGGER", "SQLITE_CREATE_TEMP_VIEW",
                        "SQLITE_CREATE_TRIGGER", "SQLITE_CREATE_VIEW",
                        "SQLITE_DROP_INDEX", "SQLITE_DROP_TABLE",
                        "SQLITE_DROP_TEMP_INDEX", "SQLITE_DROP_TEMP_TABLE",
                        "SQLITE_DROP_TEMP_TRIGGER", "SQLITE_DROP_TEMP_VIEW",
                        "SQLITE_DROP_TRIGGER", "SQLITE_DROP_VIEW",
                        "SQLITE_ALTER_TABLE", "SQLITE_ATTACH", "SQLITE_DETACH",
                        "SQLITE_CREATE_VTABLE", "SQLITE_DROP_VTABLE",
                        "SQLITE_ANALYZE", "SQLITE_REINDEX", "SQLITE_PRAGMA",
                    ) if hasattr(sqlite3, name)
                }
                protected_journal_tables = {
                    "rec_journal_meta", "rec_events", "rec_stream_heads"
                }
                def deny_adapter_transaction_control(action, arg1, arg2, database, trigger):
                    if not adapter_active["value"]:
                        return sqlite3.SQLITE_OK
                    if action in transaction_actions or action in adapter_forbidden_actions:
                        return sqlite3.SQLITE_DENY
                    if action == sqlite3.SQLITE_INSERT:
                        # Permit only a direct INSERT into the declared ordinary
                        # audit sink in main; trigger-originated or attached-db
                        # writes are outside this narrow adapter contract.
                        if (arg1 in protected_journal_tables or arg1 != self.audit_table
                                or database != "main" or trigger is not None):
                            return sqlite3.SQLITE_DENY
                    elif action in {sqlite3.SQLITE_UPDATE, sqlite3.SQLITE_DELETE}:
                        return sqlite3.SQLITE_DENY
                    elif action in {getattr(sqlite3, "SQLITE_READ", -1),
                                    getattr(sqlite3, "SQLITE_SELECT", -2)}:
                        return sqlite3.SQLITE_DENY
                    return sqlite3.SQLITE_OK

                audit_changes_before = db.total_changes
                db.set_authorizer(deny_adapter_transaction_control)
                try:
                    self.audit_adapter.append(_AuditConnectionView(db), adapter_record)
                finally:
                    adapter_active["value"] = False
                    db.set_authorizer(None)
                db.execute("DROP TRIGGER temp.rec_journal_deny_audit_replace")
                if db.total_changes - audit_changes_before != 1:
                    raise JournalError("AUDIT_ADAPTER_MUST_APPEND_EXACTLY_ONE_ROW")
                if not db.in_transaction:
                    raise JournalError("AUDIT_ADAPTER_BROKE_TRANSACTION")
                inserted_rowid = db.execute("SELECT last_insert_rowid()").fetchone()[0]
                if type(inserted_rowid) is not int or inserted_rowid < 1:
                    raise JournalError("AUDIT_ADAPTER_ROW_ID_UNAVAILABLE")
                stored_audit = db.execute(
                    f'''SELECT action, subject_id, outcome, detail_json
                        FROM main."{self.audit_table}" WHERE rowid=?''',
                    (inserted_rowid,),
                ).fetchone()
                expected_detail = canonical_json_bytes(expected_audit_record).decode("utf-8")
                if (stored_audit is None
                        or type(stored_audit["action"]) is not str
                        or type(stored_audit["subject_id"]) is not str
                        or type(stored_audit["outcome"]) is not str
                        or type(stored_audit["detail_json"]) is not str
                        or stored_audit["action"] != expected_audit_record["action"]
                        or stored_audit["subject_id"] != expected_audit_record["subject_id"]
                        or stored_audit["outcome"] != expected_audit_record["outcome"]
                        or stored_audit["detail_json"] != expected_detail):
                    raise JournalError("AUDIT_ADAPTER_RECORD_MISMATCH")
                db.commit()
                return {"status": "APPENDED", "stream_id": event["stream_id"],
                        "sequence": event["sequence"], "event_hash": event_hash}
            except Exception:
                if db.in_transaction:
                    db.rollback()
                raise
            finally:
                db.close()
        except JournalError:
            raise
        except Exception as exc:
            raise JournalError(f"JOURNAL_MUTATION_FAILED: {type(exc).__name__}: {exc}") from exc

    def read_bundle(self, stream_id: str, *, first_sequence: int = 1,
                    last_sequence: int | None = None) -> dict[str, Any]:
        if type(stream_id) is not str or not stream_id:
            raise JournalError("stream_id must be an exact non-empty string")
        if type(first_sequence) is not int or first_sequence < 1:
            raise JournalError("first_sequence must be a positive integer")
        db = self._connect()
        try:
            db.execute("BEGIN")
            if str(db.execute("PRAGMA journal_mode").fetchone()[0]).lower() != "wal":
                raise JournalError("JOURNAL_MODE_CHANGED_AFTER_CONNECT")
            self._validate_schema(db)
            head = db.execute(
                "SELECT last_sequence, head_hash FROM rec_stream_heads WHERE stream_id=?", (stream_id,)
            ).fetchone()
            if head is None:
                orphan_count = db.execute(
                    "SELECT COUNT(*) FROM rec_events WHERE stream_id=?", (stream_id,)
                ).fetchone()[0]
                if orphan_count:
                    raise JournalError("HEAD_TABLE_MISMATCH: events exist without a stream head")
                raise JournalError("STREAM_NOT_FOUND")
            if (type(head["last_sequence"]) is not int or head["last_sequence"] < 1
                    or type(head["head_hash"]) is not str
                    or not re.fullmatch(r"[0-9a-f]{64}", head["head_hash"])):
                raise JournalError("HEAD_TABLE_METADATA_INVALID")
            stream_bounds = db.execute(
                """SELECT COUNT(*) AS event_count, MIN(sequence) AS first_sequence,
                          MAX(sequence) AS last_sequence
                   FROM rec_events WHERE stream_id=?""",
                (stream_id,),
            ).fetchone()
            if (stream_bounds["event_count"] != head["last_sequence"]
                    or stream_bounds["first_sequence"] != 1
                    or stream_bounds["last_sequence"] != head["last_sequence"]):
                raise JournalError("HEAD_TABLE_MISMATCH: stream rows do not match persisted head")
            end = head["last_sequence"] if last_sequence is None else last_sequence
            if type(end) is not int or end < first_sequence or end > head["last_sequence"]:
                raise JournalError("INVALID_SEQUENCE_RANGE")
            expected_count = end - first_sequence + 1
            range_bounds = db.execute(
                """SELECT COUNT(*) AS event_count,
                          COALESCE(SUM(length(CAST(canonical_event AS BLOB))), 0) AS canonical_bytes,
                          COALESCE(MAX(length(CAST(canonical_event AS BLOB))), 0) AS max_event_bytes
                   FROM rec_events WHERE stream_id=? AND sequence BETWEEN ? AND ?""",
                (stream_id, first_sequence, end),
            ).fetchone()
            if type(range_bounds["event_count"]) is not int or range_bounds["event_count"] != expected_count:
                raise JournalError("JOURNAL_GAP_OR_TRUNCATION")
            if range_bounds["event_count"] > MAX_EVENTS:
                raise JournalError("JOURNAL_READ_RANGE_EXCEEDS_MAX_EVENTS")
            if (type(range_bounds["max_event_bytes"]) is not int
                    or range_bounds["max_event_bytes"] > MAX_EVENT_BYTES):
                raise JournalError("JOURNAL_READ_EVENT_TOO_LARGE")
            if (type(range_bounds["canonical_bytes"]) is not int
                    or range_bounds["canonical_bytes"] > MAX_BUNDLE_BYTES):
                raise JournalError("JOURNAL_READ_BUNDLE_TOO_LARGE")
            rows = db.execute(
                """SELECT stream_id, sequence, event_id, event_type, task_id, segment_id,
                          event_hash,
                          CASE WHEN length(CAST(canonical_event AS BLOB)) <= ?
                               THEN canonical_event ELSE NULL END AS canonical_event,
                          length(CAST(canonical_event AS BLOB)) AS canonical_event_bytes
                   FROM rec_events WHERE stream_id=? AND sequence BETWEEN ? AND ? ORDER BY sequence""",
                (MAX_EVENT_BYTES, stream_id, first_sequence, end),
            ).fetchall()
            predecessor = None
            if first_sequence > 1:
                predecessor = db.execute(
                    """SELECT stream_id, sequence, event_id, event_type, task_id, segment_id,
                              event_hash,
                              CASE WHEN length(CAST(canonical_event AS BLOB)) <= ?
                                   THEN canonical_event ELSE NULL END AS canonical_event,
                              length(CAST(canonical_event AS BLOB)) AS canonical_event_bytes
                       FROM rec_events WHERE stream_id=? AND sequence=?""",
                    (MAX_EVENT_BYTES, stream_id, first_sequence - 1),
                ).fetchone()
        finally:
            db.close()
        if len(rows) != end - first_sequence + 1:
            raise JournalError("JOURNAL_GAP_OR_TRUNCATION")
        if first_sequence > 1 and predecessor is None:
            raise JournalError("JOURNAL_GAP_OR_TRUNCATION: missing predecessor event")
        try:
            predecessor_event = self._decode_event_row(predecessor) if predecessor is not None else None
            events = [self._decode_event_row(row) for row in rows]
            if predecessor_event is not None and (
                    events[0]["previous_event_hash"] != predecessor_event["event_hash"]):
                raise JournalError("PARTIAL_BUNDLE_PREDECESSOR_MISMATCH")
            bundle = create_bundle(events)
            verified = verify_bundle(bundle)
        except JournalError:
            raise
        except Exception as exc:
            raise JournalError(f"JOURNAL_READ_INVALID: {type(exc).__name__}: {exc}") from exc
        if end == head["last_sequence"]:
            if verified["head_hash"] != head["head_hash"]:
                raise JournalError("HEAD_TABLE_MISMATCH")
        return bundle

    def verify_stream(self, stream_id: str) -> dict[str, Any]:
        if type(stream_id) is not str or not stream_id:
            raise JournalError("stream_id must be an exact non-empty string")
        db = self._connect()
        try:
            db.execute("BEGIN")
            if str(db.execute("PRAGMA journal_mode").fetchone()[0]).lower() != "wal":
                raise JournalError("JOURNAL_MODE_CHANGED_AFTER_CONNECT")
            self._validate_schema(db)
            head = db.execute(
                "SELECT last_sequence, head_hash FROM rec_stream_heads WHERE stream_id=?",
                (stream_id,),
            ).fetchone()
            if head is None:
                orphan_count = db.execute(
                    "SELECT COUNT(*) FROM rec_events WHERE stream_id=?", (stream_id,)
                ).fetchone()[0]
                if orphan_count:
                    raise JournalError("HEAD_TABLE_MISMATCH: events exist without a stream head")
                raise JournalError("STREAM_NOT_FOUND")
            self._verify_committed_prefix(db, stream_id, head)
            return {
                "status": "STRUCTURE_VALID_HASH_CHAIN_VALID",
                "stream_id": stream_id,
                "first_sequence": 1,
                "last_sequence": head["last_sequence"],
                "event_count": head["last_sequence"],
                "head_hash": head["head_hash"],
                "genesis_anchored": True,
                "trusted": False,
                "authorized": False,
                "safe_to_resume": False,
            }
        except JournalError:
            raise
        except Exception as exc:
            raise JournalError(f"JOURNAL_VERIFY_INVALID: {type(exc).__name__}: {exc}") from exc
        finally:
            db.close()


