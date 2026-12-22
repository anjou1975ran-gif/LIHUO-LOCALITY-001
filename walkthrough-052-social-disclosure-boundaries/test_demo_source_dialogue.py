"""DEMO source-bound 051 integration fixture; not a replacement for 050."""
from types import SimpleNamespace
import unittest
from actor_perspective_turn_assembly_051 import (
    ActorPerspectiveTurnAssembler051, ActorVoice051, DirectedRelationshipContext051)
from disposition_contract_050_bridge import validate_disposition_for_051
from test_demo_banquet_opening import opening

# Public opening fact from original seed blob b6f2f40beabdf65fb4e7b2a6b0143a04ee5c5743.
PUBLIC = {"announcement": "夏天成即將宣布重要安排"}
def fixture_disposition(actor, counterpart, utterance, requested_fact):
    # Only exact public facts are accepted. Unknown/private keys never become text.
    supported = requested_fact in PUBLIC
    clauses = (SimpleNamespace(candidate_id="c1", source_text=PUBLIC[requested_fact],
        status="SUPPORTED_ACCEPTED", accepted_source_ids=("seed:INITIAL_WORLD_STATE:PUBLICLY_KNOWN_FACTS:1",)),) if supported else ()
    return SimpleNamespace(actor_id=actor, counterpart_id=counterpart,
        original_utterance=utterance, clauses=clauses)

class DemoSourceDialogue(unittest.TestCase):
    def test_public_fact_and_unknown_boundary(self):
        world = opening()
        before = world.state_hash
        actor, other = "R_XIAXIN", "R_XIABINGBING"
        assembler = ActorPerspectiveTurnAssembler051(world)
        for key in ("announcement", "private-plan"):
            d = fixture_disposition(actor, other, "祖父今晚有什麼安排？", key)
            self.assertEqual(validate_disposition_for_051(d), ())
            result = assembler.assemble(disposition=d, voice=ActorVoice051(),
                relationship=DirectedRelationshipContext051(actor, other, .5, .3, .5))
            self.assertEqual(bool(result.accepted_clause_ids), key == "announcement")
            self.assertNotIn("private-plan", result.text)
            self.assertNotIn("seed:", result.text)
            self.assertFalse(result.write_performed)
        self.assertEqual(world.state_hash, before)
