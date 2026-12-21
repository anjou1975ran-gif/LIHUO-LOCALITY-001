"""Pluggable authenticated backup manifest interfaces.

Production signing and trust must be supplied by an external KMS/HSM-backed
adapter. This module deliberately contains no private-key storage or algorithm.
"""
from __future__ import annotations

from typing import Protocol, Sequence


class BackupSigner(Protocol):
    signer_id: str
    key_id: str
    scopes: Sequence[str]

    def sign(self, payload: bytes) -> bytes:
        """Sign canonical manifest bytes using externally managed key material."""


class BackupTrustStore(Protocol):
    def verify(
        self,
        signer_id: str,
        key_id: str,
        scope: str,
        payload: bytes,
        signature: bytes,
    ) -> tuple[bool, str]:
        """Return (verified, reason); fail closed for unknown keys or scope."""


def backup_scope(world_id: str) -> str:
    return "world_backup:" + world_id
