"""Multi-claim dialogue orchestration with partial HOLD 050.

This composes the 049 extraction boundary and 048 evidence audit. It does not
parse natural language itself, generate free-form dialogue, or mutate Runtime.
Only independently audited supported clauses enter the accepted response.
"""
from dataclasses import dataclass


class MultiClaimOrchestrationError050(ValueError):
    pass


@dataclass(frozen=True)
class ClauseDisposition050:
    candidate_id: str
    source_text: str
    status: str
    source_span: tuple[int, int] | None
    accepted_source_ids: tuple[str, ...]
    hold_reason: str | None
    clarification_prompt: str | None


@dataclass(frozen=True)
class MultiClaimDialogueResult050:
    actor_id: str
    counterpart_id: str
    original_utterance: str
    clauses: tuple[ClauseDisposition050, ...]
    accepted_response: str
    held_clauses: tuple[str, ...]
    world_version: int
    write_performed: bool


class MultiClaimDialogueOrchestrator050:
    def __init__(self, runtime, extraction_boundary, claim_auditor):
        self.runtime=runtime
        self.extraction_boundary=extraction_boundary
        self.claim_auditor=claim_auditor

    def process(self, *, actor_id, counterpart_id, utterance, candidates,
                packet, evidence_positions):
        if actor_id!=packet.actor_id or counterpart_id!=packet.counterpart_id:
            raise MultiClaimOrchestrationError050("PACKET_SCOPE_MISMATCH")
        before=(self.runtime.version,tuple(self.runtime.events),self.runtime.state_hash)
        batch=self.extraction_boundary.review(
            actor_id=actor_id,counterpart_id=counterpart_id,
            utterance=utterance,candidates=candidates,
        )
        audit=self.extraction_boundary.audit_ready(
            batch=batch,packet=packet,evidence_positions=evidence_positions
        )
        audited={row.claim_id:row for row in audit.results}
        dispositions=[]
        for extracted in batch.reviews:
            if extracted.status=="HOLD_FOR_CLARIFICATION":
                dispositions.append(ClauseDisposition050(
                    candidate_id=extracted.candidate_id,source_text=extracted.source_text,
                    status="HOLD_FOR_CLARIFICATION",source_span=extracted.source_span,
                    accepted_source_ids=(),hold_reason=extracted.hold_reason,
                    clarification_prompt="這部分我還不能確認，我們先把它單獨核對一下。",
                ))
                continue
            result=audited.get(extracted.candidate_id)
            if result is None:
                raise MultiClaimOrchestrationError050("AUDIT_RESULT_MISSING")
            dispositions.append(ClauseDisposition050(
                candidate_id=extracted.candidate_id,source_text=extracted.source_text,
                status=result.status,source_span=extracted.source_span,
                accepted_source_ids=result.accepted_source_ids,
                hold_reason=result.rejected_reason,
                clarification_prompt=result.clarification_prompt,
            ))
        accepted=[x.source_text for x in dispositions if x.status=="SUPPORTED_ACCEPTED"]
        held=[x.source_text for x in dispositions if x.status!="SUPPORTED_ACCEPTED"]
        if accepted:
            response="；".join(accepted)
            if held:
                response += "。另外，有些細節我還不能確認，我們可以再逐項核對。"
        else:
            response="目前沒有足夠證據可以確認這些內容，我們先逐項核對。"
        after=(self.runtime.version,tuple(self.runtime.events),self.runtime.state_hash)
        if before!=after:
            raise MultiClaimOrchestrationError050("READ_ONLY_INVARIANT_BROKEN")
        return MultiClaimDialogueResult050(
            actor_id=actor_id,counterpart_id=counterpart_id,
            original_utterance=batch.utterance,clauses=tuple(dispositions),
            accepted_response=response,held_clauses=tuple(held),
            world_version=batch.world_version_at_extraction,
            write_performed=False,
        )
