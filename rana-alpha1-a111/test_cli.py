import tempfile
import unittest
from pathlib import Path

from ranace_cli import doctor, run_demo


class CLITests(unittest.TestCase):
    def test_doctor_fixture_environment(self):
        with tempfile.TemporaryDirectory() as td:
            report = doctor(Path(td) / "fixture-root")
            self.assertEqual(report["mode"], "TEST_FIXTURE_ONLY")
            self.assertTrue(report["root_writable"])
            self.assertFalse(report["live_host_binding"])
            self.assertFalse(report["production_grant_provider"])

    def test_demo_runs_bounded_two_step_workflow(self):
        with tempfile.TemporaryDirectory() as td:
            result = run_demo(Path(td))
            self.assertEqual(result["mode"], "TEST_FIXTURE_ONLY")
            self.assertEqual([s["state"] for s in result["steps"]], ["CONFIRMED", "CONFIRMED"])
            self.assertEqual(result["completion"]["state"], "COMPLETE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
