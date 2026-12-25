"""Effect outcome reconciliation contract. TEST_FIXTURE_ONLY reference implementation.

A reconciliation record is evidence, never authority. The caller must supply
independent digest and operation pins. This module never dispatches work or
issues/validates Grants.
"""
from __future__ import annotations

from typing import Any
from beta1_contracts import digest


class ReconciliationError(ValueError):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code
        self.state = "UNKNOWN"
        self.dispatch = False
        self.auto_resume = False


class EffectReconciliation:
    REQUIRED_FIELDS = {
        "schema_version", "operation_id", "idempotency_key",
        "provider", "provider_operation_ref", "outcome",
        "observed_at", "evidence_ref",
    }
    OUTCOMES = {
        "CONFIRMED_NOT_APPLIED",
        "CONFIRMED_APPLIED",
        "OUTCOME_UNKNOWN",
    }

    @classmethod
    def evaluate(
        cls,
        record: dict[str, Any],
        *,
        expected_record_digest: str,
        expected_operation_id: str,
        expected_idempotency_key: str,
        expected_provider: str,
        expected_provider_operation_ref: str,
    ) -> dict[str, Any]:
        pins = (
            expected_record_digest, expected_operation_id,
            expected_idempotency_key, expected_provider,
            expected_provider_operation_ref,
        )
        if not all(isinstance(v, str) and v.strip() for v in pins):
            raise ReconciliationError("RECONCILIATION_TRUST_ANCHOR_REQUIRED")
        if not isinstance(record, dict) or set(record) != cls.REQUIRED_FIELDS:
            raise ReconciliationError("RECONCILIATION_SCHEMA_INVALID")
        if digest(record) != expected_record_digest:
            raise ReconciliationError("RECONCILIATION_DIGEST_MISMATCH")
        if record.get("schema_version") != "0.1":
            raise ReconciliationError("RECONCILIATION_VERSION_UNSUPPORTED")
        for field, expected in (
            ("operation_id", expected_operation_id),
            ("idempotency_key", expected_idempotency_key),
            ("provider", expected_provider),
            ("provider_operation_ref", expected_provider_operation_ref),
        ):
            if record.get(field) != expected:
                raise ReconciliationError("RECONCILIATION_BINDING_MISMATCH:" + field)
        if record.get("outcome") not in cls.OUTCOMES:
            raise ReconciliationError("RECONCILIATION_OUTCOME_INVALID")
        for field in ("observed_at", "evidence_ref"):
            if not isinstance(record.get(field), str) or not record[field].strip():
                raise ReconciliationError("RECONCILIATION_EVIDENCE_MISSING:" + field)

        outcome = record["outcome"]
        return {
            "state": outcome,
            "operation_id": expected_operation_id,
            "idempotency_key": expected_idempotency_key,
            "provider": expected_provider,
            "provider_operation_ref": expected_provider_operation_ref,
            "retry_permitted_after_fresh_authorization": outcome == "CONFIRMED_NOT_APPLIED",
            "effect_already_applied": outcome == "CONFIRMED_APPLIED",
            "hold_for_reconciliation": outcome == "OUTCOME_UNKNOWN",
            "dispatch": False,
            "auto_resume": False,
            "grant": None,
            "authority_status": "NOT_ESTABLISHED_BY_RECONCILIATION",
            "next_action": (
                "OBTAIN_FRESH_GRANT_AND_REAUTHORIZE_SAME_OPERATION"
                if outcome == "CONFIRMED_NOT_APPLIED"
                else "DO_NOT_RETRY_EFFECT_ALREADY_APPLIED"
                if outcome == "CONFIRMED_APPLIED"
                else "HOLD_AND_QUERY_AUTHORITATIVE_PROVIDER_EVIDENCE"
            ),
        }
