"""Authoritative live grant state adapter for Walkthrough 052."""
from dataclasses import replace
from typing import Dict, Optional
from social_disclosure_052 import DisclosureGrant, DisclosurePolicy, DisclosureRequest, DisclosureResult


class GrantRegistry:
    """Stores the current grant version; stale caller snapshots are never authoritative."""
    def __init__(self):
        self._current: Dict[str, DisclosureGrant] = {}

    def register(self, grant: DisclosureGrant) -> None:
        old = self._current.get(grant.grant_id)
        if old is not None and grant.version <= old.version:
            raise ValueError("grant version must increase")
        self._current[grant.grant_id] = grant

    def revoke(self, grant_id: str, next_version: int) -> DisclosureGrant:
        old = self._current.get(grant_id)
        if old is None:
            raise KeyError(grant_id)
        if next_version <= old.version:
            raise ValueError("revocation version must increase")
        updated = replace(old, revoked=True, version=next_version)
        self._current[grant_id] = updated
        return updated

    def current(self, grant_id: str) -> Optional[DisclosureGrant]:
        return self._current.get(grant_id)

    def evaluate(self, request: DisclosureRequest) -> DisclosureResult:
        # Resolve the live grant snapshot on every decision, never once at NPC startup.
        policy = DisclosurePolicy(tuple(self._current.values()))
        return policy.evaluate(request)
