import unittest
from demo_dialogue import public_reply
from demo_opening import opening

class DemoDialogueTests(unittest.TestCase):
    def test_public_same_room_reply(self):
        world = opening()
        before = world.state_hash
        reply = public_reply(world,"R_XIABINGBING","R_XIAXIN","祖父今晚有什麼安排？","announcement")
        self.assertIsInstance(reply,str)
        self.assertIn("夏天成即將宣布重要安排",reply)
        self.assertNotIn("seed:",reply)
        self.assertEqual(world.state_hash,before)

    def test_offstage_unknown_and_self_dialogue_hold(self):
        world = opening()
        for npc,topic in (("R_LINSISI","announcement"),("R_XIAXIN","private-plan"),("R_XIABINGBING","announcement")):
            self.assertIsNone(public_reply(world,"R_XIABINGBING",npc,"詢問",topic))
        self.assertEqual(world.version,0)
