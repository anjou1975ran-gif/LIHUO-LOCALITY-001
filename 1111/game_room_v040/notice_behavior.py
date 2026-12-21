"""Candidate behavior after rumor notices, separate from belief stance.

The planner offers context-sensitive options but never selects or executes one.
A chosen option must be explicitly submitted to the World Runtime action layer.
"""
from __future__ import annotations

from dataclasses import dataclass

from rumor_responses import NoticeStance, RumorResponseLedger
from social_actions import SocialActionKind


class NoticeBehaviorError(ValueError):
    """Behavior planning or explicit selection violates its contract."""


@dataclass(frozen=True)
class NoticeBehaviorPlan:
    actor_id: str
    notice_id: str
    target_rumor_id: str
    stance: NoticeStance
    candidate_actions: tuple[SocialActionKind, ...]
    boundary: str


class NoticeBehaviorPlanner:
    OPTIONS = {
        NoticeStance.ACCEPT: (
            SocialActionKind.ACKNOWLEDGE_CORRECTION,
            SocialActionKind.ASK_FOLLOW_UP,
            SocialActionKind.CHANGE_TOPIC,
            SocialActionKind.SILENCE,
        ),
        NoticeStance.DOUBT: (
            SocialActionKind.VERIFY_INDEPENDENTLY,
            SocialActionKind.ASK_FOLLOW_UP,
            SocialActionKind.WAIT_AND_OBSERVE,
            SocialActionKind.SILENCE,
        ),
        NoticeStance.REJECT: (
            SocialActionKind.STATE_DISAGREEMENT,
            SocialActionKind.VERIFY_INDEPENDENTLY,
            SocialActionKind.CHANGE_TOPIC,
            SocialActionKind.SILENCE,
        ),
        NoticeStance.DEFER: (
            SocialActionKind.WAIT_AND_OBSERVE,
            SocialActionKind.ASK_FOLLOW_UP,
            SocialActionKind.CHANGE_TOPIC,
            SocialActionKind.SILENCE,
        ),
    }

    def __init__(self, runtime, knowledge, responses: RumorResponseLedger):
        self._runtime = runtime
        self._knowledge = knowledge
        self._responses = responses

    def plan(self, actor_id: str, notice_id: str) -> NoticeBehaviorPlan:
        if actor_id not in self._runtime.state:
            raise NoticeBehaviorError("ACTOR_NOT_IN_WORLD")
        notice = next(
            (item for item in self._knowledge.notices_for(actor_id)
             if item.notice_id == notice_id),
            None,
        )
        if notice is None:
            raise NoticeBehaviorError("NOTICE_NOT_RECEIVED_BY_ACTOR")
        response = self._responses.current_for(actor_id, notice_id)
        if response is None:
            raise NoticeBehaviorError("NOTICE_RESPONSE_REQUIRED")
        if not any(
            item.rumor_id == notice.target_rumor_id
            for item in self._knowledge.rumors_for(actor_id)
        ):
            raise NoticeBehaviorError("TARGET_RUMOR_NOT_HELD_BY_ACTOR")
        return NoticeBehaviorPlan(
            actor_id=actor_id,
            notice_id=notice_id,
            target_rumor_id=notice.target_rumor_id,
            stance=response.stance,
            candidate_actions=self.OPTIONS[response.stance],
            boundary=(
                "Candidates only. Stance does not force action; no Runtime event "
                "is committed until an explicit SocialActionProposal is submitted."
            ),
        )


def validate_behavior_selection(
    plan: NoticeBehaviorPlan, selected: SocialActionKind
) -> SocialActionKind:
    if selected not in plan.candidate_actions:
        raise NoticeBehaviorError("ACTION_NOT_IN_CANDIDATE_SET")
    return selected
