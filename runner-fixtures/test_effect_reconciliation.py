"""Effect reconciliation contract tests. Synthetic TEST_FIXTURE_ONLY data."""
import unittest
from beta1_contracts import digest
from effect_reconciliation import EffectReconciliation, ReconciliationError


BASE = {
    "schema_version": "0.1",
    "operation_id": "OP-001",
    "idempotency_key": "IDEMPOTENCY-001",
    "provider": "fixture-provider",
    "provider_operation_ref": "provider-op-001",
    "outcome": "OUTCOME_UNKNOWN",
    "observed_at": "2026-12-25T16:30:00+08:00",
    "evidence_ref": "fixture:provider-query-001",
}


class EffectReconciliationTests(unittest.TestCase):
    def evaluate(self, record=None, **overrides):
        item = dict(BASE if record is None else record)
        pins = {
            "expected_record_digest": digest(item),
            "expected_operation_id": "OP-001",
            "expected_idempotency_key": "IDEMPOTENCY-001",
            "expected_provider": "fixture-provider",
            "expected_provider_operation_ref": "provider-op-001",
        }
        pins.update(overrides)
        return EffectReconciliation.evaluate(item, **pins)

    def test_confirmed_not_applied_allows_only_reauthorization_path(self):
        item = dict(BASE, outcome="CONFIRMED_NOT_APPLIED")
        result = self.evaluate(item)
        self.assertTrue(result["retry_permitted_after_fresh_authorization"])
        self.assertFalse(result["dispatch"])
        self.assertFalse(result["auto_resume"])
        self.assertIsNone(result["grant"])
        self.assertEqual(result["authority_status"], "NOT_ESTABLISHED_BY_RECONCILIATION")

    def test_confirmed_applied_never_allows_retry(self):
        item = dict(BASE, outcome="CONFIRMED_APPLIED")
        result = self.evaluate(item)
        self.assertTrue(result["effect_already_applied"])
        self.assertFalse(result["retry_permitted_after_fresh_authorization"])
        self.assertFalse(result["dispatch"])

    def test_unknown_remains_hold_and_no_dispatch(self):
        result = self.evaluate(BASE)
        self.assertTrue(result["hold_for_reconciliation"])
        self.assertFalse(result["retry_permitted_after_fresh_authorization"])
        self.assertFalse(result["dispatch"])
        self.assertFalse(result["auto_resume"])

    def test_external_digest_pin_required(self):
        with self.assertRaisesRegex(ReconciliationError, "TRUST_ANCHOR_REQUIRED"):
            self.evaluate(BASE, expected_record_digest="")

    def test_tampered_record_fails_external_digest(self):
        item = dict(BASE, outcome="CONFIRMED_NOT_APPLIED")
        with self.assertRaisesRegex(ReconciliationError, "DIGEST_MISMATCH"):
            self.evaluate(item, expected_record_digest="0" * 64)

    def test_wrong_operation_binding_rejected(self):
        with self.assertRaisesRegex(ReconciliationError, "BINDING_MISMATCH:operation_id"):
            self.evaluate(BASE, expected_operation_id="OP-OTHER")

    def test_wrong_idempotency_key_rejected(self):
        with self.assertRaisesRegex(ReconciliationError, "BINDING_MISMATCH:idempotency_key"):
            self.evaluate(BASE, expected_idempotency_key="IDEMPOTENCY-OTHER")

    def test_wrong_provider_reference_rejected(self):
        with self.assertRaisesRegex(ReconciliationError, "BINDING_MISMATCH:provider_operation_ref"):
            self.evaluate(BASE, expected_provider_operation_ref="provider-op-other")

    def test_missing_evidence_reference_rejected(self):
        item = dict(BASE, evidence_ref="")
        with self.assertRaisesRegex(ReconciliationError, "EVIDENCE_MISSING:evidence_ref"):
            self.evaluate(item)

    def test_unknown_outcome_spelling_rejected(self):
        item = dict(BASE, outcome="PROBABLY_NOT_APPLIED")
        with self.assertRaisesRegex(ReconciliationError, "OUTCOME_INVALID"):
            self.evaluate(item)


if __name__ == "__main__":
    unittest.main(verbosity=2)
