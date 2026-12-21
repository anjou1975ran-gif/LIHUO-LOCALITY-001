import unittest

from contract_binding_prototype import (
    GateReceipt, InProcessBoundBridge, InProcessReceiptIssuer, canonical_digest,
)


class ContractBindingBoundaryAttackTests(unittest.TestCase):
    def setUp(self):
        self.issuer = InProcessReceiptIssuer("ranace-test-issuer")
        self.bridge = InProcessBoundBridge(self.issuer)
        self.contract = {
            "contract_id": "contract-001", "path_id": "path-wait",
            "world_id": "shanghai-banquet-001", "actor_id": "npc-host",
            "action_type": "wait-for-guest", "capability": "social-action",
            "grant_id": "grant-001", "expected_world_version": 4,
            "idempotency_key": "idem-001",
        }
        self.operations = [{
            "operation_id": "op-001", "entity_id": "npc-host",
            "attribute": "current_action", "event_type": "NPC_ACTION_SELECTED",
            "value": "WAIT_FOR_GUEST",
        }]
        self.receipt = self.issuer.issue(
            status="READY", decision_id="decision-001", path_id="path-wait",
            grounding_digest="grounding-sha256", contract=self.contract,
            operations=self.operations, grant_snapshot_digest="grant-snapshot",
            nonce="nonce-001",
        )

    def test_leaked_same_process_capability_can_forge_receipt(self):
        leaked = self.receipt._issuer_capability
        forged = GateReceipt(
            decision_id="forged", issuer_id=self.receipt.issuer_id,
            status="READY", path_id=self.receipt.path_id,
            grounding_digest=self.receipt.grounding_digest,
            contract_digest=self.receipt.contract_digest,
            operations_digest=self.receipt.operations_digest,
            world_id=self.receipt.world_id,
            expected_world_version=self.receipt.expected_world_version,
            grant_snapshot_digest=self.receipt.grant_snapshot_digest,
            nonce="nonce-forged", _issuer_capability=leaked,
        )
        result = self.bridge.prepare(
            forged, self.contract, self.operations, current_world_version=4
        )
        self.assertTrue(result.accepted)

    def test_new_bridge_instance_forgets_consumed_nonce(self):
        first = self.bridge.prepare(
            self.receipt, self.contract, self.operations, current_world_version=4
        )
        restarted = InProcessBoundBridge(self.issuer)
        replay = restarted.prepare(
            self.receipt, self.contract, self.operations, current_world_version=4
        )
        self.assertTrue(first.accepted)
        self.assertTrue(replay.accepted)

    def test_rotated_issuer_rejects_old_receipt(self):
        rotated = InProcessBoundBridge(InProcessReceiptIssuer("issuer-v2"))
        result = rotated.prepare(
            self.receipt, self.contract, self.operations, current_world_version=4
        )
        self.assertFalse(result.accepted)
        self.assertIn("GATE_RECEIPT_PROVENANCE_INVALID", result.reasons)

    def test_unicode_normalization_forms_have_distinct_digests(self):
        composed = {"guest": chr(0x00E9)}
        decomposed = {"guest": chr(0x0065) + chr(0x0301)}
        self.assertNotEqual(canonical_digest(composed), canonical_digest(decomposed))

    def test_integer_and_float_representations_have_distinct_digests(self):
        self.assertNotEqual(canonical_digest({"value": 1}), canonical_digest({"value": 1.0}))

    def test_non_finite_float_is_rejected(self):
        with self.assertRaises(ValueError):
            canonical_digest({"value": float("nan")})


if __name__ == "__main__":
    unittest.main()
