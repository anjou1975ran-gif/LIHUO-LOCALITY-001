"""Walkthrough 052: context-aware social disclosure authorization."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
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
    co_owner_ids: FrozenSet[str] = frozenset()


@dataclass(frozen=True)
class DisclosureGrant:
    grant_id: str
    grant_evidence_id: str
    grant_verified: bool
    item_id: str
    source_id: str
    runtime_id: str
    scene_id: str
    grantor_ids: FrozenSet[str]
    speaker_ids: FrozenSet[str]
    recipient_ids: FrozenSet[str]
    scene_scope: SceneScope
    purpose: str
    issued_at: datetime
    expires_at: Optional[datetime] = None
    revoked: bool = False
    version: int = 1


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
    def __init__(self, grants: Tuple[DisclosureGrant, ...] = ()) -> None:
        self._grants = tuple(grants)

    def evaluate(self, request: DisclosureRequest) -> DisclosureResult:
        item, scene = request.item, request.scene
        if not isinstance(item, Intelligence):
            return self._hold("PERSONAL_MEMORY_IS_NOT_SHAREABLE_INTELLIGENCE", None)
        if request.now.tzinfo is None or request.now.utcoffset() is None:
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
        if grant.revoked or not grant.grant_verified or not grant.grant_evidence_id:
            return False
        if grant.item_id != item.item_id or grant.source_id != item.source_id:
            return False
        if grant.grantor_ids != frozenset({item.owner_id} | set(item.co_owner_ids)):
            return False
        if grant.runtime_id != scene.runtime_id:
            return False
        if grant.scene_id != scene.scene_id or request.speaker_id not in grant.speaker_ids:
            return False
        if grant.scene_scope != scene.scope or grant.purpose != scene.purpose:
            return False
        if request.intended_recipients != grant.recipient_ids:
            return False
        if grant.issued_at.tzinfo is None or grant.issued_at.utcoffset() is None:
            return False
        if request.now < grant.issued_at:
            return False
        if grant.expires_at is not None:
            if grant.expires_at.tzinfo is None or grant.expires_at.utcoffset() is None:
                return False
            if request.now >= grant.expires_at:
                return False
        return True

    @staticmethod
    def _hold(reason: str, source_id: Optional[str]) -> DisclosureResult:
        return DisclosureResult(Decision.HOLD, reason,
                                "這件事我不方便在這個場合談。", source_id, None)


def result_to_dialogue(result: DisclosureResult) -> str:
    return result.speakable_text or "這件事我不方便在這個場合談。"


def qualify_051_clause(candidate_text: str, result: DisclosureResult) -> DisclosureResult:
    if result.decision != Decision.ALLOW or result.speakable_text is None:
        return DisclosureResult(Decision.HOLD, "UPSTREAM_DISCLOSURE_NOT_ALLOWED",
                                "這件事我不方便在這個場合談。",
                                result.source_id_internal, None)
    if candidate_text != result.speakable_text:
        return DisclosureResult(Decision.HOLD, "CANDIDATE_TEXT_NOT_EXACTLY_AUTHORIZED",
                                "這件事我不方便在這個場合談。",
                                result.source_id_internal, None)
    return result
