import os
import unittest

from windows_directory_flush_probe import run_probe


class WindowsDirectoryFlushProbeGuardTests(unittest.TestCase):
    def test_probe_is_inert_on_non_windows_runner(self):
        if os.name == "nt":
            self.skipTest("The native Windows probe is manual and opt-in only.")
        result = run_probe()
        self.assertEqual(result["status"], "SKIPPED_NON_WINDOWS")
        self.assertTrue(result["observation_only"])
        self.assertEqual(result["power_loss_guarantee"], "NOT_ESTABLISHED")


if __name__ == "__main__":
    unittest.main()
