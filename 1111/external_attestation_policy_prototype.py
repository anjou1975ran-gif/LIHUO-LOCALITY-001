"""External attestation policy evaluator prototype.

This module verifies envelope structure and policy bindings only. The supplied
signature_verifier is a test seam, NOT cryptography. NonceRegistry is an
in-memory fixture, NOT durable anti-replay storage. This is not production
security code and is not wired into RANACE, Bridge, or World Runtime.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
from typing import Any, Callable, Mapping


@dataclass(frozen=True)
class Evaluation:
    status: str
    reasons: tuple[str, ...]


@dataclass
class NonceRegistry:
    consumed: set[str] = field(default_factory=set)

    def contains(self, nonce: str) -> bool:
        return nonce in self.consumed

    def consume(self, nonce: str) -> None:
        self.consumed.add(nonce)


def parse_json_reject_duplicate_keys(raw: str) -> Any:
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("DUPLICATE_JSON_PROPERTY")
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError("NON_FINITE_JSON_NUMBER:" + value)

    return json.loads(
        raw, object_pairs_hook=unique_pairs, parse_constant=reject_constant
    )


def evaluate_attestation(
    envelope: Mapping[str, Any],
    policy: Mapping[str, Any],
    *,
    now: int | None,
    time_available: bool,
    verifier_available: bool,
    nonce_registry: NonceRegistry,
    signature_verifier: Callable[[Mapping[str, Any]], bool],
) -> Evaluation:
    if not verifier_available:
        return Evaluation("HOLD", ("VERIFIER_UNAVAILABLE",))

    required = (
        "schema_version", "canonicalization_version", "issuer_id", "key_id",
        "algorithm_id", "audience", "purpose", "policy_version", "trust_epoch",
        "registry_version", "world_id", "expected_world_version",
        "path_digest", "grounding_digest", "contract_digest",
        "operation_manifest_digest", "grant_snapshot_digest",
        "capability_snapshot_digest", "approver_evidence_digest",
        "issued_at", "expires_at", "nonce", "signature",
    )
    missing = tuple(f"FIELD_MISSING:{name}" for name in required if name not in envelope)
    if missing:
        return Evaluation("HOLD", missing)

    issuer = policy.get("issuers", {}).get(envelope["issuer_id"])
    if issuer is None:
        return Evaluation("REJECT", ("UNKNOWN_ISSUER",))
    if envelope["key_id"] != issuer.get("key_id"):
        return Evaluation("REJECT", ("UNKNOWN_KEY_ID",))
    if issuer.get("revoked", False):
        return Evaluation("REJECT", ("ISSUER_KEY_REVOKED",))
    if envelope["algorithm_id"] not in policy.get("allowed_algorithms", ()):
        return Evaluation("REJECT", ("ALGORITHM_NOT_ALLOWED",))
    if envelope["algorithm_id"] != issuer.get("algorithm_id"):
        return Evaluation("REJECT", ("ISSUER_ALGORITHM_MISMATCH",))
    if not signature_verifier(envelope):
        return Evaluation("REJECT", ("SIGNATURE_INVALID",))

    exact_fields = (
        ("schema_version", "schema_version", "SCHEMA_VERSION_MISMATCH"),
        ("canonicalization_version", "canonicalization_version", "CANONICALIZATION_VERSION_MISMATCH"),
        ("audience", "audience", "AUDIENCE_MISMATCH"),
        ("purpose", "purpose", "PURPOSE_MISMATCH"),
        ("world_id", "world_id", "WORLD_ID_MISMATCH"),
    )
    for envelope_key, policy_key, reason in exact_fields:
        if envelope[envelope_key] != policy.get(policy_key):
            return Evaluation("REJECT", (reason,))

    if envelope["trust_epoch"] != policy.get("trust_epoch"):
        return Evaluation("REJECT", ("TRUST_EPOCH_MISMATCH",))
    if envelope["policy_version"] != policy.get("policy_version"):
        return Evaluation("HOLD", ("APPRAISAL_POLICY_STALE",))
    if envelope["registry_version"] != policy.get("registry_version"):
        return Evaluation("HOLD", ("AUTHORITY_REGISTRY_STALE",))

    if envelope["expected_world_version"] != policy.get("current_world_version"):
        return Evaluation("HOLD", ("WORLD_VERSION_STALE",))

    digest_bindings = (
        ("path_digest", "path_digest", "PATH_DIGEST_MISMATCH"),
        ("grounding_digest", "grounding_digest", "GROUNDING_DIGEST_MISMATCH"),
        ("contract_digest", "contract_digest", "CONTRACT_DIGEST_MISMATCH"),
        ("operation_manifest_digest", "operation_manifest_digest", "OPERATION_DIGEST_MISMATCH"),
    )
    for envelope_key, policy_key, reason in digest_bindings:
        if envelope[envelope_key] != policy.get(policy_key):
            return Evaluation("REJECT", (reason,))

    if envelope["grant_snapshot_digest"] != policy.get("grant_snapshot_digest"):
        return Evaluation("HOLD", ("GRANT_SNAPSHOT_STALE",))
    if envelope["capability_snapshot_digest"] != policy.get("capability_snapshot_digest"):
        return Evaluation("HOLD", ("CAPABILITY_SNAPSHOT_STALE",))
    if policy.get("approver_required") and not envelope["approver_evidence_digest"]:
        return Evaluation("HOLD", ("APPROVER_EVIDENCE_MISSING",))
    if (
        policy.get("expected_approver_evidence_digest") is not None
        and envelope["approver_evidence_digest"] != policy["expected_approver_evidence_digest"]
    ):
        return Evaluation("HOLD", ("APPROVER_EVIDENCE_MISMATCH",))

    if not time_available or now is None:
        return Evaluation("HOLD", ("TRUSTED_TIME_UNAVAILABLE",))
    issued_at, expires_at = envelope["issued_at"], envelope["expires_at"]
    if not isinstance(issued_at, int) or not isinstance(expires_at, int) or expires_at <= issued_at:
        return Evaluation("REJECT", ("INVALID_ATTESTATION_TIME_RANGE",))
    if issued_at > now:
        return Evaluation("HOLD", ("ATTESTATION_NOT_YET_VALID",))
    if expires_at <= now:
        return Evaluation("HOLD", ("ATTESTATION_EXPIRED",))

    nonce = envelope["nonce"]
    if not isinstance(nonce, str) or not nonce:
        return Evaluation("REJECT", ("NONCE_INVALID",))
    if nonce_registry.contains(nonce):
        return Evaluation("REJECT", ("ATTESTATION_REPLAYED",))

    nonce_registry.consume(nonce)
    return Evaluation("ACCEPT", ())
