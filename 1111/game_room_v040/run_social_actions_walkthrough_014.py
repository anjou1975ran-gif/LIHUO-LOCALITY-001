"""Clean-process no-SAVE Walkthrough 014: social action and recipient response."""
import json

from social_actions import (
    RecipientResponse, SocialActionKind, SocialActionProposal, resolve_and_commit,
)
from test_character_knowledge import make_world

runtime, knowledge = make_world()
proposal = SocialActionProposal(
    action_id="banquet-greet-host-001",
    actor_id="player",
    recipient_id="npc-host",
    kind=SocialActionKind.GREET,
    intent="Acknowledge the host politely.",
    preconditions_met=True,
    context_note="Banquet opening; newly invited guest.",
)
result = resolve_and_commit(
    runtime, proposal, RecipientResponse.IGNORE,
    expected_world_version=runtime.version, authority_verified=True,
)
assert result.status == "COMMITTED"
assert result.consequence_label == "NO_ACKNOWLEDGEMENT"
assert runtime.state["player"]["last_social_action"]["kind"] == "GREET"
assert runtime.state["npc-host"]["last_social_response"]["response"] == "IGNORE"
assert runtime.version == 4
assert runtime.verify_ledger() == (True, ())

print(json.dumps({
    "walkthrough": "014",
    "action": runtime.state["player"]["last_social_action"],
    "recipient_response": runtime.state["npc-host"]["last_social_response"]["response"],
    "consequence": result.consequence_label,
    "world_version": runtime.version,
    "ledger_verified": runtime.verify_ledger()[0],
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
