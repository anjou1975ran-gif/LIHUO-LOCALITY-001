"""EXP-04: isolated JSON transaction replay, not canonical game SAVE."""
import json
import tempfile
from pathlib import Path
from dataclasses import asdict
import unittest
from world_runtime import WorldRuntime, WorldTransaction, CommitStatus
from test_demo_final_experiments import step

class DemoSaveReplay(unittest.TestCase):
    def test_exp04_roundtrip_and_continue(self):
        initial = {"host": {}, "guest": {}}
        original = WorldRuntime("demo", initial)
        for i in range(20):
            self.assertEqual(step(original, "host", i, f"action-{i}").status,
                             CommitStatus.COMMITTED)
        # The fixture uses one operation per transaction and key == transaction ID.
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "isolated-test.json"
            file.write_text(json.dumps({"initial": initial,
                "events": [asdict(e) for e in original.events],
                "hash": original.state_hash}), encoding="utf-8")
            saved = json.loads(file.read_text(encoding="utf-8"))
        restored = WorldRuntime("demo", saved["initial"])
        for event in saved["events"]:
            tx = WorldTransaction(event["transaction_id"], event["transaction_id"],
                event["world_id"], event["actor_id"], restored.version,
                ({"entity_id": event["entity_id"], "attribute": event["attribute"],
                  "event_type": event["event_type"], "value": event["value"]},),
                True, True)
            self.assertEqual(restored.commit(tx).status, CommitStatus.COMMITTED)
            self.assertEqual(asdict(restored.events[-1]), event)
        self.assertEqual(restored.state_hash, saved["hash"])
        self.assertEqual(restored.events, original.events)
        self.assertEqual(restored.verify_ledger(), (True, ()))
        for world in (original, restored):
            self.assertEqual(step(world, "guest", 20, "respond").status,
                             CommitStatus.COMMITTED)
        self.assertEqual(restored.events, original.events)
        self.assertEqual(restored.state_hash, original.state_hash)
