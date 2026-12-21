"""Conservative natural-language proposition extraction boundary 049.

An upstream human/LLM may propose structured candidates, but this adapter
validates provenance within the utterance, ambiguity and confidence before
handing anything to the 048 evidence auditor. It does not decide truth, write
memory, or mutate World Runtime.
"""
from dataclasses import dataclass


class PropositionExtractionError049(ValueError):
    pass


@dataclass(frozen=True)
class ExtractionCandidate049:
    candidate_id: str
    source_text: str
    start: int
    end: int
    proposition_key: str
    asserted_value: str
    confidence: float
    ambiguous: bool = False
    ambiguity_reason: str | None = None


@dataclass(frozen=True)
class ExtractionReview049:
    candidate_id: str
    source_text: str
    proposition_key: str | None
    asserted_value: str | None
    confidence: float
    status: str
    hold_reason: str | None
    source_span: tuple[int, int] | None


@dataclass(frozen=True)
class ExtractionBatch049:
    actor_id: str
    counterpart_id: str
    utterance: str
    reviews: tuple[ExtractionReview049, ...]
    world_version_at_extraction: int
    write_performed: bool


class PropositionExtractionBoundary049:
    def __init__(self, runtime, auditor, *, minimum_confidence=0.8):
        if not isinstance(minimum_confidence,(int,float)) or not 0<=minimum_confidence<=1:
            raise PropositionExtractionError049("MINIMUM_CONFIDENCE_OUT_OF_RANGE")
        self.runtime=runtime
        self.auditor=auditor
        self.minimum_confidence=float(minimum_confidence)

    def review(self, *, actor_id, counterpart_id, utterance, candidates):
        if actor_id not in self.runtime.state:
            raise PropositionExtractionError049("ACTOR_NOT_IN_WORLD")
        if counterpart_id not in self.runtime.state:
            raise PropositionExtractionError049("COUNTERPART_NOT_IN_WORLD")
        if actor_id==counterpart_id:
            raise PropositionExtractionError049("SELF_EXTRACTION_NOT_ALLOWED")
        if not isinstance(utterance,str) or not utterance.strip():
            raise PropositionExtractionError049("UTTERANCE_EMPTY")
        seen=set()
        reviews=[]
        for item in candidates:
            if not isinstance(item,ExtractionCandidate049):
                raise PropositionExtractionError049("CANDIDATE_TYPE_INVALID")
            if not item.candidate_id.strip() or item.candidate_id in seen:
                raise PropositionExtractionError049("CANDIDATE_ID_INVALID_OR_DUPLICATE")
            seen.add(item.candidate_id)
            if not isinstance(item.confidence,(int,float)) or not 0<=item.confidence<=1:
                raise PropositionExtractionError049("CANDIDATE_CONFIDENCE_OUT_OF_RANGE")
            reason=None
            span=None
            if not isinstance(item.start,int) or not isinstance(item.end,int) or item.start<0 or item.end<=item.start or item.end>len(utterance):
                reason="SOURCE_SPAN_INVALID"
            else:
                span=(item.start,item.end)
                if utterance[item.start:item.end] != item.source_text:
                    reason="SOURCE_SPAN_DOES_NOT_MATCH_UTTERANCE"
            if reason is None and (not item.proposition_key.strip() or not item.asserted_value.strip()):
                reason="PROPOSITION_INCOMPLETE"
            if reason is None and item.ambiguous:
                reason=item.ambiguity_reason or "AMBIGUOUS_LANGUAGE"
            if reason is None and item.confidence < self.minimum_confidence:
                reason="EXTRACTION_CONFIDENCE_BELOW_THRESHOLD"
            if reason is None:
                status="READY_FOR_EVIDENCE_AUDIT"
            else:
                status="HOLD_FOR_CLARIFICATION"
            reviews.append(ExtractionReview049(
                candidate_id=item.candidate_id,source_text=item.source_text,
                proposition_key=item.proposition_key or None,
                asserted_value=item.asserted_value or None,
                confidence=float(item.confidence),status=status,
                hold_reason=reason,source_span=span,
            ))
        return ExtractionBatch049(
            actor_id=actor_id,counterpart_id=counterpart_id,utterance=utterance,
            reviews=tuple(reviews),world_version_at_extraction=self.runtime.version,
            write_performed=False,
        )

    def audit_ready(self, *, batch, packet, evidence_positions):
        if batch.actor_id!=packet.actor_id or batch.counterpart_id!=packet.counterpart_id:
            raise PropositionExtractionError049("BATCH_PACKET_SCOPE_MISMATCH")
        if batch.world_version_at_extraction!=self.runtime.version:
            raise PropositionExtractionError049("WORLD_VERSION_CHANGED_REQUIRES_REVIEW")
        from dialogue_claim_audit_048 import ProposedDialogueClaim048
        ready=tuple(
            ProposedDialogueClaim048(
                claim_id=row.candidate_id,text=row.source_text,
                proposition_key=row.proposition_key,asserted_value=row.asserted_value,
            )
            for row in batch.reviews if row.status=="READY_FOR_EVIDENCE_AUDIT"
        )
        return self.auditor.audit(
            packet=packet,proposed_claims=ready,evidence_positions=evidence_positions
        )
