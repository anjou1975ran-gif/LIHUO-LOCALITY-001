"""Clean-process no-SAVE Walkthrough 011: bounded attention competition."""
import json

from attention_controller import AttentionController, AttentionCue, CueSourceKind
from perception_ledger import PerceptionLedger, PerceptionMode
from test_information_relay import relay_fixture, PUBLIC

runtime, knowledge = relay_fixture()
knowledge.observe("player", runtime.events[0].event_id, "player-was-introduced", PUBLIC)
perceptions = PerceptionLedger(knowledge)
perceptions.record_perception(
    "player", "noticed-pause", PerceptionMode.PARTIAL,
    "The host pauses briefly.",
    source_event_id=runtime.events[0].event_id,
    reliability_label="medium", uncertainty_label="partial viewpoint",
)
controller = AttentionController(knowledge, perceptions)
cues = (
    AttentionCue("business", "player", CueSourceKind.FACT,
                 "player-was-introduced", "The host introduces a business contact.",
                 1.0, 0.8, 0.7, 0.8, "verified source fact"),
    AttentionCue("social", "player", CueSourceKind.PERCEPTION,
                 "noticed-pause", "The host pauses before speaking.",
                 0.7, 0.3, 0.9, 0.6, "partial viewpoint"),
    AttentionCue("noise", "player", CueSourceKind.FACT,
                 "player-was-introduced", "Background noise from another table.",
                 0.1, 0.1, 0.2, 0.0, "low relevance"),
)
frame = controller.evaluate("player", "banquet-table-01", cues, capacity=2)
assert [item.cue.cue_id for item in frame.selected] == ["business", "social"]
assert [item.cue.cue_id for item in frame.unattended] == ["noise"]
assert frame.unattended[0].status == "CAPACITY_DEFERRED"
assert frame.selected[1].cue.uncertainty_label == "partial viewpoint"
assert runtime.version == 2

print(json.dumps({
    "walkthrough": "011",
    "capacity": frame.capacity,
    "attended": [item.cue.cue_id for item in frame.selected],
    "unattended": [
        {"cue_id": item.cue.cue_id, "status": item.status}
        for item in frame.unattended
    ],
    "uncertainty_preserved": frame.selected[1].cue.uncertainty_label,
    "world_runtime_unchanged": runtime.version == 2 and len(runtime.events) == 2,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
