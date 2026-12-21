"""Walkthrough 013 tests: actor-scoped social state and interaction load."""
import unittest

from character_knowledge import Visibility
from perception_ledger import PerceptionLedger, PerceptionMode
from social_state import (
    ObligationStatus, RelationshipAssessment, SocialEvidenceKind,
    SocialInteractionContext, SocialInteractionEvaluator, SocialObligation,
    SocialStateError, SocialStateLedger,
)
from test_information_relay import relay_fixture, PUBLIC


def social_fixture():
    runtime, knowledge = relay_fixture()
    knowledge.observe("player", runtime.events[0].event_id,
                      "player-was-introduced", PUBLIC)
    perceptions = PerceptionLedger(knowledge)
    perceptions.record_perception(
        "player", "player-noticed-host-pause", PerceptionMode.PARTIAL,
        "The host pauses briefly before speaking.",
        source_event_id=runtime.events[0].event_id,
        reliability_label="medium", uncertainty_label="partial viewpoint",
    )
    ledger = SocialStateLedger(runtime, knowledge, perceptions)
    evaluator = SocialInteractionEvaluator(ledger)
    return runtime, knowledge, perceptions, ledger, evaluator


def assessment(
    assessment_id="player-host-reading",
    counterpart="npc-host",
    evidence_kind=SocialEvidenceKind.FACT,
    evidence_ref="player-was-introduced",
    stakes=0.8,
    confidence=0.75,
    uncertainty="limited evidence",
):
    return RelationshipAssessment(
        assessment_id=assessment_id, actor_id="player",
        counterpart_id=counterpart, familiarity=0.4, trust=0.6, respect=0.8,
        relationship_stakes=stakes, confidence=confidence,
        evidence_kind=evidence_kind, evidence_ref=evidence_ref,
        uncertainty_label=uncertainty,
    )


class SocialStateTests(unittest.TestCase):
    def context(self, obligations=(), **overrides):
        values = dict(
            actor_id="player", scene_id="banquet-table-01",
            role="newly invited guest", seat_position="near-host",
            counterpart_ids=("npc-host", "npc-senior-guest"),
            role_pressure=0.8, seat_salience=0.7, public_visibility=0.9,
            obligations=tuple(obligations),
            local_convention_note="Scenario-specific banquet arrangement.",
        )
        values.update(overrides)
        return SocialInteractionContext(**values)

    def test_relationship_assessment_is_actor_scoped_and_evidence_grounded(self):
        runtime, knowledge, perceptions, ledger, evaluator = social_fixture()
        ledger.add_assessment(assessment())
        self.assertEqual(len(ledger.assessments_for("player")), 1)
        self.assertEqual(ledger.assessments_for("npc-host"), ())

    def test_private_fact_cannot_be_used_as_player_relationship_evidence(self):
        runtime, knowledge, perceptions, ledger, evaluator = social_fixture()
        with self.assertRaisesRegex(SocialStateError, "RELATIONSHIP_FACT_NOT_KNOWN"):
            ledger.add_assessment(assessment(
                evidence_ref="senior-guest-private-dispute",
            ))

    def test_partial_perception_keeps_its_uncertainty_label(self):
        runtime, knowledge, perceptions, ledger, evaluator = social_fixture()
        ledger.add_assessment(assessment(
            evidence_kind=SocialEvidenceKind.PERCEPTION,
            evidence_ref="player-noticed-host-pause",
            uncertainty="partial viewpoint",
        ))
        result = evaluator.evaluate(self.context())
        self.assertEqual(result.uncertainty_labels, ("partial viewpoint",))

    def test_interaction_load_combines_relationship_role_seat_visibility_and_obligations(self):
        runtime, knowledge, perceptions, ledger, evaluator = social_fixture()
        ledger.add_assessment(assessment(stakes=0.8, confidence=0.75))
        obligations = (
            SocialObligation("greet-host", "npc-host", "Acknowledge the host.", 0.9),
            SocialObligation("respond-senior", "npc-senior-guest",
                             "Respond to the senior guest.", 0.7),
            SocialObligation("already-done", "npc-host",
                             "Offer thanks.", 1.0, ObligationStatus.FULFILLED),
        )
        result = evaluator.evaluate(self.context(obligations))
        self.assertEqual(result.relationship_component, 0.6)
        self.assertEqual(result.obligation_component, 0.8)
        self.assertEqual(result.pending_obligation_ids, ("greet-host", "respond-senior"))
        self.assertAlmostEqual(
            result.interaction_load,
            0.6 * 0.25 + 0.8 * 0.25 + 0.7 * 0.15 + 0.9 * 0.15 + 0.8 * 0.20,
        )

    def test_no_relationship_evidence_is_unknown_not_assumed(self):
        runtime, knowledge, perceptions, ledger, evaluator = social_fixture()
        result = evaluator.evaluate(self.context())
        self.assertEqual(result.relationship_component, 0.0)
        self.assertEqual(result.relationship_assessment_ids, ())
        self.assertEqual(result.uncertainty_labels, ())

    def test_counterpart_must_be_part_of_current_interaction(self):
        runtime, knowledge, perceptions, ledger, evaluator = social_fixture()
        obligation = SocialObligation(
            "private-talk", "npc-companion", "Speak privately.", 0.8
        )
        with self.assertRaisesRegex(
            SocialStateError, "OBLIGATION_COUNTERPART_NOT_IN_CONTEXT"
        ):
            evaluator.evaluate(self.context((obligation,)))

    def test_universal_cultural_rule_is_not_inferred_from_seat_label(self):
        runtime, knowledge, perceptions, ledger, evaluator = social_fixture()
        result = evaluator.evaluate(self.context())
        self.assertIn("not universal cultural rules", result.interpretation_boundary)
        self.assertEqual(result.seating_component, 0.7)

    def test_evaluation_does_not_mutate_world_knowledge_or_perceptions(self):
        runtime, knowledge, perceptions, ledger, evaluator = social_fixture()
        ledger.add_assessment(assessment())
        world_before = tuple(runtime.events)
        known_before = knowledge.view_for("player")
        perceptions_before = perceptions.perceptions_for("player")
        social_before = ledger.assessments_for("player")
        evaluator.evaluate(self.context())
        self.assertEqual(tuple(runtime.events), world_before)
        self.assertEqual(knowledge.view_for("player"), known_before)
        self.assertEqual(perceptions.perceptions_for("player"), perceptions_before)
        self.assertEqual(ledger.assessments_for("player"), social_before)


if __name__ == "__main__":
    unittest.main()
