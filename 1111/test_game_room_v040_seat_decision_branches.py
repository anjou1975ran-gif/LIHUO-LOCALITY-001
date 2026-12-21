import os
import subprocess
import sys
import unittest


GAME_ROOM_SOURCE = os.path.join(os.path.dirname(__file__), "game_room_v040")
SCRIPT = os.path.join(GAME_ROOM_SOURCE, "run_shanghai_banquet_seat_branches.py")


class ShanghaiBanquetSeatDecisionBranchTests(unittest.TestCase):  # invariant-enabled runtime
    def test_accept_decline_and_seat_collision_characterization(self):
        env = os.environ.copy()
        env["PYTHONPATH"] = GAME_ROOM_SOURCE
        result = subprocess.run(
            [sys.executable, SCRIPT], cwd=GAME_ROOM_SOURCE,
            env=env, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('"seat_id": "seat-04-near-host"', result.stdout)
        self.assertIn('"offer_status": "declined"', result.stdout)
        self.assertIn('"duplicate_assignment_allowed": false', result.stdout)
        self.assertIn('"SEAT_DOUBLE_ASSIGNED"', result.stdout)
        self.assertIn('"save_created": false', result.stdout)
        print(result.stdout.strip())


if __name__ == "__main__":
    unittest.main()
