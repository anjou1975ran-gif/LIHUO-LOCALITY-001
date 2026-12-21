"""Shanghai banquet world factory with mandatory seat-allocation invariant.

This is an isolated candidate factory. It does not alter the canonical MAIN
WorldRuntime or create/save a production world.
"""
from __future__ import annotations

from typing import Any, Mapping

from game_room_v040.seat_allocation import SeatAllocationInvariant
from game_room_v040.world_runtime import WorldRuntime


class InvalidInitialWorldState(ValueError):
    """Raised when a world snapshot violates a required domain invariant."""


def create_shanghai_banquet_world(
    world_id: str,
    initial_state: Mapping[str, Mapping[str, Any]] | None = None,
) -> WorldRuntime:
    """Create a banquet runtime with seat invariants always installed.

    The factory intentionally exposes no `invariants` or `runtime_cls`
    override. A seat-bearing world cannot accidentally omit its validator
    through ordinary factory configuration.
    """
    state = {
        entity_id: dict(attributes)
        for entity_id, attributes in (initial_state or {}).items()
    }
    invariant = SeatAllocationInvariant()

    valid, reasons = invariant.validate(state, state, None)
    if not valid:
        raise InvalidInitialWorldState(
            "INITIAL_WORLD_INVARIANT_VIOLATION:" + ",".join(reasons)
        )

    return WorldRuntime(world_id, state, invariants=(invariant,))
