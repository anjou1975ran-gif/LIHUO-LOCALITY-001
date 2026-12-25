import unittest
import shutil
import test_anchor_fault_recovery as faults
from independent_witness import verify_current_anchor
from trust_anchor_store import TrustAnchorStoreError

class WitnessTests(unittest.TestCase):
    setUp=faults.AnchorFaultTests.setUp
    def witness(self):
        return {"epoch":0,"digest":"0"*64,"root_fingerprint":"a"*64}
    def test_match_does_not_authorize(self):
        r=verify_current_anchor(self.store,witness=self.witness())
        self.assertFalse(r["dispatch"]);self.assertIsNone(r["grant"])
    def test_missing(self):
        with self.assertRaisesRegex(TrustAnchorStoreError,"WITNESS_UNAVAILABLE"):
            verify_current_anchor(self.store,witness=None)
    def test_rollback_detected_with_current_external_witness(self):
        backup=self.path.with_suffix(".bak")
        shutil.copyfile(self.path,backup)
        self.store.advance(expected_epoch=0,expected_digest="0"*64,expected_root_fingerprint="a"*64,next_epoch=1,next_digest="1"*64)
        witness={"epoch":1,"digest":"1"*64,"root_fingerprint":"a"*64}
        shutil.copyfile(backup,self.path)
        with self.assertRaisesRegex(TrustAnchorStoreError,"WITNESS_ANCHOR_MISMATCH"):
            verify_current_anchor(self.store,witness=witness)
    def test_same_epoch_fork(self):
        w=self.witness();w["digest"]="b"*64
        with self.assertRaisesRegex(TrustAnchorStoreError,"WITNESS_ANCHOR_MISMATCH"):
            verify_current_anchor(self.store,witness=w)
