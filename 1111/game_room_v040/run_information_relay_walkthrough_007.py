"""Clean-process no-SAVE Walkthrough 007: controlled information relay."""
import json

from character_knowledge import KnowledgeError
from test_information_relay import relay_fixture, PUBLIC

runtime, ledger = relay_fixture()
source_event = runtime.events[0].event_id
original = ledger.observe("npc-host", source_event, "player-was-introduced", PUBLIC)
relay_one = ledger.relay("npc-host", "npc-companion", "player-was-introduced", PUBLIC)
relay_two = ledger.relay("npc-companion", "player", "player-was-introduced", PUBLIC)

private_event = runtime.events[1].event_id
private_claim = "senior-guest-discloses-business-dispute-to-host"
ledger.observe("npc-host", private_event, "senior-guest-private-dispute", private_claim)
private_relay_blocked = False
try:
    ledger.relay("npc-host", "player", "senior-guest-private-dispute", private_claim)
except KnowledgeError as exc:
    private_relay_blocked = str(exc) == "RELAY_NOT_AUTHORIZED"

rumor = ledger.relay(
    "npc-host", "npc-companion", "player-was-introduced",
    "The host seems to know the new guest quite well.",
    transformation="paraphrase",
    uncertainty_label="second-hand paraphrase; interpretation added",
)

assert relay_one.parent_observation_id == original.observation_id
assert relay_two.parent_observation_id == relay_one.observation_id
assert private_relay_blocked
assert ledger.view_for("player")[0][0].source_event_id == source_event
assert ledger.view_for("npc-companion")[0][0].claim == PUBLIC
assert len(ledger.rumors_for("npc-companion")) == 1
assert ledger.rumors_for("npc-companion")[0] == rumor
assert runtime.version == 2
assert ledger.world_ledger_unchanged()

print(json.dumps({
    "walkthrough": "007",
    "exact_relay_chain": ["npc-host", "npc-companion", "player"],
    "original_source_preserved": relay_two.source_event_id == source_event,
    "parent_chain_preserved": relay_two.parent_observation_id == relay_one.observation_id,
    "private_relay_without_grant_blocked": private_relay_blocked,
    "paraphrase_is_rumor_not_fact": (
        len(ledger.rumors_for("npc-companion")) == 1
        and len(ledger.view_for("npc-companion")[0]) == 1
    ),
    "world_runtime_unchanged": ledger.world_ledger_unchanged(),
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
