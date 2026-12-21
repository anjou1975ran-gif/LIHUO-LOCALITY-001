"""Walkthrough 052: context-aware social disclosure authorization.

A deterministic policy evaluator. It does not infer authorization from trust,
familiarity, relationship rank, or the mere fact that an NPC remembers something.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import FrozenSet, Optional, Tuple


class SceneScope(str, Enum):
    PUBLIC_TABLE = "PUBLIC_TABLE"
    PRIVATE_CONVERSATION = "PRIVATE_CONVERSATION"
    BUSINESS_CLOSED = "BUSINESS_CLOSED"
    ONE_TO_ONE = "ONE_TO_ONE"


class Sensitivity(str, Enum):
    PUBLIC = "PUBLIC"
    PERSONAL = "PERSONAL"
    CONFIDENTIAL = "CONFIDENTIAL"
    SECRET = "SECRET"


class Decision(str, Enum):
    ALLOW = "ALLOW"
    HOLD = "HOLD"
    DENY = "DENY"


@dataclass(frozen=True)
class Scene:
    scene_id: str
    scope: SceneScope
    audience_ids: FrozenSet[str]
    purpose: str
    runtime_id: str


@dataclass(frozen=True)
class PersonalMemory:
    """Private autobiographical memory; never a disclosure authorization object."""
    memory_id: str
    owner_id: str
    content: str


@dataclass(frozen=True)
class Intelligence:
    item_id: str
    subject_id: str
    owner_id: str
    source_id: str
    content: str
    sensitivity: Sensitivity
    verified: bool
    public_record: bool = False


@dataclass(frozen=True)
class DisclosureGrant:
    grant_id: str
    item_id: str
    source_id: str
    scene_id: str
    grantor_id: str
    speaker_ids: FrozenSet[str]
    recipient_ids: FrozenSet[str]
    scene_scope: SceneScope
    purpose: str
    issued_at: datetime
    expires_at: Optional[datetime] = None
    revoked: bool = False


@dataclass(frozen=True)
class RelationshipContext:
    speaker_id: str
    addressee_id: str
    familiarity: str = "UNKNOWN"
    trust: str = "UNKNOWN"
    respect: str = "UNKNOWN"


@dataclass(frozen=True)
class DisclosureRequest:
    speaker_id: str
    scene: Scene
    item: Intelligence
    intended_recipients: FrozenSet[str]
    now: datetime
    relationship: Optional[RelationshipContext] = None


@dataclass(frozen=True)
class DisclosureResult:
    decision: Decision
    reason_code: str
    speakable_text: Optional[str]
    source_id_internal: Optional[str]
    grant_id_internal: Optional[str]
    dialogue_safe: bool = True


class DisclosurePolicy:
    """Fail-closed disclosure policy with exact scope and recipient matching."""

    def __init__(self, grants: Tuple[DisclosureGrant, ...] = ()) -> None:
        self._grants = tuple(grants)

    def evaluate(self, request: DisclosureRequest) -> DisclosureResult:
        item, scene = request.item, request.scene
        if not isinstance(item, Intelligence):
            return self._hold("PERSONAL_MEMORY_IS_NOT_SHAREABLE_INTELLIGENCE", None)
        if not request.now.tzinfo:
            return self._hold("REQUEST_TIME_NOT_TIMEZONE_AWARE", item.source_id)
        if not all((request.speaker_id, scene.scene_id, scene.runtime_id,
                    item.item_id, item.owner_id, item.source_id)):
            return self._hold("MISSING_REQUIRED_IDENTITY", item.source_id)
        if not item.verified:
            return self._hold("SOURCE_NOT_VERIFIED", item.source_id)
        if request.speaker_id not in scene.audience_ids:
            return self._hold("SPEAKER_NOT_IN_SCENE", item.source_id)
        if not request.intended_recipients:
            return self._hold("NO_INTENDED_RECIPIENT", item.source_id)
        if not request.intended_recipients.issubset(scene.audience_ids):
            return self._hold("RECIPIENT_OUTSIDE_SCENE_AUDIENCE", item.source_id)
        if request.intended_recipients != scene.audience_ids - {request.speaker_id}:
            return self._hold("AUDIENCE_SCOPE_MISMATCH", item.source_id)

        # A verified public record may be disclosed to the current scene audience.
        # Public-record status is explicit source metadata, never inferred from rumor.
        if item.sensitivity == Sensitivity.PUBLIC and item.public_record:
            return DisclosureResult(Decision.ALLOW, "VERIFIED_PUBLIC_RECORD",
                                    item.content, item.source_id, None)

        matching = [g for g in self._grants if self._grant_matches(g, request)]
        if not matching:
            return self._hold("NO_EXPLICIT_DISCLOSURE_GRANT", item.source_id)
        grant = sorted(matching, key=lambda g: (len(g.recipient_ids), g.grant_id))[0]
        return DisclosureResult(Decision.ALLOW, "EXPLICIT_GRANT_MATCHED",
                                item.content, item.source_id, grant.grant_id)

    @staticmethod
    def _grant_matches(grant: DisclosureGrant, request: DisclosureRequest) -> bool:
        item, scene = request.item, request.scene
        if grant.revoked or grant.item_id != item.item_id or grant.source_id != item.source_id:
            return False
        if grant.grantor_id != item.owner_id:
            return False
        if grant.scene_id != scene.scene_id or request.speaker_id not in grant.speaker_ids:
            return False
        if grant.scene_scope != scene.scope or grant.purpose != scene.purpose:
            return False
        if request.intended_recipients != grant.recipient_ids:
            return False
        if not grant.issued_at.tzinfo or request.now < grant.issued_at:
            return False
        if grant.expires_at is not None:
            if not grant.expires_at.tzinfo or request.now >= grant.expires_at:
                return False
        return True

    @staticmethod
    def _hold(reason: str, source_id: Optional[str]) -> DisclosureResult:
        return DisclosureResult(Decision.HOLD, reason,
                                "這件事我不方便在這個場合談。", source_id, None)


def result_to_dialogue(result: DisclosureResult) -> str:
    """Only speakable text is projected; internal IDs/reason never leak."""
    return result.speakable_text or "這件事我不方便在這個場合談。"


def qualify_051_clause(candidate_text: str, result: DisclosureResult) -> DisclosureResult:
    """Allow 051 to project only the exact text authorized by the 052 gate."""
    if result.decision != Decision.ALLOW or result.speakable_text is None:
        return DisclosureResult(Decision.HOLD, "UPSTREAM_DISCLOSURE_NOT_ALLOWED",
                                "這件事我不方便在這個場合談。",
                                result.source_id_internal, None)
    if candidate_text != result.speakable_text:
        return DisclosureResult(Decision.HOLD, "CANDIDATE_TEXT_NOT_EXACTLY_AUTHORIZED",
                                "這件事我不方便在這個場合談。",
                                result.source_id_internal, None)
    return result
