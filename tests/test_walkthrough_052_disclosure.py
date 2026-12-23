"""Discover isolated Walkthrough 052 suites inside the repository FULL CI job."""
import importlib, os, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "walkthrough-052-social-disclosure-boundaries"))
sys.path.insert(0, os.path.join(ROOT, "1111", "game_room_v040"))
MODULES = ("test_social_disclosure_052", "test_grant_registry_052",
           "test_emission_gate_052", "test_disclosure_guarded_turn_052",
           "test_sqlite_grant_registry_052")
def load_tests(loader, standard_tests, pattern):
    suite = unittest.TestSuite()
    for name in MODULES:
        suite.addTests(loader.loadTestsFromModule(importlib.import_module(name)))
    return suite
