"""Partial scene accounts and unresolved observer disagreements.

Each account is built only from one actor's own observations. The comparison
API is an external audit view: it reports divergent interpretations without
choosing a winner or writing any conclusion into character knowledge.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from social_action_aftermath import SocialActionAftermathLedger


class SceneAccountError(ValueError):
    """Scene account request violates actor-owned evidence boundaries."""


@dataclass(frozen=True)
class ActorSceneAccount:
    actor_id: str
    action_id: str
    action_observation_ids: tuple[str, ...]
    response_observation_ids: tuple[str, ...]
    unknown_components: tuple[str, ...]
    interpretations: tuple[tuple[str, str, str], ...]
    boundary: str


@dataclass(frozen=True)
class InterpretationDifference:
    event_type: str
    observation_refs: tuple[tuple[str, str], ...]
    actor_interpretations: tuple[tuple[str, str], ...]
    status: str


@dataclass(frozen=True)
class SceneAccountComparison:
    action_id: str
    accounts: tuple[ActorSceneAccount, ...]
    differences: tuple[InterpretationDifference, ...]
    unresolved: bool
    boundary: str


class PartialSceneAccountBuilder:
    def __init__(self, aftermath: SocialActionAftermathLedger):
        self._aftermath = aftermath

    def build(self, actor_id: str, action_id: str) -> ActorSceneAccount:
        observations = tuple(
            item for item in self._aftermath.observations_for(actor_id)
            if item.action_id == action_id
        )
        if not observations:
            raise SceneAccountError("ACTOR_HAS_NO_OBSERVATION_FOR_ACTION")
        action = tuple(
            item.observation_id for item in observations
            if item.event_type == "SOCIAL_ACTION_PERFORMED"
        )
        response = tuple(
            item.observation_id for item in observations
            if item.event_type == "SOCIAL_RESPONSE_RECORDED"
        )
        unknown = []
        if not action:
            unknown.append("actor_action")
        if not response:
            unknown.append("recipient_response")
        interpretations = tuple(
            (item.event_type, item.observation_id, item.interpretation)
            for item in observations
        )
        return ActorSceneAccount(
            actor_id=actor_id,
            action_id=action_id,
            action_observation_ids=action,
            response_observation_ids=response,
            unknown_components=tuple(unknown),
            interpretations=interpretations,
            boundary=(
                "This account contains only this actor's recorded observations. "
                "Unobserved components remain UNKNOWN, not inferred."
            ),
        )


class SceneAccountAuditor:
    """Compare actor accounts for an external reviewer; never resolves them."""

    def __init__(self, builder: PartialSceneAccountBuilder):
        self._builder = builder
        self._aftermath = builder._aftermath

    def compare(
        self, action_id: str, actor_ids: Iterable[str]
    ) -> SceneAccountComparison:
        actors = tuple(actor_ids)
        if not actors or len(set(actors)) != len(actors):
            raise SceneAccountError("ACTOR_LIST_EMPTY_OR_DUPLICATED")
        accounts = tuple(self._builder.build(actor, action_id) for actor in actors)
        by_event_type: dict[str, list[tuple[str, str, str]]] = {}
        for account in accounts:
            for event_type, observation_id, interpretation in account.interpretations:
                by_event_type.setdefault(event_type, []).append(
                    (account.actor_id, observation_id, interpretation)
                )
        differences = []
        for event_type, entries in by_event_type.items():
            unique_interpretations = {entry[2] for entry in entries}
            if len(entries) > 1 and len(unique_interpretations) > 1:
                differences.append(InterpretationDifference(
                    event_type=event_type,
                    observation_refs=tuple((actor, obs) for actor, obs, _ in entries),
                    actor_interpretations=tuple((actor, text) for actor, _, text in entries),
                    status="UNRESOLVED_DIFFERENCE",
                ))
        return SceneAccountComparison(
            action_id=action_id,
            accounts=accounts,
            differences=tuple(differences),
            unresolved=bool(differences),
            boundary=(
                "External audit comparison only. No account is selected as truth; "
                "no character belief, relationship, or Runtime state is modified."
            ),
        )
