"""Clean-process no-SAVE Walkthrough 013: banquet social interaction load."""
import json

from character_knowledge import Visibility
from perception_ledger import PerceptionLedger, PerceptionMode
from social_state import (
    ObligationStatus, RelationshipAssessment, SocialEvidenceKind,
    SocialInteractionContext, SocialInteractionEvaluator, SocialObligation,
    SocialStateLedger,
)
from test_information_relay import relay_fixture, PUBLIC

runtime, knowledge = relay_fixture()
knowledge.observe("player", runtime.events[0].event_id,
                  "player-was-introduced", PUBLIC)
perceptions = PerceptionLedger(knowledge)
perceptions.record_perception(
    "player", "player-noticed-pause", PerceptionMode.PARTIAL,
    "The host pauses briefly before speaking.",
    source_event_id=runtime.events[0].event_id,
    reliability_label="medium", uncertainty_label="partial viewpoint",
)
social = SocialStateLedger(runtime, knowledge, perceptions)
social.add_assessment(RelationshipAssessment(
    assessment_id="reading-host", actor_id="player", counterpart_id="npc-host",
    familiarity=0.4, trust=0.6, respect=0.8, relationship_stakes=0.8,
    confidence=0.75, evidence_kind=SocialEvidenceKind.PERCEPTION,
    evidence_ref="player-noticed-pause", uncertainty_label="partial viewpoint",
))
context = SocialInteractionContext(
    actor_id="player", scene_id="banquet-table-01",
    role="newly invited guest", seat_position="near-host",
    counterpart_ids=("npc-host", "npc-senior-guest"),
    role_pressure=0.8, seat_salience=0.7, public_visibility=0.9,
    obligations=(
        SocialObligation("greet-host", "npc-host", "Acknowledge the host.", 0.9),
        SocialObligation("respond-senior", "npc-senior-guest",
                         "Respond to the senior guest.", 0.7),
        SocialObligation("thanks-done", "npc-host", "Offer thanks.", 1.0,
                         ObligationStatus.FULFILLED),
    ),
    local_convention_note="Scenario-specific banquet arrangement.",
)
result = SocialInteractionEvaluator(social).evaluate(context)
assert result.pending_obligation_ids == ("greet-host", "respond-senior")
assert result.relationship_component == 0.6
assert result.obligation_component == 0.8
assert result.uncertainty_labels == ("partial viewpoint",)
assert runtime.version == 2

print(json.dumps({
    "walkthrough": "013",
    "scene": result.scene_id,
    "role": context.role,
    "seat_position": context.seat_position,
    "interaction_load": result.interaction_load,
    "pending_obligations": list(result.pending_obligation_ids),
    "relationship_uncertainty": list(result.uncertainty_labels),
    "runtime_unchanged": runtime.version == 2 and len(runtime.events) == 2,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
