import unittest
from demo_movement import execute_movement
from demo_semantic_input import translate_candidate
from test_demo_banquet_opening import opening
from world_runtime import CommitStatus

class DemoMovementTests(unittest.TestCase):
    def test_translation_to_actual_location_commit(self):
        world = opening()
        actor = "R_XIABINGBING"
        intent = translate_candidate(actor, "去廚房看看",
            lambda _: {"action":"move","target":"廚房","private_intent":"觀察林思思"})
        self.assertEqual(world.version, 0)
        result = execute_movement(world, intent, actor, 1)
        self.assertEqual(result.status, CommitStatus.COMMITTED)
        self.assertEqual(world.state[actor]["location"], "廚房")
        self.assertEqual(world.state["R_XIAXIN"]["location"], "客廳")
        self.assertEqual(world.verify_ledger(), (True, ()))
        self.assertNotIn("觀察林思思", str(world.events))

    def test_unknown_room_and_identity_mismatch_do_not_commit(self):
        world = opening()
        actor = "R_XIABINGBING"
        before = world.state_hash
        for target, session in (("密室",actor),("廚房","R_XIAXIN")):
            intent = translate_candidate(actor,"移動",
                lambda _: {"action":"move","target":target,"private_intent":""})
            self.assertIsNone(execute_movement(world,intent,session,1))
        self.assertEqual(world.state_hash,before)
        self.assertEqual(world.version,0)
