import unittest

from world_runtime import CommitStatus, WorldRuntime, WorldTransaction


class WorldRuntimeTests(unittest.TestCase):
    def tx(self, runtime, **overrides):
        values = dict(
            transaction_id="tx-1", idempotency_key="idem-1",
            world_id="shanghai", actor_id="npc-1",
            expected_version=runtime.version,
            operations=({"entity_id": "npc-1", "attribute": "mood",
                         "event_type": "MOOD_CHANGED", "value": "curious"},),
            authority_verified=True, preconditions_met=True,
        )
        values.update(overrides)
        return WorldTransaction(**values)

    def test_commit_updates_projection_and_ledger(self):
        runtime = WorldRuntime("shanghai", {"npc-1": {"mood": "neutral"}})
        result = runtime.commit(self.tx(runtime))
        self.assertEqual(result.status, CommitStatus.COMMITTED)
        self.assertEqual(runtime.state["npc-1"]["mood"], "curious")
        self.assertEqual(runtime.version, 1)

    def test_failed_batch_is_atomic(self):
        runtime = WorldRuntime("shanghai")
        tx = self.tx(runtime, operations=(
            {"entity_id": "npc-1", "attribute": "mood", "value": "curious"},
            {"entity_id": "", "attribute": "secret", "value": "x"},
        ))
        result = runtime.commit(tx)
        self.assertEqual(result.status, CommitStatus.REJECTED)
        self.assertEqual(runtime.version, 0)
        self.assertEqual(runtime.state, {})

    def test_optimistic_version_conflict_holds(self):
        runtime = WorldRuntime("shanghai")
        runtime.commit(self.tx(runtime))
        stale = self.tx(runtime, transaction_id="tx-2", idempotency_key="idem-2",
                        expected_version=0)
        self.assertEqual(runtime.commit(stale).status, CommitStatus.HOLD)

    def test_authority_and_preconditions_fail_closed(self):
        runtime = WorldRuntime("shanghai")
        no_auth = self.tx(runtime, authority_verified=False)
        self.assertIn("AUTHORITY_NOT_VERIFIED", runtime.commit(no_auth).reasons)

    def test_idempotent_retry_does_not_duplicate_events(self):
        runtime = WorldRuntime("shanghai")
        tx = self.tx(runtime)
        first = runtime.commit(tx)
        second = runtime.commit(tx)
        self.assertEqual(first.status, CommitStatus.COMMITTED)
        self.assertEqual(second.status, CommitStatus.IDEMPOTENT_REPLAY)
        self.assertEqual(runtime.version, 1)

    def test_idempotency_key_collision_rejected(self):
        runtime = WorldRuntime("shanghai")
        runtime.commit(self.tx(runtime))
        other = self.tx(runtime, transaction_id="tx-2")
        self.assertEqual(runtime.commit(other).status, CommitStatus.REJECTED)

    def test_replay_at_version_and_hash_chain(self):
        runtime = WorldRuntime("shanghai", {"npc-1": {"mood": "neutral"}})
        runtime.commit(self.tx(runtime))
        self.assertEqual(runtime.replay(0)["npc-1"]["mood"], "neutral")
        self.assertEqual(runtime.replay(1)["npc-1"]["mood"], "curious")
        self.assertEqual(runtime.verify_ledger(), (True, ()))

    def test_no_implicit_noop_transaction(self):
        runtime = WorldRuntime("shanghai")
        empty = self.tx(runtime, operations=())
        self.assertEqual(runtime.commit(empty).status, CommitStatus.REJECTED)
        self.assertEqual(runtime.version, 0)


if __name__ == "__main__":
    unittest.main()
