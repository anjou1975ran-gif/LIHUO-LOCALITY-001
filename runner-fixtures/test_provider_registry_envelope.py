"""Signed registry envelope and anti-rollback tests with synthetic root keys."""
import base64
import hashlib
import unittest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from provider_registry_envelope import ProviderRegistryEnvelope,ProviderRegistryEnvelopeError

class RegistryEnvelopeTests(unittest.TestCase):
    def setUp(self):
        self.root=Ed25519PrivateKey.generate()
        pub=self.root.public_key()
        self.pem=pub.public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo).decode("ascii")
        self.fp=hashlib.sha256(pub.public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)).hexdigest()
        self.registry={"schema_version":"0.1","registry_version":"v1","generated_at":"2026-12-25T16:30:00Z","keys":[]}
        self.anchor_digest="0"*64
        self.envelope={"schema_version":"0.1","epoch":1,"previous_digest":self.anchor_digest,"registry":self.registry}
        self.sign()
    def sign(self):
        self.envelope["signature_b64"]=base64.b64encode(self.root.sign(ProviderRegistryEnvelope.signing_bytes(self.envelope))).decode("ascii")
    def verify(self,**overrides):
        args={"trusted_root_public_key_pem":self.pem,"expected_root_fingerprint":self.fp,
              "last_accepted_epoch":0,"last_accepted_digest":self.anchor_digest}
        args.update(overrides)
        return ProviderRegistryEnvelope.verify(self.envelope,**args)
    def test_valid_root_signed_bootstrap_advances_anchor(self):
        r=self.verify()
        self.assertTrue(r["root_signature_valid"]);self.assertTrue(r["anti_rollback_checked"])
        self.assertEqual(r["next_anchor_epoch"],1);self.assertFalse(r["dispatch"]);self.assertIsNone(r["grant"])
    def test_wrong_root_fingerprint_rejected(self):
        with self.assertRaisesRegex(ProviderRegistryEnvelopeError,"FINGERPRINT_MISMATCH"):
            self.verify(expected_root_fingerprint="0"*64)
    def test_missing_root_anchor_rejected(self):
        with self.assertRaisesRegex(ProviderRegistryEnvelopeError,"TRUST_ANCHOR_REQUIRED"):
            self.verify(trusted_root_public_key_pem="")
    def test_invalid_root_signature_rejected(self):
        self.envelope["signature_b64"]=base64.b64encode(Ed25519PrivateKey.generate().sign(ProviderRegistryEnvelope.signing_bytes(self.envelope))).decode("ascii")
        with self.assertRaisesRegex(ProviderRegistryEnvelopeError,"SIGNATURE_INVALID"):self.verify()
    def test_payload_tampering_rejected(self):
        self.envelope["registry"]["registry_version"]="tampered"
        with self.assertRaisesRegex(ProviderRegistryEnvelopeError,"SIGNATURE_INVALID"):self.verify()
    def test_old_epoch_rollback_rejected(self):
        with self.assertRaisesRegex(ProviderRegistryEnvelopeError,"EPOCH_NOT_SUCCESSOR"):
            self.verify(last_accepted_epoch=1,last_accepted_digest="f"*64)
    def test_skipped_epoch_rejected(self):
        self.envelope["epoch"]=3;self.sign()
        with self.assertRaisesRegex(ProviderRegistryEnvelopeError,"EPOCH_NOT_SUCCESSOR"):self.verify()
    def test_previous_digest_fork_rejected(self):
        self.envelope["previous_digest"]="f"*64;self.sign()
        with self.assertRaisesRegex(ProviderRegistryEnvelopeError,"PREVIOUS_DIGEST_MISMATCH"):self.verify()
    def test_bad_anchor_shape_rejected(self):
        with self.assertRaisesRegex(ProviderRegistryEnvelopeError,"ANTI_ROLLBACK_ANCHOR_INVALID"):
            self.verify(last_accepted_epoch=-1)
    def test_next_snapshot_chains_to_prior_envelope_digest(self):
        first=self.verify()
        second={"schema_version":"0.1","epoch":2,"previous_digest":first["next_anchor_digest"],
                "registry":{"schema_version":"0.1","registry_version":"v2","generated_at":"2026-12-25T16:45:00Z","keys":[]}}
        second["signature_b64"]=base64.b64encode(self.root.sign(ProviderRegistryEnvelope.signing_bytes(second))).decode("ascii")
        r=ProviderRegistryEnvelope.verify(second,trusted_root_public_key_pem=self.pem,
            expected_root_fingerprint=self.fp,last_accepted_epoch=first["next_anchor_epoch"],
            last_accepted_digest=first["next_anchor_digest"])
        self.assertEqual(r["next_anchor_epoch"],2)
if __name__=="__main__":unittest.main(verbosity=2)
