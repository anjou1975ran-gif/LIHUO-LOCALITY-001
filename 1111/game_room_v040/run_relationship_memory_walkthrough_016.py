"""Clean-process no-SAVE Walkthrough 016: relationship memory revision."""
import json

from perception_ledger import PerceptionLedger, PerceptionMode
from relationship_memory import (
    RelationshipAssessmentHistory, RelationshipEvidenceKind,
)
from test_information_relay import relay_fixture, PUBLIC

runtime, knowledge = relay_fixture()
knowledge.observe("player", runtime.events[0].event_id,
                  "player-was-introduced", PUBLIC)
perceptions = PerceptionLedger(knowledge)
perceptions.record_perception(
    "player", "host-ignored-greeting", PerceptionMode.PARTIAL,
    "The host did not acknowledge the greeting.",
    source_event_id=runtime.events[0].event_id,
    reliability_label="medium", uncertainty_label="limited viewpoint",
)
history = RelationshipAssessmentHistory(runtime, knowledge, perceptions)
v1 = history.create(
    version_id="player-host-v1", actor_id="player", counterpart_id="npc-host",
    familiarity=0.3, trust=0.5, respect=0.6, relationship_stakes=0.7,
    confidence=0.5, evidence_kind=RelationshipEvidenceKind.FACT,
    evidence_ref="player-was-introduced", uncertainty_label="initial impression",
)
v2 = history.revise(
    actor_id="player", counterpart_id="npc-host",
    version_id="player-host-v2", supersedes_version_id=v1.version_id,
    revision_reason="The host did not acknowledge the greeting.",
    familiarity=0.3, trust=0.45, respect=0.6, relationship_stakes=0.7,
    confidence=0.3, evidence_kind=RelationshipEvidenceKind.PERCEPTION,
    evidence_ref="host-ignored-greeting",
    uncertainty_label="ambiguous; do not infer hostility",
)
assert history.history_for("player", "npc-host") == (v1, v2)
assert history.current_for("npc-host", "player") is None
assert v2.supersedes_version_id == v1.version_id
assert runtime.version == 2

print(json.dumps({
    "walkthrough": "016",
    "relationship_versions": [v.version_id for v in history.history_for("player", "npc-host")],
    "current_trust_assessment": v2.trust,
    "confidence": v2.confidence,
    "uncertainty": v2.uncertainty_label,
    "not_shared_with_counterpart": history.current_for("npc-host", "player") is None,
    "world_runtime_unchanged": runtime.version == 2 and len(runtime.events) == 2,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
