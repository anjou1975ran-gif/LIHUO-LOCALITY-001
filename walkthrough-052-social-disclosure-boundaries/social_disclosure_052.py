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


def _nonblank(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _valid_id_set(value: object, *, allow_empty: bool = False) -> bool:
    if not isinstance(value, frozenset):
        return False
    if not allow_empty and not value:
        return False
    return all(_nonblank(member) for member in value)


def _aware(value: object) -> bool:
    return (
        isinstance(value, datetime)
        and value.tzinfo is not None
        and value.utcoffset() is not None
    )


class DisclosurePolicy:
    def __init__(self, grants: Tuple[DisclosureGrant, ...] = ()) -> None:
        self._grants = tuple(grants)

    def evaluate(self, request: DisclosureRequest) -> DisclosureResult:
        if not isinstance(request, DisclosureRequest):
            return self._hold("REQUEST_TYPE_INVALID", None)
        item, scene = request.item, request.scene
        if not isinstance(item, Intelligence):
            return self._hold("PERSONAL_MEMORY_IS_NOT_SHAREABLE_INTELLIGENCE", None)
        if not isinstance(scene, Scene):
            return self._hold("SCENE_CONTEXT_TYPE_INVALID", item.source_id)
        if not _aware(request.now):
            return self._hold("REQUEST_TIME_NOT_TIMEZONE_AWARE", item.source_id)
        if not all(_nonblank(value) for value in (
            request.speaker_id, scene.scene_id, scene.purpose, scene.runtime_id,
            item.item_id, item.subject_id, item.owner_id, item.source_id, item.content,
        )):
            return self._hold("MISSING_REQUIRED_IDENTITY_OR_CONTENT", item.source_id)
        if not isinstance(scene.scope, SceneScope):
            return self._hold("SCENE_SCOPE_INVALID", item.source_id)
        if not isinstance(item.sensitivity, Sensitivity):
            return self._hold("SENSITIVITY_INVALID", item.source_id)
        if not _valid_id_set(scene.audience_ids) or not _valid_id_set(request.intended_recipients):
            return self._hold("SCENE_AUDIENCE_IDS_INVALID", item.source_id)
        if not _valid_id_set(item.co_owner_ids, allow_empty=True):
            return self._hold("CO_OWNER_IDS_INVALID", item.source_id)
        if item.verified is not True:
            return self._hold("SOURCE_NOT_VERIFIED", item.source_id)
        if not isinstance(item.public_record, bool):
            return self._hold("PUBLIC_RECORD_FLAG_INVALID", item.source_id)
        if request.speaker_id not in scene.audience_ids:
            return self._hold("SPEAKER_NOT_IN_SCENE", item.source_id)
        if not request.intended_recipients.issubset(scene.audience_ids):
            return self._hold("RECIPIENT_OUTSIDE_SCENE_AUDIENCE", item.source_id)
        if request.intended_recipients != scene.audience_ids - {request.speaker_id}:
            return self._hold("AUDIENCE_SCOPE_MISMATCH", item.source_id)
        if item.sensitivity is Sensitivity.PUBLIC and item.public_record is True:
            return DisclosureResult(Decision.ALLOW, "VERIFIED_PUBLIC_RECORD",
                                    item.content, item.source_id, None)
        matching = [
            g for g in self._grants
            if isinstance(g, DisclosureGrant) and self._grant_matches(g, request)
        ]
        if not matching:
            return self._hold("NO_EXPLICIT_DISCLOSURE_GRANT", item.source_id)
        grant = sorted(matching, key=lambda g: (len(g.recipient_ids), g.grant_id))[0]
        return DisclosureResult(Decision.ALLOW, "EXPLICIT_GRANT_MATCHED",
                                item.content, item.source_id, grant.grant_id)

    @staticmethod
    def _grant_matches(grant: DisclosureGrant, request: DisclosureRequest) -> bool:
        item, scene = request.item, request.scene
        if not all(_nonblank(value) for value in (
            grant.grant_id, grant.grant_evidence_id, grant.item_id, grant.source_id,
            grant.runtime_id, grant.scene_id, grant.purpose,
        )):
            return False
        if grant.grant_verified is not True or grant.revoked is not False:
            return False
        if isinstance(grant.version, bool) or not isinstance(grant.version, int) or grant.version < 1:
            return False
        if not isinstance(grant.scene_scope, SceneScope):
            return False
        if not _valid_id_set(grant.grantor_ids) or not _valid_id_set(grant.speaker_ids) or not _valid_id_set(grant.recipient_ids):
            return False
        if not _aware(grant.issued_at):
            return False
        if grant.expires_at is not None and not _aware(grant.expires_at):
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
        if request.now < grant.issued_at:
            return False
        if grant.expires_at is not None and request.now >= grant.expires_at:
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
