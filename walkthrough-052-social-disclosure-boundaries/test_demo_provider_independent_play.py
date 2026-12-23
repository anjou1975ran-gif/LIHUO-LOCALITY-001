"""Provider-independent play acceptance; not free-language model acceptance."""
import unittest
from demo_session import DemoSession
from demo_opening import opening
from demo_cli import offline_translator
from demo_checkpoint import checkpoint, restore
from demo_movement import ACTORS

class ProviderIndependentPlay(unittest.TestCase):
    def test_all_roles_long_play_with_checkpoint(self):
        for actor in sorted(ACTORS):
            with self.subTest(actor=actor):
                s=DemoSession(opening(),actor,offline_translator)
                for i in range(100):
                    if i==50:
                        s=restore(checkpoint(s),opening,offline_translator)
                    command=("去廚房","去客廳",".",".")[i%4]
                    out=s.submit(command)
                    self.assertIn(out["status"],("COMMITTED","IDLE"))
                    self.assertEqual(s.turn,i+1)
                    self.assertNotIn("last_action",s.world.state[actor])
                    self.assertEqual(s.world.verify_ledger(),(True,()))
                self.assertEqual(s.world.state["scene"]["time"],"21:10")
                self.assertEqual(checkpoint(restore(checkpoint(s),opening,offline_translator)),checkpoint(s))

    def test_provider_failure_does_not_prevent_idle_or_role_read(self):
        def unavailable(_):
            raise ValueError("PROVIDER_UNAVAILABLE")
        s=DemoSession(opening(),"R_XIABINGBING",unavailable)
        before=s.world.state_hash
        self.assertEqual(s.submit("去廚房"),{"status":"HOLD"})
        self.assertEqual(s.submit("角色")["status"],"ROLE_CARD")
        self.assertEqual(s.world.state_hash,before)
        self.assertEqual(s.submit(".")["status"],"IDLE")
        self.assertEqual(s.turn,1)
