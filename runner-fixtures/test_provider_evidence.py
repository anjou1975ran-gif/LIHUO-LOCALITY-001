"""Synthetic Ed25519 provider evidence trust-boundary tests."""
import base64
import hashlib
import unittest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from provider_evidence import ProviderEvidenceVerifier,ProviderEvidenceError

class ProviderEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.private=Ed25519PrivateKey.generate()
        self.public=self.private.public_key()
        self.pem=self.public.public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo).decode("ascii")
        self.fp=hashlib.sha256(self.public.public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)).hexdigest()
        self.record={"schema_version":"0.1","provider":"fixture-provider","provider_key_id":"fixture-key-01","operation_id":"OP-001","idempotency_key":"IDEMPOTENCY-001","provider_operation_ref":"provider-op-001","outcome":"OUTCOME_UNKNOWN","observed_at":"2026-12-25T16:40:00+08:00","evidence_ref":"fixture://provider/query/001","query_nonce":"challenge-nonce-001"}
        self.sign()
    def sign(self):
        sig=self.private.sign(ProviderEvidenceVerifier.signing_bytes(self.record))
        self.record["signature_b64"]=base64.b64encode(sig).decode("ascii")
    def pin(self):
        raw=ProviderEvidenceVerifier.signing_bytes(self.record)+b"\\x00"+self.record["signature_b64"].encode("ascii")
        return hashlib.sha256(raw).hexdigest()
    def verify(self,**overrides):
        pins={"expected_record_digest":self.pin(),"expected_provider":"fixture-provider","expected_provider_key_id":"fixture-key-01","expected_public_key_fingerprint":self.fp,"trusted_public_key_pem":self.pem,"expected_operation_id":"OP-001","expected_idempotency_key":"IDEMPOTENCY-001","expected_provider_operation_ref":"provider-op-001","expected_query_nonce":"challenge-nonce-001"}
        pins.update(overrides)
        return ProviderEvidenceVerifier.verify(self.record,**pins)
    def test_valid_provider_signature_authenticates_evidence(self):
        r=self.verify()
        self.assertTrue(r["provider_authenticated"]);self.assertEqual(r["state"],"OUTCOME_UNKNOWN")
        self.assertFalse(r["dispatch"]);self.assertFalse(r["auto_resume"]);self.assertIsNone(r["grant"])
    def test_tampered_outcome_invalidates_signature(self):
        self.record["outcome"]="CONFIRMED_NOT_APPLIED"
        self.record["signature_b64"]=base64.b64encode(self.private.sign(b"wrong")).decode("ascii")
        with self.assertRaisesRegex(ProviderEvidenceError,"DIGEST_MISMATCH|SIGNATURE_INVALID"):self.verify()
    def test_wrong_provider_key_pin_rejected(self):
        with self.assertRaisesRegex(ProviderEvidenceError,"PUBLIC_KEY_PIN_MISMATCH"):self.verify(expected_public_key_fingerprint="0"*64)
    def test_wrong_provider_identity_rejected(self):
        with self.assertRaisesRegex(ProviderEvidenceError,"BINDING_MISMATCH:provider"):self.verify(expected_provider="other-provider")
    def test_wrong_operation_id_rejected(self):
        with self.assertRaisesRegex(ProviderEvidenceError,"BINDING_MISMATCH:operation_id"):self.verify(expected_operation_id="OP-OTHER")
    def test_wrong_idempotency_key_rejected(self):
        with self.assertRaisesRegex(ProviderEvidenceError,"BINDING_MISMATCH:idempotency_key"):self.verify(expected_idempotency_key="OTHER")
    def test_wrong_provider_reference_rejected(self):
        with self.assertRaisesRegex(ProviderEvidenceError,"BINDING_MISMATCH:provider_operation_ref"):self.verify(expected_provider_operation_ref="OTHER")
    def test_signature_from_untrusted_key_rejected(self):
        other=Ed25519PrivateKey.generate()
        self.record["signature_b64"]=base64.b64encode(other.sign(ProviderEvidenceVerifier.signing_bytes({k:v for k,v in self.record.items() if k!="signature_b64"}))).decode("ascii")
        with self.assertRaisesRegex(ProviderEvidenceError,"DIGEST_MISMATCH|SIGNATURE_INVALID"):self.verify()
    def test_missing_trust_anchor_fails_closed(self):
        with self.assertRaisesRegex(ProviderEvidenceError,"TRUST_ANCHOR_REQUIRED"):self.verify(trusted_public_key_pem="")
    def test_malformed_signature_rejected(self):
        self.record["signature_b64"]="not-base64!"
        with self.assertRaisesRegex(ProviderEvidenceError,"SIGNATURE_INVALID"):self.verify()
    def test_invalid_outcome_rejected(self):
        self.record["outcome"]="MAYBE"
        self.sign()
        with self.assertRaisesRegex(ProviderEvidenceError,"OUTCOME_INVALID"):self.verify()
    def test_confirmed_not_applied_is_retry_eligible_only_after_fresh_authorization(self):
        self.record["outcome"]="CONFIRMED_NOT_APPLIED";self.sign()
        r=self.verify()
        self.assertTrue(r["retry_permitted_after_fresh_authorization"])
        self.assertFalse(r["dispatch"]);self.assertIsNone(r["grant"])
    def test_confirmed_applied_is_never_retry_eligible(self):
        self.record["outcome"]="CONFIRMED_APPLIED";self.sign()
        r=self.verify()
        self.assertTrue(r["effect_already_applied"])
        self.assertFalse(r["retry_permitted_after_fresh_authorization"])
        self.assertFalse(r["dispatch"])
    def test_query_nonce_mismatch_rejected_as_replay_or_wrong_query(self):
        with self.assertRaisesRegex(ProviderEvidenceError,"BINDING_MISMATCH:query_nonce"):
            self.verify(expected_query_nonce="different-challenge")
    def test_unknown_provider_unavailable_remains_unknown(self):
        self.record["outcome"]="OUTCOME_UNKNOWN";self.sign()
        r=self.verify()
        self.assertTrue(r["hold_for_reconciliation"]);self.assertFalse(r["retry_permitted_after_fresh_authorization"]);self.assertFalse(r["dispatch"])
if __name__=="__main__":unittest.main(verbosity=2)
