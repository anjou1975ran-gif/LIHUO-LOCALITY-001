import unittest,base64
import test_witnessed_recovery as fixture
from current_recovery import eligibility_digest,restore_current
from signed_witness import signing_bytes
from trust_anchor_store import TrustAnchorStoreError

class CurrentRecoveryTests(unittest.TestCase):
    prepare = fixture.WitnessedRecoveryTests.prepare
    def setUp(self):
        fixture.WitnessedRecoveryTests.setUp(self)
        d=eligibility_digest(self.pins)
        self.store.advance(expected_epoch=0,expected_digest="0"*64,expected_root_fingerprint="a"*64,next_epoch=1,next_digest=d)
        self.body["anchor"]={k:self.store.read()[k] for k in ("epoch","digest","root_fingerprint")}
        self.sig=base64.b64encode(self.key.sign(signing_bytes(self.body))).decode()
    def restore(self):
        return restore_current(self.bundle,pins=self.pins,nonce_store=self.nonces,
            anchor_store=self.store,expected_nonce=self.nonce,body=self.body,signature=self.sig,
            public_pem=self.pem,expected_fingerprint=self.fp)
    def test_current(self):
        r=self.restore()
        self.assertTrue(r["eligibility_anchor_matched"])
        self.assertFalse(r["dispatch"]);self.assertIsNone(r["grant"])
    def test_old_valid_bundle_with_fresh_signed_witness(self):
        self.store.advance(expected_epoch=1,expected_digest=eligibility_digest(self.pins),expected_root_fingerprint="a"*64,next_epoch=2,next_digest="f"*64)
        self.body["anchor"]={k:self.store.read()[k] for k in ("epoch","digest","root_fingerprint")}
        self.sig=base64.b64encode(self.key.sign(signing_bytes(self.body))).decode()
        with self.assertRaisesRegex(TrustAnchorStoreError,"RECOVERY_NOT_CURRENTLY_ELIGIBLE"):self.restore()
    def test_wrong_anchor(self):
        self.body["anchor"]["epoch"]=0
        self.sig=base64.b64encode(self.key.sign(signing_bytes(self.body))).decode()
        with self.assertRaisesRegex(TrustAnchorStoreError,"RECOVERY_ANCHOR_MISMATCH"):self.restore()
