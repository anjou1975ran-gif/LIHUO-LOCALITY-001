"""Per-character reaction planning from asymmetric information.

A planner only proposes reactions supported by the actor's own knowledge or
rumor ledger. It never upgrades rumor to fact or commits a world action.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ReactionError(ValueError):
    """Reaction planning violates actor or evidence scope."""


class InformationStatus(str, Enum):
    KNOWN_FACT = "KNOWN_FACT"
    RUMOR_ONLY = "RUMOR_ONLY"
    NO_ACCESS = "NO_ACCESS"


@dataclass(frozen=True)
class ReactionPlan:
    actor_id: str
    fact_id: str
    information_status: InformationStatus
    source_observation_ids: tuple[str, ...]
    source_rumor_ids: tuple[str, ...]
    uncertainty_labels: tuple[str, ...]
    candidate_reactions: tuple[str, ...]
    boundary: str


class CharacterReactionPlanner:
    """Build actor-local reaction options without omniscient scene narration."""

    def __init__(self, knowledge):
        self._knowledge = knowledge
        self._runtime = knowledge._runtime

    def plan(self, actor_id: str, fact_id: str) -> ReactionPlan:
        if actor_id not in self._runtime.state:
            raise ReactionError("ACTOR_NOT_IN_WORLD")
        if not fact_id.strip():
            raise ReactionError("FACT_ID_REQUIRED")
        observations, _beliefs = self._knowledge.view_for(actor_id)
        owned = tuple(item for item in observations if item.fact_id == fact_id)
        rumors = tuple(
            item for item in self._knowledge.rumors_for(actor_id)
            if item.fact_id == fact_id
        )
        if owned:
            status = InformationStatus.KNOWN_FACT
            options = ("ACKNOWLEDGE", "ASK_FOLLOW_UP", "STAY_SILENT")
            uncertainty = ()
        elif rumors:
            status = InformationStatus.RUMOR_ONLY
            options = ("VERIFY_DISCREETLY", "SEEK_SOURCE", "STAY_SILENT")
            uncertainty = tuple(item.uncertainty_label for item in rumors)
        else:
            status = InformationStatus.NO_ACCESS
            options = ()
            uncertainty = ()
        return ReactionPlan(
            actor_id=actor_id,
            fact_id=fact_id,
            information_status=status,
            source_observation_ids=tuple(item.observation_id for item in owned),
            source_rumor_ids=tuple(item.rumor_id for item in rumors),
            uncertainty_labels=uncertainty,
            candidate_reactions=options,
            boundary=(
                "Candidate reactions only; no action is executed. Rumor is not fact, "
                "and actors without access receive no event-specific reaction options."
            ),
        )
