"""Authenticated trust-bundle distribution and anti-rollback policy.

The bootstrap verifier and monotonic version store are external trust anchors.
A backup or trust bundle cannot introduce its own root of trust.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any, Callable, Mapping, Protocol, Sequence

from backup_trust_policy import TrustKeyRecord


def _canonical(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value)).hexdigest()


class TrustBundleBootstrapVerifier(Protocol):
    def verify_bundle_signature(
        self, signer_id: str, key_id: str, payload: bytes, signature: bytes
    ) -> bool: ...


class TrustBundleVersionStore(Protocol):
    def current_version(self, bundle_id: str) -> int: ...
    def accept_bundle(
        self, bundle_id: str, new_version: int, bundle_digest: str,
        records: tuple[TrustKeyRecord, ...],
    ) -> bool:
        """Atomically persist accepted records and the anti-rollback high-water mark."""
        ...


def load_authenticated_trust_bundle(
    document: Mapping[str, Any],
    bootstrap_verifier: TrustBundleBootstrapVerifier,
    version_store: TrustBundleVersionStore,
    *,
    now_epoch: Callable[[], int],
) -> tuple[tuple[TrustKeyRecord, ...] | None, tuple[str, ...]]:
    """Verify provenance, freshness and monotonic version before accepting records."""
    try:
        envelope = dict(document)
        signature_hex = envelope.pop("signature_hex")
        signer_id = envelope["signer_id"]
        key_id = envelope["key_id"]
        if envelope.get("format") != "LIHUO_BACKUP_TRUST_BUNDLE_V1":
            return None, ("TRUST_BUNDLE_FORMAT_UNSUPPORTED",)
        bundle_id = envelope["bundle_id"]
        version = envelope["version"]
        issued = envelope["issued_at_epoch"]
        expires = envelope["expires_at_epoch"]
        raw_records = envelope["records"]
        if not isinstance(bundle_id, str) or not bundle_id.strip():
            return None, ("TRUST_BUNDLE_ID_REQUIRED",)
        if not isinstance(version, int) or version < 1:
            return None, ("TRUST_BUNDLE_VERSION_INVALID",)
        if not isinstance(issued, int) or not isinstance(expires, int) or issued >= expires:
            return None, ("TRUST_BUNDLE_VALIDITY_INVALID",)
        if not isinstance(raw_records, list) or not raw_records:
            return None, ("TRUST_BUNDLE_RECORDS_EMPTY",)
        signature = bytes.fromhex(signature_hex)
        if not signature:
            return None, ("TRUST_BUNDLE_SIGNATURE_EMPTY",)
        if not bootstrap_verifier.verify_bundle_signature(
            signer_id, key_id, _canonical(envelope), signature
        ):
            return None, ("TRUST_BUNDLE_SIGNATURE_INVALID",)

        now = int(now_epoch())
        if now < issued:
            return None, ("TRUST_BUNDLE_NOT_YET_VALID",)
        if now >= expires:
            return None, ("TRUST_STATUS_UNKNOWN",)

        current = version_store.current_version(bundle_id)
        if version <= current:
            return None, ("TRUST_BUNDLE_VERSION_ROLLBACK",)

        records = tuple(TrustKeyRecord(
            signer_id=item["signer_id"],
            key_id=item["key_id"],
            algorithm=item["algorithm"],
            public_key_ref=item["public_key_ref"],
            scopes=tuple(item["scopes"]),
            valid_from_epoch=item["valid_from_epoch"],
            expires_at_epoch=item["expires_at_epoch"],
            revoked=item.get("revoked", False),
        ) for item in raw_records)
        key_ids = [record.key_id for record in records]
        if len(key_ids) != len(set(key_ids)):
            return None, ("DUPLICATE_TRUST_KEY_ID",)
        if not version_store.accept_bundle(
            bundle_id, version, _digest(envelope), records
        ):
            return None, ("TRUST_BUNDLE_ACCEPTANCE_ATOMIC_COMMIT_FAILED",)
        return records, ()
    except (KeyError, TypeError, ValueError):
        return None, ("TRUST_BUNDLE_MALFORMED",)
    except Exception:
        return None, ("TRUST_BUNDLE_VERIFICATION_UNAVAILABLE",)
