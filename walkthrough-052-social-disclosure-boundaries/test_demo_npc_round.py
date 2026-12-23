import unittest
from demo_npc_round import npc_round
from demo_movement import ACTORS
from test_demo_banquet_opening import opening
from world_runtime import CommitStatus

class NPCRoundTests(unittest.TestCase):
    def test_each_player_role_excluded_from_npc_round(self):
        for player in ACTORS:
            world = opening()
            results = npc_round(world, player, 1)
            self.assertEqual({a for a,r in results}, ACTORS-{player})
            self.assertTrue(all(r.status is CommitStatus.COMMITTED for a,r in results))
            self.assertEqual(world.version,3+(player!='R_LINSISI'))
            self.assertNotIn("last_action",world.state[player])
            self.assertEqual(world.verify_ledger(),(True,()))

    def test_state_changes_next_round_selection(self):
        world = opening()
        player = "R_XIABINGBING"
        npc_round(world,player,1)
        first = world.state["R_XIAXIN"]["last_action"]
        npc_round(world,player,2)
        self.assertNotEqual(first,world.state["R_XIAXIN"]["last_action"])
        self.assertEqual(world.version,7)
        self.assertEqual(world.verify_ledger(),(True,()))
        self.assertEqual(world.state["scene"]["milk"],"尚未分發")
