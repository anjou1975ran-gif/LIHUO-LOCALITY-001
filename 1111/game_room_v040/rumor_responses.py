"""Actor-local responses to rumor correction and retraction notices.

Receiving a notice does not imply accepting it. Responses are append-only and
never delete the rumor or mutate verified world knowledge.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class RumorResponseError(ValueError):
    """A character response violates notice ownership or revision rules."""


class NoticeStance(str, Enum):
    ACCEPT = "ACCEPT"
    DOUBT = "DOUBT"
    REJECT = "REJECT"
    DEFER = "DEFER"


@dataclass(frozen=True)
class RumorNoticeResponse:
    response_id: str
    actor_id: str
    notice_id: str
    target_rumor_id: str
    stance: NoticeStance
    reason: str
    confidence: float
    response_number: int
    supersedes_response_id: str | None
    recorded_at_world_version: int


class RumorResponseLedger:
    """Append-only stance history for each actor and delivered notice."""

    def __init__(self, runtime, knowledge):
        self._runtime = runtime
        self._knowledge = knowledge
        self._responses: dict[tuple[str, str], list[RumorNoticeResponse]] = {}
        self._response_ids: set[str] = set()

    def respond(
        self,
        *,
        actor_id: str,
        notice_id: str,
        response_id: str,
        stance: NoticeStance,
        reason: str,
        confidence: float,
        supersedes_response_id: str | None = None,
    ) -> RumorNoticeResponse:
        if actor_id not in self._runtime.state:
            raise RumorResponseError("ACTOR_NOT_IN_WORLD")
        if not isinstance(stance, NoticeStance):
            raise RumorResponseError("NOTICE_STANCE_INVALID")
        if not response_id.strip() or response_id in self._response_ids:
            raise RumorResponseError("RESPONSE_ID_INVALID_OR_DUPLICATE")
        if not reason.strip():
            raise RumorResponseError("RESPONSE_REASON_REQUIRED")
        if not isinstance(confidence, (int, float)) or not (0.0 <= confidence <= 1.0):
            raise RumorResponseError("RESPONSE_CONFIDENCE_OUT_OF_RANGE")
        notice = next(
            (item for item in self._knowledge.notices_for(actor_id)
             if item.notice_id == notice_id),
            None,
        )
        if notice is None:
            raise RumorResponseError("NOTICE_NOT_RECEIVED_BY_ACTOR")
        if not any(
            item.rumor_id == notice.target_rumor_id
            for item in self._knowledge.rumors_for(actor_id)
        ):
            raise RumorResponseError("TARGET_RUMOR_NOT_HELD_BY_ACTOR")

        key = (actor_id, notice_id)
        history = self._responses.get(key, [])
        if history:
            if supersedes_response_id != history[-1].response_id:
                raise RumorResponseError("STALE_RESPONSE_REVISION")
        elif supersedes_response_id is not None:
            raise RumorResponseError("RESPONSE_SUPERSEDES_MISSING_HISTORY")

        response = RumorNoticeResponse(
            response_id=response_id,
            actor_id=actor_id,
            notice_id=notice_id,
            target_rumor_id=notice.target_rumor_id,
            stance=stance,
            reason=reason,
            confidence=float(confidence),
            response_number=len(history) + 1,
            supersedes_response_id=supersedes_response_id,
            recorded_at_world_version=self._runtime.version,
        )
        self._responses.setdefault(key, []).append(response)
        self._response_ids.add(response_id)
        return response

    def current_for(self, actor_id: str, notice_id: str):
        history = self._responses.get((actor_id, notice_id), ())
        return history[-1] if history else None

    def history_for(self, actor_id: str, notice_id: str):
        return tuple(self._responses.get((actor_id, notice_id), ()))
