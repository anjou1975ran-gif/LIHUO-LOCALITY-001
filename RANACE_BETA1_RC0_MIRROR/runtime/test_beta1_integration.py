"""Cross-layer candidate tests. Run only with the exact pinned Alpha-1.2 fixture runtime."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from ranace_runtime import TaskEnvelope, build_fixture_runtime, fixture_request, REGISTRY, digest as runtime_digest
from beta1_contracts import (
    create_checkpoint, create_receipt, consume_receipt, create_work_index_entry,
    resolve_work_index_entry, classify_copy, decide_recovery, ContractError,
)

class Beta1Alpha12Integration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.rt, self.grants = build_fixture_runtime(self.root, now=1000)

    def tearDown(self):
        self.tmp.cleanup()

    def make_task(self, task_id):
        cap = "file.workspace/1.0.0/create"
        env = TaskEnvelope(task_id, "LH-N-140", "LH-N-140", "Create a bounded fixture note",
            (cap,), proposed_steps=({
                "step_id":"create", "capability":cap, "grant_id":"fixture-grant",
                "args":{"name":task_id+".txt", "content":"fixture-only"}
            },), created_at=1000)
        self.rt.create_task(env)
        return cap

    def test_confirmed_effect_binds_to_receipt_checkpoint_and_index(self):
        task_id = "beta1-integration"
        cap = self.make_task(task_id)
        step = self.rt.run_next_step(task_id)
        self.assertEqual(step["state"], "CONFIRMED")
        raw = step["result"]
        self.assertEqual(raw["state"], "CONFIRMED")
        request_id = raw["request_id"]
        events = self.rt.ledger.events_for(request_id)
        self.assertEqual([e["event_type"] for e in events], ["ADMITTED", "FINISHED"])
        event_hash = events[-1]["event_hash"]

        receipt = create_receipt(receipt_id="receipt-"+task_id,
            request_digest=raw["request_digest"], contract_digest=raw["contract_digest"],
            state="CONFIRMED", body={"output":raw["output"],"reason":raw["reason"]},
            evidence_ref="ledger-event:"+event_hash, confirmer_claim="fixture-adapter-verified")
        consumed = consume_receipt(receipt, expected_receipt_digest=receipt["receipt_digest"],
            expected_request_digest=raw["request_digest"], expected_contract_digest=raw["contract_digest"])
        self.assertEqual(consumed["state"], "CONFIRMED")
        self.assertFalse(consumed["dispatch"])
        self.assertEqual(consumed["authority_status"], "NOT_ESTABLISHED_BY_RECEIPT")

        task = self.rt.ledger.task_record(task_id)
        checkpoint = create_checkpoint(checkpoint_id="cp-"+task_id, owner_id="LH-N-140",
            namespace="LH-N-140/BETA1-FIXTURE", schema_version="1",
            captured_at="fixture-time", payload={"task_id":task_id,"task_digest":task["task_digest"],
            "ledger_tail":event_hash,"runtime_mode":self.rt.profile.mode})
        index = create_work_index_entry(entry_id="idx-"+task_id, work_id=task_id,
            owner_id="LH-N-140", namespace="LH-N-140/BETA1-FIXTURE",
            checkpoint=checkpoint, updated_at="fixture-time")
        resolved = resolve_work_index_entry(index, {checkpoint["checkpoint_id"]:checkpoint},
            expected_owner="LH-N-140", expected_namespace="LH-N-140/BETA1-FIXTURE")
        self.assertEqual(resolved["checkpoint"]["record_digest"], checkpoint["record_digest"])
        self.assertFalse(resolved["index_is_authoritative_state"])
        self.assertEqual(classify_copy(checkpoint, copy.deepcopy(checkpoint))["standing"], "CONFIRMED_IDENTITY_COPY")

    def test_admitted_without_finish_stays_unknown_and_no_redispatch(self):
        task_id = "beta1-unknown"
        cap = "file.workspace/1.0.0/create"
        self.make_task(task_id)
        step = self.rt.ledger.task_record(task_id)["proposed_steps"][0]
        request_id = "step-" + runtime_digest({"task_id":task_id,"step_id":step["step_id"]})[:32]
        contract = REGISTRY[cap]
        request = fixture_request(request_id, "LH-N-140", "fixture-grant", "file.workspace", "create",
            step["args"], task_id=task_id, execution_mode="TASK_BOUND")
        self.rt.ledger.admit(request_id, runtime_digest(request), contract.contract_digest)
        result = self.rt.run_next_step(task_id)
        self.assertEqual(result["state"], "UNKNOWN")
        self.assertFalse((self.root/"workspace"/(task_id+".txt")).exists())
        decision = decide_recovery(effect_state="UNKNOWN", checkpoint_valid=True,
            ledger_reconciled=False, current_authority="ALLOW")
        self.assertEqual(decision["decision"], "RECONCILE")
        self.assertFalse(decision["dispatch"])
        self.assertIsNone(decision["grant"])

    def test_revoked_fixture_grant_blocks_adapter_effect(self):
        task_id = "beta1-revoked"
        self.make_task(task_id)
        self.grants.revoke("fixture-grant")
        result = self.rt.run_next_step(task_id)
        self.assertEqual(result["state"], "DENIED")
        self.assertFalse((self.root/"workspace"/(task_id+".txt")).exists())

    def test_stop_blocks_later_effect(self):
        task_id = "beta1-stopped"
        self.make_task(task_id)
        self.rt.stop_task(task_id, "fixture stop")
        result = self.rt.run_next_step(task_id)
        self.assertEqual(result["state"], "STOPPED")
        self.assertFalse((self.root/"workspace"/(task_id+".txt")).exists())

if __name__ == "__main__":
    unittest.main()
