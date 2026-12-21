"""JWRM V0.3-inspired, source-bound SAVE compiler prototype.

The compiler persists only caller-supplied, qualified source records. It is
not an event owner, does not infer facts from prose, and does not write storage.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
import hashlib
import json
import re
from datetime import datetime
from typing import Any, Mapping, Sequence


class SaveType(str, Enum):
    HOT = "HOT_SAVE"
    PATCH = "EVENT_PATCH"
    MASTER = "MASTER_SAVE"
    CORRECTION = "CORRECTION_SAVE"


class CompileStatus(str, Enum):
    VALIDATED = "VALIDATED"
    VALID_WITH_UNKNOWN = "VALID_WITH_UNKNOWN"
    HOLD = "HOLD"
    REJECTED = "REJECTED"


@dataclass(frozen=True)
class SourceEvidence:
    ref: str
    owner: str
    route_id: str
    event_id: str
    occurred: bool
    valid: bool
    world_time: str
    facts: tuple[Mapping[str, Any], ...] = ()
    knowledge_edges: tuple[Mapping[str, Any], ...] = ()
    relation_evidence: tuple[Mapping[str, Any], ...] = ()
    invalidated_refs: tuple[str, ...] = ()


@dataclass(frozen=True)
class SaveRequest:
    save_id: str
    route_id: str
    save_type: SaveType
    source_owner: str
    source_refs: tuple[str, ...]
    cutoff_world_time: str
    base_ref: str | None = None
    previous_patch_sequence: int | None = None
    patch_sequence: int | None = None
    explicit_authorization: str | None = None
    unresolved: Mapping[str, Sequence[Any]] | None = None
    negative_continuity: Sequence[Any] = ()


@dataclass(frozen=True)
class CompileResult:
    status: CompileStatus
    artifact: Mapping[str, Any] | None
    reasons: tuple[str, ...]
    artifact_sha256: str | None


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha(value: Any) -> str:
    return hashlib.sha256(_json(value).encode("utf-8")).hexdigest()


def _is_canonical_utc(value: str) -> bool:
    """Accept only fixed-width UTC timestamps: YYYY-MM-DDTHH:MM:SSZ."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


def compile_save(
    request: SaveRequest,
    evidence_records: Sequence[SourceEvidence],
    *,
    invalid_source_refs: Sequence[str] = (),
    superseded_source_refs: Sequence[str] = (),
) -> CompileResult:
    """Validate provenance and compile a typed SAVE candidate.

    world_time and cutoff_world_time must use one canonical, lexically sortable
    clock representation supplied by the source owner. This function never
    parses or guesses clock semantics. Missing or conflicting evidence yields
    HOLD; explicitly invalid/void/superseded inputs are rejected.
    """
    reasons: list[str] = []
    if not request.save_id.strip() or not request.route_id.strip():
        return CompileResult(CompileStatus.REJECTED, None,
                             ("SAVE_ID_AND_ROUTE_REQUIRED",), None)
    if not request.source_owner.strip():
        return CompileResult(CompileStatus.HOLD, None,
                             ("SOURCE_OWNER_UNKNOWN",), None)
    if not request.cutoff_world_time.strip():
        return CompileResult(CompileStatus.HOLD, None,
                             ("CUTOFF_WORLD_TIME_UNKNOWN",), None)
    if not _is_canonical_utc(request.cutoff_world_time):
        return CompileResult(CompileStatus.HOLD, None,
                             ("CUTOFF_WORLD_TIME_NOT_CANONICAL_UTC",), None)
    if not request.source_refs:
        return CompileResult(CompileStatus.HOLD, None,
                             ("NO_AUTHORITATIVE_SOURCE_REFS",), None)
    if len(set(request.source_refs)) != len(request.source_refs):
        return CompileResult(CompileStatus.REJECTED, None,
                             ("DUPLICATE_SOURCE_REFS",), None)

    by_ref = {record.ref: record for record in evidence_records}
    missing = [ref for ref in request.source_refs if ref not in by_ref]
    if missing:
        reasons.extend(f"SOURCE_NOT_FOUND:{ref}" for ref in missing)
    invalid = set(invalid_source_refs) | set(superseded_source_refs)
    forbidden = [ref for ref in request.source_refs if ref in invalid]
    if forbidden:
        return CompileResult(
            CompileStatus.REJECTED, None,
            tuple(f"INVALID_OR_SUPERSEDED_SOURCE:{ref}" for ref in forbidden), None
        )
    if missing:
        return CompileResult(CompileStatus.HOLD, None, tuple(reasons), None)

    records = [by_ref[ref] for ref in request.source_refs]
    selected_refs = set(request.source_refs)
    invalidated_selected = sorted({
        invalidated_ref
        for record in records
        for invalidated_ref in record.invalidated_refs
        if invalidated_ref in selected_refs
    })
    if invalidated_selected:
        return CompileResult(
            CompileStatus.REJECTED, None,
            tuple(f"SOURCE_INVALIDATED_BY_SELECTED_EVIDENCE:{ref}"
                  for ref in invalidated_selected), None
        )
    for record in records:
        if not all((record.ref.strip(), record.owner.strip(),
                    record.route_id.strip(), record.event_id.strip(),
                    record.world_time.strip())):
            reasons.append(f"SOURCE_IDENTITY_OR_TIME_INCOMPLETE:{record.ref or '<empty-ref>'}")
        if not record.valid:
            reasons.append(f"SOURCE_NOT_VALID:{record.ref}")
        if record.owner != request.source_owner:
            reasons.append(f"SOURCE_OWNER_MISMATCH:{record.ref}")
        if record.route_id != request.route_id:
            reasons.append(f"ROUTE_ISOLATION_MISMATCH:{record.ref}")
        if not record.occurred:
            reasons.append(f"EVENT_NOT_ESTABLISHED:{record.ref}")
        if not _is_canonical_utc(record.world_time):
            reasons.append(f"SOURCE_WORLD_TIME_NOT_CANONICAL_UTC:{record.ref}")
        elif record.world_time > request.cutoff_world_time:
            reasons.append(f"FORWARD_CUTOFF_CONTAMINATION:{record.ref}")
    if reasons:
        return CompileResult(CompileStatus.HOLD, None, tuple(reasons), None)

    facts: list[Mapping[str, Any]] = []
    knowledge: list[Mapping[str, Any]] = []
    relations: list[Mapping[str, Any]] = []
    for record in records:
        facts.extend(dict(x, source_ref=record.ref, source_event_id=record.event_id)
                     for x in record.facts)
        knowledge.extend(dict(x, source_ref=record.ref, source_event_id=record.event_id)
                         for x in record.knowledge_edges)
        relations.extend(dict(x, source_ref=record.ref, source_event_id=record.event_id)
                         for x in record.relation_evidence)

    # Knowledge edges require an explicit holder and source event; no global
    # omniscient knowledge projection is allowed.
    for edge in knowledge:
        if not edge.get("known_by") or not edge.get("knowledge_source"):
            return CompileResult(CompileStatus.HOLD, None,
                                 ("KNOWLEDGE_PROVENANCE_INCOMPLETE",), None)

    unresolved = {
        key: list((request.unresolved or {}).get(key, ()))
        for key in ("unknown", "pending", "disputed", "waiting")
    }
    negative = list(request.negative_continuity)
    if request.save_type is SaveType.PATCH:
        if request.patch_sequence is None or request.patch_sequence < 1:
            return CompileResult(CompileStatus.HOLD, None,
                                 ("PATCH_SEQUENCE_REQUIRED",), None)
        if request.previous_patch_sequence is not None and (
            request.patch_sequence != request.previous_patch_sequence + 1
        ):
            return CompileResult(CompileStatus.HOLD, None,
                                 ("PATCH_ORDER_CONFLICT",), None)
        if not request.base_ref:
            return CompileResult(CompileStatus.HOLD, None,
                                 ("PATCH_BASE_REF_REQUIRED",), None)

    common = {
        "save_id": request.save_id,
        "route_id": request.route_id,
        "save_type": request.save_type.value,
        "source_owner": request.source_owner,
        "source_refs": list(request.source_refs),
        "cutoff_world_time": request.cutoff_world_time,
        "facts": facts,
        "knowledge_edges": knowledge,
        "relation_evidence": relations,
        "unresolved": unresolved,
        "negative_continuity": negative,
        "authorization_ref": request.explicit_authorization,
        "compiler_created_facts": False,
    }
    if request.save_type is SaveType.HOT:
        artifact = {
            **common,
            "record_type": "HOT_RESUME_PACKAGE",
            "current_scene_state": facts,
            "offscreen_material_state": [],
            "open_threads": unresolved,
            "next_resume_boundary": "SOURCE_DEFINED_ONLY",
        }
    elif request.save_type is SaveType.PATCH:
        artifact = {
            **common,
            "record_type": "ORDERED_CANONICAL_EVENT_PATCH",
            "patch_sequence": request.patch_sequence,
            "base_ref": request.base_ref,
            "deltas": {"world": facts, "knowledge": knowledge,
                       "relation_evidence": relations},
            "merge_state": "UNMERGED",
        }
    elif request.save_type is SaveType.MASTER:
        if not request.explicit_authorization:
            return CompileResult(CompileStatus.HOLD, None,
                                 ("MASTER_CONSOLIDATION_AUTHORIZATION_REQUIRED",), None)
        artifact = {
            **common,
            "record_type": "CONSOLIDATED_MASTER_ARCHIVE",
            "master_cutoff_world_time": request.cutoff_world_time,
            "canonical_history": facts,
            "durable_relation_evidence": relations,
            "durable_knowledge_edges": knowledge,
            "newer_overlays": [],
        }
    else:
        if not request.explicit_authorization:
            return CompileResult(CompileStatus.HOLD, None,
                                 ("CORRECTION_AUTHORIZATION_REQUIRED",), None)
        invalidated_refs = sorted({
            ref for record in records for ref in record.invalidated_refs
        })
        if not invalidated_refs:
            return CompileResult(CompileStatus.HOLD, None,
                                 ("CORRECTION_INVALIDATION_TARGET_REQUIRED",), None)
        artifact = {
            **common,
            "record_type": "CORRECTION_AND_INVALIDATION_RECORD",
            "invalidated_source_refs": invalidated_refs,
            "predecessor_refs": list(request.source_refs),
            "rebuild_required": True,
        }

    digest = _sha(artifact)
    artifact = dict(artifact)
    artifact["artifact_sha256"] = digest
    status = CompileStatus.VALID_WITH_UNKNOWN if any(unresolved.values()) or negative else CompileStatus.VALIDATED
    return CompileResult(status, artifact, (), digest)
