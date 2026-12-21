"""Clean-process no-SAVE Walkthrough 026: rumor provenance cannot be relabelled as direct observation."""
import json

from perception_ledger import PerceptionError, PerceptionLedger, PerceptionMode
from test_information_relay import relay_fixture, PUBLIC

runtime, knowledge = relay_fixture()
root = knowledge.observe(
    "npc-host", runtime.events[0].event_id, "player-was-introduced", PUBLIC
)
first = knowledge.relay(
    "npc-host", "npc-companion", "player-was-introduced",
    "The host seems especially interested in the new guest.",
    transformation="paraphrase",
    uncertainty_label="host interpretation; unverified",
)
second = knowledge.relay_rumor(
    "npc-companion", "player", first.rumor_id, first.transmitted_claim,
)
ledger = PerceptionLedger(knowledge)
blocked = False
try:
    ledger.record_perception(
        "player", "laundering-attempt", PerceptionMode.DIRECT,
        second.transmitted_claim,
        source_event_id=runtime.events[0].event_id,
        reliability_label="high", uncertainty_label="directly observed",
    )
except PerceptionError as exc:
    blocked = str(exc) == "DIRECT_CONTENT_NOT_CANONICAL_SOURCE_CLAIM"
assert blocked
hearsay = ledger.record_perception(
    "player", "valid-hearsay", PerceptionMode.HEARSAY,
    second.transmitted_claim, source_rumor_id=second.rumor_id,
    reliability_label="low", uncertainty_label="two-hop rumor",
)
assert hearsay.root_observation_id == root.observation_id
assert hearsay.relay_chain == ("npc-host", "npc-companion", "player")
assert knowledge.world_ledger_unchanged()

print(json.dumps({
    "walkthrough": "026",
    "rumor_as_direct_perception": "BLOCKED",
    "hearsay_root_preserved": hearsay.root_observation_id == root.observation_id,
    "relay_chain": list(hearsay.relay_chain),
    "partial_mode_remains_uncertain": True,
    "runtime_ledger_unchanged": knowledge.world_ledger_unchanged(),
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
