import json
import os
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from rec_l1 import (
    create_event, GENESIS_HASH, MAX_EVENT_BYTES, verify_event,
    verify_bundle, canonical_json_bytes,
)
from rec_journal import JournalError, RECJournal, JOURNAL_SCHEMA_VERSION
from rec_semantic import (
    validate_snapshot, SEMANTIC_VERSION, MAX_SNAPSHOT_STRING_BYTES, MAX_SNAPSHOT_NODES,
    _validate_exact_snapshot_tree, _group_runs_by_task, _bounded_utf8_length,
)


class TestAuditAdapter:
    def __init__(self, fail=False):
        self.fail = fail

    def append(self, db, record):
        db.execute("INSERT INTO test_audit_sink(action,subject_id,outcome,detail_json) VALUES(?,?,?,?)",
                   (record["action"], record["subject_id"], record["outcome"],
                    json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))))
        if self.fail:
            raise RuntimeError("injected audit failure")


def restore_event_update_trigger(db):
    db.execute("""CREATE TRIGGER rec_events_no_update
        BEFORE UPDATE ON rec_events
        BEGIN SELECT RAISE(ABORT, 'REC_EVENT_APPEND_ONLY'); END""")


class MutatingAuditRecordAdapter:
    def append(self, db, record):
        record["subject_id"] = "forged-subject"
        db.execute("INSERT INTO test_audit_sink(action,subject_id,outcome,detail_json) VALUES(?,?,?,?)",
                   (record["action"], record["subject_id"], record["outcome"],
                    json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))))


class CommitAttemptAdapter:
    def append(self, db, record):
        db.execute("INSERT INTO test_audit_sink(action,subject_id,outcome,detail_json) VALUES(?,?,?,?)",
                   (record["action"], record["subject_id"], record["outcome"],
                    json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))))
        db.commit()


class NoopAuditAdapter:
    def append(self, db, record):
        return None


class PartialPayloadAuditAdapter:
    def append(self, db, record):
        db.execute(
            "INSERT INTO test_audit_sink(action,subject_id,outcome) VALUES(?,?,?)",
            (record["action"], record["subject_id"], record["outcome"]),
        )


class MultiInsertAuditAdapter:
    def append(self, db, record):
        for _ in range(2):
            db.execute("INSERT INTO test_audit_sink(action,subject_id,outcome,detail_json) VALUES(?,?,?,?)",
                       (record["action"], record["subject_id"], record["outcome"],
                        json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))))


class JournalTamperAdapter:
    def append(self, db, record):
        db.execute("UPDATE rec_stream_heads SET head_hash=? WHERE stream_id=?",
                   ("f" * 64, record["stream_id"]))


class JournalSchemaTamperAdapter:
    def append(self, db, record):
        db.execute("DROP TRIGGER rec_events_no_update")


class AuthorizerDisableAdapter:
    def append(self, db, record):
        db.set_authorizer(None)


class RecursiveTriggersDisableAdapter:
    def append(self, db, record):
        db.execute("PRAGMA recursive_triggers=OFF")


class JournalMetaTamperAdapter:
    def append(self, db, record):
        db.execute(
            "UPDATE rec_journal_meta SET meta_value='REC-JOURNAL/999' WHERE meta_key='schema_version'"
        )


class AuditUpdateAdapter:
    def append(self, db, record):
        db.execute("UPDATE test_audit_sink SET outcome='ALTERED' WHERE audit_id=1")


class AuditDeleteAdapter:
    def append(self, db, record):
        db.execute("DELETE FROM test_audit_sink WHERE audit_id=1")


class AuditReplaceAdapter:
    def append(self, db, record):
        db.execute(
            "INSERT OR REPLACE INTO test_audit_sink(audit_id,action,subject_id,outcome) "
            "VALUES(1,'REPLACED','forged','ALTERED')"
        )


class AuditUpsertAdapter:
    def append(self, db, record):
        db.execute(
            "INSERT INTO test_audit_sink(audit_id,action,subject_id,outcome) "
            "VALUES(1,'UPSERT','forged','ALTERED') "
            "ON CONFLICT(audit_id) DO UPDATE SET outcome='ALTERED'"
        )


class AuditOtherTableAdapter:
    def append(self, db, record):
        db.execute("INSERT INTO other_table(value) VALUES('unauthorized')")


class AuditReadAdapter:
    def append(self, db, record):
        db.execute("SELECT value FROM other_table").fetchall()


class JournalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "journal.sqlite3"
        with sqlite3.connect(self.path) as db:
            db.execute("""CREATE TABLE test_audit_sink (
                audit_id INTEGER PRIMARY KEY, action TEXT NOT NULL,
                subject_id TEXT NOT NULL, outcome TEXT NOT NULL,
                detail_json TEXT NOT NULL DEFAULT '{}')""")
            db.execute("CREATE TABLE other_table(value TEXT NOT NULL)")
        self.adapter = TestAuditAdapter()
        self.journal = RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=self.adapter)

    def tearDown(self):
        self.temp.cleanup()

    def event(self, sequence=1, previous=GENESIS_HASH, event_id=None):
        return create_event(
            stream_id="stream-1", sequence=sequence,
            event_id=event_id or f"event-{sequence}",
            event_type="TASK_CREATED", occurred_at_ms=1766000000000 + sequence,
            task_id="task-1", payload={"sequence": sequence},
            previous_event_hash=previous,
        )

    def test_append_read_verify_and_reopen(self):
        first = self.event()
        result = self.journal.append(first)
        self.assertEqual(result["status"], "APPENDED")
        with sqlite3.connect(self.path) as db:
            stored_record = json.loads(db.execute(
                "SELECT detail_json FROM test_audit_sink"
            ).fetchone()[0])
        self.assertEqual(stored_record, {
            "action": "REC_L1_EVENT_APPEND",
            "subject_id": first["event_id"],
            "outcome": "RECORDED",
            "stream_id": first["stream_id"],
            "sequence": first["sequence"],
            "event_hash": verify_event(first),
        })
        bundle = self.journal.read_bundle("stream-1")
        self.assertEqual(bundle["first_sequence"], 1)
        self.assertEqual(bundle["last_sequence"], 1)
        self.assertEqual(self.journal.verify_stream("stream-1")["safe_to_resume"], False)
        reopened = RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=self.adapter)
        self.assertEqual(reopened.verify_stream("stream-1")["status"],
                         "STRUCTURE_VALID_HASH_CHAIN_VALID")

    def test_mutation_fails_closed_without_audit_adapter(self):
        unbound = RECJournal(Path(self.temp.name) / "unbound.sqlite3")
        with self.assertRaisesRegex(JournalError, "AUDIT_ADAPTER_UNAVAILABLE"):
            unbound.append(self.event())

    def test_audit_failure_rolls_back_event_and_head(self):
        failing = RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=TestAuditAdapter(fail=True))
        with self.assertRaisesRegex(JournalError, "JOURNAL_MUTATION_FAILED"):
            failing.append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_stream_heads").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 0)

    def test_adapter_must_persist_the_complete_audit_record(self):
        guarded = RECJournal(self.path, audit_table="test_audit_sink",
                             audit_adapter=PartialPayloadAuditAdapter())
        with self.assertRaisesRegex(JournalError, "AUDIT_ADAPTER_RECORD_MISMATCH"):
            guarded.append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_stream_heads").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 0)

    def test_adapter_cannot_mutate_expected_audit_record(self):
        guarded = RECJournal(self.path, audit_table="test_audit_sink",
                             audit_adapter=MutatingAuditRecordAdapter())
        with self.assertRaisesRegex(JournalError, "AUDIT_ADAPTER_RECORD_MISMATCH"):
            guarded.append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_stream_heads").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 0)

    def test_noop_audit_adapter_cannot_commit_unlogged_event(self):
        guarded = RECJournal(self.path, audit_table="test_audit_sink",
                             audit_adapter=NoopAuditAdapter())
        with self.assertRaisesRegex(JournalError, "AUDIT_ADAPTER_MUST_APPEND_EXACTLY_ONE_ROW"):
            guarded.append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_stream_heads").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 0)

    def test_multirow_audit_adapter_is_rejected_atomically(self):
        guarded = RECJournal(self.path, audit_table="test_audit_sink",
                             audit_adapter=MultiInsertAuditAdapter())
        with self.assertRaisesRegex(JournalError, "AUDIT_ADAPTER_MUST_APPEND_EXACTLY_ONE_ROW"):
            guarded.append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_stream_heads").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 0)

    def test_adapter_cannot_commit_outside_journal_transaction(self):
        guarded = RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=CommitAttemptAdapter())
        with self.assertRaises(JournalError):
            guarded.append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_stream_heads").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 0)

    def test_adapter_cannot_disable_recursive_trigger_guard(self):
        guarded = RECJournal(self.path, audit_table="test_audit_sink",
                             audit_adapter=RecursiveTriggersDisableAdapter())
        with self.assertRaises(JournalError):
            guarded.append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 0)

    def test_adapter_cannot_disable_journal_authorizer(self):
        guarded = RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=AuthorizerDisableAdapter())
        with self.assertRaises(JournalError):
            guarded.append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_stream_heads").fetchone()[0], 0)

    def test_adapter_cannot_read_unrelated_tables(self):
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO other_table(value) VALUES('secret')")
        with self.assertRaises(JournalError):
            RECJournal(self.path, audit_table="test_audit_sink",
                       audit_adapter=AuditReadAdapter()).append(self.event())

    def test_audit_sink_without_detail_json_is_rejected(self):
        path = Path(self.temp.name) / "missing-detail.sqlite3"
        with sqlite3.connect(path) as db:
            db.execute("""CREATE TABLE audit (
                audit_id INTEGER PRIMARY KEY, action TEXT NOT NULL,
                subject_id TEXT NOT NULL, outcome TEXT NOT NULL)""")
        with self.assertRaisesRegex(JournalError, "AUDIT_TABLE_SCHEMA_INCOMPATIBLE"):
            RECJournal(path, audit_table="audit", audit_adapter=self.adapter)
        with sqlite3.connect(path) as db:
            self.assertIsNone(db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='rec_events'"
            ).fetchone())

    def test_audit_sink_without_rowid_is_rejected(self):
        path = Path(self.temp.name) / "without-rowid.sqlite3"
        with sqlite3.connect(path) as db:
            db.execute("""CREATE TABLE audit (
                action TEXT NOT NULL, subject_id TEXT NOT NULL,
                outcome TEXT NOT NULL, detail_json TEXT NOT NULL,
                PRIMARY KEY(action,subject_id)) WITHOUT ROWID""")
        with self.assertRaisesRegex(JournalError, "AUDIT_TABLE_ROWID_REQUIRED"):
            RECJournal(path, audit_table="audit", audit_adapter=self.adapter)

    def test_audit_sink_with_trigger_is_rejected_before_adapter_use(self):
        with sqlite3.connect(self.path) as db:
            db.execute("""CREATE TRIGGER test_audit_sink_side_effect
                          AFTER INSERT ON test_audit_sink
                          BEGIN INSERT INTO other_table(value) VALUES('triggered'); END""")
        with self.assertRaisesRegex(JournalError, "AUDIT_TABLE_TRIGGERS_UNSUPPORTED"):
            RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=self.adapter)
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM other_table").fetchone()[0], 0)

    def test_audit_sink_trigger_added_after_init_is_rejected_atomically(self):
        with sqlite3.connect(self.path) as db:
            db.execute("""CREATE TRIGGER late_audit_sink_side_effect
                          AFTER INSERT ON test_audit_sink
                          BEGIN INSERT INTO other_table(value) VALUES('late-trigger'); END""")
        with self.assertRaisesRegex(JournalError, "AUDIT_TABLE_TRIGGERS_UNSUPPORTED"):
            self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_stream_heads").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM other_table").fetchone()[0], 0)

    def test_virtual_table_cannot_be_used_as_audit_sink(self):
        virtual_path = Path(self.temp.name) / "virtual.sqlite3"
        with sqlite3.connect(virtual_path) as db:
            try:
                db.execute("CREATE VIRTUAL TABLE audit USING fts5(action, subject_id, outcome)")
            except sqlite3.OperationalError:
                self.skipTest("SQLite FTS5 module unavailable")
        with self.assertRaisesRegex(JournalError, "AUDIT_TABLE_MUST_BE_ORDINARY_TABLE"):
            RECJournal(virtual_path, audit_table="audit", audit_adapter=self.adapter)

    def test_adapter_can_only_append_to_declared_audit_sink(self):
        with self.assertRaises(JournalError):
            RECJournal(self.path, audit_table="test_audit_sink",
                       audit_adapter=AuditOtherTableAdapter()).append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM other_table").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)

    def test_adapter_cannot_update_existing_audit_rows(self):
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO test_audit_sink(audit_id,action,subject_id,outcome) VALUES(1,'A','S','RECORDED')")
        with self.assertRaises(JournalError):
            RECJournal(self.path, audit_table="test_audit_sink",
                       audit_adapter=AuditUpdateAdapter()).append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT outcome FROM test_audit_sink").fetchone()[0], "RECORDED")

    def test_adapter_cannot_delete_existing_audit_rows(self):
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO test_audit_sink(audit_id,action,subject_id,outcome) VALUES(1,'A','S','RECORDED')")
        with self.assertRaises(JournalError):
            RECJournal(self.path, audit_table="test_audit_sink",
                       audit_adapter=AuditDeleteAdapter()).append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 1)

    def test_adapter_cannot_replace_existing_audit_rows(self):
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO test_audit_sink(audit_id,action,subject_id,outcome) VALUES(1,'A','S','RECORDED')")
        with self.assertRaises(JournalError):
            RECJournal(self.path, audit_table="test_audit_sink",
                       audit_adapter=AuditReplaceAdapter()).append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute(
                "SELECT action,subject_id,outcome FROM test_audit_sink WHERE audit_id=1"
            ).fetchone(), ("A", "S", "RECORDED"))
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)

    def test_adapter_cannot_upsert_existing_audit_rows(self):
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO test_audit_sink(audit_id,action,subject_id,outcome) VALUES(1,'A','S','RECORDED')")
        with self.assertRaises(JournalError):
            RECJournal(self.path, audit_table="test_audit_sink",
                       audit_adapter=AuditUpsertAdapter()).append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute(
                "SELECT action,subject_id,outcome FROM test_audit_sink WHERE audit_id=1"
            ).fetchone(), ("A", "S", "RECORDED"))
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)

    def test_adapter_cannot_mutate_journal_head(self):
        guarded = RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=JournalTamperAdapter())
        with self.assertRaises(JournalError):
            guarded.append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_stream_heads").fetchone()[0], 0)

    def test_adapter_cannot_mutate_journal_schema_metadata(self):
        guarded = RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=JournalMetaTamperAdapter())
        with self.assertRaises(JournalError):
            guarded.append(self.event())
        with sqlite3.connect(self.path) as db:
            version = db.execute(
                "SELECT meta_value FROM rec_journal_meta WHERE meta_key='schema_version'"
            ).fetchone()[0]
            self.assertEqual(version, JOURNAL_SCHEMA_VERSION)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)

    def test_adapter_cannot_change_journal_schema(self):
        guarded = RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=JournalSchemaTamperAdapter())
        with self.assertRaises(JournalError):
            guarded.append(self.event())
        with sqlite3.connect(self.path) as db:
            trigger = db.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='trigger' AND name='rec_events_no_update'"
            ).fetchone()[0]
            self.assertEqual(trigger, 1)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)

    def test_replaced_noop_append_only_trigger_is_rejected(self):
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_update")
            db.execute("""CREATE TRIGGER rec_events_no_update
                BEFORE UPDATE ON rec_events WHEN 0
                BEGIN SELECT RAISE(ABORT, 'REC_EVENT_APPEND_ONLY'); END""")
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_TRIGGER_INVALID"):
            RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=self.adapter)

    def test_unexpected_foreign_key_on_journal_table_is_rejected(self):
        path = Path(self.temp.name) / "foreign-key-schema.sqlite3"
        with sqlite3.connect(path) as db:
            db.execute("""CREATE TABLE rec_journal_meta (
                meta_key TEXT NOT NULL PRIMARY KEY, meta_value TEXT NOT NULL)""")
            db.execute(
                "INSERT INTO rec_journal_meta VALUES('schema_version',?)",
                (JOURNAL_SCHEMA_VERSION,),
            )
            db.execute("""CREATE TABLE rec_stream_heads (
                stream_id TEXT NOT NULL PRIMARY KEY,
                last_sequence INTEGER NOT NULL CHECK(last_sequence >= 1),
                head_hash TEXT NOT NULL CHECK(length(head_hash) = 64),
                FOREIGN KEY(stream_id) REFERENCES rec_journal_meta(meta_key))""")
            db.execute("""CREATE TABLE rec_events (
                stream_id TEXT NOT NULL, sequence INTEGER NOT NULL CHECK(sequence >= 1),
                event_id TEXT NOT NULL, event_type TEXT NOT NULL, task_id TEXT NOT NULL,
                segment_id TEXT, event_hash TEXT NOT NULL CHECK(length(event_hash) = 64),
                canonical_event BLOB NOT NULL, PRIMARY KEY(stream_id, sequence),
                UNIQUE(stream_id, event_id))""")
        with self.assertRaisesRegex(JournalError, "unexpected foreign key"):
            RECJournal(path, audit_table="test_audit_sink", audit_adapter=self.adapter)

    def test_unexpected_unique_index_on_journal_table_is_rejected(self):
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE UNIQUE INDEX extra_head_hash ON rec_stream_heads(head_hash)")
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_CONSTRAINT_INVALID"):
            RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=self.adapter)

    def test_unexpected_nonunique_index_on_journal_table_is_rejected(self):
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE INDEX extra_event_task ON rec_events(task_id)")
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_CONSTRAINT_INVALID"):
            RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=self.adapter)

    def test_schema_drift_after_init_blocks_append_atomically(self):
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE INDEX late_event_task ON rec_events(task_id)")
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_CONSTRAINT_INVALID"):
            self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_stream_heads").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 0)

    def test_schema_drift_after_init_blocks_read(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE INDEX late_event_task ON rec_events(task_id)")
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_CONSTRAINT_INVALID"):
            self.journal.verify_stream("stream-1")

    def test_schema_version_drift_after_init_blocks_append_atomically(self):
        with sqlite3.connect(self.path) as db:
            db.execute(
                "UPDATE rec_journal_meta SET meta_value='REC-JOURNAL/999' WHERE meta_key='schema_version'"
            )
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_VERSION_UNSUPPORTED"):
            self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_stream_heads").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 0)

    def test_schema_version_drift_after_init_blocks_read(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            db.execute(
                "UPDATE rec_journal_meta SET meta_value='REC-JOURNAL/999' WHERE meta_key='schema_version'"
            )
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_VERSION_UNSUPPORTED"):
            self.journal.verify_stream("stream-1")

    def test_extra_journal_metadata_key_is_rejected(self):
        with sqlite3.connect(self.path) as db:
            db.execute(
                "INSERT INTO rec_journal_meta(meta_key,meta_value) VALUES('unexpected','value')"
            )
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_METADATA_INVALID"):
            self.journal.verify_stream("stream-1")

    def test_missing_append_only_trigger_on_existing_store_is_rejected(self):
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_delete")
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_TRIGGER_INVALID"):
            RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=self.adapter)
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='trigger' AND name='rec_events_no_delete'"
            ).fetchone()[0], 0)

    def test_unexpected_trigger_on_journal_table_is_rejected(self):
        with sqlite3.connect(self.path) as db:
            db.execute("""CREATE TRIGGER rec_events_extra AFTER INSERT ON rec_events
                BEGIN UPDATE rec_stream_heads SET head_hash='0' WHERE stream_id=NEW.stream_id; END""")
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_TRIGGER_INVALID"):
            RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=self.adapter)

    def test_versioned_schema_without_required_primary_keys_is_rejected(self):
        path = Path(self.temp.name) / "weak-schema.sqlite3"
        with sqlite3.connect(path) as db:
            db.execute("CREATE TABLE rec_journal_meta(meta_key TEXT NOT NULL, meta_value TEXT NOT NULL)")
            db.execute(
                "INSERT INTO rec_journal_meta VALUES('schema_version',?)",
                (JOURNAL_SCHEMA_VERSION,),
            )
            db.execute("""CREATE TABLE rec_stream_heads(
                stream_id TEXT NOT NULL, last_sequence INTEGER NOT NULL,
                head_hash TEXT NOT NULL)""")
            db.execute("""CREATE TABLE rec_events(
                stream_id TEXT NOT NULL, sequence INTEGER NOT NULL, event_id TEXT NOT NULL,
                event_type TEXT NOT NULL, task_id TEXT NOT NULL, segment_id TEXT,
                event_hash TEXT NOT NULL, canonical_event BLOB NOT NULL)""")
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_CONSTRAINT_INVALID"):
            RECJournal(path, audit_table="test_audit_sink", audit_adapter=self.adapter)
        with sqlite3.connect(path) as db:
            trigger_count = db.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='trigger'"
            ).fetchone()[0]
            self.assertEqual(trigger_count, 0)

    def test_sqlite_durability_pragmas_and_schema_version_are_explicit(self):
        db = self.journal._connect()
        try:
            self.assertEqual(db.execute("PRAGMA foreign_keys").fetchone()[0], 1)
            self.assertEqual(db.execute("PRAGMA busy_timeout").fetchone()[0], 10000)
            self.assertEqual(db.execute("PRAGMA synchronous").fetchone()[0], 2)
            self.assertEqual(db.execute("PRAGMA recursive_triggers").fetchone()[0], 1)
            self.assertEqual(db.execute("PRAGMA journal_mode").fetchone()[0].lower(), "wal")
            version = db.execute(
                "SELECT meta_value FROM rec_journal_meta WHERE meta_key='schema_version'"
            ).fetchone()[0]
            self.assertEqual(version, JOURNAL_SCHEMA_VERSION)
        finally:
            db.close()

    def test_append_rechecks_wal_after_connect_before_mutation(self):
        original_connect = self.journal._connect

        def connect_then_switch_mode():
            prepared = original_connect()
            prepared.close()
            external = sqlite3.connect(self.path)
            try:
                mode = external.execute("PRAGMA journal_mode=DELETE").fetchone()[0]
                self.assertEqual(str(mode).lower(), "delete")
            finally:
                external.close()
            db = sqlite3.connect(self.path, timeout=10, isolation_level=None)
            db.row_factory = sqlite3.Row
            return db

        with patch.object(self.journal, "_connect", side_effect=connect_then_switch_mode):
            with self.assertRaisesRegex(JournalError, "JOURNAL_MODE_CHANGED_AFTER_CONNECT"):
                self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 0)

    def test_read_rechecks_wal_after_connect_before_read_transaction(self):
        self.journal.append(self.event())
        original_connect = self.journal._connect

        def connect_then_switch_mode():
            prepared = original_connect()
            prepared.close()
            external = sqlite3.connect(self.path)
            try:
                mode = external.execute("PRAGMA journal_mode=DELETE").fetchone()[0]
                self.assertEqual(str(mode).lower(), "delete")
            finally:
                external.close()
            db = sqlite3.connect(self.path, timeout=10, isolation_level=None)
            db.row_factory = sqlite3.Row
            return db

        with patch.object(self.journal, "_connect", side_effect=connect_then_switch_mode):
            with self.assertRaisesRegex(JournalError, "JOURNAL_MODE_CHANGED_AFTER_CONNECT"):
                self.journal.read_bundle("stream-1")

    def test_verify_stream_rechecks_wal_after_connect_before_read_transaction(self):
        self.journal.append(self.event())
        original_connect = self.journal._connect

        def connect_then_switch_mode():
            prepared = original_connect()
            prepared.close()
            external = sqlite3.connect(self.path)
            try:
                mode = external.execute("PRAGMA journal_mode=DELETE").fetchone()[0]
                self.assertEqual(str(mode).lower(), "delete")
            finally:
                external.close()
            db = sqlite3.connect(self.path, timeout=10, isolation_level=None)
            db.row_factory = sqlite3.Row
            return db

        with patch.object(self.journal, "_connect", side_effect=connect_then_switch_mode):
            with self.assertRaisesRegex(JournalError, "JOURNAL_MODE_CHANGED_AFTER_CONNECT"):
                self.journal.verify_stream("stream-1")

    def test_unknown_journal_schema_version_is_rejected(self):
        with sqlite3.connect(self.path) as db:
            db.execute(
                "UPDATE rec_journal_meta SET meta_value='REC-JOURNAL/999' WHERE meta_key='schema_version'"
            )
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_VERSION_UNSUPPORTED"):
            RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=self.adapter)

    def test_existing_partial_journal_without_schema_version_is_rejected_atomically(self):
        partial_path = Path(self.temp.name) / "partial.sqlite3"
        with sqlite3.connect(partial_path) as db:
            db.execute("""CREATE TABLE rec_journal_meta (
                meta_key TEXT PRIMARY KEY, meta_value TEXT NOT NULL)""")
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_VERSION_MISSING"):
            RECJournal(partial_path, audit_table="test_audit_sink", audit_adapter=self.adapter)
        with sqlite3.connect(partial_path) as db:
            tables = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )}
            self.assertEqual(tables, {"rec_journal_meta"})

    def test_legacy_incompatible_journal_schema_is_rejected(self):
        legacy_path = Path(self.temp.name) / "legacy.sqlite3"
        with sqlite3.connect(legacy_path) as db:
            db.execute("""CREATE TABLE rec_journal_meta (
                meta_key TEXT PRIMARY KEY, meta_value TEXT NOT NULL)""")
            db.execute(
                "INSERT INTO rec_journal_meta(meta_key,meta_value) VALUES('schema_version',?)",
                (JOURNAL_SCHEMA_VERSION,),
            )
            db.execute("""CREATE TABLE rec_stream_heads (
                stream_id TEXT PRIMARY KEY, last_sequence INTEGER NOT NULL,
                head_hash TEXT NOT NULL)""")
            db.execute("""CREATE TABLE rec_events (
                stream_id TEXT, sequence INTEGER, event_id TEXT,
                event_hash TEXT, canonical_event BLOB)""")
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_INCOMPATIBLE"):
            RECJournal(legacy_path, audit_table="test_audit_sink", audit_adapter=self.adapter)
        with sqlite3.connect(legacy_path) as db:
            tables = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )}
            self.assertEqual(tables, {"rec_journal_meta", "rec_stream_heads", "rec_events"})

    def test_existing_versioned_partial_journal_schema_is_rejected(self):
        partial_path = Path(self.temp.name) / "versioned-partial.sqlite3"
        with sqlite3.connect(partial_path) as db:
            db.execute("""CREATE TABLE rec_journal_meta (
                meta_key TEXT PRIMARY KEY, meta_value TEXT NOT NULL)""")
            db.execute(
                "INSERT INTO rec_journal_meta(meta_key,meta_value) VALUES('schema_version',?)",
                (JOURNAL_SCHEMA_VERSION,),
            )
        with self.assertRaisesRegex(JournalError, "JOURNAL_SCHEMA_INCOMPLETE"):
            RECJournal(partial_path, audit_table="test_audit_sink", audit_adapter=self.adapter)
        with sqlite3.connect(partial_path) as db:
            tables = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )}
            self.assertEqual(tables, {"rec_journal_meta"})

    def test_audit_table_name_cannot_target_journal_or_sqlite_tables(self):
        for name in ("rec_events", "rec_stream_heads", "rec_journal_meta", "sqlite_master", "bad-name"):
            with self.subTest(name=name):
                with self.assertRaisesRegex(JournalError, "AUDIT_TABLE_NAME_INVALID"):
                    RECJournal(self.path, audit_table=name, audit_adapter=self.adapter)

    def test_audit_sink_with_trigger_is_rejected_at_initialization(self):
        path = Path(self.temp.name) / "triggered-audit.sqlite3"
        with sqlite3.connect(path) as db:
            db.execute("""CREATE TABLE test_audit_sink (
                audit_id INTEGER PRIMARY KEY, action TEXT NOT NULL,
                subject_id TEXT NOT NULL, outcome TEXT NOT NULL)""")
            db.execute("""CREATE TRIGGER audit_side_effect AFTER INSERT ON test_audit_sink
                BEGIN SELECT 1; END""")
        with self.assertRaisesRegex(JournalError, "AUDIT_TABLE_TRIGGERS_UNSUPPORTED"):
            RECJournal(path, audit_table="test_audit_sink", audit_adapter=self.adapter)

    def test_audit_sink_with_foreign_key_is_rejected_at_initialization(self):
        path = Path(self.temp.name) / "foreign-key-audit.sqlite3"
        with sqlite3.connect(path) as db:
            db.execute("CREATE TABLE principals(id TEXT PRIMARY KEY)")
            db.execute("""CREATE TABLE test_audit_sink (
                audit_id INTEGER PRIMARY KEY, action TEXT NOT NULL,
                subject_id TEXT NOT NULL REFERENCES principals(id),
                outcome TEXT NOT NULL)""")
        with self.assertRaisesRegex(JournalError, "AUDIT_TABLE_FOREIGN_KEYS_UNSUPPORTED"):
            RECJournal(path, audit_table="test_audit_sink", audit_adapter=self.adapter)

    def test_missing_audit_table_is_rejected(self):
        path = Path(self.temp.name) / "missing-audit.sqlite3"
        with self.assertRaisesRegex(JournalError, "AUDIT_TABLE_NOT_FOUND"):
            RECJournal(path, audit_table="absent_audit", audit_adapter=self.adapter)
        with sqlite3.connect(path) as db:
            self.assertEqual(db.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='rec_journal_meta'"
            ).fetchone()[0], 0)

    def test_relative_database_path_is_pinned_to_absolute_location(self):
        original_cwd = os.getcwd()
        try:
            os.chdir(self.temp.name)
            with sqlite3.connect("relative.sqlite3") as db:
                db.execute("""CREATE TABLE test_audit_sink (
                    audit_id INTEGER PRIMARY KEY, action TEXT NOT NULL,
                    subject_id TEXT NOT NULL, outcome TEXT NOT NULL,
                    detail_json TEXT NOT NULL DEFAULT '{}')""")
            journal = RECJournal("relative.sqlite3", audit_table="test_audit_sink", audit_adapter=self.adapter)
            expected = str((Path(self.temp.name) / "relative.sqlite3").resolve())
            self.assertEqual(journal.db_path, expected)
            os.chdir(original_cwd)
            self.assertEqual(journal.append(self.event())["status"], "APPENDED")
            self.assertEqual(journal.verify_stream("stream-1")["last_sequence"], 1)
        finally:
            os.chdir(original_cwd)

    def test_in_memory_database_is_rejected(self):
        with self.assertRaisesRegex(JournalError, "IN_MEMORY_DATABASE_UNSUPPORTED"):
            RECJournal(":memory:", audit_table="test_audit_sink", audit_adapter=self.adapter)

    def test_partial_bundle_is_not_genesis_anchored(self):
        first = self.event()
        self.journal.append(first)
        second = self.event(sequence=2, previous=verify_event(first))
        self.journal.append(second)
        partial = self.journal.read_bundle("stream-1", first_sequence=2, last_sequence=2)
        verified = verify_bundle(partial)
        self.assertFalse(verified["genesis_anchored"])
        self.assertEqual(verified["first_sequence"], 2)
        self.assertFalse(verified["safe_to_resume"])

    def test_partial_bundle_checks_persisted_predecessor_hash(self):
        first = self.event()
        self.journal.append(first)
        second = self.event(sequence=2, previous=verify_event(first))
        self.journal.append(second)
        forged = self.event(sequence=2, previous="f" * 64)
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_update")
            db.execute(
                """UPDATE rec_events SET event_hash=?, canonical_event=?
                   WHERE stream_id=? AND sequence=2""",
                (verify_event(forged), canonical_json_bytes(forged), "stream-1"),
            )
            restore_event_update_trigger(db)
        with self.assertRaisesRegex(JournalError, "PARTIAL_BUNDLE_PREDECESSOR_MISMATCH"):
            self.journal.read_bundle("stream-1", first_sequence=2, last_sequence=2)

    def test_partial_range_ending_at_head_checks_persisted_head_hash(self):
        first = self.event()
        self.journal.append(first)
        second = self.event(sequence=2, previous=verify_event(first))
        self.journal.append(second)
        with sqlite3.connect(self.path) as db:
            db.execute("UPDATE rec_stream_heads SET head_hash=? WHERE stream_id=?",
                       ("f" * 64, "stream-1"))
        with self.assertRaisesRegex(JournalError, "HEAD_TABLE_MISMATCH"):
            self.journal.read_bundle("stream-1", first_sequence=2, last_sequence=2)

    def test_read_bundle_rejects_non_integer_stream_head(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            db.execute("PRAGMA ignore_check_constraints=ON")
            db.execute("UPDATE rec_stream_heads SET last_sequence=1.5 WHERE stream_id='stream-1'")
        with self.assertRaisesRegex(JournalError, "HEAD_TABLE_METADATA_INVALID"):
            self.journal.read_bundle("stream-1", first_sequence=1, last_sequence=1)

    def test_verify_stream_does_not_construct_bounded_bundle(self):
        self.journal.append(self.event())
        with patch("rec_journal.create_bundle", side_effect=AssertionError("Bundle export path used")):
            result = self.journal.verify_stream("stream-1")
        self.assertEqual(result["status"], "STRUCTURE_VALID_HASH_CHAIN_VALID")
        self.assertEqual(result["event_count"], 1)
        self.assertFalse(result["safe_to_resume"])

    def test_append_prefix_verification_does_not_construct_bounded_bundle(self):
        first = self.event()
        self.journal.append(first)
        second = self.event(sequence=2, previous=verify_event(first))
        with patch("rec_journal.create_bundle", side_effect=AssertionError("Bundle export path used")):
            result = self.journal.append(second)
            verified = self.journal.verify_stream("stream-1")
        self.assertEqual(result["status"], "APPENDED")
        self.assertEqual(verified["last_sequence"], 2)

    def test_append_uses_frozen_canonical_snapshot_if_caller_mutates_original(self):
        original = self.event()
        original_task_id = original["task_id"]
        original_verify = verify_event

        def verify_then_mutate(candidate):
            digest = original_verify(candidate)
            original["task_id"] = "mutated-after-snapshot"
            return digest

        with patch("rec_journal.verify_event", side_effect=verify_then_mutate):
            result = self.journal.append(original)
        self.assertEqual(result["status"], "APPENDED")
        bundle = self.journal.read_bundle("stream-1")
        self.assertEqual(bundle["events"][0]["task_id"], original_task_id)
        self.assertEqual(self.journal.verify_stream("stream-1")["status"],
                         "STRUCTURE_VALID_HASH_CHAIN_VALID")

    def test_append_rejects_corrupt_historical_chain(self):
        first = self.event()
        self.journal.append(first)
        second = self.event(sequence=2, previous=verify_event(first))
        self.journal.append(second)
        forged_first = create_event(
            stream_id="stream-1", sequence=1, event_id="event-1",
            event_type="TASK_CREATED", occurred_at_ms=1766000000001,
            task_id="task-1", payload={"tampered": True},
            previous_event_hash=GENESIS_HASH,
        )
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_update")
            db.execute(
                """UPDATE rec_events SET event_hash=?, canonical_event=?
                   WHERE stream_id=? AND sequence=1""",
                (verify_event(forged_first), canonical_json_bytes(forged_first), "stream-1"),
            )
            restore_event_update_trigger(db)
        third = self.event(sequence=3, previous=verify_event(second))
        with self.assertRaises(JournalError):
            self.journal.append(third)
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 2)

    def test_read_rejects_orphan_events_without_stream_head(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            db.execute("DELETE FROM rec_stream_heads WHERE stream_id='stream-1'")
        with self.assertRaisesRegex(JournalError, "HEAD_TABLE_MISMATCH"):
            self.journal.read_bundle("stream-1")

    def test_read_rejects_event_tail_beyond_rolled_back_head(self):
        first = self.event()
        self.journal.append(first)
        second = self.event(sequence=2, previous=verify_event(first))
        self.journal.append(second)
        with sqlite3.connect(self.path) as db:
            db.execute(
                "UPDATE rec_stream_heads SET last_sequence=1,head_hash=? WHERE stream_id='stream-1'",
                (verify_event(first),),
            )
        with self.assertRaisesRegex(JournalError, "HEAD_TABLE_MISMATCH"):
            self.journal.read_bundle("stream-1")
        with self.assertRaisesRegex(JournalError, "HEAD_TABLE_MISMATCH"):
            self.journal.read_bundle("stream-1", first_sequence=1, last_sequence=1)
        with self.assertRaisesRegex(JournalError, "HEAD_TABLE_MISMATCH"):
            self.journal.verify_stream("stream-1")

    def test_append_rejects_orphan_events_without_stream_head(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            db.execute("DELETE FROM rec_stream_heads WHERE stream_id='stream-1'")
        with self.assertRaisesRegex(JournalError, "HEAD_TABLE_MISMATCH"):
            self.journal.append(self.event())

    def test_verify_rejects_zero_sequence_stream_head(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            db.execute("PRAGMA ignore_check_constraints=ON")
            db.execute(
                "UPDATE rec_stream_heads SET last_sequence=0, head_hash=? WHERE stream_id=?",
                (GENESIS_HASH, "stream-1"),
            )
        with self.assertRaisesRegex(JournalError, "HEAD_TABLE_METADATA_INVALID"):
            self.journal.verify_stream("stream-1")

    def test_append_rejects_corrupt_stream_head(self):
        first = self.event()
        self.journal.append(first)
        with sqlite3.connect(self.path) as db:
            db.execute("UPDATE rec_stream_heads SET head_hash=? WHERE stream_id=?",
                       ("1" * 64, "stream-1"))
        with self.assertRaisesRegex(JournalError, "HEAD_TABLE_MISMATCH"):
            self.journal.append(self.event(sequence=2, previous="1" * 64))

    def test_noncanonical_stored_event_bytes_are_rejected(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_update")
            raw = db.execute("SELECT canonical_event FROM rec_events WHERE sequence=1").fetchone()[0]
            db.execute("UPDATE rec_events SET canonical_event=? WHERE sequence=1",
                       (b" " + bytes(raw),))
            restore_event_update_trigger(db)
        with self.assertRaisesRegex(JournalError, "NON_CANONICAL_STORED_EVENT"):
            self.journal.verify_stream("stream-1")

    def test_sequence_conflict_and_hash_head_conflict(self):
        self.journal.append(self.event())
        with self.assertRaisesRegex(JournalError, "SEQUENCE_CONFLICT"):
            self.journal.append(self.event(sequence=3, previous="1" * 64))
        with self.assertRaisesRegex(JournalError, "HEAD_CONFLICT"):
            self.journal.append(self.event(sequence=2, previous="1" * 64))

    def test_external_insert_or_replace_cannot_delete_existing_event_with_recursive_triggers_off(self):
        original = self.event()
        self.journal.append(original)
        original_hash = verify_event(original)
        sequence_conflict = create_event(
            stream_id="stream-1", sequence=1, event_id="forged-event",
            event_type="TASK_CREATED", occurred_at_ms=1766000000002,
            task_id="task-1", payload={"forged": "sequence"},
            previous_event_hash=GENESIS_HASH,
        )
        event_id_conflict = create_event(
            stream_id="stream-1", sequence=2, event_id=original["event_id"],
            event_type="TASK_CREATED", occurred_at_ms=1766000000003,
            task_id="task-1", payload={"forged": "event_id"},
            previous_event_hash=original_hash,
        )
        rowid_conflict = create_event(
            stream_id="stream-2", sequence=1, event_id="forged-rowid",
            event_type="TASK_CREATED", occurred_at_ms=1766000000004,
            task_id="task-2", payload={"forged": "rowid"},
            previous_event_hash=GENESIS_HASH,
        )
        with sqlite3.connect(self.path) as db:
            db.execute("PRAGMA recursive_triggers=OFF")
            existing_rowid = db.execute(
                "SELECT rowid FROM rec_events WHERE stream_id='stream-1' AND sequence=1"
            ).fetchone()[0]
            for forged in (sequence_conflict, event_id_conflict):
                with self.assertRaisesRegex(sqlite3.IntegrityError, "REC_EVENT_APPEND_ONLY"):
                    db.execute(
                        """INSERT OR REPLACE INTO rec_events(
                            stream_id,sequence,event_id,event_type,task_id,segment_id,event_hash,canonical_event
                        ) VALUES(?,?,?,?,?,?,?,?)""",
                        (forged["stream_id"], forged["sequence"], forged["event_id"],
                         forged["event_type"], forged["task_id"], forged["segment_id"],
                         verify_event(forged), canonical_json_bytes(forged)),
                    )
            with self.assertRaisesRegex(sqlite3.IntegrityError, "REC_EVENT_APPEND_ONLY"):
                db.execute(
                    """INSERT OR REPLACE INTO rec_events(
                        rowid,stream_id,sequence,event_id,event_type,task_id,segment_id,event_hash,canonical_event
                    ) VALUES(?,?,?,?,?,?,?,?,?)""",
                    (existing_rowid, rowid_conflict["stream_id"], rowid_conflict["sequence"],
                     rowid_conflict["event_id"], rowid_conflict["event_type"], rowid_conflict["task_id"],
                     rowid_conflict["segment_id"], verify_event(rowid_conflict),
                     canonical_json_bytes(rowid_conflict)),
                )
        with sqlite3.connect(self.path) as db:
            row = db.execute(
                "SELECT event_id,event_hash FROM rec_events WHERE stream_id='stream-1' AND sequence=1"
            ).fetchone()
            self.assertEqual(row, (original["event_id"], original_hash))
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 1)
        self.assertEqual(self.journal.verify_stream("stream-1")["last_sequence"], 1)

    def test_event_rows_are_append_only(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE rec_events SET event_id='changed' WHERE sequence=1")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("DELETE FROM rec_events WHERE sequence=1")

    def test_persisted_event_identity_columns_are_verified_on_read(self):
        original = self.event()
        self.journal.append(original)
        forged = create_event(
            stream_id="stream-1", sequence=1, event_id="different-event-id",
            event_type="TASK_CREATED", occurred_at_ms=1766000000001,
            task_id="task-1", payload={"sequence": 1},
            previous_event_hash=GENESIS_HASH,
        )
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_update")
            db.execute(
                """UPDATE rec_events SET event_hash=?, canonical_event=?
                   WHERE stream_id=? AND sequence=1""",
                (verify_event(forged), canonical_json_bytes(forged), "stream-1"),
            )
            restore_event_update_trigger(db)
        with self.assertRaisesRegex(JournalError, "STORED_EVENT_METADATA_MISMATCH"):
            self.journal.verify_stream("stream-1")

    def test_event_metadata_columns_are_verified(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_update")
            db.execute("UPDATE rec_events SET task_id='other-task' WHERE sequence=1")
            restore_event_update_trigger(db)
        with self.assertRaisesRegex(JournalError, "STORED_EVENT_METADATA_MISMATCH"):
            self.journal.verify_stream("stream-1")

    def test_journal_persists_required_event_metadata_columns(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            columns = {row[1] for row in db.execute("PRAGMA table_info(rec_events)")}
        self.assertTrue({"stream_id", "sequence", "event_id", "event_type",
                         "task_id", "segment_id", "canonical_event", "event_hash"} <= columns)

    def test_read_rejects_string_subclass_stream_identity(self):
        class DerivedString(str):
            pass
        with self.assertRaisesRegex(JournalError, "exact non-empty string"):
            self.journal.read_bundle(DerivedString("stream-1"))

    def test_partial_bundle_predecessor_oversized_blob_is_guarded_before_materialization(self):
        first = self.event()
        self.journal.append(first)
        self.journal.append(self.event(sequence=2, previous=verify_event(first)))
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_update")
            db.execute(
                "UPDATE rec_events SET canonical_event=? WHERE sequence=1",
                (sqlite3.Binary(b"x" * (MAX_EVENT_BYTES + 1)),),
            )
            restore_event_update_trigger(db)
        with self.assertRaisesRegex(JournalError, "STORED_EVENT_EXCEEDS_MAX_EVENT_BYTES"):
            self.journal.read_bundle("stream-1", first_sequence=2, last_sequence=2)

    def test_read_range_limits_are_preflighted_before_bundle_construction(self):
        self.journal.append(self.event())
        with patch("rec_journal.MAX_EVENTS", 0):
            with patch("rec_journal.create_bundle", side_effect=AssertionError("Bundle construction reached")):
                with self.assertRaisesRegex(JournalError, "JOURNAL_READ_RANGE_EXCEEDS_MAX_EVENTS"):
                    self.journal.read_bundle("stream-1")
        with patch("rec_journal.MAX_BUNDLE_BYTES", 0):
            with patch("rec_journal.create_bundle", side_effect=AssertionError("Bundle construction reached")):
                with self.assertRaisesRegex(JournalError, "JOURNAL_READ_BUNDLE_TOO_LARGE"):
                    self.journal.read_bundle("stream-1")

    def test_read_bundle_rejects_oversized_stored_event_before_bundle_construction(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_update")
            db.execute(
                "UPDATE rec_events SET canonical_event=? WHERE sequence=1",
                (sqlite3.Binary(b"x" * (MAX_EVENT_BYTES + 1)),),
            )
            restore_event_update_trigger(db)
        with patch("rec_journal.create_bundle", side_effect=AssertionError("Bundle construction reached")):
            with self.assertRaisesRegex(JournalError, "JOURNAL_READ_EVENT_TOO_LARGE"):
                self.journal.read_bundle("stream-1")

    def test_read_range_byte_preflight_counts_utf8_bytes_for_text_corruption(self):
        self.journal.append(self.event())
        oversized_text = "漢" * (MAX_EVENT_BYTES // 3 + 1)
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_update")
            db.execute(
                "UPDATE rec_events SET canonical_event=? WHERE sequence=1",
                (oversized_text,),
            )
            restore_event_update_trigger(db)
        with patch("rec_journal.create_bundle", side_effect=AssertionError("Bundle construction reached")):
            with self.assertRaisesRegex(JournalError, "JOURNAL_READ_EVENT_TOO_LARGE"):
                self.journal.read_bundle("stream-1")

    def test_read_rejects_oversized_stored_event_before_json_decode(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_update")
            db.execute(
                "UPDATE rec_events SET canonical_event=? WHERE sequence=1",
                (sqlite3.Binary(b"x" * (MAX_EVENT_BYTES + 1)),),
            )
            restore_event_update_trigger(db)
        with self.assertRaisesRegex(JournalError, "STORED_EVENT_EXCEEDS_MAX_EVENT_BYTES"):
            self.journal.verify_stream("stream-1")

    def test_read_rejects_non_blob_canonical_event_storage(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_update")
            db.execute("UPDATE rec_events SET canonical_event='not-a-blob' WHERE sequence=1")
            restore_event_update_trigger(db)
        with self.assertRaisesRegex(JournalError, "STORED_EVENT_BLOB_TYPE_INVALID"):
            self.journal.verify_stream("stream-1")

    def test_read_rejects_non_text_event_hash_storage(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_update")
            db.execute("UPDATE rec_events SET event_hash=? WHERE sequence=1",
                       (sqlite3.Binary(b"x" * 64),))
            restore_event_update_trigger(db)
        with self.assertRaisesRegex(JournalError, "STORED_EVENT_METADATA_TYPE_INVALID"):
            self.journal.verify_stream("stream-1")

    def test_persisted_event_hash_column_is_verified_on_read(self):
        self.journal.append(self.event())
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER rec_events_no_update")
            db.execute("UPDATE rec_events SET event_hash=? WHERE sequence=1", ("0" * 64,))
            restore_event_update_trigger(db)
        with self.assertRaisesRegex(JournalError, "STORED_EVENT_HASH_COLUMN_MISMATCH"):
            self.journal.verify_stream("stream-1")

    def test_concurrent_first_initialization_is_serialized(self):
        path = Path(self.temp.name) / "concurrent-init.sqlite3"
        with sqlite3.connect(path) as db:
            db.execute("""CREATE TABLE test_audit_sink (
                audit_id INTEGER PRIMARY KEY, action TEXT NOT NULL,
                subject_id TEXT NOT NULL, outcome TEXT NOT NULL,
                detail_json TEXT NOT NULL DEFAULT '{}')""")
            db.execute("PRAGMA journal_mode=WAL")
        barrier = threading.Barrier(2)
        results = []
        errors = []
        def initialize():
            try:
                barrier.wait(timeout=5)
                results.append(RECJournal(
                    path, audit_table="test_audit_sink", audit_adapter=self.adapter
                ))
            except Exception as exc:
                errors.append(exc)
        threads = [threading.Thread(target=initialize) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=15)
        self.assertFalse(any(thread.is_alive() for thread in threads))
        self.assertEqual(errors, [])
        self.assertEqual(len(results), 2)

    def test_two_writers_serialize_and_only_one_wins(self):
        barrier = threading.Barrier(2)
        outcomes = []
        def writer():
            local = RECJournal(self.path, audit_table="test_audit_sink", audit_adapter=self.adapter)
            barrier.wait()
            try:
                outcomes.append(local.append(self.event()))
            except Exception as exc:
                outcomes.append(exc)
        threads = [threading.Thread(target=writer) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(sum(isinstance(item, dict) for item in outcomes), 1)
        self.assertEqual(sum(isinstance(item, JournalError) for item in outcomes), 1)
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM rec_events").fetchone()[0], 1)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM test_audit_sink").fetchone()[0], 1)


class SemanticValidatorTests(unittest.TestCase):
    def valid_snapshot(self):
        return {
            "schema_version": SEMANTIC_VERSION,
            "tasks": [{"task_id": "t1", "state": "ACTIVE",
                       "segment_ids": ["s1"], "completion_evidence_id": None}],
            "segments": [{"segment_id": "s1", "task_id": "t1", "state": "IN_PROGRESS",
                          "run_ids": ["r1"], "stable_idempotency_key": "idem-1",
                          "outcome": None, "outcome_evidence_id": None,
                          "reconciliation_required": False}],
            "runs": [{"run_id": "r1", "task_id": "t1", "segment_id": "s1",
                      "attempt_id": "attempt-1", "state": "RUNNING",
                      "idempotency_key": "idem-1", "outcome_evidence_id": None,
                      "reconciliation_required": False, "retry_allowed": False}],
            "transitions": [
                {"entity_type": "TASK", "entity_id": "t1", "sequence": 1,
                 "from_state": "READY", "to_state": "ACTIVE"},
                {"entity_type": "SEGMENT", "entity_id": "s1", "sequence": 2,
                 "from_state": "PENDING", "to_state": "CLAIMED"},
                {"entity_type": "SEGMENT", "entity_id": "s1", "sequence": 3,
                 "from_state": "CLAIMED", "to_state": "IN_PROGRESS"},
                {"entity_type": "RUN", "entity_id": "r1", "sequence": 4,
                 "from_state": "CLAIMED", "to_state": "RUNNING"},
            ],
            "authorization_assessments": [{
                "assessment_id": "a1", "actor_id": "actor", "source": "local",
                "data_scope": "task", "action": "READ", "destination": "SELF",
                "grant_version": 1, "binding": "binding-1", "evaluated_at": 1,
                "expires_at": 9999999999, "status": "ALLOW"
            }],
            "provider_operations": [],
        }

    def test_snapshot_tree_rejects_integers_outside_signed_64_bit_range(self):
        _validate_exact_snapshot_tree({"value": (1 << 63) - 1})
        _validate_exact_snapshot_tree({"value": -(1 << 63)})
        for value in ((1 << 63), -(1 << 63) - 1):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "signed 64-bit range"):
                    _validate_exact_snapshot_tree({"value": value})

    def test_bounded_utf8_length_counts_multibyte_and_rejects_over_budget(self):
        self.assertEqual(_bounded_utf8_length("Aé漢😀", 10), 10)
        with self.assertRaisesRegex(ValueError, "aggregate UTF-8 string budget"):
            _bounded_utf8_length("漢" * 4, 10)
        with self.assertRaisesRegex(ValueError, "non-UTF-8"):
            _bounded_utf8_length("\ud800", 10)

    def test_run_by_task_index_groups_each_run_once(self):
        runs = [
            {"task_id": "t1", "run_id": "r1"},
            {"task_id": "t2", "run_id": "r2"},
            {"task_id": "t1", "run_id": "r3"},
        ]
        grouped = _group_runs_by_task(runs)
        self.assertEqual([run["run_id"] for run in grouped["t1"]], ["r1", "r3"])
        self.assertEqual([run["run_id"] for run in grouped["t2"]], ["r2"])
        self.assertEqual(sum(len(group) for group in grouped.values()), len(runs))

    def test_valid_snapshot_never_authorizes_resume(self):
        result = validate_snapshot(self.valid_snapshot())
        self.assertEqual(result["status"], "SEMANTIC_VALID")
        self.assertTrue(result["quarantine_required"])
        self.assertFalse(result["resume_authorized"])
        self.assertFalse(result["safe_to_resume"])

    def test_pending_segment_has_no_run_attempts(self):
        snapshot = self.valid_snapshot()
        snapshot["segments"][0]["state"] = "PENDING"
        snapshot["segments"][0]["run_ids"] = []
        snapshot["runs"] = []
        snapshot["transitions"] = snapshot["transitions"][:1]
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_VALID")

    def test_claimed_segment_with_claimed_run_is_valid(self):
        snapshot = self.valid_snapshot()
        snapshot["segments"][0]["state"] = "CLAIMED"
        snapshot["runs"][0]["state"] = "CLAIMED"
        snapshot["transitions"] = snapshot["transitions"][:2]
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_VALID")

    def test_claimed_segment_rejects_only_terminal_run_attempts(self):
        snapshot = self.valid_snapshot()
        snapshot["segments"][0]["state"] = "CLAIMED"
        snapshot["runs"][0]["state"] = "FAILED"
        snapshot["transitions"] = snapshot["transitions"][:2] + [{
            "entity_type": "RUN", "entity_id": "r1", "sequence": 4,
            "from_state": "CLAIMED", "to_state": "FAILED",
        }]
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_claimed_segment_requires_a_run_attempt(self):
        snapshot = self.valid_snapshot()
        snapshot["segments"][0]["state"] = "CLAIMED"
        snapshot["segments"][0]["run_ids"] = []
        snapshot["runs"] = []
        snapshot["transitions"] = snapshot["transitions"][:2]
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_in_progress_segment_rejects_persisted_claimed_retry_intermediate(self):
        snapshot = self.valid_snapshot()
        snapshot["runs"][0]["state"] = "CLAIMED"
        snapshot["transitions"] = snapshot["transitions"][:3]
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_active_or_succeeded_runs_cannot_allow_retry(self):
        claimed = self.valid_snapshot()
        claimed["segments"][0]["state"] = "CLAIMED"
        claimed["runs"][0]["state"] = "CLAIMED"
        claimed["runs"][0]["retry_allowed"] = True
        claimed["transitions"] = claimed["transitions"][:2]
        self.assertEqual(validate_snapshot(claimed)["status"], "SEMANTIC_INVALID")

        running = self.valid_snapshot()
        running["runs"][0]["retry_allowed"] = True
        self.assertEqual(validate_snapshot(running)["status"], "SEMANTIC_INVALID")

        succeeded = self.valid_snapshot()
        succeeded["segments"][0]["state"] = "OUTCOME_RECORDED"
        succeeded["segments"][0]["outcome"] = "SUCCEEDED"
        succeeded["segments"][0]["outcome_evidence_id"] = "segment-evidence"
        succeeded["runs"][0]["state"] = "SUCCEEDED"
        succeeded["runs"][0]["outcome_evidence_id"] = "run-evidence"
        succeeded["runs"][0]["retry_allowed"] = True
        succeeded["transitions"].append({
            "entity_type": "SEGMENT", "entity_id": "s1", "sequence": 4,
            "from_state": "IN_PROGRESS", "to_state": "OUTCOME_RECORDED",
        })
        succeeded["transitions"].append({
            "entity_type": "RUN", "entity_id": "r1", "sequence": 5,
            "from_state": "RUNNING", "to_state": "SUCCEEDED",
        })
        self.assertEqual(validate_snapshot(succeeded)["status"], "SEMANTIC_INVALID")

    def test_segment_cannot_be_referenced_by_multiple_tasks(self):
        snapshot = self.valid_snapshot()
        snapshot["tasks"].append({
            "task_id": "t2", "state": "ACTIVE",
            "segment_ids": ["s1"], "completion_evidence_id": None,
        })
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_distinct_segments_require_distinct_stable_idempotency_keys(self):
        snapshot = self.valid_snapshot()
        second = dict(snapshot["segments"][0])
        second["segment_id"] = "s2"
        second["state"] = "PENDING"
        second["run_ids"] = []
        snapshot["segments"].append(second)
        snapshot["tasks"][0]["segment_ids"].append("s2")
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_active_segment_cannot_follow_terminal_attempt_that_forbade_retry(self):
        for segment_state, active_run_state in (("CLAIMED", "CLAIMED"),
                                                 ("IN_PROGRESS", "RUNNING")):
            for terminal_state in ("FAILED", "CANCELLED", "EXPIRED"):
                with self.subTest(segment_state=segment_state, terminal_state=terminal_state):
                    snapshot = self.valid_snapshot()
                    snapshot["segments"][0]["state"] = segment_state
                    snapshot["runs"][0]["state"] = active_run_state
                    if segment_state == "CLAIMED":
                        snapshot["transitions"] = snapshot["transitions"][:2]
                    prior = dict(snapshot["runs"][0])
                    prior["run_id"] = "r0"
                    prior["attempt_id"] = "attempt-0"
                    prior["state"] = terminal_state
                    prior["outcome_evidence_id"] = None
                    prior["retry_allowed"] = False
                    snapshot["runs"].append(prior)
                    snapshot["segments"][0]["run_ids"].append("r0")
                    snapshot["transitions"].append({
                        "entity_type": "RUN", "entity_id": "r0", "sequence": 1,
                        "from_state": "CLAIMED", "to_state": terminal_state,
                    })
                    self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_retry_attempt_can_follow_failed_run_with_one_running_attempt(self):
        snapshot = self.valid_snapshot()
        prior = dict(snapshot["runs"][0])
        prior["run_id"] = "r0"
        prior["attempt_id"] = "attempt-0"
        prior["state"] = "FAILED"
        prior["outcome_evidence_id"] = "failure-evidence"
        prior["retry_allowed"] = True
        snapshot["runs"].append(prior)
        snapshot["segments"][0]["run_ids"].append("r0")
        snapshot["transitions"].append({
            "entity_type": "RUN", "entity_id": "r0", "sequence": 4,
            "from_state": "CLAIMED", "to_state": "FAILED",
        })
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_VALID")

    def test_recorded_segment_outcome_closes_prior_retry_permissions(self):
        snapshot = self.valid_snapshot()
        prior = dict(snapshot["runs"][0])
        prior["run_id"] = "r0"
        prior["attempt_id"] = "attempt-0"
        prior["state"] = "FAILED"
        prior["outcome_evidence_id"] = "failure-evidence"
        prior["retry_allowed"] = True
        snapshot["runs"].append(prior)
        snapshot["segments"][0]["run_ids"].append("r0")
        snapshot["segments"][0]["state"] = "OUTCOME_RECORDED"
        snapshot["segments"][0]["outcome"] = "SUCCEEDED"
        snapshot["segments"][0]["outcome_evidence_id"] = "segment-evidence"
        snapshot["runs"][0]["state"] = "SUCCEEDED"
        snapshot["runs"][0]["outcome_evidence_id"] = "run-evidence"
        snapshot["runs"][0]["retry_allowed"] = False
        snapshot["transitions"].extend([
            {"entity_type": "SEGMENT", "entity_id": "s1", "sequence": 4,
             "from_state": "IN_PROGRESS", "to_state": "OUTCOME_RECORDED"},
            {"entity_type": "RUN", "entity_id": "r1", "sequence": 5,
             "from_state": "RUNNING", "to_state": "SUCCEEDED"},
            {"entity_type": "RUN", "entity_id": "r0", "sequence": 4,
             "from_state": "CLAIMED", "to_state": "FAILED"},
        ])
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_recorded_success_requires_exactly_one_successful_run(self):
        snapshot = self.valid_snapshot()
        prior_success = dict(snapshot["runs"][0])
        prior_success["run_id"] = "r0"
        prior_success["attempt_id"] = "attempt-0"
        prior_success["state"] = "SUCCEEDED"
        prior_success["outcome_evidence_id"] = "prior-success-evidence"
        prior_success["retry_allowed"] = False
        snapshot["runs"].append(prior_success)
        snapshot["segments"][0]["run_ids"].append("r0")
        snapshot["segments"][0]["state"] = "OUTCOME_RECORDED"
        snapshot["segments"][0]["outcome"] = "SUCCEEDED"
        snapshot["segments"][0]["outcome_evidence_id"] = "segment-evidence"
        snapshot["runs"][0]["state"] = "SUCCEEDED"
        snapshot["runs"][0]["outcome_evidence_id"] = "run-evidence"
        snapshot["runs"][0]["retry_allowed"] = False
        snapshot["transitions"].extend([
            {"entity_type": "SEGMENT", "entity_id": "s1", "sequence": 4,
             "from_state": "IN_PROGRESS", "to_state": "OUTCOME_RECORDED"},
            {"entity_type": "RUN", "entity_id": "r1", "sequence": 5,
             "from_state": "RUNNING", "to_state": "SUCCEEDED"},
            {"entity_type": "RUN", "entity_id": "r0", "sequence": 4,
             "from_state": "CLAIMED", "to_state": "RUNNING"},
            {"entity_type": "RUN", "entity_id": "r0", "sequence": 5,
             "from_state": "RUNNING", "to_state": "SUCCEEDED"},
        ])
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_segment_rejects_multiple_active_run_attempts(self):
        snapshot = self.valid_snapshot()
        second = dict(snapshot["runs"][0])
        second["run_id"] = "r2"
        second["attempt_id"] = "attempt-2"
        snapshot["runs"].append(second)
        snapshot["segments"][0]["run_ids"].append("r2")
        snapshot["transitions"].append({
            "entity_type": "RUN", "entity_id": "r2", "sequence": 5,
            "from_state": "CLAIMED", "to_state": "RUNNING",
        })
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_recorded_segment_outcome_requires_matching_terminal_run(self):
        snapshot = self.valid_snapshot()
        snapshot["segments"][0]["state"] = "OUTCOME_RECORDED"
        snapshot["segments"][0]["outcome"] = "SUCCEEDED"
        snapshot["segments"][0]["outcome_evidence_id"] = "segment-evidence"
        snapshot["runs"][0]["state"] = "SUCCEEDED"
        snapshot["runs"][0]["outcome_evidence_id"] = "run-evidence"
        snapshot["transitions"].append({
            "entity_type": "SEGMENT", "entity_id": "s1", "sequence": 4,
            "from_state": "IN_PROGRESS", "to_state": "OUTCOME_RECORDED",
        })
        snapshot["transitions"].append({
            "entity_type": "RUN", "entity_id": "r1", "sequence": 5,
            "from_state": "RUNNING", "to_state": "SUCCEEDED",
        })
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_VALID")

    def test_unknown_outcome_forbids_blind_retry(self):
        snapshot = self.valid_snapshot()
        snapshot["runs"][0]["state"] = "UNKNOWN"
        snapshot["runs"][0]["reconciliation_required"] = True
        snapshot["runs"][0]["retry_allowed"] = True
        snapshot["transitions"][-1]["from_state"] = "RUNNING"
        snapshot["transitions"][-1]["to_state"] = "UNKNOWN"
        result = validate_snapshot(snapshot)
        self.assertEqual(result["status"], "SEMANTIC_INVALID")

    def test_successful_run_requires_successful_recorded_segment(self):
        snapshot = self.valid_snapshot()
        snapshot["runs"][0]["state"] = "SUCCEEDED"
        snapshot["runs"][0]["outcome_evidence_id"] = "run-evidence"
        snapshot["transitions"].append({
            "entity_type": "RUN", "entity_id": "r1", "sequence": 5,
            "from_state": "RUNNING", "to_state": "SUCCEEDED",
        })
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_unknown_run_requires_unknown_segment_outcome(self):
        snapshot = self.valid_snapshot()
        snapshot["runs"][0]["state"] = "UNKNOWN"
        snapshot["runs"][0]["reconciliation_required"] = True
        snapshot["runs"][0]["retry_allowed"] = False
        snapshot["transitions"][3] = {
            "entity_type": "RUN", "entity_id": "r1", "sequence": 4,
            "from_state": "RUNNING", "to_state": "UNKNOWN",
        }
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_unknown_segment_outcome_with_matching_run_is_valid(self):
        snapshot = self.valid_snapshot()
        snapshot["segments"][0]["state"] = "OUTCOME_RECORDED"
        snapshot["segments"][0]["outcome"] = "UNKNOWN"
        snapshot["segments"][0]["outcome_evidence_id"] = "unknown-evidence"
        snapshot["segments"][0]["reconciliation_required"] = True
        snapshot["runs"][0]["state"] = "UNKNOWN"
        snapshot["runs"][0]["reconciliation_required"] = True
        snapshot["runs"][0]["retry_allowed"] = False
        snapshot["transitions"].append({
            "entity_type": "SEGMENT", "entity_id": "s1", "sequence": 4,
            "from_state": "IN_PROGRESS", "to_state": "OUTCOME_RECORDED",
        })
        snapshot["transitions"].append({
            "entity_type": "RUN", "entity_id": "r1", "sequence": 5,
            "from_state": "RUNNING", "to_state": "UNKNOWN",
        })
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_VALID")

    def test_unknown_segment_outcome_rejects_multiple_unknown_run_attempts(self):
        snapshot = self.valid_snapshot()
        snapshot["segments"][0]["state"] = "OUTCOME_RECORDED"
        snapshot["segments"][0]["outcome"] = "UNKNOWN"
        snapshot["segments"][0]["outcome_evidence_id"] = "unknown-evidence"
        snapshot["segments"][0]["reconciliation_required"] = True
        snapshot["runs"][0]["state"] = "UNKNOWN"
        snapshot["runs"][0]["reconciliation_required"] = True
        snapshot["runs"][0]["retry_allowed"] = False
        prior_unknown = dict(snapshot["runs"][0])
        prior_unknown["run_id"] = "r0"
        prior_unknown["attempt_id"] = "attempt-0"
        snapshot["runs"].append(prior_unknown)
        snapshot["segments"][0]["run_ids"].append("r0")
        snapshot["transitions"].extend([
            {"entity_type": "SEGMENT", "entity_id": "s1", "sequence": 4,
             "from_state": "IN_PROGRESS", "to_state": "OUTCOME_RECORDED"},
            {"entity_type": "RUN", "entity_id": "r1", "sequence": 5,
             "from_state": "RUNNING", "to_state": "UNKNOWN"},
            {"entity_type": "RUN", "entity_id": "r0", "sequence": 1,
             "from_state": "CLAIMED", "to_state": "RUNNING"},
            {"entity_type": "RUN", "entity_id": "r0", "sequence": 2,
             "from_state": "RUNNING", "to_state": "UNKNOWN"},
        ])
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_draft_or_ready_task_cannot_have_started_segment_work(self):
        for task_state in ("DRAFT", "READY"):
            with self.subTest(task_state=task_state):
                snapshot = self.valid_snapshot()
                snapshot["tasks"][0]["state"] = task_state
                snapshot["segments"][0]["state"] = "CLAIMED"
                snapshot["runs"][0]["state"] = "CLAIMED"
                snapshot["transitions"] = [{
                    "entity_type": "SEGMENT", "entity_id": "s1", "sequence": 1,
                    "from_state": "PENDING", "to_state": "CLAIMED",
                }]
                self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_blocked_or_terminal_task_cannot_retain_active_run(self):
        for task_state in ("BLOCKED", "PAUSED", "FAILED", "CANCELLED", "QUARANTINED"):
            with self.subTest(task_state=task_state):
                snapshot = self.valid_snapshot()
                snapshot["tasks"][0]["state"] = task_state
                snapshot["transitions"].append({
                    "entity_type": "TASK", "entity_id": "t1", "sequence": 2,
                    "from_state": "ACTIVE", "to_state": task_state,
                })
                self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_quarantined_task_can_preserve_unknown_segment_outcome(self):
        snapshot = self.valid_snapshot()
        snapshot["tasks"][0]["state"] = "QUARANTINED"
        snapshot["segments"][0]["state"] = "OUTCOME_RECORDED"
        snapshot["segments"][0]["outcome"] = "UNKNOWN"
        snapshot["segments"][0]["outcome_evidence_id"] = "unknown-evidence"
        snapshot["segments"][0]["reconciliation_required"] = True
        snapshot["runs"][0]["state"] = "UNKNOWN"
        snapshot["runs"][0]["reconciliation_required"] = True
        snapshot["runs"][0]["retry_allowed"] = False
        snapshot["transitions"].append({
            "entity_type": "TASK", "entity_id": "t1", "sequence": 2,
            "from_state": "ACTIVE", "to_state": "QUARANTINED",
        })
        snapshot["transitions"].append({
            "entity_type": "SEGMENT", "entity_id": "s1", "sequence": 4,
            "from_state": "IN_PROGRESS", "to_state": "OUTCOME_RECORDED",
        })
        snapshot["transitions"].append({
            "entity_type": "RUN", "entity_id": "r1", "sequence": 5,
            "from_state": "RUNNING", "to_state": "UNKNOWN",
        })
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_VALID")

    def test_failed_or_cancelled_task_cannot_close_unknown_segment_outcome(self):
        for task_state in ("FAILED", "CANCELLED"):
            with self.subTest(task_state=task_state):
                snapshot = self.valid_snapshot()
                snapshot["tasks"][0]["state"] = task_state
                snapshot["segments"][0]["state"] = "OUTCOME_RECORDED"
                snapshot["segments"][0]["outcome"] = "UNKNOWN"
                snapshot["segments"][0]["outcome_evidence_id"] = "unknown-evidence"
                snapshot["segments"][0]["reconciliation_required"] = True
                snapshot["runs"][0]["state"] = "UNKNOWN"
                snapshot["runs"][0]["reconciliation_required"] = True
                snapshot["runs"][0]["retry_allowed"] = False
                snapshot["transitions"].append({
                    "entity_type": "TASK", "entity_id": "t1", "sequence": 2,
                    "from_state": "ACTIVE", "to_state": task_state,
                })
                snapshot["transitions"].append({
                    "entity_type": "SEGMENT", "entity_id": "s1", "sequence": 4,
                    "from_state": "IN_PROGRESS", "to_state": "OUTCOME_RECORDED",
                })
                snapshot["transitions"].append({
                    "entity_type": "RUN", "entity_id": "r1", "sequence": 5,
                    "from_state": "RUNNING", "to_state": "UNKNOWN",
                })
                self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_completed_task_requires_all_segment_outcomes(self):
        snapshot = self.valid_snapshot()
        snapshot["tasks"][0]["state"] = "COMPLETED"
        snapshot["tasks"][0]["completion_evidence_id"] = "evidence-1"
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_illegal_transition_is_rejected(self):
        snapshot = self.valid_snapshot()
        snapshot["transitions"][0]["to_state"] = "QUARANTINED"
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_non_initial_state_requires_transition_history(self):
        snapshot = self.valid_snapshot()
        snapshot["transitions"] = []
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_transition_history_cannot_skip_initial_state(self):
        snapshot = self.valid_snapshot()
        snapshot["transitions"] = [
            {"entity_type": "TASK", "entity_id": "t1", "sequence": 1,
             "from_state": "READY", "to_state": "ACTIVE"},
            {"entity_type": "SEGMENT", "entity_id": "s1", "sequence": 2,
             "from_state": "CLAIMED", "to_state": "IN_PROGRESS"},
            {"entity_type": "RUN", "entity_id": "r1", "sequence": 3,
             "from_state": "CLAIMED", "to_state": "RUNNING"},
        ]
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_snapshot_rejects_python_subclasses_and_cycles(self):
        class DerivedString(str):
            pass
        subclass_snapshot = self.valid_snapshot()
        subclass_snapshot["tasks"][0]["task_id"] = DerivedString("t1")
        self.assertEqual(validate_snapshot(subclass_snapshot)["status"], "SEMANTIC_INVALID")

        cyclic_snapshot = self.valid_snapshot()
        cyclic_snapshot["provider_operations"].append(cyclic_snapshot)
        self.assertEqual(validate_snapshot(cyclic_snapshot)["status"], "SEMANTIC_INVALID")

    def test_snapshot_node_budget_boundary_is_exact(self):
        _validate_exact_snapshot_tree([None] * (MAX_SNAPSHOT_NODES - 1))
        with self.assertRaisesRegex(ValueError, "node budget"):
            _validate_exact_snapshot_tree([None] * MAX_SNAPSHOT_NODES)

    def test_snapshot_container_depth_boundary_is_exact(self):
        allowed = None
        for _ in range(64):
            allowed = [allowed]
        _validate_exact_snapshot_tree(allowed)
        rejected = None
        for _ in range(65):
            rejected = [rejected]
        with self.assertRaisesRegex(ValueError, "maximum container depth"):
            _validate_exact_snapshot_tree(rejected)

    def test_snapshot_aggregate_utf8_string_budget_is_enforced(self):
        snapshot = self.valid_snapshot()
        snapshot["tasks"][0]["task_id"] = "x" * (MAX_SNAPSHOT_STRING_BYTES + 1)
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_snapshot_rejects_non_utf8_surrogate_string(self):
        snapshot = self.valid_snapshot()
        snapshot["tasks"][0]["task_id"] = "\ud800"
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_unknown_fields_are_rejected(self):
        snapshot = self.valid_snapshot()
        snapshot["tasks"][0]["surprise"] = True
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_task_cannot_reference_missing_segment(self):
        snapshot = self.valid_snapshot()
        snapshot["tasks"][0]["segment_ids"] = ["missing"]
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_recorded_segment_outcome_requires_evidence(self):
        snapshot = self.valid_snapshot()
        snapshot["segments"][0]["state"] = "OUTCOME_RECORDED"
        snapshot["segments"][0]["outcome"] = "SUCCEEDED"
        snapshot["segments"][0]["reconciliation_required"] = False
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_success_evidence_must_be_a_nonempty_string(self):
        snapshot = self.valid_snapshot()
        snapshot["runs"][0]["state"] = "SUCCEEDED"
        snapshot["runs"][0]["outcome_evidence_id"] = 7
        snapshot["transitions"][-1]["from_state"] = "RUNNING"
        snapshot["transitions"][-1]["to_state"] = "SUCCEEDED"
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_unknown_authorization_assessment_rejects_malformed_present_fields(self):
        snapshot = self.valid_snapshot()
        snapshot["authorization_assessments"][0]["status"] = "UNKNOWN"
        snapshot["authorization_assessments"][0]["actor_id"] = {"not": "an identity"}
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_run_optional_evidence_reference_must_be_string(self):
        snapshot = self.valid_snapshot()
        snapshot["runs"][0]["outcome_evidence_id"] = {"forged": "reference"}
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_ambiguous_provider_receipt_reference_must_be_string(self):
        snapshot = self.valid_snapshot()
        snapshot["provider_operations"] = [{
            "operation_id": "op1", "status": "RECONCILIATION_REQUIRED",
            "outcome": "UNKNOWN", "receipt_ref": 123,
        }]
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_pending_provider_operation_cannot_carry_receipt(self):
        snapshot = self.valid_snapshot()
        snapshot["provider_operations"] = [{
            "operation_id": "op1", "status": "PENDING",
            "outcome": None, "receipt_ref": "receipt-1"
        }]
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")

    def test_duplicate_provider_operation_identity_is_rejected(self):
        snapshot = self.valid_snapshot()
        operation = {"operation_id": "op1", "status": "PENDING",
                     "outcome": None, "receipt_ref": None}
        snapshot["provider_operations"] = [operation, dict(operation)]
        self.assertEqual(validate_snapshot(snapshot)["status"], "SEMANTIC_INVALID")


if __name__ == "__main__":
    unittest.main()
