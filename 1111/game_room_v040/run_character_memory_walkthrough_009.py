"""Clean-process no-SAVE Walkthrough 009: character memory lifecycle."""
import json

from character_memory import CharacterMemoryLedger, MemoryKind
from perception_ledger import PerceptionLedger, PerceptionMode
from test_information_relay import relay_fixture, PUBLIC

runtime, knowledge = relay_fixture()
knowledge.observe("player", runtime.events[0].event_id, "player-was-introduced", PUBLIC)
perceptions = PerceptionLedger(knowledge)
perceptions.record_perception(
    "player", "partial-pause", PerceptionMode.PARTIAL,
    "The host pauses briefly before speaking.",
    source_event_id=runtime.events[0].event_id,
    reliability_label="medium", uncertainty_label="limited viewpoint",
)
memory = CharacterMemoryLedger(knowledge, perceptions)
first = memory.encode(
    "player", "memory-v1", MemoryKind.PERCEPTION, "partial-pause",
    "The host paused because he was testing the guest.",
    initial_strength=1.0, decay_per_tick=0.8, recall_threshold=0.2,
)
second = memory.encode(
    "player", "memory-v2", MemoryKind.FACT, "player-was-introduced",
    "The host introduced the guest; the motive for the pause is unknown.",
    supersedes_memory_id="memory-v1",
    correction_reason="later review shows the motive was not established",
)
memory.advance_time("player", 8)
old_recall = memory.recall("player", "memory-v1")
new_recall = memory.recall("player", "memory-v2")
history = memory.history_for("player", "memory-v1")

assert old_recall.status == "SUPERSEDED"
assert new_recall.available
assert len(history) == 2 and history[0] == first and history[1] == second
assert runtime.version == 2

print(json.dumps({
    "walkthrough": "009",
    "memory_history_versions": len(history),
    "old_memory_preserved": history[0].memory_id == "memory-v1",
    "old_memory_status": old_recall.status,
    "corrected_memory_status": new_recall.status,
    "world_runtime_version": runtime.version,
    "world_event_history_immutable": len(runtime.events) == 2,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
