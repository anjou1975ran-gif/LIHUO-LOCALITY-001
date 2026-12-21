import hashlib
import hmac
import unittest

from backup_trust_policy import (
    BackupTrustBundle, TrustKeyRecord,
)


class TestVerifier:
    def __init__(self, secret=b"test-public-ref-mapped-secret"):
        self.secret = secret

    def verify(self, public_key_ref, algorithm, payload, signature):
        if public_key_ref != "kms://test/key-1" or algorithm != "TEST-HMAC":
            return False
        expected = hmac.new(self.secret, payload, hashlib.sha256).digest()
        return hmac.compare_digest(expected, signature)


class AuditLog:
    def __init__(self):
        self.events = []

    def record(self, event):
        self.events.append(event)


class BackupTrustPolicyTests(unittest.TestCase):
    def record(self, **overrides):
        values = dict(
            signer_id="signer-A",
            key_id="key-1",
            algorithm="TEST-HMAC",
            public_key_ref="kms://test/key-1",
            scopes=("world_backup:shanghai",),
            valid_from_epoch=100,
            expires_at_epoch=500,
            revoked=False,
        )
        values.update(overrides)
        return TrustKeyRecord(**values)

    def bundle(self, records=None, now=200, audit=None):
        return BackupTrustBundle(
            records or (self.record(),),
            TestVerifier(),
            now_epoch=lambda: now,
            audit_sink=audit,
        )

    def signature(self, payload=b"manifest"):
        return hmac.new(
            b"test-public-ref-mapped-secret", payload, hashlib.sha256
        ).digest()

    def test_valid_key_and_signature_pass(self):
        ok, reason = self.bundle().verify(
            "signer-A", "key-1", "world_backup:shanghai",
            b"manifest", self.signature(),
        )
        self.assertTrue(ok)
        self.assertEqual(reason, "OK")

    def test_unknown_key_fails(self):
        ok, reason = self.bundle().verify(
            "signer-A", "missing", "world_backup:shanghai",
            b"manifest", self.signature(),
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "UNKNOWN_KEY")

    def test_wrong_signer_fails(self):
        ok, reason = self.bundle().verify(
            "signer-B", "key-1", "world_backup:shanghai",
            b"manifest", self.signature(),
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "UNKNOWN_SIGNER")

    def test_wrong_scope_fails(self):
        ok, reason = self.bundle().verify(
            "signer-A", "key-1", "world_backup:taipei",
            b"manifest", self.signature(),
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "SIGNER_SCOPE_MISMATCH")

    def test_revoked_key_fails_immediately(self):
        ok, reason = self.bundle((self.record(revoked=True),)).verify(
            "signer-A", "key-1", "world_backup:shanghai",
            b"manifest", self.signature(),
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "REVOKED_KEY")

    def test_not_yet_valid_key_fails(self):
        ok, reason = self.bundle(now=99).verify(
            "signer-A", "key-1", "world_backup:shanghai",
            b"manifest", self.signature(),
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "KEY_NOT_YET_VALID")

    def test_expired_key_fails(self):
        ok, reason = self.bundle(now=500).verify(
            "signer-A", "key-1", "world_backup:shanghai",
            b"manifest", self.signature(),
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "KEY_EXPIRED")

    def test_invalid_signature_fails(self):
        ok, reason = self.bundle().verify(
            "signer-A", "key-1", "world_backup:shanghai",
            b"manifest", b"wrong",
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "INVALID_SIGNATURE")

    def test_key_rotation_allows_two_distinct_active_keys(self):
        old = self.record(key_id="key-old", public_key_ref="kms://test/key-1")
        new = self.record(key_id="key-new", public_key_ref="kms://test/key-1")
        bundle = self.bundle((old, new))
        ok_old, _ = bundle.verify(
            "signer-A", "key-old", "world_backup:shanghai",
            b"manifest", self.signature(),
        )
        ok_new, _ = bundle.verify(
            "signer-A", "key-new", "world_backup:shanghai",
            b"manifest", self.signature(),
        )
        self.assertTrue(ok_old)
        self.assertTrue(ok_new)

    def test_duplicate_key_id_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "DUPLICATE_TRUST_KEY_ID"):
            self.bundle((self.record(), self.record()))

    def test_audit_records_success_and_failure_without_secret_material(self):
        audit = AuditLog()
        bundle = self.bundle(audit=audit)
        bundle.verify(
            "signer-A", "key-1", "world_backup:shanghai",
            b"manifest", self.signature(),
        )
        bundle.verify(
            "signer-A", "missing", "world_backup:shanghai",
            b"manifest", self.signature(),
        )
        self.assertEqual([event["outcome"] for event in audit.events],
                         ["OK", "UNKNOWN_KEY"])
        self.assertNotIn("signature", str(audit.events).lower())
        self.assertNotIn("secret", str(audit.events).lower())


if __name__ == "__main__":
    unittest.main()
