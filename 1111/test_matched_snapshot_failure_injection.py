import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import matched_snapshot_prototype as matched
import filesystem_durability_prototype as fsdurable
from durable_replay_registry_prototype import (
    DurableReplayRegistry, MonotonicEpochAnchor, NonceScope,
)
from filesystem_durability_prototype import DurabilityResult
from matched_snapshot_prototype import (
    create_matched_snapshot, restore_matched_snapshot,
)
from proposal_bound_sqlite_ledger_prototype import ProposalBoundSQLiteLedgerStore
from proposal_runtime_handoff_prototype import ProposalBinding
from world_runtime import WorldRuntime, WorldTransaction


class MatchedSnapshotFailureInjectionTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.registry_path = os.path.join(self.tempdir.name, "registry.sqlite")
        self.runtime_path = os.path.join(self.tempdir.name, "runtime.sqlite")
        self.registry = DurableReplayRegistry(self.registry_path)
        self.runtime_store = ProposalBoundSQLiteLedgerStore(self.runtime_path)
        self.world_id = "shanghai-banquet-030"
        self.initial = {"npc-host": {"current_action": "INTRODUCE_GUESTS"}}
        self.runtime = WorldRuntime(
            self.world_id, self.initial, ledger_store=self.runtime_store
        )
        self.anchor = MonotonicEpochAnchor(1)
        self.scope = NonceScope(
            "ranace-issuer", "key-1", "bridge-1111",
            "world-transaction-gate", 1, "nonce-030",
        )
        self.assertEqual(
            self.registry.register_pending(self.scope, expires_at=9000).status,
            "REGISTERED",
        )

    def tearDown(self):
        self.tempdir.cleanup()

    def tx(self, *, transaction_id="tx-030", idem="idem-030", expected=0,
           value="WAIT_FOR_GUEST"):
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

    def accepted_binding(self, tx=None, *, proposal_id="proposal-030",
                         receipt_id="receipt-030"):
        tx = tx or self.tx()
        binding = ProposalBinding.from_transaction(
            proposal_id=proposal_id,
            receipt_id=receipt_id,
            receipt_digest="receipt-digest-030",
            contract_digest="contract-digest-030",
            transaction=tx,
        )
        consumed = self.registry.consume(
            self.scope, receipt_id=binding.receipt_id,
            payload_digest=binding.payload_digest,
            proposal_id=binding.proposal_id, now=1000,
        )
        self.assertEqual(consumed.status, "CONSUMED")
        registered = self.runtime_store.register_proposal_binding(binding)
        self.assertEqual(registered.status.value, "APPENDED")
        return tx, binding

    def make_pair(self, name="pair"):
        directory = os.path.join(self.tempdir.name, name)
        status, snapshot_id, reasons = create_matched_snapshot(
            self.registry, self.runtime_store, self.world_id,
            directory, self.anchor,
        )
        self.assertEqual(status, "CREATED", reasons)
        return directory, snapshot_id

    def assert_no_staging(self):
        leftovers = [
            name for name in os.listdir(self.tempdir.name)
            if name.startswith(".1111-matched-snapshot-")
            or name.startswith(".1111-matched-restore-")
        ]
        self.assertEqual(leftovers, [])

    def test_create_publish_ack_loss_is_recovered_idempotently(self):
        self.accepted_binding()
        destination = os.path.join(self.tempdir.name, "create-ack-lost")
        original_publish = matched.publish_directory_durable

        def publish_then_lose_ack(source, target, expected_digest):
            result = original_publish(source, target, expected_digest)
            if target == destination and result.status == "PUBLISHED":
                raise RuntimeError("INJECTED_PUBLISH_ACK_LOSS")
            return result

        with patch("matched_snapshot_prototype.publish_directory_durable", side_effect=publish_then_lose_ack):
            first, _, reasons = create_matched_snapshot(
                self.registry, self.runtime_store, self.world_id,
                destination, self.anchor,
            )
        self.assertEqual(first, "HOLD")
        self.assertTrue(os.path.isdir(destination))
        second, snapshot_id, retry_reasons = create_matched_snapshot(
            self.registry, self.runtime_store, self.world_id,
            destination, self.anchor,
        )
        self.assertEqual(second, "ALREADY_PUBLISHED", retry_reasons)
        self.assertTrue(snapshot_id)
        self.assert_no_staging()

    def test_restore_publish_ack_loss_is_recovered_idempotently(self):
        self.accepted_binding()
        source, _ = self.make_pair("restore-source")
        destination = os.path.join(self.tempdir.name, "restore-ack-lost")
        original_publish = matched.publish_directory_durable

        def publish_then_lose_ack(src, target, expected_digest):
            result = original_publish(src, target, expected_digest)
            if target == destination and result.status == "PUBLISHED":
                raise RuntimeError("INJECTED_RESTORE_ACK_LOSS")
            return result

        with patch("matched_snapshot_prototype.publish_directory_durable", side_effect=publish_then_lose_ack):
            first, _, _, reasons = restore_matched_snapshot(
                source, destination, self.world_id, self.anchor
            )
        self.assertEqual(first, "HOLD")
        self.assertTrue(os.path.isdir(destination))
        second, registry, runtime_store, retry_reasons = restore_matched_snapshot(
            source, destination, self.world_id, self.anchor
        )
        self.assertEqual(second, "ALREADY_RESTORED", retry_reasons)
        self.assertEqual(registry.proposal_state("proposal-030"), "ACCEPTED")
        self.assert_no_staging()

    def test_registry_first_runtime_restore_failure_cleans_staging(self):
        self.accepted_binding()
        source, _ = self.make_pair("registry-first-source")
        runtime_backup = os.path.join(source, "runtime.sqlite")
        connection = sqlite3.connect(runtime_backup)
        try:
            row = connection.execute(
                "SELECT manifest_json FROM backup_manifest WHERE world_id=?",
                (self.world_id,),
            ).fetchone()
            import json
            manifest = json.loads(row[0])
            manifest["proposal_extension"]["snapshot_id"] = "wrong-snapshot"
            connection.execute(
                "UPDATE backup_manifest SET manifest_json=? WHERE world_id=?",
                (json.dumps(manifest, ensure_ascii=False, sort_keys=True,
                            separators=(",", ":")), self.world_id),
            )
            connection.commit()
        finally:
            connection.close()
        destination = os.path.join(self.tempdir.name, "registry-first-restore-fail")
        status, registry, runtime_store, reasons = restore_matched_snapshot(
            source, destination, self.world_id, self.anchor,
            restore_order="registry_first",
        )
        self.assertEqual(status, "HOLD")
        self.assertIn("RUNTIME_RESTORE_FAILED", reasons[0])
        self.assertFalse(os.path.exists(destination))
        self.assert_no_staging()

    def test_runtime_first_registry_restore_failure_cleans_staging(self):
        self.accepted_binding()
        source, _ = self.make_pair("runtime-first-source")
        registry_backup = os.path.join(source, "registry.sqlite")
        with open(registry_backup, "wb") as handle:
            handle.write(b"not-a-sqlite-database")
        destination = os.path.join(self.tempdir.name, "runtime-first-restore-fail")
        status, registry, runtime_store, reasons = restore_matched_snapshot(
            source, destination, self.world_id, self.anchor,
            restore_order="runtime_first",
        )
        self.assertEqual(status, "HOLD")
        self.assertIn("MATCHED_SNAPSHOT_RESTORE_FAILED", reasons[0])
        self.assertFalse(os.path.exists(destination))
        self.assert_no_staging()

    def test_runtime_source_mutation_during_capture_aborts_pair(self):
        tx, binding = self.accepted_binding()
        original_backup = self.runtime_store.create_backup

        def mutate_runtime_after_backup(*args, **kwargs):
            result = original_backup(*args, **kwargs)
            extra_tx = self.tx(
                transaction_id="tx-extra-030", idem="idem-extra-030",
                expected=0, value="WAIT_FOR_SECOND_GUEST",
            )
            extra_binding = ProposalBinding.from_transaction(
                proposal_id="orphan-runtime-proposal",
                receipt_id="orphan-runtime-receipt",
                receipt_digest="orphan-receipt-digest",
                contract_digest="orphan-contract-digest",
                transaction=extra_tx,
            )
            registered = self.runtime_store.register_proposal_binding(extra_binding)
            self.assertEqual(registered.status.value, "APPENDED")
            committed = self.runtime.commit(extra_tx)
            self.assertEqual(committed.status.value, "COMMITTED")
            return result

        self.runtime_store.create_backup = mutate_runtime_after_backup
        destination = os.path.join(self.tempdir.name, "runtime-source-mutated")
        status, _, reasons = create_matched_snapshot(
            self.registry, self.runtime_store, self.world_id,
            destination, self.anchor,
        )
        self.assertEqual(status, "HOLD")
        self.assertIn("RUNTIME_CHANGED_DURING_SNAPSHOT", reasons)
        self.assertFalse(os.path.exists(destination))
        self.assert_no_staging()

    def test_destination_race_does_not_overwrite_or_publish_partial_pair(self):
        self.accepted_binding()
        destination = os.path.join(self.tempdir.name, "destination-race")
        original_rename = os.rename

        def create_destination_then_fail(source, target):
            if target == destination and not os.path.exists(target):
                os.mkdir(target)
                raise FileExistsError("INJECTED_DESTINATION_RACE")
            return original_rename(source, target)

        with patch("filesystem_durability_prototype.os.rename", side_effect=create_destination_then_fail):
            status, _, reasons = create_matched_snapshot(
                self.registry, self.runtime_store, self.world_id,
                destination, self.anchor,
            )
        self.assertEqual(status, "HOLD")
        self.assertTrue(os.path.isdir(destination))
        self.assertEqual(os.listdir(destination), [])
        self.assertIn("PUBLISHED_DIRECTORY_DIGEST_MISMATCH", reasons[0])
        self.assert_no_staging()


    def test_create_pair_parent_fsync_failure_recovers_on_retry(self):
        self.accepted_binding()
        destination = os.path.join(self.tempdir.name, "create-fsync-failure")
        synced = DurabilityResult("SYNCED")
        failed = DurabilityResult("HOLD", ("INJECTED_PARENT_FSYNC_FAILURE",))
        with patch(
            "filesystem_durability_prototype.fsync_directory",
            side_effect=[synced, synced, synced, failed],
        ):
            first, _, reasons = create_matched_snapshot(
                self.registry, self.runtime_store, self.world_id,
                destination, self.anchor,
            )
        self.assertEqual(first, "HOLD")
        self.assertTrue(os.path.isdir(destination))
        second, snapshot_id, retry_reasons = create_matched_snapshot(
            self.registry, self.runtime_store, self.world_id,
            destination, self.anchor,
        )
        self.assertEqual(second, "ALREADY_PUBLISHED", retry_reasons)
        self.assertTrue(snapshot_id)

    def test_restore_pair_parent_fsync_failure_recovers_on_retry(self):
        self.accepted_binding()
        source, _ = self.make_pair("restore-fsync-source")
        destination = os.path.join(self.tempdir.name, "restore-fsync-failure")
        synced = DurabilityResult("SYNCED")
        failed = DurabilityResult("HOLD", ("INJECTED_PARENT_FSYNC_FAILURE",))
        with patch(
            "filesystem_durability_prototype.fsync_directory",
            side_effect=[synced, synced, synced, failed],
        ):
            first, _, _, reasons = restore_matched_snapshot(
                source, destination, self.world_id, self.anchor
            )
        self.assertEqual(first, "HOLD")
        self.assertTrue(os.path.isdir(destination))
        second, registry, runtime_store, retry_reasons = restore_matched_snapshot(
            source, destination, self.world_id, self.anchor
        )
        self.assertEqual(second, "ALREADY_RESTORED", retry_reasons)
        self.assertEqual(registry.proposal_state("proposal-030"), "ACCEPTED")



if __name__ == "__main__":
    unittest.main()
