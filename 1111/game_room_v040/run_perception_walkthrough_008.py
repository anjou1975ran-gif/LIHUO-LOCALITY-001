"""Clean-process no-SAVE Walkthrough 008: perception and belief revisions."""
import json

from perception_ledger import PerceptionLedger, PerceptionMode
from test_information_relay import relay_fixture, PUBLIC

runtime, knowledge = relay_fixture()
knowledge.observe("player", runtime.events[0].event_id, "player-was-introduced", PUBLIC)
perceptions = PerceptionLedger(knowledge)
partial = perceptions.record_perception(
    "player", "walkthrough-008-partial", PerceptionMode.PARTIAL,
    "The host pauses briefly before introducing the guest.",
    source_event_id=runtime.events[0].event_id,
    reliability_label="medium", uncertainty_label="limited viewpoint",
)
belief1 = perceptions.create_belief(
    "player", "host-intent", "host-intent-v1",
    "The host may be testing the guest's social awareness.",
    basis_perception_ids=(partial.perception_id,),
)
belief2 = perceptions.revise_belief(
    "player", "host-intent", "host-intent-v2",
    "The pause may have been caused by an interruption.",
    supersedes_version_id=belief1.version_id,
    revision_reason="later contextual evidence changes interpretation",
    basis_fact_ids=("player-was-introduced",),
    basis_perception_ids=(partial.perception_id,),
)
history = perceptions.belief_history("player", "host-intent")
assert len(history) == 2
assert history[0] == belief1 and history[1] == belief2
assert belief2.supersedes_version_id == belief1.version_id
assert runtime.version == 2

print(json.dumps({
    "walkthrough": "008",
    "perception_mode": partial.mode.value,
    "perception_uncertainty": partial.uncertainty_label,
    "belief_versions": len(history),
    "old_belief_preserved": history[0].statement == belief1.statement,
    "new_belief_supersedes_old": belief2.supersedes_version_id == belief1.version_id,
    "world_runtime_version": runtime.version,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
