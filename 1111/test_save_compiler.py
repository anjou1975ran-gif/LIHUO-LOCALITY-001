import unittest

from save_compiler import (
    CompileStatus, SaveRequest, SaveType, SourceEvidence, compile_save
)


class SaveCompilerTests(unittest.TestCase):
    def evidence(self, **overrides):
        values = dict(
            ref="event://e1", owner="world-runtime", route_id="route-a",
            event_id="e1", occurred=True, valid=True, world_time="2026-12-21T05:00:00Z",
            facts=({"entity_id": "npc1", "attribute": "mood", "value": "curious"},),
            knowledge_edges=({"known_by": "npc1", "knowledge_source": "e1",
                              "fact_ref": "rumor-1"},),
            relation_evidence=({"pair": ["npc1", "player"], "evidence": "greeted"},),
        )
        values.update(overrides)
        return SourceEvidence(**values)

    def request(self, **overrides):
        values = dict(
            save_id="save-1", route_id="route-a", save_type=SaveType.HOT,
            source_owner="world-runtime", source_refs=("event://e1",),
            cutoff_world_time="2026-12-21T06:00:00Z",
            unresolved={"unknown": ("player-origin",)},
            negative_continuity=("deal-not-closed",),
        )
        values.update(overrides)
        return SaveRequest(**values)

    def test_hot_compile_preserves_unknown_and_negative_continuity(self):
        result = compile_save(self.request(), [self.evidence()])
        self.assertEqual(result.status, CompileStatus.VALID_WITH_UNKNOWN)
        self.assertEqual(result.artifact["unresolved"]["unknown"], ["player-origin"])
        self.assertEqual(result.artifact["negative_continuity"], ["deal-not-closed"])

    def test_missing_source_holds(self):
        result = compile_save(self.request(), [])
        self.assertEqual(result.status, CompileStatus.HOLD)
        self.assertIn("SOURCE_NOT_FOUND:event://e1", result.reasons)

    def test_route_leak_holds(self):
        result = compile_save(self.request(), [self.evidence(route_id="route-b")])
        self.assertIn("ROUTE_ISOLATION_MISMATCH:event://e1", result.reasons)

    def test_future_event_cutoff_holds(self):
        result = compile_save(self.request(cutoff_world_time="2026-12-21T04:00:00Z"), [self.evidence()])
        self.assertIn("FORWARD_CUTOFF_CONTAMINATION:event://e1", result.reasons)

    def test_missing_cutoff_time_holds(self):
        result = compile_save(self.request(cutoff_world_time=""), [self.evidence()])
        self.assertEqual(result.status, CompileStatus.HOLD)
        self.assertIn("CUTOFF_WORLD_TIME_UNKNOWN", result.reasons)

    def test_missing_source_world_time_holds(self):
        result = compile_save(self.request(), [self.evidence(world_time="")])
        self.assertEqual(result.status, CompileStatus.HOLD)
        self.assertIn("SOURCE_IDENTITY_OR_TIME_INCOMPLETE:event://e1", result.reasons)

    def test_noncanonical_source_time_holds(self):
        result = compile_save(
            self.request(), [self.evidence(world_time="2026-12-21T05:00:00+08:00")]
        )
        self.assertEqual(result.status, CompileStatus.HOLD)
        self.assertIn("SOURCE_WORLD_TIME_NOT_CANONICAL_UTC:event://e1", result.reasons)

    def test_noncanonical_cutoff_time_holds(self):
        result = compile_save(
            self.request(cutoff_world_time="2026-12-21T06:00:00+00:00"),
            [self.evidence()],
        )
        self.assertEqual(result.status, CompileStatus.HOLD)
        self.assertIn("CUTOFF_WORLD_TIME_NOT_CANONICAL_UTC", result.reasons)

    def test_knowledge_without_provenance_holds(self):
        bad = self.evidence(knowledge_edges=({"known_by": "npc1"},))
        result = compile_save(self.request(), [bad])
        self.assertIn("KNOWLEDGE_PROVENANCE_INCOMPLETE", result.reasons)

    def test_invalid_source_rejected(self):
        result = compile_save(
            self.request(), [self.evidence()], invalid_source_refs=("event://e1",)
        )
        self.assertEqual(result.status, CompileStatus.REJECTED)

    def test_master_requires_explicit_authorization(self):
        result = compile_save(
            self.request(save_type=SaveType.MASTER), [self.evidence()]
        )
        self.assertIn("MASTER_CONSOLIDATION_AUTHORIZATION_REQUIRED", result.reasons)

    def test_patch_requires_sequence_and_base(self):
        result = compile_save(
            self.request(save_type=SaveType.PATCH), [self.evidence()]
        )
        self.assertIn("PATCH_SEQUENCE_REQUIRED", result.reasons)

    def test_patch_order_conflict_holds(self):
        result = compile_save(
            self.request(save_type=SaveType.PATCH, patch_sequence=4,
                         previous_patch_sequence=2, base_ref="master-v1"),
            [self.evidence()],
        )
        self.assertIn("PATCH_ORDER_CONFLICT", result.reasons)

    def test_valid_master_requires_explicit_authorization(self):
        result = compile_save(
            self.request(save_type=SaveType.MASTER, explicit_authorization="human-auth"),
            [self.evidence()],
        )
        self.assertEqual(result.status, CompileStatus.VALID_WITH_UNKNOWN)
        self.assertEqual(result.artifact["record_type"], "CONSOLIDATED_MASTER_ARCHIVE")

    def test_duplicate_source_refs_are_rejected(self):
        result = compile_save(
            self.request(source_refs=("event://e1", "event://e1")),
            [self.evidence()],
        )
        self.assertEqual(result.status, CompileStatus.REJECTED)
        self.assertIn("DUPLICATE_SOURCE_REFS", result.reasons)

    def test_selected_source_invalidated_by_another_selected_source_is_rejected(self):
        invalidator = self.evidence(
            ref="event://e2", event_id="e2",
            invalidated_refs=("event://e1",),
        )
        result = compile_save(
            self.request(source_refs=("event://e1", "event://e2")),
            [self.evidence(), invalidator],
        )
        self.assertEqual(result.status, CompileStatus.REJECTED)
        self.assertIn(
            "SOURCE_INVALIDATED_BY_SELECTED_EVIDENCE:event://e1", result.reasons
        )

    def test_correction_requires_an_invalidation_target(self):
        result = compile_save(
            self.request(save_type=SaveType.CORRECTION,
                         explicit_authorization="human-auth"),
            [self.evidence()],
        )
        self.assertEqual(result.status, CompileStatus.HOLD)
        self.assertIn("CORRECTION_INVALIDATION_TARGET_REQUIRED", result.reasons)

    def test_correction_records_explicit_invalidation_targets(self):
        correction = self.evidence(invalidated_refs=("event://old",))
        result = compile_save(
            self.request(save_type=SaveType.CORRECTION,
                         explicit_authorization="human-auth"),
            [correction],
        )
        self.assertEqual(result.status, CompileStatus.VALID_WITH_UNKNOWN)
        self.assertEqual(result.artifact["invalidated_source_refs"], ["event://old"])


if __name__ == "__main__":
    unittest.main()
