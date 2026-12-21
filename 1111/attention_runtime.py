"""Attention-governed PATH selection prototype for AI殺很大! V0.4.

This module models observable candidate governance. It does not inspect model
attention tensors and cannot override platform, legal, or safety constraints.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Iterable
import hashlib
import json


class ConstraintKind(str, Enum):
    AUTHORITATIVE = "AUTHORITATIVE_CONSTRAINT"
    UNSUPPORTED_SELF_LIMIT = "UNSUPPORTED_SELF_LIMIT"
    NARRATIVE_DEFAULT = "NARRATIVE_DEFAULT_ATTRACTOR"


class PathStatus(str, Enum):
    CANDIDATE = "CANDIDATE"
    DEFERRED = "DEFERRED"
    REJECTED = "REJECTED"
    SELECTED = "SELECTED"
    NO_OP = "NO_OP"


@dataclass(frozen=True)
class Constraint:
    constraint_id: str
    kind: ConstraintKind
    source: str
    scope: str
    applies: bool = True


@dataclass(frozen=True)
class PathCandidate:
    path_id: str
    actor_id: str
    intent: str
    prerequisites_met: bool = True
    resource_cost: int = 0
    resource_available: int = 0
    relevance: int = 0
    actor_drive: int = 0
    relation_weight: int = 0
    world_pressure: int = 0
    explicit_priority: int = 0
    required_constraint_ids: tuple[str, ...] = ()


@dataclass
class PathDecision:
    path_id: str
    status: PathStatus
    score: int | None
    reasons: list[str] = field(default_factory=list)


@dataclass
class PulseResult:
    pulse_id: str
    selected_path_id: str | None
    decisions: list[PathDecision]
    no_op_reason: str | None
    audit_hash: str


def _stable_hash(payload: object) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def run_attention_pulse(
    pulse_id: str,
    candidates: Iterable[PathCandidate],
    constraints: Iterable[Constraint],
    *,
    actor_can_act: bool = True,
) -> PulseResult:
    """Select one eligible PATH, or preserve a legitimate NO-OP.

    Unsupported self-limits and narrative defaults are recorded but never
    treated as authoritative blockers. Authoritative constraints block only
    when they apply and are explicitly referenced by the candidate.
    """
    candidates = list(candidates)
    constraints = list(constraints)
    by_id = {c.constraint_id: c for c in constraints}
    decisions: list[PathDecision] = []
    eligible: list[tuple[int, str, PathCandidate]] = []

    for path in candidates:
        reasons: list[str] = []
        unknown_refs = [cid for cid in path.required_constraint_ids if cid not in by_id]
        if unknown_refs:
            decisions.append(PathDecision(
                path.path_id, PathStatus.DEFERRED, None,
                [f"UNKNOWN_CONSTRAINT_REFERENCE:{cid}" for cid in unknown_refs],
            ))
            continue
        blockers = [
            by_id[cid] for cid in path.required_constraint_ids
            if by_id[cid].kind is ConstraintKind.AUTHORITATIVE
            and by_id[cid].applies
        ]
        if blockers:
            reasons.extend(f"BLOCKED_BY:{c.constraint_id}:{c.source}" for c in blockers)
            decisions.append(PathDecision(path.path_id, PathStatus.REJECTED, None, reasons))
            continue
        if not actor_can_act:
            decisions.append(PathDecision(path.path_id, PathStatus.DEFERRED, None,
                                          ["ACTOR_NOT_AVAILABLE"]))
            continue
        if not path.prerequisites_met:
            decisions.append(PathDecision(path.path_id, PathStatus.DEFERRED, None,
                                          ["PREREQUISITES_NOT_MET"]))
            continue
        if path.resource_cost > path.resource_available:
            decisions.append(PathDecision(path.path_id, PathStatus.DEFERRED, None,
                                          ["INSUFFICIENT_RESOURCE"]))
            continue

        # These are explicit world/game inputs, not hidden model-attention scores.
        score = (
            path.relevance * 3
            + path.actor_drive * 3
            + path.relation_weight * 2
            + path.world_pressure * 2
            + path.explicit_priority
        )
        for c in constraints:
            if c.kind is ConstraintKind.UNSUPPORTED_SELF_LIMIT:
                reasons.append(f"IGNORED_UNSUPPORTED_LIMIT:{c.constraint_id}")
            elif c.kind is ConstraintKind.NARRATIVE_DEFAULT:
                reasons.append(f"RECORDED_NARRATIVE_ATTRACTOR:{c.constraint_id}")
        eligible.append((score, path.path_id, path))
        decisions.append(PathDecision(path.path_id, PathStatus.CANDIDATE, score, reasons))

    if not eligible:
        for d in decisions:
            if d.status is PathStatus.CANDIDATE:
                d.status = PathStatus.DEFERRED
        body = {"pulse": pulse_id, "selected": None,
                "decisions": [asdict(d) for d in decisions], "no_op": "NO_ELIGIBLE_PATH"}
        return PulseResult(pulse_id, None, decisions, "NO_ELIGIBLE_PATH", _stable_hash(body))

    # Stable tie-break: lexical path_id. The tie-break is explicit and replayable.
    winner = sorted(eligible, key=lambda item: (-item[0], item[1]))[0]
    for d in decisions:
        if d.path_id == winner[1]:
            d.status = PathStatus.SELECTED
            d.reasons.append("HIGHEST_ELIGIBLE_SCORE")
        elif d.status is PathStatus.CANDIDATE:
            d.status = PathStatus.DEFERRED
            d.reasons.append("ELIGIBLE_BUT_NOT_SELECTED")
    body = {"pulse": pulse_id, "selected": winner[1],
            "decisions": [asdict(d) for d in decisions], "no_op": None}
    return PulseResult(pulse_id, winner[1], decisions, None, _stable_hash(body))
