import unittest
from demo_session import DemoSession
from demo_opening import opening
from demo_role_knowledge import ROLES
from demo_checkpoint import checkpoint,restore
from demo_movement import ACTORS

def movement(_):
    return {"action":"move","target":"廚房","private_intent":""}

class RoleRuntimeTests(unittest.TestCase):
    def test_own_role_card_no_other_knowledge_and_no_provider(self):
        for actor in ACTORS:
            s=DemoSession(opening(),actor,lambda _:self.fail("private card must not call provider"))
            before=s.world.state_hash
            card=s.submit("角色")
            self.assertEqual(card["known"],ROLES[actor].known)
            for other in ACTORS-{actor}:
                for fact in ROLES[other].known:
                    self.assertNotIn(fact,str(card))
            self.assertEqual(s.world.state_hash,before)

    def test_npc_real_effect_and_divergence_from_identical_state(self):
        idle=DemoSession(opening(),"R_XIABINGBING",movement)
        nearby=DemoSession(opening(),"R_XIABINGBING",movement)
        self.assertEqual(idle.world.state_hash,nearby.world.state_hash)
        idle.submit(".");nearby.submit("我想去廚房")
        self.assertEqual(idle.world.state["scene"]["milk_preparation"],"已準備")
        self.assertEqual(nearby.world.state["scene"]["milk_preparation"],"尚未完成")
        self.assertEqual(nearby.world.state["R_LINSISI"]["last_action"],"觀察周圍")
        effect=[e for e in idle.world.events if e.attribute=="milk_preparation"]
        self.assertEqual(len(effect),1)
        self.assertEqual(effect[0].actor_id,"R_LINSISI")
        self.assertEqual(idle.world.state["scene"]["milk"],"尚未分發")
        self.assertEqual(nearby.world.state["scene"]["milk"],"尚未分發")
        self.assertTrue(idle.world.verify_ledger()[0]);self.assertTrue(nearby.world.verify_ledger()[0])
        for _ in range(3): idle.submit(".")
        self.assertEqual(len([e for e in idle.world.events if e.attribute=="milk_preparation"]),1)

    def test_atomic_effect_replay(self):
        s=DemoSession(opening(),"R_XIABINGBING",movement);s.submit(".")
        saved=checkpoint(s);restored=restore(saved,opening,movement)
        self.assertEqual(checkpoint(restored),saved)
        self.assertEqual(restored.submit("."),s.submit("."))
        self.assertEqual(checkpoint(restored),checkpoint(s))

    def test_untrusted_translation_requires_confirmation(self):
        class WrongTranslator:
            requires_confirmation=True
            def __call__(self,text):
                return {"action":"move","target":"廚房","private_intent":""}
        s=DemoSession(opening(),"R_XIABINGBING",WrongTranslator())
        before=s.world.state_hash
        self.assertEqual(s.submit("讓其他人去廚房")["status"],"CONFIRM_CANDIDATE")
        self.assertEqual(s.world.state_hash,before)
        self.assertEqual(s.submit("取消")["status"],"CANCELLED")
        self.assertEqual(s.submit("確認")["status"],"HOLD")
        self.assertEqual(s.world.state_hash,before)
        self.assertEqual(s.submit("我去廚房")["status"],"CONFIRM_CANDIDATE")
        self.assertEqual(s.submit("確認")["status"],"COMMITTED")
        self.assertEqual(s.submit("確認")["status"],"HOLD")

    def test_pending_candidate_cannot_survive_another_turn_or_restore(self):
        class Model:
            requires_confirmation=True
            def __call__(self,text):
                return {"action":"move","target":"廚房","private_intent":""}
        s=DemoSession(opening(),"R_XIABINGBING",Model())
        s.submit("我去廚房")
        restored=restore(checkpoint(s),opening,Model())
        self.assertEqual(restored.submit("確認"),{"status":"HOLD"})
        s.submit(".")
        before=s.world.state_hash
        self.assertEqual(s.submit("確認"),{"status":"HOLD"})
        self.assertEqual(s.world.state_hash,before)
