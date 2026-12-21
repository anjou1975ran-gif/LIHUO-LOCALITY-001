import hashlib
import hmac
import unittest

from backup_trust_distribution import (
    load_authenticated_trust_bundle,
    _canonical,
)


class BootstrapVerifier:
    secret = b"test-only-bootstrap-root"

    def verify_bundle_signature(self, signer_id, key_id, payload, signature):
        if signer_id != "bundle-authority" or key_id != "root-key-1":
            return False
        expected = hmac.new(self.secret, payload, hashlib.sha256).digest()
        return hmac.compare_digest(expected, signature)


class VersionStore:
    def __init__(self, current=0, advance_ok=True):
        self.version = current
        self.advance_ok = advance_ok

    def current_version(self, bundle_id):
        return self.version

    def accept_bundle(self, bundle_id, new_version, bundle_digest, records):
        if not self.advance_ok or new_version <= self.version:
            return False
        # Test store models one atomic write of records + version + digest.
        self.version = new_version
        self.bundle_digest = bundle_digest
        self.records = records
        return True


class TrustDistributionTests(unittest.TestCase):
    def document(self, version=1, expires=1000):
        return {
            "format": "LIHUO_BACKUP_TRUST_BUNDLE_V1",
            "bundle_id": "1111-backup-trust",
            "version": version,
            "issued_at_epoch": 100,
            "expires_at_epoch": expires,
            "signer_id": "bundle-authority",
            "key_id": "root-key-1",
            "records": [{
                "signer_id": "backup-signer-A",
                "key_id": "backup-key-1",
                "algorithm": "ED25519",
                "public_key_ref": "kms://backup/key-1",
                "scopes": ["world_backup:shanghai"],
                "valid_from_epoch": 100,
                "expires_at_epoch": 900,
                "revoked": False,
            }],
        }

    def sign(self, document):
        payload = _canonical(document)
        signature = hmac.new(
            BootstrapVerifier.secret, payload, hashlib.sha256
        ).hexdigest()
        return {**document, "signature_hex": signature}

    def load(self, doc, store=None, now=200):
        return load_authenticated_trust_bundle(
            doc, BootstrapVerifier(), store or VersionStore(),
            now_epoch=lambda: now,
        )

    def test_valid_bundle_accepted_and_version_advanced(self):
        store = VersionStore()
        records, errors = self.load(self.sign(self.document()), store)
        self.assertEqual(errors, ())
        self.assertEqual(len(records), 1)
        self.assertEqual(store.version, 1)
        self.assertEqual(records[0].key_id, "backup-key-1")

    def test_invalid_bootstrap_signature_rejected(self):
        doc = self.sign(self.document())
        doc["signature_hex"] = "00" * 32
        records, errors = self.load(doc)
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_SIGNATURE_INVALID", errors)

    def test_old_bundle_version_rejected(self):
        store = VersionStore(current=4)
        records, errors = self.load(self.sign(self.document(version=4)), store)
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_VERSION_ROLLBACK", errors)

    def test_expired_bundle_reports_trust_status_unknown(self):
        records, errors = self.load(
            self.sign(self.document(expires=200)), now=200
        )
        self.assertIsNone(records)
        self.assertIn("TRUST_STATUS_UNKNOWN", errors)

    def test_future_bundle_rejected(self):
        records, errors = self.load(
            self.sign(self.document()), now=99
        )
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_NOT_YET_VALID", errors)

    def test_version_store_failure_fails_closed(self):
        store = VersionStore(advance_ok=False)
        records, errors = self.load(self.sign(self.document()), store)
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_ACCEPTANCE_ATOMIC_COMMIT_FAILED", errors)

    def test_duplicate_key_ids_rejected(self):
        doc = self.document()
        doc["records"].append(dict(doc["records"][0]))
        records, errors = self.load(self.sign(doc))
        self.assertIsNone(records)
        self.assertIn("DUPLICATE_TRUST_KEY_ID", errors)



    def test_invalid_record_identity_rejected_before_version_advance(self):
        store = VersionStore()
        document = self.document()
        document["records"][0]["signer_id"] = ""
        records, errors = self.load(self.sign(document), store)
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_RECORD_IDENTITY_INVALID", errors)
        self.assertEqual(store.version, 0)

    def test_invalid_record_validity_window_rejected_before_version_advance(self):
        store = VersionStore()
        document = self.document()
        document["records"][0]["valid_from_epoch"] = 900
        document["records"][0]["expires_at_epoch"] = 100
        records, errors = self.load(self.sign(document), store)
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_RECORD_VALIDITY_INVALID", errors)
        self.assertEqual(store.version, 0)

    def test_empty_record_scopes_rejected_before_version_advance(self):
        store = VersionStore()
        document = self.document()
        document["records"][0]["scopes"] = []
        records, errors = self.load(self.sign(document), store)
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_RECORD_SCOPE_INVALID", errors)
        self.assertEqual(store.version, 0)

    def test_string_scope_rejected_before_version_advance(self):
        store = VersionStore()
        document = self.document()
        document["records"][0]["scopes"] = "world_backup:shanghai"
        records, errors = self.load(self.sign(document), store)
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_RECORD_SCOPE_INVALID", errors)
        self.assertEqual(store.version, 0)

    def test_boolean_epoch_rejected_before_version_advance(self):
        store = VersionStore()
        document = self.document()
        document["records"][0]["valid_from_epoch"] = True
        records, errors = self.load(self.sign(document), store)
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_RECORD_VALIDITY_INVALID", errors)
        self.assertEqual(store.version, 0)

    def test_non_boolean_revocation_flag_rejected_before_version_advance(self):
        store = VersionStore()
        document = self.document()
        document["records"][0]["revoked"] = "false"
        records, errors = self.load(self.sign(document), store)
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_RECORD_REVOCATION_INVALID", errors)
        self.assertEqual(store.version, 0)



    def test_boolean_bundle_version_rejected_before_version_advance(self):
        store = VersionStore()
        document = self.document()
        document["version"] = True
        records, errors = self.load(self.sign(document), store)
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_VERSION_INVALID", errors)
        self.assertEqual(store.version, 0)

    def test_boolean_bundle_issue_time_rejected_before_version_advance(self):
        store = VersionStore()
        document = self.document()
        document["issued_at_epoch"] = True
        records, errors = self.load(self.sign(document), store)
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_VALIDITY_INVALID", errors)
        self.assertEqual(store.version, 0)

    def test_empty_bootstrap_identity_rejected_before_version_advance(self):
        store = VersionStore()
        document = self.document()
        document["signer_id"] = ""
        records, errors = self.load(self.sign(document), store)
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_SIGNER_IDENTITY_INVALID", errors)
        self.assertEqual(store.version, 0)

    def test_invalid_version_store_state_fails_closed(self):
        store = VersionStore(current=True)
        records, errors = self.load(self.sign(self.document()), store)
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_VERSION_STORE_INVALID", errors)
        self.assertEqual(store.version, True)

    def test_unsigned_bundle_rejected(self):
        records, errors = self.load(self.document())
        self.assertIsNone(records)
        self.assertIn("TRUST_BUNDLE_MALFORMED", errors)


if __name__ == "__main__":
    unittest.main()
