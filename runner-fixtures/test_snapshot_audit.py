import unittest, tempfile, hashlib
from pathlib import Path
from unittest.mock import patch
from test_runtime_recovery import make_bundle
from runtime_recovery import RuntimeRecovery, RuntimeRecoveryError

class SnapshotAuditTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.root=Path(t.name);self.pins=make_bundle(self.root)
    def test_sidecar_rejected(self):
        for suffix in ("-wal","-shm","-journal"):
            p=self.root/("ledger.sqlite3"+suffix)
            p.touch()
            try:
                with self.assertRaisesRegex(RuntimeRecoveryError,"LEDGER_SIDECAR_PRESENT"):
                    RuntimeRecovery.restore(self.root,**self.pins)
            finally:p.unlink()
    def test_manifest_symlink_rejected(self):
        p=self.root/"manifest.json";q=self.root/"original.json";p.rename(q);p.symlink_to(q)
        with self.assertRaisesRegex(RuntimeRecoveryError,"MANIFEST_UNREADABLE"):
            RuntimeRecovery.restore(self.root,**self.pins)
    def test_source_unchanged(self):
        before={p.name:p.read_bytes() for p in self.root.iterdir() if p.is_file()}
        RuntimeRecovery.restore(self.root,**self.pins)
        self.assertEqual(before,{p.name:p.read_bytes() for p in self.root.iterdir() if p.is_file()})
    def test_source_replacement_after_capture_not_interpreted(self):
        original=RuntimeRecovery._restore_snapshot
        def mutate(snapshot,**pins):
            (self.root/"checkpoint.json").write_text("{}")
            return original(snapshot,**pins)
        with patch.object(RuntimeRecovery,"_restore_snapshot",side_effect=mutate):
            self.assertEqual(RuntimeRecovery.restore(self.root,**self.pins)["state"],"RECOVERED_QUARANTINED")
