import unittest

from evidence_adapter import (
    BindingStatus, ProvenanceAttestation, bind_world_event_to_save_evidence,
)
from save_compiler import CompileStatus, SaveRequest, SaveType, compile_save
from world_runtime import WorldRuntime, WorldTransaction


class EvidenceAdapterTests(unittest.TestCase):
    def setUp(self):
        self.runtime = WorldRuntime("shanghai")
        tx = WorldTransaction(
            transaction_id="tx-1", idempotency_key="idem-1",
            world_id="shanghai", actor_id="npc-1", expected_version=0,
            operations=({
                "entity_id": "npc-1", "attribute": "mood",
                "event_type": "MOOD_CHANGED", "value": "curious",
            },),
            authority_verified=True, preconditions_met=True,
        )
        self.runtime.commit(tx)
        self.event = self.runtime.events[0]
        self.attestation = ProvenanceAttestation(
            attestation_ref="attest://route-a/e1", verified_by="trusted-ledger",
            verified=True, source_owner="world-runtime", route_id="route-a",
            world_time="2026-12-21T05:00:00Z",
        )

    def test_verified_event_maps_ledger_fact_and_external_provenance(self):
        result = bind_world_event_to_save_evidence(
            self.runtime, self.event.event_id, self.attestation
        )
        self.assertEqual(result.status, BindingStatus.BOUND)
        evidence = result.evidence
        self.assertEqual(evidence.event_id, self.event.event_id)
        self.assertEqual(evidence.owner, "world-runtime")
        self.assertEqual(evidence.route_id, "route-a")
        self.assertEqual(evidence.world_time, "2026-12-21T05:00:00Z")
        self.assertEqual(evidence.facts[0]["value"], "curious")
        self.assertEqual(evidence.facts[0]["event_hash"], self.event.event_hash)

    def test_bound_evidence_compiles_into_save_without_inventing_knowledge(self):
        bound = bind_world_event_to_save_evidence(
            self.runtime, self.event.event_id, self.attestation
        )
        request = SaveRequest(
            save_id="save-from-ledger", route_id="route-a", save_type=SaveType.HOT,
            source_owner="world-runtime", source_refs=(bound.evidence.ref,),
            cutoff_world_time="2026-12-21T05:10:00Z",
        )
        result = compile_save(request, [bound.evidence])
        self.assertEqual(result.status, CompileStatus.VALIDATED)
        self.assertEqual(result.artifact["facts"][0]["value"], "curious")
        self.assertEqual(result.artifact["knowledge_edges"], [])
        self.assertEqual(result.artifact["relation_evidence"], [])

    def test_missing_attestation_holds(self):
        result = bind_world_event_to_save_evidence(
            self.runtime, self.event.event_id, None
        )
        self.assertEqual(result.status, BindingStatus.HOLD)
        self.assertIn("PROVENANCE_ATTESTATION_MISSING", result.reasons)
        self.assertIsNone(result.evidence)

    def test_unverified_attestation_holds(self):
        bad = ProvenanceAttestation(**{
            **self.attestation.__dict__, "verified": False
        })
        result = bind_world_event_to_save_evidence(
            self.runtime, self.event.event_id, bad
        )
        self.assertEqual(result.status, BindingStatus.HOLD)
        self.assertIn("PROVENANCE_ATTESTATION_NOT_VERIFIED", result.reasons)

    def test_incomplete_attestation_holds(self):
        bad = ProvenanceAttestation(**{
            **self.attestation.__dict__, "route_id": ""
        })
        result = bind_world_event_to_save_evidence(
            self.runtime, self.event.event_id, bad
        )
        self.assertEqual(result.status, BindingStatus.HOLD)
        self.assertIn("PROVENANCE_ATTESTATION_INCOMPLETE", result.reasons)

    def test_unknown_event_holds(self):
        result = bind_world_event_to_save_evidence(
            self.runtime, "not-here", self.attestation
        )
        self.assertEqual(result.status, BindingStatus.HOLD)
        self.assertIn("WORLD_EVENT_NOT_FOUND", result.reasons)

    def test_tampered_ledger_rejected(self):
        object.__setattr__(self.runtime._events[0], "value", "tampered")
        result = bind_world_event_to_save_evidence(
            self.runtime, self.event.event_id, self.attestation
        )
        self.assertEqual(result.status, BindingStatus.REJECTED)
        self.assertTrue(any(
            reason.startswith("LEDGER_INTEGRITY_FAILURE:")
            for reason in result.reasons
        ))


if __name__ == "__main__":
    unittest.main()
