"""Clean-process no-SAVE Walkthrough 006 for actor-scoped knowledge."""
import json

from test_character_knowledge import make_world
from character_knowledge import KnowledgeError

runtime, ledger = make_world()
public_event = runtime.events[0].event_id
private_event = runtime.events[1].event_id
public_claim = "host-introduces-player-to-room"
private_claim = "senior-guest-discloses-business-dispute-to-host"

ledger.observe("player", public_event, "player-was-introduced", public_claim)
ledger.observe("npc-host", public_event, "player-was-introduced", public_claim)
ledger.observe("npc-companion", public_event, "player-was-introduced", public_claim)
ledger.observe("npc-host", private_event, "senior-guest-private-dispute", private_claim)

private_leak_blocked = False
try:
    ledger.observe("player", private_event, "senior-guest-private-dispute", private_claim)
except KnowledgeError as exc:
    private_leak_blocked = str(exc) == "KNOWLEDGE_ACCESS_DENIED"

belief = ledger.record_belief(
    "player", "player-interpretation-001",
    "The host may be testing the guest's understanding of local etiquette.",
    ("player-was-introduced",),
)
unsupported_belief_blocked = False
try:
    ledger.record_belief(
        "player", "player-interpretation-002",
        "The senior guest is in a business dispute.",
        ("senior-guest-private-dispute",),
    )
except KnowledgeError as exc:
    unsupported_belief_blocked = str(exc) == "BELIEF_BASIS_NOT_KNOWN_BY_ACTOR"

player_facts = sorted(x.fact_id for x in ledger.view_for("player")[0])
host_facts = sorted(x.fact_id for x in ledger.view_for("npc-host")[0])
companion_facts = sorted(x.fact_id for x in ledger.view_for("npc-companion")[0])

assert private_leak_blocked
assert unsupported_belief_blocked
assert player_facts == ["player-was-introduced"]
assert host_facts == ["player-was-introduced", "senior-guest-private-dispute"]
assert companion_facts == ["player-was-introduced"]
assert len(ledger.view_for("player")[1]) == 1
assert runtime.version == 2
assert ledger.world_ledger_unchanged()

print(json.dumps({
    "walkthrough": "006",
    "world_runtime_version": runtime.version,
    "player_known_facts": player_facts,
    "host_known_facts": host_facts,
    "companion_known_facts": companion_facts,
    "private_information_leak_blocked": private_leak_blocked,
    "belief_without_known_basis_blocked": unsupported_belief_blocked,
    "belief_is_actor_owned": belief.actor_id == "player",
    "world_runtime_unchanged": ledger.world_ledger_unchanged(),
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
