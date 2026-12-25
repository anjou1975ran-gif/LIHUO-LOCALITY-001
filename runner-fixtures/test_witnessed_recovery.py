import unittest,base64
import test_signed_witness as signed
from test_runtime_recovery import make_bundle
from nonce_store import NonceStore
from signed_witness import signing_bytes
from witnessed_recovery import recovery_scope,restore_with_witness
from trust_anchor_store import TrustAnchorStoreError
from runtime_recovery import RuntimeRecoveryError

class WitnessedRecoveryTests(unittest.TestCase):
    def setUp(self):
        signed.SignedWitnessTests.setUp(self)
        self.bundle=self.path.parent/"bundle";self.bundle.mkdir()
        self.pins=make_bundle(self.bundle)
        self.nonces=NonceStore.provision(self.path.with_name("nonce.db"))
        self.prepare()
    def prepare(self):
        scope=recovery_scope(self.pins)
        self.nonce=self.nonces.issue(scope)
        self.body.update(scope=scope,nonce=self.nonce)
        self.sig=base64.b64encode(self.key.sign(signing_bytes(self.body))).decode()
    def restore(self):
        return restore_with_witness(self.bundle,pins=self.pins,nonce_store=self.nonces,
            anchor_store=self.store,expected_nonce=self.nonce,body=self.body,signature=self.sig,
            public_pem=self.pem,expected_fingerprint=self.fp)
    def test_valid_quarantined(self):
        r=self.restore()
        self.assertTrue(r["witness_scope_verified"])
        self.assertEqual(r["state"],"RECOVERED_QUARANTINED")
        self.assertFalse(r["dispatch"]);self.assertFalse(r["auto_resume"]);self.assertIsNone(r["grant"])
    def test_pin_substitution(self):
        self.pins["expected_manifest_digest"]="f"*64
        with self.assertRaises(TrustAnchorStoreError):self.restore()
    def test_bundle_tamper_after_witness(self):
        with (self.bundle/"checkpoint.json").open("a") as f:f.write(" ")
        with self.assertRaisesRegex(RuntimeRecoveryError,"PERSISTED_FILE_DIGEST_MISMATCH"):self.restore()
        with self.assertRaises(TrustAnchorStoreError):self.restore()
    def test_replay(self):
        self.restore()
        with self.assertRaises(TrustAnchorStoreError):self.restore()
