"""EQ25-R1 equipment custody integrated with Alpha-1.2 and BETA-1 contracts.
All inputs are synthetic; no native L9/O9/Radar provider or external effect.
"""
import copy
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent))
sys.path.insert(0, str(ROOT.parent / "equipment_fixture"))

from ranace_runtime import TaskEnvelope, build_fixture_runtime
from beta1_contracts import (
    create_checkpoint, create_receipt, consume_receipt,
    create_work_index_entry, resolve_work_index_entry,
    classify_operational_copy, decide_recovery,
)
import equipment_cycle


class Beta1EquipmentIntegration(unittest.TestCase):
    def test_eq25r1_equipment_cycle_binds_to_beta_receipt_checkpoint_index(self):
        state = {
            "schema": 1, "owner": "NODE-512", "host": "EPHEMERAL",
            "tasks": [{"id": "EQ-CYCLE-001", "state": "ACTIVE",
                       "next": "Recheck equipment evidence", "effect": "NONE"}],
            "constraints": ["NO-WORK", "TEST_FIXTURE_ONLY", "NO_LIVE_HOST", "NO_NEW_COST"],
            "sources": ["#189", "#202", "#212"],
        }
        retrieval = {
            "capability": "RETRIEVAL_MODULE", "version": "L9REG-1.3.2",
            "caller": "NODE-512", "source": "fixture://retrieval/001",
            "blob": "a" * 40, "status": "SUCCESS", "binding": "CONNECTOR_BOUND",
            "interface_ref": "fixture://L9/receipt/001", "gap": "",
        }
        observation = {
            "cycle": "EQ-CYCLE-001", "round": 1, "owner": "MAIN_SAC_O9",
            "competition_ref": "fixture://competition/001",
            "observation_ref": "fixture://observation/001",
            "visibility": {"red": 1, "blue": 0},
            "dark_zones": ["zone-3"], "suppression": ["synthetic"],
            "closure": "fixture observation only", "status": "OBSERVED",
        }
        signals = [{
            "target_ref": "fixture://target/001", "tension_level": "LOW",
            "reason_refs": ["fixture://reason/001"],
            "suggested_direction": "OWNER_REVIEW_ONLY",
        }]
        retrieval_original = copy.deepcopy(retrieval)
        observation_original = copy.deepcopy(observation)
        signals_original = copy.deepcopy(signals)

        packet = equipment_cycle.build(
            state, "PREPARED_NOT_CONSUMED", retrieval, observation, "AVAILABLE", signals
        )
        # Mutating caller-owned inputs after build must not mutate pinned receipts.
        retrieval["source"] = "tampered"
        observation["visibility"]["red"] = 999
        signals[0]["reason_refs"].append("tampered")
        self.assertEqual(packet["equipment"]["l9"]["body"], retrieval_original)
        self.assertEqual(packet["equipment"]["lamp"]["body"], observation_original)
        self.assertEqual(packet["equipment"]["radar"]["body"]["signals"], signals_original)

        reopened = equipment_cycle.reopen(packet, packet["save"]["sha256"])
        self.assertFalse(reopened["dispatch"])
        self.assertIsNone(reopened["grant"])
        self.assertEqual(reopened["binding"], "RECHECK_REQUIRED")
        self.assertEqual(reopened["trace"], "REFERENCE_READY")
        self.assertEqual(reopened["radar"], "OWNER_REVIEW")

        equipment_digest = packet["save"]["sha256"]
        receipt = create_receipt(
            receipt_id="receipt-EQ-CYCLE-001",
            request_digest=equipment_digest,
            contract_digest="EQ25R1-EQUIPMENT-CYCLE-CONTRACT",
            state="CONFIRMED",
            body={"equipment": packet["equipment"], "save_digest": equipment_digest},
            evidence_ref="equipment-save:" + equipment_digest,
            confirmer_claim="TEST_FIXTURE_ONLY",
        )
        consumed = consume_receipt(
            receipt,
            expected_receipt_digest=receipt["receipt_digest"],
            expected_request_digest=equipment_digest,
            expected_contract_digest="EQ25R1-EQUIPMENT-CYCLE-CONTRACT",
        )
        self.assertEqual(consumed["state"], "CONFIRMED")
        self.assertFalse(consumed["dispatch"])
        self.assertEqual(consumed["authority_status"], "NOT_ESTABLISHED_BY_RECEIPT")

        checkpoint = create_checkpoint(
            checkpoint_id="checkpoint-EQ-CYCLE-001",
            owner_id="NODE-512",
            namespace="LH-N-140/BETA1",
            schema_version="1",
            captured_at="fixture-time",
            payload={
                "schema": 1, "owner": "NODE-512", "host": "EPHEMERAL",
                "constraints": state["constraints"],
                "sources": [*state["sources"], "EQ:" + equipment_digest,
                            "RECEIPT:" + receipt["receipt_digest"]],
                "tasks": [{"id": "EQ-CYCLE-001", "state": "ACTIVE",
                           "effect": "NONE", "next": "Recheck equipment evidence"}],
            },
        )
        index = create_work_index_entry(
            entry_id="index-EQ-CYCLE-001", work_id="EQ-CYCLE-001",
            owner_id="NODE-512", namespace="LH-N-140/BETA1",
            checkpoint=checkpoint, updated_at="fixture-time",
        )
        resolved = resolve_work_index_entry(
            index, {checkpoint["checkpoint_id"]: checkpoint},
            expected_owner="NODE-512", expected_namespace="LH-N-140/BETA1",
        )
        self.assertEqual(resolved["checkpoint"]["record_digest"], checkpoint["record_digest"])
        self.assertFalse(resolved["index_is_authoritative_state"])

        copy_record = copy.deepcopy(checkpoint)
        relation = classify_operational_copy(checkpoint, copy_record)
        self.assertEqual(relation["relation"], "COPY_OPERATIONAL")
        self.assertFalse(relation["causal_succession"])

        recovery = decide_recovery(
            effect_state="UNKNOWN", checkpoint_valid=True,
            ledger_reconciled=False, current_authority="ALLOW",
        )
        self.assertEqual(recovery["decision"], "RECONCILE")
        self.assertFalse(recovery["dispatch"])
        self.assertIsNone(recovery["grant"])

    def test_tampered_equipment_packet_fails_closed(self):
        state = {
            "schema": 1, "owner": "NODE-512", "host": "EPHEMERAL",
            "tasks": [{"id": "T", "state": "ACTIVE", "next": "verify", "effect": "NONE"}],
            "constraints": ["NO-WORK"], "sources": ["#202"],
        }
        retrieval = {
            "capability": "RETRIEVAL_MODULE", "version": "L9REG-1.3.2",
            "caller": "NODE-512", "source": "fixture://retrieval/002",
            "blob": "b" * 40, "status": "SUCCESS", "binding": "CONNECTOR_BOUND",
            "interface_ref": "fixture://L9/receipt/002", "gap": "",
        }
        observation = {
            "cycle": "C2", "round": 1, "owner": "MAIN_SAC_O9",
            "competition_ref": "fixture://competition/002",
            "observation_ref": "fixture://observation/002",
            "visibility": {"red": 0}, "dark_zones": [],
            "suppression": [], "closure": "fixture", "status": "OBSERVED",
        }
        packet = equipment_cycle.build(
            state, "PREPARED_NOT_CONSUMED", retrieval, observation, "GAP", []
        )
        tampered = copy.deepcopy(packet)
        tampered["equipment"]["lamp"]["body"]["visibility"]["red"] = 99
        with self.assertRaises(ValueError):
            equipment_cycle.reopen(tampered, packet["save"]["sha256"])


if __name__ == "__main__":
    unittest.main()
