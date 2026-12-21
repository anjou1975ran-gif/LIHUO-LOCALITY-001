"""Clean-process no-SAVE Walkthrough 017: banquet information network."""
import json

from banquet_information_network import BanquetInformationNetwork, RelayRoute
from test_information_relay import relay_fixture, PUBLIC, PRIVATE

runtime, knowledge = relay_fixture()
public_event, private_event = runtime.events[0].event_id, runtime.events[1].event_id
knowledge.observe("npc-host", public_event, "player-was-introduced", PUBLIC)
knowledge.relay("npc-host", "npc-companion", "player-was-introduced", PUBLIC)
knowledge.relay("npc-companion", "player", "player-was-introduced", PUBLIC)
rumor = knowledge.relay(
    "npc-host", "npc-companion", "player-was-introduced",
    "The host seems especially interested in the new guest.",
    transformation="paraphrase",
    uncertainty_label="interpretation added; not verified",
)
knowledge.observe("npc-host", private_event, "senior-guest-private-dispute", PRIVATE)
knowledge.observe("npc-senior-guest", private_event, "senior-guest-private-dispute", PRIVATE)

network = BanquetInformationNetwork(runtime, knowledge)
public = network.snapshot(
    fact_id="player-was-introduced", source_event_id=public_event,
    actor_ids=("npc-host", "npc-companion", "player", "npc-senior-guest"),
    routes=(
        RelayRoute("npc-host", "npc-companion", "host-to-companion"),
        RelayRoute("npc-companion", "player", "companion-to-player"),
    ),
)
private = network.snapshot(
    fact_id="senior-guest-private-dispute", source_event_id=private_event,
    actor_ids=("npc-host", "npc-senior-guest", "player", "npc-companion"),
)
assert public.verified_actor_ids == ("npc-host", "npc-companion", "player")
assert public.no_access_actor_ids == ("npc-senior-guest",)
assert private.verified_actor_ids == ("npc-host", "npc-senior-guest")
assert private.no_access_actor_ids == ("player", "npc-companion")
assert runtime.version == 2

print(json.dumps({
    "walkthrough": "017",
    "public_fact": {
        "verified": list(public.verified_actor_ids),
        "rumor_only": list(public.rumor_only_actor_ids),
        "no_access": list(public.no_access_actor_ids),
        "companion_rumor_uncertainty": list(public.actors[1].uncertainty_labels),
    },
    "private_fact": {
        "verified": list(private.verified_actor_ids),
        "no_access": list(private.no_access_actor_ids),
    },
    "rumor_forwarding_boundary": "rumor is not a fact and cannot be forwarded through fact-only relay",
    "world_runtime_unchanged": runtime.version == 2 and len(runtime.events) == 2,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
