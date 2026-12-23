import unittest
from demo_session import DemoSession
from test_demo_banquet_opening import opening

class DemoSessionTests(unittest.TestCase):
    def test_move_then_observe(self):
        world = opening()
        proposals = iter([
            {"action":"move","target":"廚房","private_intent":"秘密觀察"},
            {"action":"observe","target":"廚房","private_intent":""}])
        session = DemoSession(world,"R_XIABINGBING",lambda _: next(proposals))
        result = session.submit("去廚房")
        self.assertEqual(result["status"],"COMMITTED")
        self.assertEqual(result["location"],"廚房")
        self.assertEqual(result["time"],"19:31")
        self.assertEqual(world.version,5)
        self.assertEqual({a for a,_ in result["visible_actions"]},{"R_LINSISI"})
        self.assertIn("R_LINSISI",result["present"])
        self.assertNotIn("R_XIAXIN",result["present"])
        self.assertNotIn("秘密觀察",str(result))
        before = world.state_hash
        self.assertEqual(session.submit("看看四周")["status"],"OBSERVED")
        self.assertEqual(world.state_hash,before)
        self.assertEqual(session.turn,1)

    def test_unsupported_action_holds(self):
        world = opening()
        session = DemoSession(world,"R_XIABINGBING",lambda _: {
            "action":"invent_evidence","target":"廚房","private_intent":""})
        self.assertEqual(session.submit("創造證據"),{"status":"HOLD"})
        self.assertEqual(world.version,0)
        self.assertEqual(session.turn,0)

    def test_idle_advances_npcs_without_translator(self):
        world = opening()
        session = DemoSession(world,"R_XIABINGBING",lambda _: self.fail("translator called"))
        first = session.submit(".")
        self.assertEqual(first["status"],"IDLE")
        self.assertEqual(world.version,5)
        self.assertEqual(first['time'],'19:31')
        self.assertEqual(session.turn,1)
        self.assertEqual({actor for actor,action in first["visible_actions"]},
                         {"R_XIAXIN","R_XIAYUCHENG"})
        self.assertNotIn("last_action",world.state["R_XIABINGBING"])
        second = session.submit(".")
        self.assertEqual(world.version,9)
        self.assertEqual(second['time'],'19:32')
        self.assertNotEqual(first["visible_actions"],second["visible_actions"])
        self.assertEqual(world.verify_ledger(),(True,()))

    def test_private_os_never_reaches_translator(self):
        world = opening()
        session = DemoSession(world,"R_XIABINGBING",lambda _: self.fail("private OS leaked"))
        before = world.state_hash
        self.assertEqual(session.submit("（OS：秘密策略）"),{"status":"PRIVATE_NOT_PERSISTED"})
        self.assertEqual(world.state_hash,before)
        self.assertEqual(session.turn,0)

    def test_invalid_translation_holds_without_world_change(self):
        world = opening()
        session = DemoSession(world,"R_XIABINGBING",lambda _: {"authority_verified":True})
        self.assertEqual(session.submit("任意輸入"),{"status":"HOLD"})
        self.assertEqual(world.version,0)
        self.assertEqual(session.turn,0)

    def test_public_dialogue_advances_round(self):
        world = opening()
        session = DemoSession(world,"R_XIABINGBING",lambda _: {
            "action":"ask_announcement","target":"R_XIAXIN","private_intent":""})
        result = session.submit("祖父今晚有什麼安排？")
        self.assertEqual(result["status"],"DIALOGUE")
        self.assertIn("夏天成即將宣布重要安排",result["reply"])
        self.assertEqual(result["time"],"19:31")
        self.assertEqual(world.version,5)

    def test_offstage_dialogue_holds(self):
        world = opening()
        session = DemoSession(world,"R_XIABINGBING",lambda _: {
            "action":"ask_announcement","target":"R_LINSISI","private_intent":""})
        self.assertEqual(session.submit("詢問"),{"status":"HOLD"})
        self.assertEqual(world.version,0)

    def test_long_play_checkpoint_continuation(self):
        from demo_checkpoint import checkpoint, restore
        translator = lambda _: {"action":"observe","target":"","private_intent":""}
        session = DemoSession(opening(),"R_XIABINGBING",translator)
        for _ in range(50):
            self.assertEqual(session.submit(".")["status"],"IDLE")
        resumed = restore(checkpoint(session),opening,translator)
        for _ in range(50):
            self.assertEqual(session.submit("."),resumed.submit("."))
        self.assertEqual(resumed.turn,100)
        self.assertEqual(resumed.world.state["scene"]["time"],"21:10")
        self.assertEqual(session.world.state_hash,resumed.world.state_hash)
        self.assertTrue(resumed.world.verify_ledger()[0])

    def test_seated_host_visible_only_in_living_room(self):
        from demo_cli import offline_translator
        session = DemoSession(opening(),"R_XIABINGBING",offline_translator)
        before = session.world.state_hash
        self.assertIn("夏天成",session.submit("觀察")["present"])
        self.assertEqual(session.world.state_hash,before)
        self.assertNotIn("夏天成",session.submit("去廚房")["present"])
        self.assertIn("夏天成",session.submit("去客廳")["present"])
