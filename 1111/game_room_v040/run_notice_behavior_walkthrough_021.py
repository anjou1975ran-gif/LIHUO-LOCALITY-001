"""Clean-process no-SAVE Walkthrough 021: behavior after correction."""
import json

from character_knowledge import RumorNoticeType
from notice_behavior import NoticeBehaviorPlanner, validate_behavior_selection
from rumor_responses import NoticeStance, RumorResponseLedger
from social_actions import (
    RecipientResponse, SocialActionKind, SocialActionProposal, resolve_and_commit,
)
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
responses.respond(
    actor_id="player", notice_id=downstream.notice_id,
    response_id="player-defer", stance=NoticeStance.DEFER,
    reason="I do not know the host well enough.", confidence=0.3,
)
planner = NoticeBehaviorPlanner(runtime, knowledge, responses)
plan = planner.plan("player", downstream.notice_id)
assert runtime.version == 2
selected = validate_behavior_selection(plan, SocialActionKind.WAIT_AND_OBSERVE)
proposal = SocialActionProposal(
    action_id="player-waits-after-correction",
    actor_id="player", recipient_id="npc-host", kind=selected,
    intent="Wait and observe before deciding whether to respond.",
    preconditions_met=True, context_note="After correction notice.",
)
result = resolve_and_commit(
    runtime, proposal, RecipientResponse.IGNORE,
    expected_world_version=runtime.version, authority_verified=True,
)
assert result.status == "COMMITTED"
assert runtime.state["player"]["last_social_action"]["kind"] == "WAIT_AND_OBSERVE"
assert runtime.version == 4

print(json.dumps({
    "walkthrough": "021",
    "stance": plan.stance.value,
    "candidate_actions": [item.value for item in plan.candidate_actions],
    "selected_action": selected.value,
    "runtime_commit": result.status,
    "recipient_response": result.consequence_label,
    "world_version": runtime.version,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
