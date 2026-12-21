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
        if type(version) is not int or version < 1:
            return None, ("TRUST_BUNDLE_VERSION_INVALID",)
        if type(issued) is not int or type(expires) is not int or issued >= expires:
            return None, ("TRUST_BUNDLE_VALIDITY_INVALID",)
        if not isinstance(raw_records, list) or not raw_records:
            return None, ("TRUST_BUNDLE_RECORDS_EMPTY",)
        if (
            not isinstance(signer_id, str) or not signer_id.strip()
            or not isinstance(key_id, str) or not key_id.strip()
        ):
            return None, ("TRUST_BUNDLE_SIGNER_IDENTITY_INVALID",)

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

        parsed_records = []
        for item in raw_records:
            if not isinstance(item, Mapping):
                return None, ("TRUST_BUNDLE_RECORD_MALFORMED",)
            identities = (
                item.get("signer_id"),
                item.get("key_id"),
                item.get("algorithm"),
                item.get("public_key_ref"),
            )
            if not all(isinstance(value, str) and value.strip() for value in identities):
                return None, ("TRUST_BUNDLE_RECORD_IDENTITY_INVALID",)
            scopes = item.get("scopes")
            if (
                not isinstance(scopes, list)
                or not scopes
                or any(not isinstance(scope, str) or not scope.strip() for scope in scopes)
                or len(scopes) != len(set(scopes))
            ):
                return None, ("TRUST_BUNDLE_RECORD_SCOPE_INVALID",)
            valid_from = item.get("valid_from_epoch")
            record_expires = item.get("expires_at_epoch")
            if (
                type(valid_from) is not int
                or type(record_expires) is not int
                or valid_from >= record_expires
            ):
                return None, ("TRUST_BUNDLE_RECORD_VALIDITY_INVALID",)
            revoked = item.get("revoked", False)
            if type(revoked) is not bool:
                return None, ("TRUST_BUNDLE_RECORD_REVOCATION_INVALID",)
            parsed_records.append(TrustKeyRecord(
                signer_id=identities[0],
                key_id=identities[1],
                algorithm=identities[2],
                public_key_ref=identities[3],
                scopes=tuple(scopes),
                valid_from_epoch=valid_from,
                expires_at_epoch=record_expires,
                revoked=revoked,
            ))
        records = tuple(parsed_records)
        key_ids = [record.key_id for record in records]
        if len(key_ids) != len(set(key_ids)):
            return None, ("DUPLICATE_TRUST_KEY_ID",)

        current = version_store.current_version(bundle_id)
        if type(current) is not int or current < 0:
            return None, ("TRUST_BUNDLE_VERSION_STORE_INVALID",)
        if version <= current:
            return None, ("TRUST_BUNDLE_VERSION_ROLLBACK",)
        if not version_store.accept_bundle(
            bundle_id, version, _digest(envelope), records
        ):
            return None, ("TRUST_BUNDLE_ACCEPTANCE_ATOMIC_COMMIT_FAILED",)
        return records, ()
    except (KeyError, TypeError, ValueError):
        return None, ("TRUST_BUNDLE_MALFORMED",)
    except Exception:
        return None, ("TRUST_BUNDLE_VERIFICATION_UNAVAILABLE",)
