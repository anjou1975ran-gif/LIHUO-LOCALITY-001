"""EXP-02/05 bounded policy experiment; synthetic motives, not LLM NPCs."""
import unittest
from attention_runtime import PathCandidate, run_attention_pulse
from world_runtime import WorldRuntime, CommitStatus
from test_demo_final_experiments import step

def simulate(motive):
    world = WorldRuntime("demo", {"host": {}, "guest": {}})
    for turn in range(12):
        for actor in ("host", "guest"):
            previous = world.state[actor].get("last_action")
            choices = [PathCandidate(actor+"-talk", actor, "talk",
                       actor_drive=4 if motive == "social" else 1,
                       relevance=0 if previous == "talk" else 2),
                       PathCandidate(actor+"-observe", actor, "observe",
                       actor_drive=4 if motive == "cautious" else 1,
                       relevance=0 if previous == "observe" else 2)]
            pulse = run_attention_pulse(f"{actor}-{turn}", choices, ())
            action = next(p.intent for p in choices if p.path_id == pulse.selected_path_id)
            result = step(world, actor, turn, action)
            if result.status is not CommitStatus.COMMITTED:
                raise AssertionError(result)
    return world

class DemoNPCBranching(unittest.TestCase):
    def test_exp02_no_player_actor(self):
        world = simulate("social")
        self.assertEqual(world.version, 24)
        self.assertEqual({e.actor_id for e in world.events}, {"host", "guest"})
        self.assertEqual(world.verify_ledger(), (True, ()))

    def test_exp05_motive_counterfactual(self):
        social, cautious = simulate("social"), simulate("cautious")
        self.assertNotEqual(social.state_hash, cautious.state_hash)
        self.assertEqual(social.events[0].value, "talk")
        self.assertEqual(cautious.events[0].value, "observe")
        self.assertEqual(social.events, simulate("social").events)
        self.assertEqual(cautious.events, simulate("cautious").events)
