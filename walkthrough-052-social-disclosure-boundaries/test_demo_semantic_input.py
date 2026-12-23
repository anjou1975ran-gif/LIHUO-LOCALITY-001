import unittest
from demo_semantic_input import translate_candidate
from test_demo_banquet_opening import opening

class SemanticInputTests(unittest.TestCase):
    def test_translation_is_read_only(self):
        world = opening()
        before = world.state_hash
        intent = translate_candidate("R_XIABINGBING", "我想去廚房看看",
            lambda _: {"action":"observe","target":"廚房","private_intent":"觀察"})
        self.assertEqual(intent.actor_id, "R_XIABINGBING")
        self.assertEqual(intent.target, "廚房")
        self.assertEqual(world.state_hash, before)
        self.assertEqual(world.version, 0)

    def test_translator_cannot_supply_authority_or_outcome(self):
        for field in ("actor_id", "authority_verified", "outcome", "operations"):
            proposal = {"action":"observe","target":"廚房","private_intent":""}
            proposal[field] = True
            with self.assertRaisesRegex(ValueError, "INVALID_PROPOSAL_FIELDS"):
                translate_candidate("R_XIABINGBING", "觀察", lambda _: proposal)

    def test_invalid_types_and_empty_action(self):
        for proposal in ({"action":None,"target":"廚房","private_intent":""},
                         {"action":" ","target":"廚房","private_intent":""}):
            with self.assertRaises(ValueError):
                translate_candidate("R_XIABINGBING", "觀察", lambda _: proposal)

    def test_empty_input_does_not_call_translator(self):
        with self.assertRaisesRegex(ValueError, "EMPTY_INPUT"):
            translate_candidate("R_XIABINGBING", " ", lambda _: self.fail("called"))
