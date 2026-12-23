import unittest
from demo_session import DemoSession
from demo_opening import opening
from demo_cli import offline_translator
from demo_checkpoint import checkpoint, restore

class FireworksView(unittest.TestCase):
    def test_source_countdown_and_resume(self):
        s=DemoSession(opening(),"R_XIABINGBING",offline_translator)
        self.assertEqual(s.observe()["fireworks"],{"started":False,"minutes_until_start":20})
        for _ in range(19):
            s.submit(".")
        self.assertEqual(s.observe()["fireworks"],{"started":False,"minutes_until_start":1})
        s=restore(checkpoint(s),opening,offline_translator)
        self.assertEqual(s.submit(".")["fireworks"],{"started":True,"minutes_until_start":0})
        self.assertEqual(s.world.state["scene"]["announcement"],"未宣布")
        self.assertEqual(s.world.state["scene"]["milk"],"尚未分發")
        self.assertEqual(s.world.verify_ledger(),(True,()))
