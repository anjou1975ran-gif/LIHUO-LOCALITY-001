"""Read-only dialogue claim audit and contradiction handling 048.

The caller must supply structured proposition positions tied to memory source
IDs. This module does not infer propositions from prose. Conflicts are retained
rather than resolved by confidence ranking or majority vote.
"""
from dataclasses import dataclass


class DialogueClaimAuditError048(ValueError):
    pass


@dataclass(frozen=True)
class EvidencePosition048:
    source_id: str
    proposition_key: str
    value: str
    actor_id: str
    counterpart_id: str


@dataclass(frozen=True)
class ProposedDialogueClaim048:
    claim_id: str
    text: str
    proposition_key: str
    asserted_value: str


@dataclass(frozen=True)
class ClaimAuditResult048:
    claim_id: str
    status: str
    text: str
    accepted_source_ids: tuple[str, ...]
    conflicting_positions: tuple[EvidencePosition048, ...]
    rejected_reason: str | None
    clarification_prompt: str | None


@dataclass(frozen=True)
class DialogueAuditReport048:
    actor_id: str
    counterpart_id: str
    results: tuple[ClaimAuditResult048, ...]
    packet_source_ids: tuple[str, ...]
    world_version_at_audit: int
    read_only: bool


class DialogueClaimAuditor048:
    def __init__(self, runtime):
        self.runtime=runtime

    def audit(self, *, packet, proposed_claims, evidence_positions):
        if packet.actor_id not in self.runtime.state:
            raise DialogueClaimAuditError048("ACTOR_NOT_IN_WORLD")
        if packet.counterpart_id not in self.runtime.state:
            raise DialogueClaimAuditError048("COUNTERPART_NOT_IN_WORLD")
        if packet.actor_id==packet.counterpart_id:
            raise DialogueClaimAuditError048("SELF_AUDIT_NOT_ALLOWED")
        allowed={x.source_id:x for x in packet.claims}
        for source_id,claim in allowed.items():
            if not source_id or claim.source_id!=source_id:
                raise DialogueClaimAuditError048("PACKET_SOURCE_INVALID")
        positions=tuple(evidence_positions)
        for pos in positions:
            if not isinstance(pos,EvidencePosition048):
                raise DialogueClaimAuditError048("EVIDENCE_POSITION_TYPE_INVALID")
            if pos.actor_id!=packet.actor_id or pos.counterpart_id!=packet.counterpart_id:
                raise DialogueClaimAuditError048("EVIDENCE_POSITION_SCOPE_MISMATCH")
            if pos.source_id not in allowed:
                raise DialogueClaimAuditError048("EVIDENCE_SOURCE_NOT_IN_PACKET")
            if not pos.proposition_key.strip() or not pos.value.strip():
                raise DialogueClaimAuditError048("EVIDENCE_POSITION_EMPTY")
        results=[]
        seen=set()
        for claim in proposed_claims:
            if not isinstance(claim,ProposedDialogueClaim048):
                raise DialogueClaimAuditError048("PROPOSED_CLAIM_TYPE_INVALID")
            if not claim.claim_id.strip() or claim.claim_id in seen:
                raise DialogueClaimAuditError048("CLAIM_ID_INVALID_OR_DUPLICATE")
            seen.add(claim.claim_id)
            if not claim.text.strip() or not claim.proposition_key.strip() or not claim.asserted_value.strip():
                raise DialogueClaimAuditError048("PROPOSED_CLAIM_EMPTY")
            matching=[x for x in positions if x.proposition_key==claim.proposition_key]
            values={x.value for x in matching}
            if len(values)>1:
                results.append(ClaimAuditResult048(
                    claim_id=claim.claim_id,status="CONFLICT_REQUIRES_CLARIFICATION",
                    text=claim.text,accepted_source_ids=(),
                    conflicting_positions=tuple(matching),
                    rejected_reason="CONTRADICTORY_ACTOR_OWNED_EVIDENCE",
                    clarification_prompt="我記得的版本不太一致，你能再確認一下當時實際怎麼說的嗎？",
                ))
            elif not matching:
                results.append(ClaimAuditResult048(
                    claim_id=claim.claim_id,status="UNSUPPORTED_REJECTED",
                    text=claim.text,accepted_source_ids=(),conflicting_positions=(),
                    rejected_reason="NO_PACKET_EVIDENCE_FOR_PROPOSITION",
                    clarification_prompt="這件事我沒有足夠的記憶可以確認，你能再說明一下嗎？",
                ))
            elif values!={claim.asserted_value}:
                results.append(ClaimAuditResult048(
                    claim_id=claim.claim_id,status="CONTRADICTED_REJECTED",
                    text=claim.text,accepted_source_ids=(),
                    conflicting_positions=tuple(matching),
                    rejected_reason="PROPOSED_VALUE_CONTRADICTS_PACKET_EVIDENCE",
                    clarification_prompt="我記得的情況和你說的不太一樣，我們要不要再核對一下？",
                ))
            else:
                results.append(ClaimAuditResult048(
                    claim_id=claim.claim_id,status="SUPPORTED_ACCEPTED",
                    text=claim.text,
                    accepted_source_ids=tuple(x.source_id for x in matching),
                    conflicting_positions=(),rejected_reason=None,
                    clarification_prompt=None,
                ))
        return DialogueAuditReport048(
            actor_id=packet.actor_id,counterpart_id=packet.counterpart_id,
            results=tuple(results),packet_source_ids=tuple(allowed),
            world_version_at_audit=self.runtime.version,read_only=True,
        )
