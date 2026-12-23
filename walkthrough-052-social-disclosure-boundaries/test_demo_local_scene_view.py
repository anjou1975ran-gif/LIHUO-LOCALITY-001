import unittest
from demo_session import DemoSession
from demo_opening import opening
from demo_cli import offline_translator

class LocalSceneView(unittest.TestCase):
    def test_local_facts_follow_player_and_runtime(self):
        s=DemoSession(opening(),"R_XIABINGBING",offline_translator)
        self.assertEqual(s.observe()["visible_scene"],{"host_condition":"脆弱但清醒"})
        s.submit(".")
        self.assertNotIn("milk_preparation",s.observe()["visible_scene"])
        self.assertEqual(s.submit("去廚房")["visible_scene"],{"milk_preparation":"已準備"})
        self.assertEqual(s.submit("去客廳")["visible_scene"],{"host_condition":"脆弱但清醒"})
        before=s.world.state_hash
        s.observe()
        self.assertEqual(s.world.state_hash,before)
