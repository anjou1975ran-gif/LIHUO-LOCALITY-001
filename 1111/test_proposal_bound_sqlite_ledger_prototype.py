import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from durable_replay_registry_prototype import MonotonicEpochAnchor
from filesystem_durability_prototype import DurabilityResult
from proposal_bound_sqlite_ledger_prototype import ProposalBoundSQLiteLedgerStore
from proposal_runtime_handoff_prototype import ProposalBinding
from world_runtime import CommitStatus, WorldRuntime, WorldTransaction


class ProposalBoundSQLiteLedgerPrototypeTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.database_path = os.path.join(self.tempdir.name, "proposal-bound-runtime.sqlite")
        self.store = ProposalBoundSQLiteLedgerStore(self.database_path)
        self.world_id = "shanghai-banquet-026"
        self.initial = {"npc-host": {"current_action": "INTRODUCE_GUESTS"}}
        self.runtime = WorldRuntime(
            self.world_id, self.initial, ledger_store=self.store
        )

    def tearDown(self):
        self.tempdir.cleanup()

    def transaction(self, *, transaction_id="tx-026", idem="idem-026",
                    expected=0, value="WAIT_FOR_GUEST"):
        return WorldTransaction(
            transaction_id=transaction_id,
            idempotency_key=idem,
            world_id=self.world_id,
            actor_id="npc-host",
            expected_version=expected,
            operations=({
                "entity_id": "npc-host",
                "attribute": "current_action",
                "event_type": "NPC_ACTION_SELECTED",
                "value": value,
            },),
            authority_verified=True,
            preconditions_met=True,
        )

    def binding(self, tx, *, proposal_id="proposal-026", receipt_id="receipt-026"):
        return ProposalBinding.from_transaction(
            proposal_id=proposal_id,
            receipt_id=receipt_id,
            receipt_digest="receipt-digest-026",
            contract_digest="contract-digest-026",
            transaction=tx,
        )

    def register(self, tx, **kwargs):
        binding = self.binding(tx, **kwargs)
        result = self.store.register_proposal_binding(binding)
        self.assertEqual(result.status.value, "APPENDED", result.reasons)
        return binding

    def test_runtime_event_and_proposal_link_commit_in_same_sqlite_transaction(self):
        tx = self.transaction()
        binding = self.register(tx)
        result = self.runtime.commit(tx)
        self.assertEqual(result.status, CommitStatus.COMMITTED)

        link = self.store.proposal_link(binding.proposal_id)
        self.assertIsNotNone(link)
        self.assertEqual(link["transaction_id"], tx.transaction_id)
        self.assertEqual(link["receipt_id"], binding.receipt_id)
        self.assertEqual(link["payload_digest"], binding.payload_digest)
        self.assertEqual(link["operation_manifest_digest"], binding.operation_manifest_digest)
        self.assertEqual(link["committed_world_version"], 1)
        self.assertEqual(tuple(__import__("json").loads(link["event_ids_json"])),
                         ("tx-026:1",))
        self.assertTrue(self.store.verify_and_replay(self.world_id)[0])

    def test_runtime_commit_without_proposal_binding_is_rejected(self):
        tx = self.transaction()
        result = self.runtime.commit(tx)
        self.assertEqual(result.status, CommitStatus.REJECTED)
        self.assertIn("PROPOSAL_BINDING_REQUIRED", result.reasons)
        self.assertEqual(self.runtime.version, 0)
        self.assertEqual(self.store.proposal_link("proposal-026"), None)

    def test_operation_substitution_is_rejected_before_ledger_append(self):
        original = self.transaction(value="WAIT_FOR_GUEST")
        self.register(original)
        changed = self.transaction(value="START_BUSINESS_TALK")
        result = self.runtime.commit(changed)
        self.assertEqual(result.status, CommitStatus.REJECTED)
        self.assertIn("PROPOSAL_OPERATION_DIGEST_MISMATCH", result.reasons)
        self.assertEqual(self.runtime.version, 0)
        ledger = self.store.load_ledger(self.world_id)
        self.assertEqual(ledger["events"], [])
        self.assertEqual(ledger["idempotency"], [])
        self.assertIsNone(self.store.proposal_link("proposal-026"))

    def test_proposal_link_trigger_failure_rolls_back_events_and_idempotency(self):
        tx = self.transaction()
        self.register(tx)
        with self.store._connection_scope() as db:
            db.execute("""
                CREATE TRIGGER inject_proposal_link_failure
                BEFORE INSERT ON proposal_links
                BEGIN SELECT RAISE(ABORT, 'INJECTED_PROPOSAL_LINK_FAILURE'); END
            """)
        result = self.runtime.commit(tx)
        self.assertEqual(result.status, CommitStatus.HOLD)
        self.assertEqual(self.runtime.version, 0)
        ledger = self.store.load_ledger(self.world_id)
        self.assertEqual(ledger["events"], [])
        self.assertEqual(ledger["idempotency"], [])
        self.assertIsNone(self.store.proposal_link("proposal-026"))

        with self.store._connection_scope() as db:
            db.execute("DROP TRIGGER inject_proposal_link_failure")
        self.assertTrue(self.store.verify_and_replay(self.world_id)[0])
        retried = self.runtime.commit(tx)
        self.assertEqual(retried.status, CommitStatus.COMMITTED)
        self.assertIsNotNone(self.store.proposal_link("proposal-026"))

    def test_lost_ack_after_atomic_link_commit_recovers_after_restart(self):
        tx = self.transaction()
        binding = self.register(tx)
        self.store._clear_binding_intent = (
            lambda *args: (_ for _ in ()).throw(RuntimeError("INJECTED_ACK_LOSS"))
        )
        first = self.runtime.commit(tx)
        # Events and proposal link were committed together; cleanup/ack failed.
        self.assertEqual(first.status, CommitStatus.HOLD)
        self.assertEqual(self.runtime.version, 0)
        link = self.store.proposal_link(binding.proposal_id)
        self.assertIsNotNone(link)
        ledger = self.store.load_ledger(self.world_id)
        self.assertEqual(len(ledger["events"]), 1)
        self.assertTrue(self.store.verify_and_replay(self.world_id)[0])

        reopened_store = ProposalBoundSQLiteLedgerStore(self.database_path)
        reopened = WorldRuntime(
            self.world_id, self.initial, ledger_store=reopened_store
        )
        self.assertEqual(reopened.version, 1)
        replay = reopened.commit(tx)
        self.assertEqual(replay.status, CommitStatus.IDEMPOTENT_REPLAY)
        self.assertEqual(reopened_store.proposal_link(binding.proposal_id)["payload_digest"],
                         binding.payload_digest)

    def test_stale_world_version_leaves_binding_pending_without_link_or_event(self):
        tx = self.transaction(expected=9)
        binding = self.register(tx)
        result = self.runtime.commit(tx)
        self.assertEqual(result.status, CommitStatus.HOLD)
        self.assertIn("WORLD_VERSION_CONFLICT", result.reasons)
        self.assertEqual(self.runtime.version, 0)
        self.assertIsNone(self.store.proposal_link(binding.proposal_id))
        ledger = self.store.load_ledger(self.world_id)
        self.assertEqual(ledger["events"], [])
        with self.store._connection_scope() as db:
            pending = db.execute(
                "SELECT COUNT(*) FROM proposal_binding_intents WHERE proposal_id=?",
                (binding.proposal_id,),
            ).fetchone()[0]
        self.assertEqual(pending, 1)

    def test_same_runtime_transaction_cannot_be_bound_to_two_proposals(self):
        tx = self.transaction()
        first = self.register(tx)
        second = self.binding(tx, proposal_id="proposal-other", receipt_id="receipt-other")
        result = self.store.register_proposal_binding(second)
        self.assertEqual(result.status.value, "REJECTED")
        self.assertIsNotNone(first)

    def test_same_proposal_cannot_be_bound_to_two_runtime_transactions(self):
        first_tx = self.transaction()
        first = self.register(first_tx)
        second_tx = self.transaction(
            transaction_id="tx-other", idem="idem-other", expected=0
        )
        second = self.binding(second_tx, proposal_id=first.proposal_id,
                              receipt_id="receipt-other")
        result = self.store.register_proposal_binding(second)
        self.assertEqual(result.status.value, "REJECTED")

    def test_tampered_durable_proposal_link_is_detected_on_replay(self):
        tx = self.transaction()
        binding = self.register(tx)
        committed = self.runtime.commit(tx)
        self.assertEqual(committed.status, CommitStatus.COMMITTED)
        with self.store._connection_scope() as db:
            db.execute(
                "UPDATE proposal_links SET payload_digest='tampered' WHERE proposal_id=?",
                (binding.proposal_id,),
            )
        ok, projection, errors = self.store.verify_and_replay(self.world_id)
        self.assertFalse(ok)
        self.assertIsNone(projection)
        self.assertIn("PROPOSAL_PAYLOAD_DIGEST_MISMATCH:tx-026", errors)


    def test_backup_preserves_pending_intent_for_post_restore_commit(self):
        tx = self.transaction()
        binding = self.register(tx)
        backup = os.path.join(self.tempdir.name, "pending-intent.backup.sqlite")
        restored_path = os.path.join(self.tempdir.name, "pending-intent.restored.sqlite")
        ok, manifest, reasons = self.store.create_backup(backup, self.world_id)
        self.assertTrue(ok, reasons)
        self.assertEqual(manifest["proposal_extension"]["pending_intent_count"], 1)
        restored, errors = ProposalBoundSQLiteLedgerStore.restore_backup(
            backup, restored_path, self.world_id, require_authenticated=False
        )
        self.assertIsNotNone(restored, errors)
        reopened = WorldRuntime(self.world_id, self.initial, ledger_store=restored)
        committed = reopened.commit(tx)
        self.assertEqual(committed.status, CommitStatus.COMMITTED)
        self.assertIsNotNone(restored.proposal_link(binding.proposal_id))
        self.assertTrue(restored.verify_and_replay(self.world_id)[0])

    def test_backup_restore_rejects_tampered_proposal_link(self):
        tx = self.transaction()
        binding = self.register(tx)
        committed = self.runtime.commit(tx)
        self.assertEqual(committed.status, CommitStatus.COMMITTED)
        backup = os.path.join(self.tempdir.name, "tampered-link.backup.sqlite")
        destination = os.path.join(self.tempdir.name, "tampered-link.restored.sqlite")
        ok, _, reasons = self.store.create_backup(backup, self.world_id)
        self.assertTrue(ok, reasons)
        connection = sqlite3.connect(backup)
        try:
            connection.execute(
                "UPDATE proposal_links SET payload_digest='tampered' WHERE proposal_id=?",
                (binding.proposal_id,),
            )
            connection.commit()
        finally:
            connection.close()
        restored, errors = ProposalBoundSQLiteLedgerStore.restore_backup(
            backup, destination, self.world_id, require_authenticated=False
        )
        self.assertIsNone(restored)
        self.assertTrue(any("BACKUP_LEDGER_INVALID" in error for error in errors))
        self.assertFalse(os.path.exists(destination))

    def test_backup_manifest_extension_digest_tampering_is_rejected(self):
        tx = self.transaction()
        self.register(tx)
        backup = os.path.join(self.tempdir.name, "tampered-manifest.backup.sqlite")
        destination = os.path.join(self.tempdir.name, "tampered-manifest.restored.sqlite")
        ok, _, reasons = self.store.create_backup(backup, self.world_id)
        self.assertTrue(ok, reasons)
        connection = sqlite3.connect(backup)
        try:
            row = connection.execute(
                "SELECT manifest_json FROM backup_manifest WHERE world_id=?",
                (self.world_id,),
            ).fetchone()
            manifest = __import__("json").loads(row[0])
            manifest["proposal_extension"]["proposal_links_sha256"] = "0" * 64
            connection.execute(
                "UPDATE backup_manifest SET manifest_json=? WHERE world_id=?",
                (__import__("json").dumps(manifest, ensure_ascii=False, sort_keys=True,
                                           separators=(",", ":")), self.world_id),
            )
            connection.commit()
        finally:
            connection.close()
        restored, errors = ProposalBoundSQLiteLedgerStore.restore_backup(
            backup, destination, self.world_id, require_authenticated=False
        )
        self.assertIsNone(restored)
        self.assertIn("BACKUP_MANIFEST_HASH_MISMATCH", errors)
        self.assertFalse(os.path.exists(destination))



    def test_runtime_backup_external_epoch_anchor_rejects_rollback(self):
        anchor = MonotonicEpochAnchor(1)
        backup = os.path.join(self.tempdir.name, "epoch-one.backup.sqlite")
        first_restore = os.path.join(self.tempdir.name, "epoch-one.restored.sqlite")
        ok, manifest, reasons = self.store.create_backup(
            backup, self.world_id, epoch_anchor=anchor
        )
        self.assertTrue(ok, reasons)
        self.assertEqual(manifest["proposal_extension"]["backup_epoch"], 1)

        restored, errors = ProposalBoundSQLiteLedgerStore.restore_backup(
            backup, first_restore, self.world_id,
            require_authenticated=False, epoch_anchor=anchor,
        )
        self.assertIsNotNone(restored, errors)

        anchor.value = 2
        rollback_destination = os.path.join(self.tempdir.name, "rollback.restored.sqlite")
        rejected, rollback_errors = ProposalBoundSQLiteLedgerStore.restore_backup(
            backup, rollback_destination, self.world_id,
            require_authenticated=False, epoch_anchor=anchor,
        )
        self.assertIsNone(rejected)
        self.assertIn("BACKUP_ROLLBACK_DETECTED", rollback_errors)
        self.assertFalse(os.path.exists(rollback_destination))

    def test_tampered_pending_intent_payload_is_detected_by_replay_verifier(self):
        tx = self.transaction()
        binding = self.register(tx)
        with self.store._connection_scope() as db:
            db.execute(
                "UPDATE proposal_binding_intents SET payload_digest='tampered' "
                "WHERE proposal_id=?",
                (binding.proposal_id,),
            )
        ok, projection, errors = self.store.verify_and_replay(self.world_id)
        self.assertFalse(ok)
        self.assertIsNone(projection)
        self.assertIn(
            "PROPOSAL_INTENT_PAYLOAD_DIGEST_MISMATCH:tx-026", errors
        )



    def test_backup_file_fsync_failure_after_link_recovers_on_retry(self):
        tx = self.transaction()
        binding = self.register(tx)
        committed = self.runtime.commit(tx)
        self.assertEqual(committed.status, CommitStatus.COMMITTED)
        backup = os.path.join(self.tempdir.name, "durable-retry.backup.sqlite")
        injected = DurabilityResult("HOLD", ("INJECTED_PARENT_FSYNC_FAILURE",))
        with patch(
            "filesystem_durability_prototype.fsync_directory",
            return_value=injected,
        ):
            ok, _, reasons = self.store.create_backup(backup, self.world_id)
        self.assertFalse(ok)
        self.assertTrue(os.path.isfile(backup))
        self.assertTrue(any("BACKUP_PUBLICATION_HOLD" in reason for reason in reasons))

        retried, manifest, retry_reasons = self.store.create_backup(backup, self.world_id)
        self.assertTrue(retried, retry_reasons)
        self.assertEqual(manifest["proposal_extension"]["proposal_link_count"], 1)

    def test_restore_file_fsync_failure_after_link_recovers_on_retry(self):
        tx = self.transaction()
        self.register(tx)
        committed = self.runtime.commit(tx)
        self.assertEqual(committed.status, CommitStatus.COMMITTED)
        backup = os.path.join(self.tempdir.name, "restore-source.backup.sqlite")
        ok, _, reasons = self.store.create_backup(backup, self.world_id)
        self.assertTrue(ok, reasons)
        destination = os.path.join(self.tempdir.name, "restore-durable-retry.sqlite")
        injected = DurabilityResult("HOLD", ("INJECTED_PARENT_FSYNC_FAILURE",))
        with patch(
            "filesystem_durability_prototype.fsync_directory",
            return_value=injected,
        ):
            first, first_reasons = ProposalBoundSQLiteLedgerStore.restore_backup(
                backup, destination, self.world_id, require_authenticated=False
            )
        self.assertIsNone(first)
        self.assertTrue(os.path.isfile(destination))
        self.assertTrue(any("RESTORE_PUBLICATION_HOLD" in reason for reason in first_reasons))

        restored, retry_reasons = ProposalBoundSQLiteLedgerStore.restore_backup(
            backup, destination, self.world_id, require_authenticated=False
        )
        self.assertIsNotNone(restored, retry_reasons)
        self.assertTrue(restored.verify_and_replay(self.world_id)[0])



if __name__ == "__main__":
    unittest.main()
