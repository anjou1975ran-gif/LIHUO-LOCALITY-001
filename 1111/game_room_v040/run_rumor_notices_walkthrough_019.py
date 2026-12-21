"""Clean-process no-SAVE Walkthrough 019: correction and retraction notices."""
import json

from character_knowledge import RumorNoticeType
from test_information_relay import relay_fixture, PUBLIC

runtime, knowledge = relay_fixture()
source = runtime.events[0].event_id
knowledge.observe("npc-host", source, "player-was-introduced", PUBLIC)
first = knowledge.relay(
    "npc-host", "npc-companion", "player-was-introduced",
    "The host seems especially interested in the new guest.",
    transformation="paraphrase",
    uncertainty_label="first-hand interpretation; not verified",
)
second = knowledge.relay_rumor(
    "npc-companion", "player", first.rumor_id, first.transmitted_claim,
)
original_first = knowledge.rumors_for("npc-companion")
original_second = knowledge.rumors_for("player")
notice = knowledge.issue_rumor_notice(
    "npc-host", "npc-companion", first.rumor_id,
    RumorNoticeType.CORRECT,
    "The earlier interpretation was inaccurate.",
    corrected_claim="The host was following ordinary banquet courtesy.",
)
downstream = knowledge.forward_rumor_notice(
    "npc-companion", "player", notice.notice_id, second.rumor_id,
)
assert downstream.parent_notice_id == notice.notice_id
assert downstream.target_rumor_id == second.rumor_id
assert downstream.notice_chain == ("npc-host", "npc-companion", "player")
assert knowledge.rumors_for("npc-companion") == original_first
assert knowledge.rumors_for("player") == original_second
assert runtime.version == 2

print(json.dumps({
    "walkthrough": "019",
    "correction_notice_chain": list(downstream.notice_chain),
    "corrected_rumor_ids": [notice.target_rumor_id, downstream.target_rumor_id],
    "correction_reached_companion": len(knowledge.notices_for("npc-companion")) == 1,
    "correction_reached_player": len(knowledge.notices_for("player")) == 1,
    "original_rumors_preserved": (
        knowledge.rumors_for("npc-companion") == original_first
        and knowledge.rumors_for("player") == original_second
    ),
    "world_runtime_unchanged": runtime.version == 2 and len(runtime.events) == 2,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
