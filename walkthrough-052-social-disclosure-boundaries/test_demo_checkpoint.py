import unittest
import json
from demo_checkpoint import checkpoint, restore
from demo_session import DemoSession
from test_demo_banquet_opening import opening

def translator(_):
    return {"action":"move","target":"廚房","private_intent":"private"}

class DemoCheckpointTests(unittest.TestCase):
    def test_session_roundtrip_and_continue(self):
        original = DemoSession(opening(),"R_XIABINGBING",translator)
        original.submit("去廚房")
        original.submit(".")
        saved = json.loads(json.dumps(checkpoint(original),ensure_ascii=False))
        resumed = restore(saved,opening,translator)
        self.assertEqual(checkpoint(resumed),saved)
        self.assertEqual(original.submit("."),resumed.submit("."))
        self.assertEqual(checkpoint(original),checkpoint(resumed))

    def test_corrupted_event_rejected(self):
        session = DemoSession(opening(),"R_XIABINGBING",translator)
        session.submit(".")
        saved = checkpoint(session)
        saved["events"][0]["value"] = "corrupted"
        with self.assertRaises(ValueError):
            restore(saved,opening,translator)

    def test_forged_round_counter_rejected(self):
        session = DemoSession(opening(),"R_XIABINGBING",translator)
        session.submit(".")
        saved = checkpoint(session)
        saved["turn"] += 1
        with self.assertRaisesRegex(ValueError,"ROUND_MISMATCH"):
            restore(saved,opening,translator)
