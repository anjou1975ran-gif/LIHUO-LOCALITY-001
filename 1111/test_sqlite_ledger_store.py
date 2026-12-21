import os
import sqlite3
import tempfile
import unittest

from sqlite_ledger_store import SQLiteLedgerStore, StoreStatus
from world_runtime import WorldRuntime, WorldTransaction


class SQLiteLedgerStoreTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tempdir.name, "world.sqlite")
        self.store = SQLiteLedgerStore(self.path)
        self.initial = {"npc-1": {"mood": "neutral"}}
        self.store.initialize_world("shanghai", self.initial)
        self.runtime = WorldRuntime("shanghai", self.initial)
        tx = WorldTransaction(
            transaction_id="tx-1", idempotency_key="idem-1",
            world_id="shanghai", actor_id="npc-1", expected_version=0,
            operations=(
                {"entity_id": "npc-1", "attribute": "mood",
                 "event_type": "MOOD_CHANGED", "value": "curious"},
            ),
            authority_verified=True, preconditions_met=True,
        )
        self.runtime.commit(tx)
        self.events = self.runtime.events

    def tearDown(self):
        self.tempdir.cleanup()

    def test_atomic_append_and_restart_replay(self):
        result = self.store.append_batch(
            "shanghai", 0, "tx-1", "idem-1", self.events
        )
        self.assertEqual(result.status, StoreStatus.APPENDED)
        reopened = SQLiteLedgerStore(self.path)
        ok, projection, errors = reopened.verify_and_replay("shanghai")
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        self.assertEqual(projection["npc-1"]["mood"], "curious")

    def test_idempotent_retry_after_reopen(self):
        self.store.append_batch("shanghai", 0, "tx-1", "idem-1", self.events)
        reopened = SQLiteLedgerStore(self.path)
        result = reopened.append_batch("shanghai", 0, "tx-1", "idem-1", self.events)
        self.assertEqual(result.status, StoreStatus.IDEMPOTENT_REPLAY)
        self.assertEqual(result.version, 1)

    def test_stale_version_holds_without_append(self):
        result = self.store.append_batch(
            "shanghai", 3, "tx-1", "idem-1", self.events
        )
        self.assertEqual(result.status, StoreStatus.HOLD)
        self.assertEqual(self.store.load_ledger("shanghai")["events"], [])

    def test_hash_mismatch_rejected_without_partial_append(self):
        from dataclasses import replace
        tampered = replace(self.events[0], value="forged")
        result = self.store.append_batch(
            "shanghai", 0, "tx-1", "idem-1", (tampered,)
        )
        self.assertEqual(result.status, StoreStatus.REJECTED)
        self.assertEqual(result.reasons, ("EVENT_HASH_MISMATCH",))
        self.assertEqual(self.store.load_ledger("shanghai")["events"], [])

    def test_multi_event_batch_is_all_or_nothing(self):
        from dataclasses import replace
        first = self.events[0]
        second = replace(
            first, event_id="tx-1:2", sequence=2,
            attribute="status", value="seated",
            previous_hash="wrong-parent",
        )
        result = self.store.append_batch(
            "shanghai", 0, "tx-1", "idem-1", (first, second)
        )
        self.assertEqual(result.status, StoreStatus.REJECTED)
        self.assertEqual(self.store.load_ledger("shanghai")["events"], [])

    def test_initial_state_cannot_be_redefined(self):
        result = self.store.initialize_world(
            "shanghai", {"npc-1": {"mood": "rewritten"}}
        )
        self.assertEqual(result.status, StoreStatus.REJECTED)
        self.assertIn("INITIAL_STATE_MISMATCH", result.reasons)


    def test_schema_version_is_recorded_and_future_version_is_rejected(self):
        with sqlite3.connect(self.path) as connection:
            version = connection.execute(
                "SELECT value FROM schema_meta WHERE key='schema_version'"
            ).fetchone()[0]
            self.assertEqual(version, "1")
            connection.execute(
                "UPDATE schema_meta SET value='999' WHERE key='schema_version'"
            )
        with self.assertRaisesRegex(RuntimeError, "UNSUPPORTED_SCHEMA_VERSION:999"):
            SQLiteLedgerStore(self.path)

    def test_corrupted_idempotency_index_is_detected(self):
        self.store.append_batch("shanghai", 0, "tx-1", "idem-1", self.events)
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                "UPDATE idempotency SET event_ids_json='[\"wrong-event\"]' "
                "WHERE world_id='shanghai' AND idempotency_key='idem-1'"
            )
        ok, projection, errors = self.store.verify_and_replay("shanghai")
        self.assertFalse(ok)
        self.assertIsNone(projection)
        self.assertIn("IDEMPOTENCY_INDEX_MISMATCH", errors)

    def test_persisted_tampering_is_detected(self):
        self.store.append_batch("shanghai", 0, "tx-1", "idem-1", self.events)
        with sqlite3.connect(self.path) as connection:
            row = connection.execute(
                "SELECT event_json FROM events WHERE world_id='shanghai'"
            ).fetchone()
            import json
            event = json.loads(row[0])
            event["value"] = "tampered"
            connection.execute(
                "UPDATE events SET event_json=? WHERE world_id='shanghai'",
                (json.dumps(event, sort_keys=True, separators=(",", ":")),),
            )
        ok, projection, errors = self.store.verify_and_replay("shanghai")
        self.assertFalse(ok)
        self.assertIsNone(projection)
        self.assertTrue(any(error.startswith("EVENT_HASH_MISMATCH") for error in errors))

        next_event = self.runtime.events[0]
        blocked = self.store.append_batch(
            "shanghai", 1, "tx-2", "idem-2", (next_event,)
        )
        self.assertEqual(blocked.status, StoreStatus.REJECTED)
        self.assertTrue(any(
            reason.startswith("PERSISTED_EVENT_HASH_MISMATCH:")
            for reason in blocked.reasons
        ))


if __name__ == "__main__":
    unittest.main()
