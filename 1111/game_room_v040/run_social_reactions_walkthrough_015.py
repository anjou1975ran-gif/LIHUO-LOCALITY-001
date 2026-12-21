"""Clean-process no-SAVE Walkthrough 015: asymmetric knowledge and reactions."""
import json

from social_reactions import CharacterReactionPlanner
from test_information_relay import relay_fixture, PUBLIC

runtime, knowledge = relay_fixture()
knowledge.observe("npc-host", runtime.events[0].event_id,
                  "player-was-introduced", PUBLIC)
rumor = knowledge.relay(
    "npc-host", "npc-companion", "player-was-introduced",
    "The host seems to know the new guest quite well.",
    transformation="paraphrase",
    uncertainty_label="second-hand interpretation; not verified",
)
planner = CharacterReactionPlanner(knowledge)
actors = ("npc-host", "npc-companion", "npc-senior-guest")
plans = {actor: planner.plan(actor, "player-was-introduced") for actor in actors}
assert plans["npc-host"].information_status.value == "KNOWN_FACT"
assert plans["npc-companion"].information_status.value == "RUMOR_ONLY"
assert plans["npc-senior-guest"].information_status.value == "NO_ACCESS"
assert "ACKNOWLEDGE" not in plans["npc-companion"].candidate_reactions
assert plans["npc-senior-guest"].candidate_reactions == ()
assert runtime.version == 2

print(json.dumps({
    "walkthrough": "015",
    "per_character_information": {
        actor: {
            "status": plan.information_status.value,
            "candidate_reactions": list(plan.candidate_reactions),
            "uncertainty": list(plan.uncertainty_labels),
        } for actor, plan in plans.items()
    },
    "rumor_is_not_fact": knowledge.view_for("npc-companion")[0] == (),
    "world_runtime_unchanged": runtime.version == 2 and len(runtime.events) == 2,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
