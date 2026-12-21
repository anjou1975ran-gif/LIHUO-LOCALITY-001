import hashlib
import os
import platform
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

from sqlite_ledger_store import SQLiteLedgerStore
from filesystem_durability_prototype import (
    DurabilityResult, directory_digest, file_digest,
    publish_directory_durable, publish_file_durable,
)


print(
    "FILESYSTEM_DURABILITY_ENV "
    f"platform={platform.platform()} os_name={os.name} "
    f"python={sys.version.split()[0]} sqlite={sqlite3.sqlite_version}"
)


class FilesystemDurabilityPrototypeTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tempdir.cleanup()

    def write_file(self, path, value):
        with open(path, "wb") as handle:
            handle.write(value)

    def test_file_publish_directory_fsync_failure_then_retry_recovers(self):
        staging = os.path.join(self.tempdir.name, "backup.staging.sqlite")
        destination = os.path.join(self.tempdir.name, "backup.sqlite")
        self.write_file(staging, b"durable-backup-payload")
        expected = file_digest(staging)
        sync = DurabilityResult("SYNCED")
        fail = DurabilityResult("HOLD", ("INJECTED_DIRECTORY_FSYNC_FAILURE",))
        with patch(
            "filesystem_durability_prototype.fsync_directory",
            side_effect=[fail, sync, sync],
        ):
            first = publish_file_durable(staging, destination, expected)
        self.assertEqual(first.status, "HOLD")
        self.assertTrue(os.path.exists(destination))
        self.assertTrue(os.path.exists(staging))

        retry = publish_file_durable(staging, destination, expected)
        self.assertEqual(retry.status, "ALREADY_PUBLISHED")
        self.assertTrue(os.path.exists(destination))
        self.assertFalse(os.path.exists(staging))

    def test_file_fsync_failure_holds_before_link_publication(self):
        staging = os.path.join(self.tempdir.name, "backup-fsync.staging.sqlite")
        destination = os.path.join(self.tempdir.name, "backup-fsync.sqlite")
        self.write_file(staging, b"must-not-publish")
        expected = file_digest(staging)
        fail = DurabilityResult("HOLD", ("INJECTED_FILE_FSYNC_FAILURE",))
        with patch(
            "filesystem_durability_prototype.fsync_file",
            return_value=fail,
        ):
            result = publish_file_durable(staging, destination, expected)
        self.assertEqual(result.status, "HOLD")
        self.assertFalse(os.path.exists(destination))
        self.assertTrue(os.path.exists(staging))

    def test_directory_publish_parent_fsync_failure_then_retry_recovers(self):
        staging = os.path.join(self.tempdir.name, "pair.staging")
        destination = os.path.join(self.tempdir.name, "pair")
        os.mkdir(staging)
        self.write_file(os.path.join(staging, "registry.sqlite"), b"registry-snapshot")
        self.write_file(os.path.join(staging, "runtime.sqlite"), b"runtime-snapshot")
        expected = directory_digest(staging)
        sync = DurabilityResult("SYNCED")
        fail = DurabilityResult("HOLD", ("INJECTED_PARENT_FSYNC_FAILURE",))
        with patch(
            "filesystem_durability_prototype.fsync_directory",
            side_effect=[sync, fail],
        ):
            first = publish_directory_durable(staging, destination, expected)
        self.assertEqual(first.status, "HOLD")
        self.assertTrue(os.path.isdir(destination))
        self.assertFalse(os.path.exists(staging))

        retry = publish_directory_durable(staging, destination, expected)
        self.assertEqual(retry.status, "ALREADY_PUBLISHED")
        self.assertEqual(directory_digest(destination), expected)

    def test_directory_file_fsync_failure_prevents_rename(self):
        staging = os.path.join(self.tempdir.name, "pair-fsync.staging")
        destination = os.path.join(self.tempdir.name, "pair-fsync")
        os.mkdir(staging)
        self.write_file(os.path.join(staging, "registry.sqlite"), b"registry")
        self.write_file(os.path.join(staging, "runtime.sqlite"), b"runtime")
        expected = directory_digest(staging)
        fail = DurabilityResult("HOLD", ("INJECTED_FILE_FSYNC_FAILURE",))
        with patch(
            "filesystem_durability_prototype.fsync_file",
            return_value=fail,
        ):
            result = publish_directory_durable(staging, destination, expected)
        self.assertEqual(result.status, "HOLD")
        self.assertFalse(os.path.exists(destination))
        self.assertTrue(os.path.isdir(staging))

    def test_directory_fsync_unsupported_fails_closed_before_rename(self):
        staging = os.path.join(self.tempdir.name, "pair-no-dir-fsync.staging")
        destination = os.path.join(self.tempdir.name, "pair-no-dir-fsync")
        os.mkdir(staging)
        self.write_file(os.path.join(staging, "registry.sqlite"), b"registry")
        self.write_file(os.path.join(staging, "runtime.sqlite"), b"runtime")
        expected = directory_digest(staging)
        fail = DurabilityResult("HOLD", ("DIRECTORY_FSYNC_UNSUPPORTED_ON_PLATFORM",))
        with patch(
            "filesystem_durability_prototype.fsync_directory",
            return_value=fail,
        ):
            result = publish_directory_durable(staging, destination, expected)
        self.assertEqual(result.status, "HOLD")
        self.assertIn("DIRECTORY_FSYNC_UNSUPPORTED_ON_PLATFORM", result.reasons)
        self.assertFalse(os.path.exists(destination))
        self.assertTrue(os.path.isdir(staging))

    def test_destination_digest_mismatch_is_never_overwritten(self):
        staging = os.path.join(self.tempdir.name, "existing.staging.sqlite")
        destination = os.path.join(self.tempdir.name, "existing.sqlite")
        self.write_file(staging, b"new")
        self.write_file(destination, b"old")
        expected = file_digest(staging)
        result = publish_file_durable(staging, destination, expected)
        self.assertEqual(result.status, "REJECTED")
        with open(destination, "rb") as handle:
            self.assertEqual(handle.read(), b"old")
        self.assertTrue(os.path.exists(staging))


    def test_each_sqlite_connection_uses_wal_and_full_synchronous(self):
        database = os.path.join(self.tempdir.name, "runtime-pragmas.sqlite")
        store = SQLiteLedgerStore(database)
        observed = []
        for _ in range(3):
            with store._connection_scope() as connection:
                journal_mode = connection.execute("PRAGMA journal_mode").fetchone()[0]
                synchronous = connection.execute("PRAGMA synchronous").fetchone()[0]
                observed.append((str(journal_mode).lower(), int(synchronous)))
        self.assertEqual(observed, [("wal", 2), ("wal", 2), ("wal", 2)])

    def test_backup_snapshot_is_sealed_to_delete_journal_mode(self):
        database = os.path.join(self.tempdir.name, "runtime-source.sqlite")
        backup = os.path.join(self.tempdir.name, "runtime-backup.sqlite")
        store = SQLiteLedgerStore(database)
        store.initialize_world("durability-world", {"npc": {"state": "before"}})
        ok, manifest, reasons = store.create_backup(backup, "durability-world")
        self.assertTrue(ok, reasons)
        connection = sqlite3.connect(backup)
        try:
            mode = connection.execute("PRAGMA journal_mode").fetchone()[0]
            synchronous = connection.execute("PRAGMA synchronous").fetchone()[0]
        finally:
            connection.close()
        self.assertEqual(str(mode).lower(), "delete")
        self.assertEqual(int(synchronous), 2)
        self.assertFalse(os.path.exists(backup + "-wal"))
        self.assertFalse(os.path.exists(backup + "-shm"))


if __name__ == "__main__":
    unittest.main()
