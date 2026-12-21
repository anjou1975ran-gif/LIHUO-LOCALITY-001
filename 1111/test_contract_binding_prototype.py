import copy
import unittest

from contract_binding_prototype import (
    GateReceipt, InProcessBoundBridge, InProcessReceiptIssuer, canonical_digest,
)


class ContractBindingPrototypeTests(unittest.TestCase):
    def setUp(self):
        self.issuer = InProcessReceiptIssuer("ranace-test-issuer")
        self.bridge = InProcessBoundBridge(self.issuer)
        self.contract = {
            "contract_id": "contract-001",
            "path_id": "path-wait",
            "world_id": "shanghai-banquet-001",
            "actor_id": "npc-host",
            "action_type": "wait-for-guest",
            "capability": "social-action",
            "grant_id": "grant-001",
            "expected_world_version": 4,
            "idempotency_key": "idem-001",
        }
        self.operations = [{
            "operation_id": "op-001",
            "entity_id": "npc-host",
            "attribute": "current_action",
            "event_type": "NPC_ACTION_SELECTED",
            "value": "WAIT_FOR_GUEST",
        }]
        self.receipt = self.issuer.issue(
            status="READY",
            decision_id="decision-001",
            path_id="path-wait",
            grounding_digest="grounding-sha256",
            contract=self.contract,
            operations=self.operations,
            grant_snapshot_digest="grant-snapshot-sha256",
            nonce="nonce-001",
        )

    def test_valid_receipt_accepts_exact_contract_and_operations(self):
        result = self.bridge.prepare(
            self.receipt, self.contract, self.operations,
            current_world_version=4,
        )
        self.assertTrue(result.accepted)
        self.assertEqual(result.reasons, ())
        self.assertEqual(result.contract_digest, canonical_digest(self.contract))
        self.assertEqual(
            result.operations_digest, canonical_digest(self.operations)
        )

    def test_contract_substitution_is_rejected(self):
        changed = dict(self.contract, action_type="delete-world")
        result = self.bridge.prepare(
            self.receipt, changed, self.operations, current_world_version=4
        )
        self.assertFalse(result.accepted)
        self.assertIn("CONTRACT_DIGEST_MISMATCH", result.reasons)

    def test_path_substitution_is_rejected(self):
        changed = dict(self.contract, path_id="path-admin")
        result = self.bridge.prepare(
            self.receipt, changed, self.operations, current_world_version=4
        )
        self.assertFalse(result.accepted)
        self.assertIn("PATH_ID_MISMATCH", result.reasons)

    def test_operation_substitution_is_rejected(self):
        changed = [dict(self.operations[0], event_type="ADMIN_OVERRIDE")]
        result = self.bridge.prepare(
            self.receipt, self.contract, changed, current_world_version=4
        )
        self.assertFalse(result.accepted)
        self.assertIn("OPERATION_MANIFEST_DIGEST_MISMATCH", result.reasons)

    def test_stale_world_version_is_rejected(self):
        result = self.bridge.prepare(
            self.receipt, self.contract, self.operations,
            current_world_version=5,
        )
        self.assertFalse(result.accepted)
        self.assertIn("WORLD_VERSION_STALE", result.reasons)

    def test_receipt_from_another_issuer_is_rejected(self):
        other = InProcessReceiptIssuer("other-issuer")
        forged = other.issue(
            status="READY", decision_id="decision-x", path_id="path-wait",
            grounding_digest="grounding-sha256", contract=self.contract,
            operations=self.operations, grant_snapshot_digest="grant-snapshot",
            nonce="nonce-x",
        )
        result = self.bridge.prepare(
            forged, self.contract, self.operations, current_world_version=4
        )
        self.assertFalse(result.accepted)
        self.assertIn("GATE_RECEIPT_PROVENANCE_INVALID", result.reasons)

    def test_caller_constructed_receipt_without_capability_is_rejected(self):
        forged = GateReceipt(
            decision_id=self.receipt.decision_id,
            issuer_id=self.receipt.issuer_id,
            status="READY",
            path_id=self.receipt.path_id,
            grounding_digest=self.receipt.grounding_digest,
            contract_digest=self.receipt.contract_digest,
            operations_digest=self.receipt.operations_digest,
            world_id=self.receipt.world_id,
            expected_world_version=self.receipt.expected_world_version,
            grant_snapshot_digest=self.receipt.grant_snapshot_digest,
            nonce="nonce-forged",
            _issuer_capability=object(),
        )
        result = self.bridge.prepare(
            forged, self.contract, self.operations, current_world_version=4
        )
        self.assertFalse(result.accepted)
        self.assertIn("GATE_RECEIPT_PROVENANCE_INVALID", result.reasons)

    def test_receipt_nonce_is_single_use(self):
        first = self.bridge.prepare(
            self.receipt, self.contract, self.operations, current_world_version=4
        )
        second = self.bridge.prepare(
            self.receipt, self.contract, self.operations, current_world_version=4
        )
        self.assertTrue(first.accepted)
        self.assertFalse(second.accepted)
        self.assertIn("GATE_RECEIPT_REPLAYED", second.reasons)

    def test_canonical_digest_ignores_mapping_key_order(self):
        left = {"a": 1, "b": {"x": 2, "y": 3}}
        right = {"b": {"y": 3, "x": 2}, "a": 1}
        self.assertEqual(canonical_digest(left), canonical_digest(right))

    def test_non_ready_decision_cannot_issue_receipt(self):
        with self.assertRaisesRegex(ValueError, "ONLY_READY_DECISIONS"):
            self.issuer.issue(
                status="HOLD", decision_id="hold-001", path_id="path-wait",
                grounding_digest="grounding", contract=self.contract,
                operations=self.operations, grant_snapshot_digest="grant",
                nonce="nonce-hold",
            )


if __name__ == "__main__":
    unittest.main()
