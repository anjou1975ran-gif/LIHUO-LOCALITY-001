import json
import tempfile
import unittest
from pathlib import Path

from locality_kernel.monitor import read_monitor_sources


class MonitorReadOnlyAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "manifest.json").write_text("{}", encoding="utf-8")
        (self.root / "audit").mkdir()
        (self.root / "receipts").mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def test_keeps_audit_events_and_receipts_as_separate_sources(self):
        event = {
            "event_id": "evt-001",
            "timestamp": "2026-12-17T00:00:00Z",
            "event_type": "TASK_CREATED",
            "details": {"task_id": "task-001"},
            "evidence_level": "LOCAL_FILE_OPERATION",
        }
        receipt = {
            "receipt_id": "rcpt-001",
            "timestamp": "2026-12-17T00:01:00Z",
            "actor": "agent-001",
            "action": "draft",
            "status": "PARTIAL",
            "summary": "Draft only",
            "evidence_refs": [],
            "execution_basis": "SELF_REPORTED",
            "verified_by": None,
        }
        (self.root / "audit" / "events.jsonl").write_text(
            json.dumps(event) + "\n", encoding="utf-8"
        )
        (self.root / "receipts" / "ledger.json").write_text(
            json.dumps({"receipts": [receipt]}), encoding="utf-8"
        )

        result = read_monitor_sources(self.root)

        self.assertTrue(result["read_only"])
        self.assertEqual(result["audit_events"][0]["source_type"], "NATIVE_KERNEL_AUDIT_EVENT")
        self.assertEqual(result["work_receipts"][0]["source_type"], "NATIVE_WORK_RECEIPT")
        self.assertEqual(result["audit_events"][0]["source_record_id"], "evt-001")
        self.assertEqual(result["work_receipts"][0]["source_record_id"], "rcpt-001")
        self.assertNotIn("event_id", result["work_receipts"][0])
        self.assertNotIn("status", result["audit_events"][0])
        self.assertEqual(result["audit_events"][0]["payload"], event)
        self.assertEqual(result["work_receipts"][0]["payload"], receipt)

    def test_missing_source_is_reported_not_fabricated(self):
        result = read_monitor_sources(self.root)
        self.assertEqual(result["source_status"]["audit_events"], "MISSING")
        self.assertEqual(result["source_status"]["work_receipts"], "MISSING")
        self.assertEqual(result["audit_events"], [])
        self.assertEqual(result["work_receipts"], [])

    def test_malformed_audit_line_fails_closed(self):
        (self.root / "audit" / "events.jsonl").write_text("{bad json}\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "invalid JSON"):
            read_monitor_sources(self.root)

    def test_missing_native_audit_field_fails_closed(self):
        event = {"event_id": "evt-001", "timestamp": "now"}
        (self.root / "audit" / "events.jsonl").write_text(
            json.dumps(event) + "\n", encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "missing required fields"):
            read_monitor_sources(self.root)

    def test_malformed_receipt_ledger_fails_closed(self):
        (self.root / "receipts" / "ledger.json").write_text(
            json.dumps({"receipts": [{"receipt_id": "rcpt-001"}]}), encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "missing required fields"):
            read_monitor_sources(self.root)

    def test_does_not_create_or_modify_source_files(self):
        event_path = self.root / "audit" / "events.jsonl"
        event_path.write_text("", encoding="utf-8")
        before = event_path.read_bytes()
        read_monitor_sources(self.root)
        self.assertEqual(event_path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
