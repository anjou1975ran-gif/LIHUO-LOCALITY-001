"""Bounded working-memory attention competition over actor-owned cues.

Unselected cues remain explicitly unattended; they are never promoted to
perception or knowledge by the attention controller.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class AttentionError(ValueError):
    """Attention input violates ownership, capacity, or score constraints."""


class CueSourceKind(str, Enum):
    FACT = "fact"
    PERCEPTION = "perception"
    RUMOR = "rumor"


@dataclass(frozen=True)
class AttentionCue:
    cue_id: str
    actor_id: str
    source_kind: CueSourceKind
    source_ref: str
    content: str
    goal_relevance: float
    urgency: float
    salience: float
    social_pressure: float
    uncertainty_label: str = "unspecified"


@dataclass(frozen=True)
class CueDisposition:
    cue: AttentionCue
    score: float
    status: str
    reason: str


@dataclass(frozen=True)
class AttentionFrame:
    actor_id: str
    scene_id: str
    capacity: int
    selected: tuple[CueDisposition, ...]
    unattended: tuple[CueDisposition, ...]
    scoring_weights: tuple[tuple[str, float], ...]


class AttentionController:
    """Select a bounded subset; never equate an unselected cue with perception."""

    WEIGHTS = (
        ("goal_relevance", 0.35),
        ("urgency", 0.25),
        ("salience", 0.20),
        ("social_pressure", 0.20),
    )

    def __init__(self, knowledge, perceptions):
        self._knowledge = knowledge
        self._perceptions = perceptions
        self._runtime = knowledge._runtime

    def _validate_source(self, cue: AttentionCue) -> None:
        actor = cue.actor_id
        if actor not in self._runtime.state:
            raise AttentionError("CHARACTER_NOT_IN_WORLD")
        if cue.source_kind is CueSourceKind.FACT:
            known = {item.fact_id for item in self._knowledge.view_for(actor)[0]}
            if cue.source_ref not in known:
                raise AttentionError("CUE_FACT_NOT_KNOWN_BY_ACTOR")
        elif cue.source_kind is CueSourceKind.PERCEPTION:
            known = {item.perception_id for item in self._perceptions.perceptions_for(actor)}
            if cue.source_ref not in known:
                raise AttentionError("CUE_PERCEPTION_NOT_OWNED_BY_ACTOR")
        elif cue.source_kind is CueSourceKind.RUMOR:
            known = {item.rumor_id for item in self._knowledge.rumors_for(actor)}
            if cue.source_ref not in known:
                raise AttentionError("CUE_RUMOR_NOT_RECEIVED_BY_ACTOR")
        else:
            raise AttentionError("CUE_SOURCE_KIND_INVALID")

    def evaluate(
        self,
        actor_id: str,
        scene_id: str,
        cues: Iterable[AttentionCue],
        *,
        capacity: int = 3,
        minimum_score: float = 0.0,
    ) -> AttentionFrame:
        if actor_id not in self._runtime.state:
            raise AttentionError("CHARACTER_NOT_IN_WORLD")
        if not scene_id.strip():
            raise AttentionError("SCENE_ID_REQUIRED")
        if not isinstance(capacity, int) or capacity < 1 or capacity > 20:
            raise AttentionError("CAPACITY_OUT_OF_RANGE")
        if not (0.0 <= minimum_score <= 1.0):
            raise AttentionError("MINIMUM_SCORE_OUT_OF_RANGE")

        supplied = tuple(cues)
        ids = [cue.cue_id for cue in supplied]
        if len(set(ids)) != len(ids):
            raise AttentionError("DUPLICATE_CUE_ID")
        for cue in supplied:
            if cue.actor_id != actor_id:
                raise AttentionError("CROSS_ACTOR_CUE")
            if not cue.cue_id.strip() or not cue.content.strip():
                raise AttentionError("CUE_ID_AND_CONTENT_REQUIRED")
            if not cue.uncertainty_label.strip():
                raise AttentionError("CUE_UNCERTAINTY_REQUIRED")
            for value in (
                cue.goal_relevance, cue.urgency, cue.salience, cue.social_pressure
            ):
                if not isinstance(value, (int, float)) or not (0.0 <= value <= 1.0):
                    raise AttentionError("CUE_SCORE_COMPONENT_OUT_OF_RANGE")
            self._validate_source(cue)

        ranked = []
        for cue in supplied:
            score = (
                cue.goal_relevance * 0.35
                + cue.urgency * 0.25
                + cue.salience * 0.20
                + cue.social_pressure * 0.20
            )
            ranked.append((round(score, 6), cue))
        ranked.sort(key=lambda item: (-item[0], item[1].cue_id))

        selected = []
        unattended = []
        for index, (score, cue) in enumerate(ranked):
            if score < minimum_score:
                unattended.append(CueDisposition(
                    cue, score, "BELOW_ATTENTION_THRESHOLD",
                    "Score did not reach the configured attention threshold; not attended.",
                ))
            elif len(selected) < capacity:
                selected.append(CueDisposition(
                    cue, score, "ATTENDED",
                    "Selected within the actor's bounded working-memory capacity.",
                ))
            else:
                unattended.append(CueDisposition(
                    cue, score, "CAPACITY_DEFERRED",
                    "Competed cues ranked higher; this cue was not attended in this frame.",
                ))
        return AttentionFrame(
            actor_id=actor_id,
            scene_id=scene_id,
            capacity=capacity,
            selected=tuple(selected),
            unattended=tuple(unattended),
            scoring_weights=self.WEIGHTS,
        )
