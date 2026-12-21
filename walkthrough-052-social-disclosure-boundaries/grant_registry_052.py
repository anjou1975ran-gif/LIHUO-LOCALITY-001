"""Authoritative live grant state adapter with serialized revocation/emission."""
from dataclasses import replace
from threading import RLock
from typing import Callable, Dict, Optional, Sequence, Tuple
from social_disclosure_052 import (
    DisclosureGrant, DisclosurePolicy, DisclosureRequest, DisclosureResult, Decision
)


class GrantRegistry:
    """Current grant versions are authoritative; all mutations/checks share one lock."""
    def __init__(self):
        self._current: Dict[str, DisclosureGrant] = {}
        self._lock = RLock()

    def register(self, grant: DisclosureGrant) -> None:
        with self._lock:
            if not isinstance(grant, DisclosureGrant):
                raise ValueError("grant must be a DisclosureGrant record")
            if not grant.grant_id or isinstance(grant.version, bool) or not isinstance(grant.version, int) or grant.version < 1:
                raise ValueError("grant identity and positive integer version are required")
            old = self._current.get(grant.grant_id)
            if old is not None and old.revoked is True:
                raise ValueError("revoked grant IDs are terminal; issue a new grant ID")
            if old is not None and grant.version <= old.version:
                raise ValueError("grant version must increase")
            if old is not None and grant != old and grant.grant_evidence_id == old.grant_evidence_id:
                raise ValueError("grant mutation requires new authorization evidence")
            self._current[grant.grant_id] = grant

    def revoke(self, grant_id: str, next_version: int) -> DisclosureGrant:
        with self._lock:
            old = self._current.get(grant_id)
            if old is None:
                raise KeyError(grant_id)
            if isinstance(next_version, bool) or not isinstance(next_version, int) or next_version < 1:
                raise ValueError("revocation version must be a positive integer")
            if next_version <= old.version:
                raise ValueError("revocation version must increase")
            updated = replace(old, revoked=True, version=next_version)
            self._current[grant_id] = updated
            return updated

    def current(self, grant_id: str) -> Optional[DisclosureGrant]:
        with self._lock:
            return self._current.get(grant_id)

    def evaluate(self, request: DisclosureRequest) -> DisclosureResult:
        with self._lock:
            return DisclosurePolicy(tuple(self._current.values())).evaluate(request)

    def emit_if_authorized(
        self, requests: Sequence[DisclosureRequest],
        expected_texts: Sequence[str], dialogue: str,
        sink: Callable[[str], object],
    ) -> Tuple[bool, Tuple[str, ...]]:
        """Linearize final authorization check and emission against revocation.

        The sink executes while the same lock used by revoke() is held. Thus an
        emission either linearizes before revocation or is blocked after it.
        """
        with self._lock:
            if len(requests) != len(expected_texts):
                return False, ("REQUEST_TEXT_CARDINALITY_MISMATCH",)
            policy = DisclosurePolicy(tuple(self._current.values()))
            for request, expected in zip(requests, expected_texts):
                result = policy.evaluate(request)
                if result.decision is not Decision.ALLOW:
                    return False, (result.reason_code,)
                if result.speakable_text != expected:
                    return False, ("EMISSION_TEXT_NOT_AUTHORIZED",)
            sink(dialogue)
            return True, ()
