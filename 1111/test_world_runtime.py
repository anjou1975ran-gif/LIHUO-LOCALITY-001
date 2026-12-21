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


    def test_durable_commit_persists_before_memory_publication_and_restores(self):
        import os
        import tempfile
        from sqlite_ledger_store import SQLiteLedgerStore

        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "runtime.sqlite")
            runtime = WorldRuntime(
                "shanghai", {"npc-1": {"mood": "neutral"}},
                ledger_store=SQLiteLedgerStore(path),
            )
            result = runtime.commit(self.tx(runtime))
            self.assertEqual(result.status, CommitStatus.COMMITTED)
            self.assertEqual(runtime.version, 1)

            restored = WorldRuntime(
                "shanghai", {"npc-1": {"mood": "neutral"}},
                ledger_store=SQLiteLedgerStore(path),
            )
            self.assertEqual(restored.version, 1)
            self.assertEqual(restored.state["npc-1"]["mood"], "curious")
            retry = restored.commit(self.tx(restored))
            self.assertEqual(retry.status, CommitStatus.IDEMPOTENT_REPLAY)
            self.assertEqual(restored.version, 1)

    def test_durable_append_failure_never_publishes_memory_state(self):
        class FailingStore:
            def initialize_world(self, world_id, initial_state):
                from sqlite_ledger_store import StoreResult, StoreStatus
                return StoreResult(StoreStatus.APPENDED, 0, (), ())
            def verify_and_replay(self, world_id):
                return True, {}, ()
            def load_ledger(self, world_id):
                return {"events": [], "idempotency": []}
            def append_batch(self, *args):
                raise OSError("simulated disk failure")

        runtime = WorldRuntime("shanghai", ledger_store=FailingStore())
        result = runtime.commit(self.tx(runtime))
        self.assertEqual(result.status, CommitStatus.HOLD)
        self.assertTrue(any(
            reason.startswith("DURABLE_APPEND_FAILED:OSError")
            for reason in result.reasons
        ))
        self.assertEqual(runtime.version, 0)
        self.assertEqual(runtime.state, {})
        self.assertEqual(runtime.events, ())

    def test_durable_rejection_never_publishes_memory_state(self):
        class RejectingStore:
            def initialize_world(self, world_id, initial_state):
                from sqlite_ledger_store import StoreResult, StoreStatus
                return StoreResult(StoreStatus.APPENDED, 0, (), ())
            def verify_and_replay(self, world_id):
                return True, {}, ()
            def load_ledger(self, world_id):
                return {"events": [], "idempotency": []}
            def append_batch(self, *args):
                from sqlite_ledger_store import StoreResult, StoreStatus
                return StoreResult(StoreStatus.REJECTED, 0, (), ("STORE_REJECTED",))

        runtime = WorldRuntime("shanghai", ledger_store=RejectingStore())
        result = runtime.commit(self.tx(runtime))
        self.assertEqual(result.status, CommitStatus.REJECTED)
        self.assertEqual(runtime.version, 0)
        self.assertEqual(runtime.events, ())


    def test_ambiguous_durable_commit_recovers_without_duplicate_on_restart(self):
        import os
        import tempfile
        from sqlite_ledger_store import SQLiteLedgerStore

        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "runtime.sqlite")
            real_store = SQLiteLedgerStore(path)

            class CommitThenLoseAck:
                def initialize_world(self, world_id, initial_state):
                    return real_store.initialize_world(world_id, initial_state)
                def verify_and_replay(self, world_id):
                    return real_store.verify_and_replay(world_id)
                def load_ledger(self, world_id):
                    return real_store.load_ledger(world_id)
                def append_batch(self, *args):
                    real_store.append_batch(*args)
                    raise OSError("ack lost after durable commit")

            runtime = WorldRuntime(
                "shanghai", {"npc-1": {"mood": "neutral"}},
                ledger_store=CommitThenLoseAck(),
            )
            result = runtime.commit(self.tx(runtime))
            self.assertEqual(result.status, CommitStatus.HOLD)
            self.assertEqual(runtime.version, 0)

            recovered = WorldRuntime(
                "shanghai", {"npc-1": {"mood": "neutral"}},
                ledger_store=SQLiteLedgerStore(path),
            )
            self.assertEqual(recovered.version, 1)
            self.assertEqual(recovered.state["npc-1"]["mood"], "curious")
            retry = recovered.commit(self.tx(recovered))
            self.assertEqual(retry.status, CommitStatus.IDEMPOTENT_REPLAY)
            self.assertEqual(recovered.version, 1)


    def test_concurrent_runtime_same_transaction_refreshes_from_durable_store(self):
        import os
        import tempfile
        from sqlite_ledger_store import SQLiteLedgerStore

        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "runtime.sqlite")
            first = WorldRuntime(
                "shanghai", {"npc-1": {"mood": "neutral"}},
                ledger_store=SQLiteLedgerStore(path),
            )
            second = WorldRuntime(
                "shanghai", {"npc-1": {"mood": "neutral"}},
                ledger_store=SQLiteLedgerStore(path),
            )
            self.assertEqual(first.commit(self.tx(first)).status, CommitStatus.COMMITTED)
            replay = second.commit(self.tx(second))
            self.assertEqual(replay.status, CommitStatus.IDEMPOTENT_REPLAY)
            self.assertEqual(second.version, 1)
            self.assertEqual(second.state["npc-1"]["mood"], "curious")

    def test_no_implicit_noop_transaction(self):
        runtime = WorldRuntime("shanghai")
        empty = self.tx(runtime, operations=())
        self.assertEqual(runtime.commit(empty).status, CommitStatus.REJECTED)
        self.assertEqual(runtime.version, 0)


if __name__ == "__main__":
    unittest.main()
