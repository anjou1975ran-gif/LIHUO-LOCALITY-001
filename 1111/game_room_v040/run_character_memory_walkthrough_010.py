"""Clean-process no-SAVE Walkthrough 010: context-sensitive memory retrieval."""
import json

from character_memory import CharacterMemoryLedger, MemoryKind, MemoryRetrievalQuery
from perception_ledger import PerceptionLedger, PerceptionMode
from test_information_relay import relay_fixture, PUBLIC

runtime, knowledge = relay_fixture()
knowledge.observe("player", runtime.events[0].event_id, "player-was-introduced", PUBLIC)
perceptions = PerceptionLedger(knowledge)
perceptions.record_perception(
    "player", "player-saw-pause", PerceptionMode.PARTIAL,
    "The host paused briefly before speaking.",
    source_event_id=runtime.events[0].event_id,
    reliability_label="medium", uncertainty_label="limited viewpoint",
)
memory = CharacterMemoryLedger(knowledge, perceptions)
memory.encode(
    "player", "memory-business", MemoryKind.FACT, "player-was-introduced",
    "The host introduced the new guest.",
    tags=("banquet", "business", "introduction"), importance=0.8,
    uncertainty_label="verified source event",
)
memory.encode(
    "player", "memory-social", MemoryKind.PERCEPTION, "player-saw-pause",
    "The host paused before speaking.",
    tags=("banquet", "social-reading"), importance=0.6,
    uncertainty_label="partial observation",
)
memory.encode(
    "player", "memory-unrelated", MemoryKind.FACT, "player-was-introduced",
    "The host introduced the new guest.",
    tags=("travel", "weather"), importance=1.0,
)
results = memory.retrieve(MemoryRetrievalQuery(
    actor_id="player", scene_id="banquet-table-01",
    context_tags=("banquet", "business"),
    goal_tags=("business", "negotiation"),
))
assert [item.memory.memory_id for item in results] == ["memory-business", "memory-social"]
assert results[0].evidence_status == "KNOWN_FACT"
assert results[1].evidence_status == "SUBJECTIVE_PERCEPTION"
assert results[1].uncertainty_label == "partial observation"
assert runtime.version == 2

print(json.dumps({
    "walkthrough": "010",
    "retrieved_memory_ids": [item.memory.memory_id for item in results],
    "unrelated_memory_excluded": "memory-unrelated" not in [item.memory.memory_id for item in results],
    "subjective_uncertainty_preserved": results[1].uncertainty_label,
    "runtime_unchanged": runtime.version == 2 and len(runtime.events) == 2,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
