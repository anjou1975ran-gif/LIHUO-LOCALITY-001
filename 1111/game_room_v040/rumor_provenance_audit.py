"""Adversarial audit of rumor provenance, relay continuity, and source authorization.

Missing ancestry is UNKNOWN. Contradictory, cyclic, or unauthorized ancestry is
HOLD. No malformed record is repaired or promoted to an independent source.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ProvenanceStatus(str, Enum):
    VERIFIED = "VERIFIED"
    HOLD = "HOLD"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class ProvenanceAuditResult:
    holder_id: str
    rumor_id: str
    status: ProvenanceStatus
    reasons: tuple[str, ...]
    root_observation_id: str | None
    relay_chain: tuple[str, ...]
    boundary: str


class RumorProvenanceAuditor:
    def __init__(self, runtime, knowledge):
        self._runtime = runtime
        self._knowledge = knowledge

    def _find_rumor(self, holder_id: str, rumor_id: str):
        return next(
            (item for item in self._knowledge.rumors_for(holder_id)
             if item.rumor_id == rumor_id),
            None,
        )

    def _find_root(self, observation_id: str):
        found = []
        for actor_id in self._runtime.state:
            found.extend(
                item for item in self._knowledge.view_for(actor_id)[0]
                if item.observation_id == observation_id
            )
        if len(found) == 0:
            return None
        if len(found) > 1:
            return "DUPLICATE"
        return found[0]

    def audit(self, holder_id: str, rumor_id: str) -> ProvenanceAuditResult:
        if holder_id not in self._runtime.state:
            return self._result(holder_id, rumor_id, ProvenanceStatus.HOLD,
                                ("HOLDER_NOT_IN_WORLD",), None, ())
        rumor = self._find_rumor(holder_id, rumor_id)
        if rumor is None:
            return self._result(holder_id, rumor_id, ProvenanceStatus.UNKNOWN,
                                ("RUMOR_NOT_HELD",), None, ())
        status, reasons, root_id, chain = self._audit_record(
            holder_id, rumor, set()
        )
        return self._result(holder_id, rumor_id, status, reasons, root_id, chain)

    def _audit_record(self, holder_id, rumor, seen):
        if rumor.rumor_id in seen:
            return ProvenanceStatus.HOLD, ("PARENT_RUMOR_CYCLE",), None, rumor.relay_chain
        seen = set(seen)
        seen.add(rumor.rumor_id)

        chain = tuple(rumor.relay_chain)
        if not chain:
            return ProvenanceStatus.UNKNOWN, ("RELAY_CHAIN_MISSING",), None, chain
        if len(chain) < 2 or len(set(chain)) != len(chain):
            return ProvenanceStatus.HOLD, ("RELAY_CHAIN_INVALID_OR_CYCLIC",), None, chain
        if chain[-1] != holder_id or rumor.recipient_id != holder_id:
            return ProvenanceStatus.HOLD, ("RELAY_RECIPIENT_MISMATCH",), None, chain
        if rumor.relay_actor_id != chain[-2]:
            return ProvenanceStatus.HOLD, ("IMMEDIATE_RELAY_ACTOR_MISMATCH",), None, chain
        if rumor.hop_count != len(chain) - 1:
            return ProvenanceStatus.HOLD, ("HOP_COUNT_MISMATCH",), None, chain
        if len(rumor.transformation_chain) != rumor.hop_count:
            return ProvenanceStatus.HOLD, ("TRANSFORMATION_CHAIN_LENGTH_MISMATCH",), None, chain
        if not rumor.transformation_chain or rumor.transformation_chain[-1] != rumor.transformation:
            return ProvenanceStatus.HOLD, ("FINAL_TRANSFORMATION_MISMATCH",), None, chain

        root = self._find_root(rumor.parent_observation_id)
        if root is None:
            return ProvenanceStatus.UNKNOWN, ("ROOT_OBSERVATION_MISSING",), rumor.parent_observation_id, chain
        if root == "DUPLICATE":
            return ProvenanceStatus.HOLD, ("ROOT_OBSERVATION_NOT_UNIQUE",), rumor.parent_observation_id, chain
        if root.actor_id != chain[0]:
            return ProvenanceStatus.HOLD, ("ROOT_ACTOR_RELAY_CHAIN_MISMATCH",), root.observation_id, chain
        if root.source_event_id != rumor.original_source_event_id:
            return ProvenanceStatus.HOLD, ("ROOT_SOURCE_EVENT_MISMATCH",), root.observation_id, chain
        if root.fact_id != rumor.fact_id:
            return ProvenanceStatus.HOLD, ("ROOT_FACT_ID_MISMATCH",), root.observation_id, chain

        for relay, recipient in zip(chain, chain[1:]):
            try:
                allowed = self._knowledge.relay_is_authorized(
                    rumor.original_source_event_id, relay, recipient
                )
            except Exception:
                return ProvenanceStatus.UNKNOWN, ("SOURCE_POLICY_UNAVAILABLE",), root.observation_id, chain
            if not allowed:
                return ProvenanceStatus.HOLD, ("RELAY_EDGE_NOT_AUTHORIZED",), root.observation_id, chain

        if rumor.parent_rumor_id is None:
            if rumor.hop_count != 1 or len(chain) != 2:
                return ProvenanceStatus.HOLD, ("ROOT_RUMOR_PARENT_MISSING",), root.observation_id, chain
            if root.actor_id != rumor.relay_actor_id:
                return ProvenanceStatus.HOLD, ("ROOT_RELAY_ACTOR_MISMATCH",), root.observation_id, chain
            return ProvenanceStatus.VERIFIED, (), root.observation_id, chain

        parent_holder = chain[-2]
        parent = self._find_rumor(parent_holder, rumor.parent_rumor_id)
        if parent is None:
            return ProvenanceStatus.HOLD, ("PARENT_RUMOR_NOT_FOUND_AT_PREVIOUS_HOP",), root.observation_id, chain
        if parent.relay_chain != chain[:-1]:
            return ProvenanceStatus.HOLD, ("PARENT_RELAY_CHAIN_DISCONTINUITY",), root.observation_id, chain
        if parent.parent_observation_id != rumor.parent_observation_id:
            return ProvenanceStatus.HOLD, ("PARENT_ROOT_OBSERVATION_MISMATCH",), root.observation_id, chain
        if parent.original_source_event_id != rumor.original_source_event_id or parent.fact_id != rumor.fact_id:
            return ProvenanceStatus.HOLD, ("PARENT_SOURCE_OR_FACT_MISMATCH",), root.observation_id, chain
        if rumor.transformation_chain[:-1] != parent.transformation_chain:
            return ProvenanceStatus.HOLD, ("TRANSFORMATION_HISTORY_DISCONTINUITY",), root.observation_id, chain

        parent_status, parent_reasons, _, _ = self._audit_record(
            parent_holder, parent, seen
        )
        if parent_status is not ProvenanceStatus.VERIFIED:
            return parent_status, ("PARENT_PROVENANCE_INVALID",) + parent_reasons, root.observation_id, chain
        return ProvenanceStatus.VERIFIED, (), root.observation_id, chain

    @staticmethod
    def _result(holder, rumor_id, status, reasons, root_id, chain):
        return ProvenanceAuditResult(
            holder_id=holder,
            rumor_id=rumor_id,
            status=status,
            reasons=tuple(reasons),
            root_observation_id=root_id,
            relay_chain=tuple(chain),
            boundary=(
                "Audit only. Missing ancestry stays UNKNOWN; contradictory or "
                "unauthorized ancestry stays HOLD. No repair, promotion, or mutation."
            ),
        )
