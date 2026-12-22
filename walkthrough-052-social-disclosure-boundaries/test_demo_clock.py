import unittest
from demo_clock import advance_clock
from test_demo_banquet_opening import opening
from world_runtime import CommitStatus

class DemoClockTests(unittest.TestCase):
    def test_twenty_minutes_reach_fireworks_threshold_without_inventing_event(self):
        world = opening()
        for i in range(1,21):
            self.assertEqual(advance_clock(world,i).status,CommitStatus.COMMITTED)
        self.assertEqual(world.state["scene"]["time"],"19:50")
        self.assertEqual(world.state["scene"]["announcement"],"未宣布")
        self.assertEqual(world.state["scene"]["milk"],"尚未分發")
        self.assertEqual(world.verify_ledger(),(True,()))

    def test_hour_rollover(self):
        world = opening()
        for i in range(1,31):
            self.assertEqual(advance_clock(world,i).status,CommitStatus.COMMITTED)
        self.assertEqual(world.state["scene"]["time"],"20:00")
        self.assertEqual(world.version,30)
