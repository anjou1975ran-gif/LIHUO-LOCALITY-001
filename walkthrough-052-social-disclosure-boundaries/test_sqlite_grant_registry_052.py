import os
import multiprocessing
import time
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from threading import Event, Thread

from social_disclosure_052 import (
    Scene, SceneScope, Sensitivity, Intelligence, DisclosureGrant, DisclosureRequest,
    Decision,
)
from sqlite_grant_registry_052 import SQLiteGrantRegistry052

NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)


def fixture():
    scene = Scene("scene-db", SceneScope.PUBLIC_TABLE,
                  frozenset({"npc", "guest"}), "social_exchange", "runtime-db")
    item = Intelligence("item-db", "guest", "guest", "source-db",
                        "database protected fact", Sensitivity.PERSONAL, True)
    request = DisclosureRequest("npc", scene, item, frozenset({"guest"}), NOW)
    grant = DisclosureGrant(
        "grant-db", "consent-db-1", True, item.item_id, item.source_id,
        scene.runtime_id, scene.scene_id, frozenset({"guest"}), frozenset({"npc"}),
        frozenset({"guest"}), scene.scope, scene.purpose,
        NOW - timedelta(minutes=1), None, False, 1
    )
    return request, grant



def _revoke_in_separate_process(database_path, grant_id, started, completed):
    registry = SQLiteGrantRegistry052(database_path)
    started.set()
    registry.revoke(grant_id, 2)
    registry.close()
    completed.set()



def _crash_during_uncommitted_revoke(database_path, grant_id, ready):
    from dataclasses import replace
    from sqlite_grant_registry_052 import _decode_grant, _encode_grant
    registry = SQLiteGrantRegistry052(database_path)
    registry._conn.execute("BEGIN IMMEDIATE")
    row = registry._conn.execute(
        "SELECT payload FROM disclosure_grants WHERE grant_id=?", (grant_id,)
    ).fetchone()
    old = _decode_grant(row[0])
    updated = replace(old, revoked=True, version=old.version + 1)
    registry._conn.execute(
        "UPDATE disclosure_grants SET version=?, revoked=1, payload=? WHERE grant_id=?",
        (updated.version, _encode_grant(updated), grant_id),
    )
    ready.set()
    while True:
        time.sleep(1)


class SQLiteGrantRegistry052Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "grants.sqlite3")
        self.request, self.grant = fixture()

    def tearDown(self):
        self.tmp.cleanup()

    def test_01_grant_survives_registry_reopen(self):
        first = SQLiteGrantRegistry052(self.db)
        first.register(self.grant); first.close()
        second = SQLiteGrantRegistry052(self.db)
        self.assertEqual(second.evaluate(self.request).decision, Decision.ALLOW)
        second.close()

    def test_02_revoke_from_one_instance_is_seen_by_another(self):
        a = SQLiteGrantRegistry052(self.db); b = SQLiteGrantRegistry052(self.db)
        a.register(self.grant)
        self.assertEqual(b.evaluate(self.request).decision, Decision.ALLOW)
        b.revoke(self.grant.grant_id, 2)
        self.assertEqual(a.evaluate(self.request).decision, Decision.HOLD)
        a.close(); b.close()

    def test_03_revoked_grant_cannot_be_resurrected_after_reopen(self):
        a = SQLiteGrantRegistry052(self.db); a.register(self.grant)
        a.revoke(self.grant.grant_id, 2); a.close()
        b = SQLiteGrantRegistry052(self.db)
        from dataclasses import replace
        with self.assertRaises(ValueError):
            b.register(replace(self.grant, version=3, revoked=False,
                               grant_evidence_id="new-evidence"))
        b.close()

    def test_04_stale_version_rejected_across_instances(self):
        a = SQLiteGrantRegistry052(self.db); b = SQLiteGrantRegistry052(self.db)
        a.register(self.grant)
        b.revoke(self.grant.grant_id, 2)
        from dataclasses import replace
        with self.assertRaises(ValueError):
            a.register(replace(self.grant, version=2, grant_evidence_id="new-evidence"))
        a.close(); b.close()

    def test_05_new_grant_id_can_be_issued_after_revocation(self):
        a = SQLiteGrantRegistry052(self.db); a.register(self.grant)
        a.revoke(self.grant.grant_id, 2)
        from dataclasses import replace
        renewed = replace(self.grant, grant_id="grant-db-renewed",
                          grant_evidence_id="consent-db-renewed")
        a.register(renewed)
        self.assertEqual(a.evaluate(self.request).decision, Decision.ALLOW)
        a.close()

    def test_06_final_emission_uses_persisted_live_state(self):
        a = SQLiteGrantRegistry052(self.db); a.register(self.grant)
        b = SQLiteGrantRegistry052(self.db); b.revoke(self.grant.grant_id, 2)
        emitted = []
        ok, reasons = a.emit_if_authorized(
            (self.request,), (self.grant and self.request.item.content,),
            "protected dialogue", emitted.append
        )
        self.assertFalse(ok); self.assertEqual(emitted, [])
        a.close(); b.close()

    def test_07_revocation_waits_for_inflight_cross_instance_emission(self):
        a = SQLiteGrantRegistry052(self.db); b = SQLiteGrantRegistry052(self.db)
        a.register(self.grant)
        entered = Event(); release = Event(); revoke_started = Event(); revoked = Event()
        outcomes = []
        def sink(dialogue):
            entered.set()
            if not release.wait(5):
                raise TimeoutError("sink release timed out")
        def emit():
            outcomes.append(a.emit_if_authorized(
                (self.request,), (self.request.item.content,), "dialogue", sink))
        def revoke():
            revoke_started.set()
            b.revoke(self.grant.grant_id, 2)
            revoked.set()
        emitter = Thread(target=emit); emitter.start()
        self.assertTrue(entered.wait(5))
        revoker = Thread(target=revoke); revoker.start()
        self.assertTrue(revoke_started.wait(5))
        self.assertFalse(revoked.is_set())
        release.set()
        emitter.join(5); revoker.join(5)
        self.assertFalse(emitter.is_alive()); self.assertFalse(revoker.is_alive())
        self.assertTrue(outcomes[0][0]); self.assertTrue(revoked.is_set())
        self.assertEqual(a.evaluate(self.request).decision, Decision.HOLD)
        a.close(); b.close()

    def test_08_unknown_grant_revoke_raises(self):
        a = SQLiteGrantRegistry052(self.db)
        with self.assertRaises(KeyError):
            a.revoke("missing", 2)
        a.close()



    def test_11_process_crash_before_commit_rolls_back_partial_revocation(self):
        context = multiprocessing.get_context("spawn")
        initial = SQLiteGrantRegistry052(self.db)
        initial.register(self.grant); initial.close()
        ready = context.Event()
        process = context.Process(
            target=_crash_during_uncommitted_revoke,
            args=(self.db, self.grant.grant_id, ready),
        )
        process.start()
        self.assertTrue(ready.wait(8))
        process.terminate(); process.join(8)
        self.assertFalse(process.is_alive())
        recovered = SQLiteGrantRegistry052(self.db)
        self.assertEqual(recovered.evaluate(self.request).decision, Decision.ALLOW)
        self.assertFalse(recovered.current(self.grant.grant_id).revoked)
        recovered.close()

    def test_10_separate_process_revoke_waits_for_atomic_emission(self):
        context = multiprocessing.get_context("spawn")
        a = SQLiteGrantRegistry052(self.db); a.register(self.grant)
        entered = Event(); release = Event()
        started = context.Event(); completed = context.Event()
        outcomes = []
        def sink(dialogue):
            self.assertTrue(a._conn.in_transaction)
            entered.set()
            if not release.wait(8):
                raise TimeoutError("emission sink release timed out")
        def emit():
            outcomes.append(a.emit_if_authorized(
                (self.request,), (self.request.item.content,), "dialogue", sink))
        emitter = Thread(target=emit); emitter.start()
        self.assertTrue(entered.wait(5))
        process = context.Process(
            target=_revoke_in_separate_process,
            args=(self.db, self.grant.grant_id, started, completed),
        )
        process.start()
        self.assertTrue(started.wait(8))
        self.assertFalse(completed.wait(0.25))
        release.set()
        emitter.join(8); process.join(8)
        self.assertFalse(emitter.is_alive())
        self.assertFalse(process.is_alive())
        self.assertEqual(process.exitcode, 0)
        self.assertTrue(outcomes[0][0])
        self.assertTrue(completed.is_set())
        self.assertEqual(a.evaluate(self.request).decision, Decision.HOLD)
        a.close()

    def test_09_bad_version_rejected(self):
        a = SQLiteGrantRegistry052(self.db)
        from dataclasses import replace
        with self.assertRaises(ValueError):
            a.register(replace(self.grant, version=0))
        a.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
