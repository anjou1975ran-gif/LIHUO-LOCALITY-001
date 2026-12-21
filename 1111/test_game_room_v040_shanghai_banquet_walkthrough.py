import os
import subprocess
import sys
import unittest


GAME_ROOM_SOURCE = os.path.join(os.path.dirname(__file__), "game_room_v040")
WALKTHROUGH_SCRIPT = os.path.join(
    GAME_ROOM_SOURCE, "run_shanghai_banquet_first_pulse.py"
)


# The runner and all imported modules are committed in the same source snapshot.
class ShanghaiBanquetFirstPulseWalkthroughTests(unittest.TestCase):  # four-pulse source walkthrough with seat invariant enabled
    def test_exact_game_room_v040_sources_in_clean_process(self):
        env = os.environ.copy()
        env["PYTHONPATH"] = GAME_ROOM_SOURCE
        result = subprocess.run(
            [sys.executable, WALKTHROUGH_SCRIPT],
            cwd=GAME_ROOM_SOURCE,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('"runtime_version": 5', result.stdout)
        self.assertIn('"unknowns_preserved": true', result.stdout)
        self.assertIn('"grounding_actor_ids": ["player", "npc-host", "npc-host", "npc-companion"]', result.stdout)
        self.assertIn('"seat_offer": "seat-04-near-host"', result.stdout)
        self.assertIn('"companion_position": "continues-observing-from-service-area"', result.stdout)
        self.assertIn('"companion_agency_preserved": true', result.stdout)
        self.assertIn('"gate_statuses": ["READY_FOR_RUNTIME", "READY_FOR_RUNTIME", "READY_FOR_RUNTIME", "READY_FOR_RUNTIME"]', result.stdout)
        self.assertIn('"bridge_acceptances": [true, true, true, true]', result.stdout)
        self.assertIn('"host-assigns-seat-without-acceptance": "DEFERRED"', result.stdout)
        self.assertIn('"companion-sits-next-to-player": "DEFERRED"', result.stdout)
        self.assertIn('"player-self-select-seat": "DEFERRED"', result.stdout)
        self.assertIn('"host-assign-seat-immediately": "DEFERRED"', result.stdout)
        print(result.stdout.strip())


if __name__ == "__main__":
    unittest.main()
