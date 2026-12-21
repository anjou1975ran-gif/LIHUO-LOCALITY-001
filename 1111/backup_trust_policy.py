"""Offline backup trust-bundle policy.

This module enforces signer/key identity, scope, validity and revocation.
Cryptographic signature verification is delegated to an external adapter
referenced by public_key_ref. Private key material is never stored here.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Protocol, Sequence


@dataclass(frozen=True)
class TrustKeyRecord:
    signer_id: str
    key_id: str
    algorithm: str
    public_key_ref: str
    scopes: tuple[str, ...]
    valid_from_epoch: int
    expires_at_epoch: int
    revoked: bool = False

    def __post_init__(self) -> None:
        identities = (
            self.signer_id, self.key_id, self.algorithm, self.public_key_ref
        )
        if not all(isinstance(value, str) and value.strip() for value in identities):
            raise ValueError("TRUST_RECORD_IDENTITY_INCOMPLETE")
        if (
            not isinstance(self.scopes, tuple)
            or not self.scopes
            or any(not isinstance(scope, str) or not scope.strip() for scope in self.scopes)
            or len(self.scopes) != len(set(self.scopes))
        ):
            raise ValueError("TRUST_RECORD_SCOPE_INVALID")
        if (
            type(self.valid_from_epoch) is not int
            or type(self.expires_at_epoch) is not int
            or self.valid_from_epoch >= self.expires_at_epoch
        ):
            raise ValueError("TRUST_RECORD_VALIDITY_WINDOW_INVALID")
        if type(self.revoked) is not bool:
            raise ValueError("TRUST_RECORD_REVOCATION_INVALID")


class SignatureVerifier(Protocol):
    def verify(
        self, public_key_ref: str, algorithm: str,
        payload: bytes, signature: bytes,
    ) -> bool: ...


class TrustAuditSink(Protocol):
    def record(self, event: dict[str, str | int]) -> None: ...


class BackupTrustBundle:
    """Immutable offline trust metadata with injected crypto and time providers."""

    def __init__(
        self,
        records: Sequence[TrustKeyRecord],
        signature_verifier: SignatureVerifier,
        *,
        now_epoch: Callable[[], int],
        audit_sink: TrustAuditSink | None = None,
    ):
        self.records = tuple(records)
        self.signature_verifier = signature_verifier
        self.now_epoch = now_epoch
        self.audit_sink = audit_sink
        ids = [record.key_id for record in self.records]
        if len(ids) != len(set(ids)):
            raise ValueError("DUPLICATE_TRUST_KEY_ID")
        for record in self.records:
            if not all((
                record.signer_id.strip(), record.key_id.strip(),
                record.algorithm.strip(), record.public_key_ref.strip(),
            )):
                raise ValueError("TRUST_RECORD_IDENTITY_INCOMPLETE")
            if record.valid_from_epoch >= record.expires_at_epoch:
                raise ValueError("TRUST_RECORD_VALIDITY_WINDOW_INVALID")
            if not record.scopes:
                raise ValueError("TRUST_RECORD_SCOPE_EMPTY")

    def _audit(
        self, signer_id: str, key_id: str, scope: str, outcome: str
    ) -> None:
        if self.audit_sink is not None:
            self.audit_sink.record({
                "signer_id": signer_id,
                "key_id": key_id,
                "scope": scope,
                "outcome": outcome,
                "at_epoch": int(self.now_epoch()),
            })

    def verify(
        self,
        signer_id: str,
        key_id: str,
        scope: str,
        payload: bytes,
        signature: bytes,
    ) -> tuple[bool, str]:
        matches = [record for record in self.records if record.key_id == key_id]
        if not matches:
            outcome = "UNKNOWN_KEY"
            self._audit(signer_id, key_id, scope, outcome)
            return False, outcome
        record = matches[0]
        if record.signer_id != signer_id:
            outcome = "UNKNOWN_SIGNER"
        elif record.revoked:
            outcome = "REVOKED_KEY"
        elif scope not in record.scopes:
            outcome = "SIGNER_SCOPE_MISMATCH"
        else:
            now = int(self.now_epoch())
            if now < record.valid_from_epoch:
                outcome = "KEY_NOT_YET_VALID"
            elif now >= record.expires_at_epoch:
                outcome = "KEY_EXPIRED"
            else:
                try:
                    valid = self.signature_verifier.verify(
                        record.public_key_ref, record.algorithm, payload, signature
                    )
                except Exception:
                    valid = False
                outcome = "OK" if valid else "INVALID_SIGNATURE"
        self._audit(signer_id, key_id, scope, outcome)
        return outcome == "OK", outcome
