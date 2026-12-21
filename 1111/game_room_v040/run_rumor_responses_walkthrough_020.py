"""Clean-process no-SAVE Walkthrough 020: actor-local correction responses."""
import json

from character_knowledge import RumorNoticeType
from rumor_responses import NoticeStance, RumorResponseLedger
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
notice = knowledge.issue_rumor_notice(
    "npc-host", "npc-companion", first.rumor_id,
    RumorNoticeType.CORRECT, "The earlier interpretation was inaccurate.",
    corrected_claim="The host was following ordinary banquet courtesy.",
)
downstream = knowledge.forward_rumor_notice(
    "npc-companion", "player", notice.notice_id, second.rumor_id,
)
responses = RumorResponseLedger(runtime, knowledge)
companion = responses.respond(
    actor_id="npc-companion", notice_id=notice.notice_id,
    response_id="companion-accept", stance=NoticeStance.ACCEPT,
    reason="The original source clarified the intent.", confidence=0.8,
)
player = responses.respond(
    actor_id="player", notice_id=downstream.notice_id,
    response_id="player-defers", stance=NoticeStance.DEFER,
    reason="I do not know the host well enough.", confidence=0.3,
)
assert companion.stance is NoticeStance.ACCEPT
assert player.stance is NoticeStance.DEFER
assert len(knowledge.rumors_for("npc-companion")) == 1
assert len(knowledge.rumors_for("player")) == 1
assert runtime.version == 2

print(json.dumps({
    "walkthrough": "020",
    "companion_response": companion.stance.value,
    "player_response": player.stance.value,
    "different_responses_preserved": companion.stance != player.stance,
    "original_rumors_preserved": True,
    "notice_receipt_not_equal_acceptance": True,
    "world_runtime_unchanged": runtime.version == 2 and len(runtime.events) == 2,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
