import copy
import json
import unittest

from external_attestation_policy_prototype import (
    NonceRegistry, evaluate_attestation, parse_json_reject_duplicate_keys,
)


class ExternalAttestationPolicyPrototypeTests(unittest.TestCase):
    def setUp(self):
        self.policy = {
            "schema_version": "1",
            "canonicalization_version": "JCS-RFC8785-candidate-v1",
            "audience": "bridge-1111",
            "purpose": "world-transaction-gate",
            "policy_version": "policy-7",
            "trust_epoch": 3,
            "registry_version": 12,
            "world_id": "world-1",
            "current_world_version": 4,
            "path_digest": "path-digest",
            "grounding_digest": "grounding-digest",
            "contract_digest": "contract-digest",
            "operation_manifest_digest": "operations-digest",
            "grant_snapshot_digest": "grant-snapshot",
            "capability_snapshot_digest": "capability-snapshot",
            "approver_required": True,
            "expected_approver_evidence_digest": "approver-proof",
            "allowed_algorithms": ("TEST-SIGNATURE-ONLY",),
            "issuers": {
                "ranace-verifier": {
                    "key_id": "test-key-1",
                    "algorithm_id": "TEST-SIGNATURE-ONLY",
                    "revoked": False,
                }
            },
        }
        self.envelope = {
            "schema_version": "1",
            "canonicalization_version": "JCS-RFC8785-candidate-v1",
            "issuer_id": "ranace-verifier",
            "key_id": "test-key-1",
            "algorithm_id": "TEST-SIGNATURE-ONLY",
            "audience": "bridge-1111",
            "purpose": "world-transaction-gate",
            "policy_version": "policy-7",
            "trust_epoch": 3,
            "registry_version": 12,
            "world_id": "world-1",
            "expected_world_version": 4,
            "path_digest": "path-digest",
            "grounding_digest": "grounding-digest",
            "contract_digest": "contract-digest",
            "operation_manifest_digest": "operations-digest",
            "grant_snapshot_digest": "grant-snapshot",
            "capability_snapshot_digest": "capability-snapshot",
            "approver_evidence_digest": "approver-proof",
            "issued_at": 900,
            "expires_at": 1100,
            "nonce": "nonce-001",
            "signature": "test-valid",
        }
        self.registry = NonceRegistry()

    def verify(self, envelope=None, policy=None, **kwargs):
        return evaluate_attestation(
            envelope or self.envelope,
            policy or self.policy,
            now=kwargs.get("now", 1000),
            time_available=kwargs.get("time_available", True),
            verifier_available=kwargs.get("verifier_available", True),
            nonce_registry=kwargs.get("nonce_registry", self.registry),
            signature_verifier=kwargs.get(
                "signature_verifier", lambda e: e.get("signature") == "test-valid"
            ),
        )

    def test_valid_envelope_is_accepted_once(self):
        result = self.verify()
        self.assertEqual(result.status, "ACCEPT")
        self.assertEqual(result.reasons, ())

    def test_unknown_issuer_is_rejected(self):
        e = dict(self.envelope, issuer_id="unknown")
        self.assertIn("UNKNOWN_ISSUER", self.verify(e).reasons)

    def test_unknown_key_is_rejected(self):
        e = dict(self.envelope, key_id="unknown-key")
        self.assertIn("UNKNOWN_KEY_ID", self.verify(e).reasons)

    def test_invalid_signature_is_rejected(self):
        self.assertIn(
            "SIGNATURE_INVALID",
            self.verify(signature_verifier=lambda e: False).reasons,
        )

    def test_unapproved_algorithm_is_rejected(self):
        e = dict(self.envelope, algorithm_id="NONE")
        self.assertIn("ALGORITHM_NOT_ALLOWED", self.verify(e).reasons)

    def test_wrong_audience_is_rejected(self):
        e = dict(self.envelope, audience="other-service")
        self.assertIn("AUDIENCE_MISMATCH", self.verify(e).reasons)

    def test_wrong_purpose_is_rejected(self):
        e = dict(self.envelope, purpose="different-purpose")
        self.assertIn("PURPOSE_MISMATCH", self.verify(e).reasons)

    def test_contract_digest_substitution_is_rejected(self):
        e = dict(self.envelope, contract_digest="changed")
        self.assertIn("CONTRACT_DIGEST_MISMATCH", self.verify(e).reasons)

    def test_operation_digest_substitution_is_rejected(self):
        e = dict(self.envelope, operation_manifest_digest="changed")
        self.assertIn("OPERATION_DIGEST_MISMATCH", self.verify(e).reasons)

    def test_path_and_grounding_substitution_are_rejected(self):
        e = dict(self.envelope, path_digest="changed")
        self.assertIn("PATH_DIGEST_MISMATCH", self.verify(e).reasons)
        e = dict(self.envelope, grounding_digest="changed")
        self.assertIn("GROUNDING_DIGEST_MISMATCH", self.verify(e).reasons)

    def test_world_version_stale_is_held(self):
        e = dict(self.envelope, expected_world_version=3)
        self.assertIn("WORLD_VERSION_STALE", self.verify(e).reasons)

    def test_grant_or_capability_snapshot_stale_is_held(self):
        e = dict(self.envelope, grant_snapshot_digest="revoked")
        self.assertIn("GRANT_SNAPSHOT_STALE", self.verify(e).reasons)
        e = dict(self.envelope, capability_snapshot_digest="changed")
        self.assertIn("CAPABILITY_SNAPSHOT_STALE", self.verify(e).reasons)

    def test_required_approver_evidence_missing_is_held(self):
        e = dict(self.envelope, approver_evidence_digest="")
        self.assertIn("APPROVER_EVIDENCE_MISSING", self.verify(e).reasons)

    def test_expired_attestation_is_held(self):
        self.assertIn("ATTESTATION_EXPIRED", self.verify(now=1100).reasons)

    def test_trusted_time_unavailable_is_held(self):
        self.assertIn(
            "TRUSTED_TIME_UNAVAILABLE",
            self.verify(time_available=False).reasons,
        )

    def test_replayed_nonce_is_rejected(self):
        first = self.verify()
        second = self.verify()
        self.assertEqual(first.status, "ACCEPT")
        self.assertIn("ATTESTATION_REPLAYED", second.reasons)

    def test_revoked_issuer_key_is_rejected(self):
        p = copy.deepcopy(self.policy)
        p["issuers"]["ranace-verifier"]["revoked"] = True
        self.assertIn("ISSUER_KEY_REVOKED", self.verify(policy=p).reasons)

    def test_old_trust_epoch_is_rejected(self):
        e = dict(self.envelope, trust_epoch=2)
        self.assertIn("TRUST_EPOCH_MISMATCH", self.verify(e).reasons)

    def test_policy_and_registry_version_staleness_hold(self):
        e = dict(self.envelope, policy_version="policy-old")
        self.assertIn("APPRAISAL_POLICY_STALE", self.verify(e).reasons)
        e = dict(self.envelope, registry_version=11)
        self.assertIn("AUTHORITY_REGISTRY_STALE", self.verify(e).reasons)

    def test_canonicalization_version_mismatch_is_rejected(self):
        e = dict(self.envelope, canonicalization_version="python-json-v0")
        self.assertIn(
            "CANONICALIZATION_VERSION_MISMATCH", self.verify(e).reasons
        )

    def test_duplicate_json_property_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "DUPLICATE_JSON_PROPERTY"):
            parse_json_reject_duplicate_keys('{"issuer_id":"a","issuer_id":"b"}')

    def test_non_finite_json_number_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "NON_FINITE_JSON_NUMBER"):
            parse_json_reject_duplicate_keys('{"issued_at":NaN}')

    def test_verifier_unavailable_fails_closed(self):
        self.assertIn(
            "VERIFIER_UNAVAILABLE",
            self.verify(verifier_available=False).reasons,
        )

    def test_restart_with_empty_nonce_registry_allows_replay_characterization(self):
        first = self.verify()
        restored_empty_registry = NonceRegistry()
        replay_after_restart = self.verify(nonce_registry=restored_empty_registry)
        self.assertEqual(first.status, "ACCEPT")
        self.assertEqual(replay_after_restart.status, "ACCEPT")


if __name__ == "__main__":
    unittest.main()
