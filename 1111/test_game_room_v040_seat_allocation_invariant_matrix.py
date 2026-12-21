import os
import subprocess
import sys
import unittest


GAME_ROOM_SOURCE = os.path.join(os.path.dirname(__file__), "game_room_v040")
SCRIPT = os.path.join(GAME_ROOM_SOURCE, "run_seat_allocation_invariant_matrix.py")


class SeatAllocationInvariantMatrixTests(unittest.TestCase):  # rerun after partial-claim fixture correction
    def test_commit_time_seat_invariant_negative_and_positive_matrix(self):
        env = os.environ.copy()
        env["PYTHONPATH"] = GAME_ROOM_SOURCE
        result = subprocess.run(
            [sys.executable, SCRIPT], cwd=GAME_ROOM_SOURCE,
            env=env, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('"unknown_seat_reference": {"reasons": ["SEAT_REFERENCE_UNKNOWN"]', result.stdout)
        self.assertIn('"partial_assignment_batch": {"reasons": ["AVAILABLE_SEAT_ALREADY_ASSIGNED"]', result.stdout)
        self.assertIn('"seat_record_only_update": {"reasons": ["SEAT_OCCUPANT_BACKREF_MISMATCH"]', result.stdout)
        self.assertIn('"same_transaction_double_claim": {"reasons": ["SEAT_DOUBLE_ASSIGNED"]', result.stdout)
        self.assertIn('"valid_occupied_state": {"reasons": [], "status": "COMMITTED"', result.stdout)
        print(result.stdout.strip())


if __name__ == "__main__":
    unittest.main()
