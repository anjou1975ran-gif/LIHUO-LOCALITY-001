import unittest, hashlib, base64
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import test_anchor_fault_recovery as faults
from signed_witness import signing_bytes, verify_signed_witness
from trust_anchor_store import TrustAnchorStoreError

class SignedWitnessTests(unittest.TestCase):
    def setUp(self):
        faults.AnchorFaultTests.setUp(self)
        self.key=Ed25519PrivateKey.generate()
        pub=self.key.public_key()
        self.pem=pub.public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo).decode()
        self.fp=hashlib.sha256(pub.public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)).hexdigest()
        self.body={"nonce":"1"*64,"scope":"fixture-512","anchor":{"epoch":0,"digest":"0"*64,"root_fingerprint":"a"*64}}
        self.sig=base64.b64encode(self.key.sign(signing_bytes(self.body))).decode()
    def verify(self,**kw):
        args=dict(body=self.body,signature=self.sig,public_pem=self.pem,expected_fingerprint=self.fp,expected_nonce="1"*64,expected_scope="fixture-512")
        args.update(kw)
        return verify_signed_witness(self.store,**args)
    def test_valid(self):
        self.assertFalse(self.verify()["dispatch"])
    def test_old_challenge(self):
        with self.assertRaisesRegex(TrustAnchorStoreError,"SIGNED_WITNESS_INVALID"):
            self.verify(expected_nonce="2"*64)
    def test_wrong_scope(self):
        with self.assertRaisesRegex(TrustAnchorStoreError,"SIGNED_WITNESS_INVALID"):
            self.verify(expected_scope="other")
    def test_wrong_key_pin(self):
        with self.assertRaisesRegex(TrustAnchorStoreError,"SIGNED_WITNESS_INVALID"):
            self.verify(expected_fingerprint="0"*64)
    def test_tamper(self):
        self.body["anchor"]["epoch"]=1
        with self.assertRaisesRegex(TrustAnchorStoreError,"SIGNED_WITNESS_INVALID"):
            self.verify()
    def test_signed_stale_anchor(self):
        self.store.advance(expected_epoch=0,expected_digest="0"*64,expected_root_fingerprint="a"*64,next_epoch=1,next_digest="1"*64)
        with self.assertRaisesRegex(TrustAnchorStoreError,"WITNESS_ANCHOR_MISMATCH"):
            self.verify()
