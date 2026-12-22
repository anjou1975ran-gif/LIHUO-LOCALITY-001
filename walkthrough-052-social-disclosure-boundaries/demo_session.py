"""Playable-loop candidate: movement and local observation, provider injected.
No live provider, clock, or complete NPC policy is implemented here.
"""
from demo_semantic_input import translate_candidate
from demo_movement import execute_movement, ACTORS
from world_runtime import CommitStatus

class DemoSession:
    def __init__(self, world, actor, translator):
        if actor not in ACTORS or actor not in world.state:
            raise ValueError("INVALID_SESSION_ACTOR")
        self.world, self.actor, self.translator = world, actor, translator
        self.turn = 0

    def observe(self):
        room = self.world.state[self.actor]["location"]
        return {"location": room, "present": tuple(sorted(
            actor for actor in ACTORS if actor in self.world.state
            and self.world.state[actor].get("location") == room))}

    def submit(self, utterance):
        intent = translate_candidate(self.actor, utterance, self.translator)
        if intent.action == "observe" and intent.target in ("", self.observe()["location"]):
            return {"status":"OBSERVED", **self.observe()}
        if intent.action != "move":
            return {"status":"HOLD"}
        result = execute_movement(self.world, intent, self.actor, self.turn + 1)
        if result is None or result.status is not CommitStatus.COMMITTED:
            return {"status":"HOLD"}
        self.turn += 1
        return {"status":"COMMITTED", **self.observe()}
