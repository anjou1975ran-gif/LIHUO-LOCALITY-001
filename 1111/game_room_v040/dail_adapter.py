"""DAIL V0.3 semantic adapter for PATH review.

This is a light semantic grounding boundary, not a rigid six-step pipeline.
It preserves unknowns and relation/state context; it never grants authority.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Mapping, Sequence

from attention_runtime import Constraint, ConstraintKind, PathCandidate


class GroundingStatus(str, Enum):
    GROUNDED = "GROUNDED"
    HOLD_UNKNOWN = "HOLD_UNKNOWN"
    BLOCKED = "BLOCKED"


@dataclass(frozen=True)
class DAILFieldContext:
    """A field-oriented view of one current scene.

    Values remain opaque domain facts. The adapter does not infer missing
    relations, states, ownership, or constraints from narrative proximity.
    """
    world_id: str
    world_scope: str
    relation_facts: tuple[str, ...] = ()
    state_facts: tuple[str, ...] = ()
    unknowns: tuple[str, ...] = ()
    owners: Mapping[str, str] = field(default_factory=dict)
    constraints: tuple[Constraint, ...] = ()


@dataclass(frozen=True)
class GroundingReview:
    path_id: str
    actor_id: str
    status: GroundingStatus
    preserved_unknowns: tuple[str, ...]
    reasons: tuple[str, ...]
    context_fingerprint: str


def review_path_grounding(
    path: PathCandidate,
    context: DAILFieldContext,
) -> GroundingReview:
    """Review whether a candidate is grounded enough to enter competition.

    Missing world identity/scope and unknown constraint references cause HOLD.
    Applicable authoritative constraints explicitly attached to this PATH
    block it. No relationship or actor knowledge is inferred.
    """
    import hashlib
    import json

    reasons: list[str] = []
    if not context.world_id.strip() or not context.world_scope.strip():
        reasons.append("WORLD_SCOPE_UNDERDEFINED")

    known_constraints = {c.constraint_id: c for c in context.constraints}
    missing = [cid for cid in path.required_constraint_ids if cid not in known_constraints]
    if missing:
        reasons.extend(f"UNKNOWN_CONSTRAINT_REFERENCE:{cid}" for cid in missing)

    blockers = [
        known_constraints[cid] for cid in path.required_constraint_ids
        if cid in known_constraints
        and known_constraints[cid].kind is ConstraintKind.AUTHORITATIVE
        and known_constraints[cid].applies
    ]
    if blockers:
        reasons.extend(f"AUTHORITATIVE_CONSTRAINT:{c.constraint_id}" for c in blockers)
        status = GroundingStatus.BLOCKED
    elif reasons:
        status = GroundingStatus.HOLD_UNKNOWN
    else:
        status = GroundingStatus.GROUNDED

    snapshot = {
        "world_id": context.world_id,
        "world_scope": context.world_scope,
        "relations": context.relation_facts,
        "states": context.state_facts,
        "unknowns": context.unknowns,
        "owners": dict(context.owners),
        "constraints": [
            (c.constraint_id, c.kind.value, c.source, c.scope, c.applies)
            for c in context.constraints
        ],
        "path_id": path.path_id,
        "actor_id": path.actor_id,
    }
    fingerprint = hashlib.sha256(
        json.dumps(snapshot, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return GroundingReview(
        path_id=path.path_id,
        actor_id=path.actor_id,
        status=status,
        preserved_unknowns=context.unknowns,
        reasons=tuple(reasons),
        context_fingerprint=fingerprint,
    )
