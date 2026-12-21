import hashlib
import hmac
import os
import sqlite3
import tempfile
import unittest

from backup_auth import backup_scope
from backup_trust_distribution import load_authenticated_trust_bundle, _canonical
from backup_trust_policy import BackupTrustBundle
from sqlite_ledger_store import SQLiteLedgerStore
from world_runtime import WorldRuntime, WorldTransaction


BACKUP_SECRET = b"test-only-secret-do-not-use-in-production"
BOOTSTRAP_SECRET = b"test-only-bootstrap-root"


class BackupSigner:
    signer_id = "test-signer"
    scopes = (backup_scope("shanghai"),)

    def __init__(self, key_id="test-key-1"):
        self.key_id = key_id

    def sign(self, payload):
        return hmac.new(BACKUP_SECRET, payload, hashlib.sha256).digest()


class BootstrapVerifier:
    def verify_bundle_signature(self, signer_id, key_id, payload, signature):
        if signer_id != "bundle-authority" or key_id != "root-key-1":
            return False
        return hmac.compare_digest(
            hmac.new(BOOTSTRAP_SECRET, payload, hashlib.sha256).digest(),
            signature,
        )


class BackupCryptoVerifier:
    def verify(self, public_key_ref, algorithm, payload, signature):
        if algorithm != "TEST-HMAC" or not public_key_ref.startswith("kms://test/"):
            return False
        return hmac.compare_digest(
            hmac.new(BACKUP_SECRET, payload, hashlib.sha256).digest(),
            signature,
        )


class VersionStore:
    def __init__(self):
        self.version = 0
        self.digest = None
        self.records = ()

    def current_version(self, bundle_id):
        return self.version

    def accept_bundle(self, bundle_id, version, digest, records):
        if version <= self.version:
            return False
        self.version, self.digest, self.records = version, digest, records
        return True


class EndToEndBackupTrustTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.source_path = os.path.join(self.tempdir.name, "source.sqlite")
        self.backup_path = os.path.join(self.tempdir.name, "backup.sqlite")
        self.restore_path = os.path.join(self.tempdir.name, "restored.sqlite")
        self.store = SQLiteLedgerStore(self.source_path)
        initial = {"npc-1": {"mood": "neutral"}}
        self.store.initialize_world("shanghai", initial)
        runtime = WorldRuntime("shanghai", initial)
        tx = WorldTransaction(
            transaction_id="tx-1", idempotency_key="idem-1",
            world_id="shanghai", actor_id="npc-1", expected_version=0,
            operations=({"entity_id": "npc-1", "attribute": "mood",
                         "event_type": "MOOD_CHANGED", "value": "curious"},),
            authority_verified=True, preconditions_met=True,
        )
        runtime.commit(tx)
        self.events = runtime.events

    def tearDown(self):
        self.tempdir.cleanup()

    def trust_document(self, version=1, revoked=False, key_id="test-key-1"):
        return {
            "format": "LIHUO_BACKUP_TRUST_BUNDLE_V1",
            "bundle_id": "1111-backup-trust",
            "version": version,
            "issued_at_epoch": 100,
            "expires_at_epoch": 1000,
            "signer_id": "bundle-authority",
            "key_id": "root-key-1",
            "records": [{
                "signer_id": "test-signer",
                "key_id": key_id,
                "algorithm": "TEST-HMAC",
                "public_key_ref": "kms://test/" + key_id,
                "scopes": [backup_scope("shanghai")],
                "valid_from_epoch": 100,
                "expires_at_epoch": 900,
                "revoked": revoked,
            }],
        }

    def signed_bundle(self, document):
        signature = hmac.new(
            BOOTSTRAP_SECRET, _canonical(document), hashlib.sha256
        ).hexdigest()
        return {**document, "signature_hex": signature}

    def load_trust(self, store, document):
        records, errors = load_authenticated_trust_bundle(
            self.signed_bundle(document), BootstrapVerifier(), store,
            now_epoch=lambda: 200,
        )
        self.assertEqual(errors, ())
        return BackupTrustBundle(
            records, BackupCryptoVerifier(), now_epoch=lambda: 200
        )

    def make_backup(self, signer):
        self.store.append_batch("shanghai", 0, "tx-1", "idem-1", self.events)
        ok, _, errors = self.store.create_backup(
            self.backup_path, "shanghai", signer=signer
        )
        self.assertTrue(ok, errors)



    def test_unexpected_sqlite_table_is_rejected_before_restore(self):
        self.make_backup(BackupSigner())
        with sqlite3.connect(self.backup_path) as connection:
            connection.execute(
                "CREATE TABLE attacker_payload (payload TEXT NOT NULL)"
            )
            connection.execute(
                "INSERT INTO attacker_payload(payload) VALUES ('untrusted')"
            )
        trust = self.load_trust(VersionStore(), self.trust_document())
        restored, errors = SQLiteLedgerStore.restore_backup(
            self.backup_path, self.restore_path, "shanghai",
            trust_store=trust, require_authenticated=True,
        )
        self.assertIsNone(restored)
        self.assertTrue(
            any(error.startswith("BACKUP_SCHEMA_INVALID:") and "SCHEMA_UNEXPECTED_OBJECTS" in error for error in errors),
            errors,
        )
        self.assertFalse(os.path.exists(self.restore_path))

    def test_unexpected_sqlite_trigger_is_rejected_before_restore(self):
        self.make_backup(BackupSigner())
        with sqlite3.connect(self.backup_path) as connection:
            connection.execute("""
                CREATE TRIGGER attacker_trigger AFTER INSERT ON events
                BEGIN
                    UPDATE worlds SET initial_state_json='{}'
                    WHERE world_id='shanghai';
                END
            """)
        trust = self.load_trust(VersionStore(), self.trust_document())
        restored, errors = SQLiteLedgerStore.restore_backup(
            self.backup_path, self.restore_path, "shanghai",
            trust_store=trust, require_authenticated=True,
        )
        self.assertIsNone(restored)
        self.assertTrue(
            any(error.startswith("BACKUP_SCHEMA_INVALID:") and "SCHEMA_UNEXPECTED_OBJECTS" in error for error in errors),
            errors,
        )
        self.assertFalse(os.path.exists(self.restore_path))

    def test_extra_ledger_column_is_rejected_before_restore(self):
        self.make_backup(BackupSigner())
        with sqlite3.connect(self.backup_path) as connection:
            connection.execute("ALTER TABLE events ADD COLUMN injected TEXT")
        trust = self.load_trust(VersionStore(), self.trust_document())
        restored, errors = SQLiteLedgerStore.restore_backup(
            self.backup_path, self.restore_path, "shanghai",
            trust_store=trust, require_authenticated=True,
        )
        self.assertIsNone(restored)
        self.assertTrue(
            any(error.startswith("BACKUP_SCHEMA_INVALID:") and "SCHEMA_COLUMNS_MISMATCH" in error for error in errors),
            errors,
        )
        self.assertFalse(os.path.exists(self.restore_path))

    def test_signed_backup_restores_through_loaded_trust_bundle(self):
        self.make_backup(BackupSigner())
        trust = self.load_trust(VersionStore(), self.trust_document())
        restored, errors = SQLiteLedgerStore.restore_backup(
            self.backup_path, self.restore_path, "shanghai",
            trust_store=trust, require_authenticated=True,
        )
        self.assertEqual(errors, ())
        self.assertIsNotNone(restored)
        self.assertEqual(
            restored.verify_and_replay("shanghai")[1]["npc-1"]["mood"],
            "curious",
        )

    def test_revocation_update_blocks_previously_valid_backup(self):
        self.make_backup(BackupSigner())
        version_store = VersionStore()
        self.load_trust(version_store, self.trust_document(version=1))
        revoked_trust = self.load_trust(
            version_store, self.trust_document(version=2, revoked=True)
        )
        restored, errors = SQLiteLedgerStore.restore_backup(
            self.backup_path, self.restore_path, "shanghai",
            trust_store=revoked_trust, require_authenticated=True,
        )
        self.assertIsNone(restored)
        self.assertIn("BACKUP_REVOKED_KEY", errors)
        self.assertFalse(os.path.exists(self.restore_path))

    def test_rotated_key_can_restore_when_both_keys_are_trusted(self):
        self.make_backup(BackupSigner(key_id="test-key-2"))
        document = self.trust_document()
        document["records"].append({
            "signer_id": "test-signer",
            "key_id": "test-key-2",
            "algorithm": "TEST-HMAC",
            "public_key_ref": "kms://test/test-key-2",
            "scopes": [backup_scope("shanghai")],
            "valid_from_epoch": 150,
            "expires_at_epoch": 900,
            "revoked": False,
        })
        trust = self.load_trust(VersionStore(), document)
        restored, errors = SQLiteLedgerStore.restore_backup(
            self.backup_path, self.restore_path, "shanghai",
            trust_store=trust, require_authenticated=True,
        )
        self.assertEqual(errors, ())
        self.assertIsNotNone(restored)


if __name__ == "__main__":
    unittest.main()
