"""Banquet information-network snapshots over actor-local knowledge ledgers.

The graph describes possible authorized routes; the ledger remains the source
of truth for what each actor actually knows. Rumors are never promoted to facts.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class NetworkAuditError(ValueError):
    """Network audit input is invalid or outside the world."""


class AccessState(str, Enum):
    VERIFIED = "VERIFIED"
    RUMOR_ONLY = "RUMOR_ONLY"
    NO_ACCESS = "NO_ACCESS"


@dataclass(frozen=True)
class RelayRoute:
    relay_actor_id: str
    recipient_id: str
    route_label: str


@dataclass(frozen=True)
class ActorInformationState:
    actor_id: str
    access_state: AccessState
    observation_ids: tuple[str, ...]
    rumor_ids: tuple[str, ...]
    relay_sources: tuple[str, ...]
    uncertainty_labels: tuple[str, ...]


@dataclass(frozen=True)
class InformationNetworkSnapshot:
    fact_id: str
    source_event_id: str
    actors: tuple[ActorInformationState, ...]
    routes: tuple[RelayRoute, ...]
    verified_actor_ids: tuple[str, ...]
    rumor_only_actor_ids: tuple[str, ...]
    no_access_actor_ids: tuple[str, ...]
    boundary: str


class BanquetInformationNetwork:
    """Summarize a scene's information topology without changing any ledger."""

    def __init__(self, runtime, knowledge):
        self._runtime = runtime
        self._knowledge = knowledge

    def snapshot(
        self,
        *,
        fact_id: str,
        source_event_id: str,
        actor_ids: Iterable[str],
        routes: Iterable[RelayRoute] = (),
    ) -> InformationNetworkSnapshot:
        if source_event_id not in {event.event_id for event in self._runtime.events}:
            raise NetworkAuditError("SOURCE_EVENT_NOT_IN_WORLD")
        if not fact_id.strip():
            raise NetworkAuditError("FACT_ID_REQUIRED")
        actors = tuple(actor_ids)
        if not actors or len(set(actors)) != len(actors):
            raise NetworkAuditError("ACTOR_LIST_EMPTY_OR_DUPLICATED")
        for actor_id in actors:
            if actor_id not in self._runtime.state:
                raise NetworkAuditError("ACTOR_NOT_IN_WORLD")

        route_items = tuple(routes)
        for route in route_items:
            if route.relay_actor_id not in self._runtime.state:
                raise NetworkAuditError("ROUTE_RELAY_ACTOR_NOT_IN_WORLD")
            if route.recipient_id not in self._runtime.state:
                raise NetworkAuditError("ROUTE_RECIPIENT_NOT_IN_WORLD")
            if route.relay_actor_id == route.recipient_id:
                raise NetworkAuditError("SELF_RELAY_ROUTE_NOT_ALLOWED")
            if not route.route_label.strip():
                raise NetworkAuditError("ROUTE_LABEL_REQUIRED")

        states = []
        for actor_id in actors:
            observations = tuple(
                item for item in self._knowledge.view_for(actor_id)[0]
                if item.fact_id == fact_id and item.source_event_id == source_event_id
            )
            rumors = tuple(
                item for item in self._knowledge.rumors_for(actor_id)
                if item.fact_id == fact_id and item.original_source_event_id == source_event_id
            )
            if observations:
                state = AccessState.VERIFIED
            elif rumors:
                state = AccessState.RUMOR_ONLY
            else:
                state = AccessState.NO_ACCESS
            states.append(ActorInformationState(
                actor_id=actor_id,
                access_state=state,
                observation_ids=tuple(item.observation_id for item in observations),
                rumor_ids=tuple(item.rumor_id for item in rumors),
                relay_sources=tuple(
                    item.relayed_by for item in observations if item.relayed_by
                ) + tuple(item.relay_actor_id for item in rumors),
                uncertainty_labels=tuple(item.uncertainty_label for item in rumors),
            ))

        verified = tuple(item.actor_id for item in states if item.access_state is AccessState.VERIFIED)
        rumor_only = tuple(item.actor_id for item in states if item.access_state is AccessState.RUMOR_ONLY)
        no_access = tuple(item.actor_id for item in states if item.access_state is AccessState.NO_ACCESS)
        return InformationNetworkSnapshot(
            fact_id=fact_id,
            source_event_id=source_event_id,
            actors=tuple(states),
            routes=route_items,
            verified_actor_ids=verified,
            rumor_only_actor_ids=rumor_only,
            no_access_actor_ids=no_access,
            boundary=(
                "Snapshot reports actor-owned ledger state, not omniscient truth. "
                "A route is a possible path, not proof of transmission. Rumors remain "
                "rumors; rumor-to-rumor forwarding is not implemented by this ledger."
            ),
        )
