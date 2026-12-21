"""Clean-process no-SAVE Walkthrough 018: controlled rumor forwarding."""
import json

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
    transformation="exact",
)
assert second.parent_rumor_id == first.rumor_id
assert second.original_source_event_id == source
assert second.relay_chain == ("npc-host", "npc-companion", "player")
assert second.hop_count == 2
assert second.uncertainty_label == first.uncertainty_label
assert knowledge.view_for("player")[0] == ()
assert knowledge.rumors_for("player") == (second,)
assert runtime.version == 2

print(json.dumps({
    "walkthrough": "018",
    "rumor_chain": list(second.relay_chain),
    "hop_count": second.hop_count,
    "original_source_preserved": second.original_source_event_id == source,
    "parent_rumor_preserved": second.parent_rumor_id == first.rumor_id,
    "uncertainty_preserved": second.uncertainty_label,
    "transformation_history": list(second.transformation_chain),
    "recipient_has_verified_fact": bool(knowledge.view_for("player")[0]),
    "recipient_rumor_count": len(knowledge.rumors_for("player")),
    "world_runtime_unchanged": runtime.version == 2 and len(runtime.events) == 2,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
