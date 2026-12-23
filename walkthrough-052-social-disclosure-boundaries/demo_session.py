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
from demo_role_knowledge import player_card

class DemoSession:
    def __init__(self, world, actor, translator):
        if actor not in ACTORS or actor not in world.state:
            raise ValueError("INVALID_SESSION_ACTOR")
        self.world, self.actor, self.translator = world, actor, translator
        self.turn = 0
        self._pending = None

    def role_card(self):
        return player_card(self.actor)

    def observe(self):
        state = self.world.state
        room = state[self.actor]["location"]
        present = {actor for actor in ACTORS if actor in state
                   and state[actor].get("location") == room}
        host = state.get("夏天成", {})
        if room == "客廳" and host.get("location") == "客廳輪椅":
            present.add("夏天成")
        time = state["scene"]["time"]
        hour, minute = map(int, time.split(":"))
        # Source CLOCK_02: fixed 19:50 onset; duration is unspecified.
        remaining = max(0, 19*60+50-hour*60-minute)
        visible = {}
        if room == "廚房":
            visible["milk_preparation"] = state["scene"].get("milk_preparation", "未知")
        if "夏天成" in present:
            visible["host_condition"] = host.get("condition", "未知")
        return {"location": room, "present": tuple(sorted(present)),
                "fireworks": {"started": remaining == 0, "minutes_until_start": remaining},
                "visible_scene": visible}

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
        if utterance in ('確認','confirm'):
            pending,self._pending=self._pending,None
            if pending is None:
                return {'status':'HOLD'}
            intent,public,version,digest=pending
            if self.world.version!=version or self.world.state_hash!=digest or intent.actor_id!=self.actor:
                return {'status':'HOLD'}
            return self._execute(intent,public)
        if utterance in ('取消','cancel'):
            self._pending=None
            return {'status':'CANCELLED'}
        self._pending=None
        if utterance == '角色':
            return {'status':'ROLE_CARD', **self.role_card()}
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
        # Model candidates may be semantically wrong even when authority is correct.
        # No state-changing model translation is committed without explicit player confirmation.
        if getattr(self.translator,"requires_confirmation",False) and intent.action in ("move","ask_announcement"):
            self._pending=(intent,utterance,self.world.version,self.world.state_hash)
            return {"status":"CONFIRM_CANDIDATE","action":intent.action,"target":intent.target}
        return self._execute(intent,utterance)

    def _execute(self,intent,utterance):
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
