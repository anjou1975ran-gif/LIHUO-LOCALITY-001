"""Playable-loop candidate: movement and local observation, provider injected.
No live provider or complete NPC policy is implemented here.
"""
import re
from demo_semantic_input import translate_candidate
from demo_movement import execute_movement, ACTORS
from world_runtime import CommitStatus
from demo_npc_round import npc_round
from demo_clock import advance_clock
from demo_dialogue import public_reply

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

    def advance_npcs(self):
        self.turn += 1
        results = npc_round(self.world, self.actor, self.turn)
        clock = advance_clock(self.world, self.turn)
        if clock.status is not CommitStatus.COMMITTED:
            raise RuntimeError('CLOCK_COMMIT_FAILED')
        room = self.observe()['location']
        return tuple((actor, self.world.state[actor]['last_action'])
                     for actor, result in results
                     if result.status is CommitStatus.COMMITTED
                     and self.world.state[actor].get('location') == room)

    def submit(self, utterance):
        if utterance == '.':
            return {'status':'IDLE', 'visible_actions':self.advance_npcs(), 'time':self.world.state['scene']['time'], **self.observe()}
        if not isinstance(utterance,str):
            return {'status':'HOLD'}
        # OS may be mixed with public input. Never send private text to a provider.
        public = re.sub(r"（OS：[^（）]*）", "", utterance).strip()
        if "OS：" in public or "OS:" in public:
            return {'status':'HOLD'}
        if public != utterance and not public:
            return {'status':'PRIVATE_NOT_PERSISTED'}
        utterance = public
        try:
            intent = translate_candidate(self.actor, utterance, self.translator)
        except ValueError:
            return {'status':'HOLD'}
        if intent.action == "observe" and intent.target in ("", self.observe()["location"]):
            return {"status":"OBSERVED", **self.observe()}
        if intent.action == "ask_announcement":
            reply = public_reply(self.world, self.actor, intent.target, utterance, "announcement")
            if reply is None:
                return {"status":"HOLD"}
            visible = self.advance_npcs()
            return {"status":"DIALOGUE", "speaker":intent.target, "reply":reply,
                    "visible_actions":visible, "time":self.world.state["scene"]["time"], **self.observe()}
        if intent.action != "move":
            return {"status":"HOLD"}
        result = execute_movement(self.world, intent, self.actor, self.turn + 1)
        if result is None or result.status is not CommitStatus.COMMITTED:
            return {"status":"HOLD"}
        visible = self.advance_npcs()
        return {"status":"COMMITTED", "visible_actions":visible,
                "time":self.world.state["scene"]["time"], **self.observe()}
