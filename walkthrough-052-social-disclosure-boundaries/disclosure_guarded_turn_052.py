"""052 disclosure guard around the native 051 actor-perspective assembler.

The wrapper filters accepted clauses before 051 assembly and requires a final,
serialized authorization check at the actual emission boundary.
"""
from dataclasses import dataclass, replace
from contextlib import nullcontext
import hashlib
from datetime import datetime
from typing import Callable, Mapping, Tuple

from actor_perspective_turn_assembly_051 import ActorPerspectiveTurnAssembler051
from grant_registry_052 import GrantRegistry
from social_disclosure_052 import Decision, DisclosureRequest
from disposition_contract_050_bridge import validate_disposition_for_051


@dataclass(frozen=True)
class PreparedTurn052:
    turn: object
    approved_requests: Tuple[DisclosureRequest, ...]
    approved_texts: Tuple[str, ...]
    held_for_disclosure: Tuple[str, ...]
    dialogue_sha256: str
    runtime_version: int
    runtime_state_hash: str


class DisclosureGuardedTurnAssembler052:
    def __init__(self, runtime, registry: GrantRegistry):
        self.runtime = runtime
        self.registry = registry
        self.assembler_051 = ActorPerspectiveTurnAssembler051(runtime)

    def prepare(self, *, disposition, voice, relationship,
                disclosure_requests: Mapping[str, DisclosureRequest]) -> PreparedTurn052:
        contract_errors = validate_disposition_for_051(disposition)
        if contract_errors:
            raise ValueError("050_TO_051_DISPOSITION_CONTRACT_INVALID:" + "|".join(contract_errors))
        before_version = self.runtime.version
        before_hash = self.runtime.state_hash
        safe_clauses = []
        approved_requests = []
        approved_texts = []
        held_ids = []

        for clause in disposition.clauses:
            if clause.status != "SUPPORTED_ACCEPTED":
                safe_clauses.append(clause)
                continue

            request = disclosure_requests.get(clause.candidate_id)
            reason = "DISCLOSURE_AUTHORIZATION_MISSING"
            allowed = False
            if request is not None:
                if request.scene.runtime_id != self.runtime.world_id:
                    reason = "DISCLOSURE_RUNTIME_ID_MISMATCH"
                elif not request.scene.audience_ids.issubset(self.runtime.state.keys()):
                    reason = "SCENE_AUDIENCE_NOT_IN_RUNTIME"
                elif request.speaker_id != disposition.actor_id:
                    reason = "DISCLOSURE_SPEAKER_SCOPE_MISMATCH"
                elif disposition.counterpart_id not in request.intended_recipients:
                    reason = "DISCLOSURE_ADDRESSEE_NOT_AUTHORIZED"
                else:
                    result = self.registry.evaluate(request)
                    reason = result.reason_code
                    allowed = (
                        result.decision is Decision.ALLOW
                        and result.speakable_text == clause.source_text
                    )
                    if result.decision is Decision.ALLOW and not allowed:
                        reason = "DISCLOSURE_TEXT_NOT_EXACTLY_AUTHORIZED"

            if allowed:
                safe_clauses.append(clause)
                approved_requests.append(request)
                approved_texts.append(clause.source_text)
            else:
                # Do not echo a potentially sensitive clause into a clarification.
                safe_clauses.append(replace(
                    clause,
                    source_text="這部分",
                    status="HOLD_FOR_CLARIFICATION",
                    accepted_source_ids=(),
                    hold_reason=reason,
                    clarification_prompt="這部分我不方便在這個場合談。",
                ))
                held_ids.append(clause.candidate_id)

        safe_disposition = replace(disposition, clauses=tuple(safe_clauses))
        turn = self.assembler_051.assemble(
            disposition=safe_disposition, voice=voice, relationship=relationship
        )
        if self.runtime.version != before_version or self.runtime.state_hash != before_hash:
            raise RuntimeError("RUNTIME_CHANGED_DURING_DISCLOSURE_PREPARE")
        return PreparedTurn052(
            turn=turn,
            approved_requests=tuple(approved_requests),
            approved_texts=tuple(approved_texts),
            held_for_disclosure=tuple(held_ids),
            dialogue_sha256=hashlib.sha256(turn.text.encode("utf-8")).hexdigest(),
            runtime_version=before_version,
            runtime_state_hash=before_hash,
        )

    def emit(self, prepared: PreparedTurn052, *, emission_time: datetime,
             sink: Callable[[str], object]) -> Tuple[bool, Tuple[str, ...]]:
        if not emission_time.tzinfo or emission_time.utcoffset() is None:
            return False, ("EMISSION_TIME_NOT_TIMEZONE_AWARE",)
        runtime_guard = getattr(self.runtime, "emission_guard", None)
        if callable(runtime_guard):
            guard = runtime_guard(prepared.runtime_version, prepared.runtime_state_hash)
        else:
            guard = nullcontext(
                self.runtime.version == prepared.runtime_version
                and self.runtime.state_hash == prepared.runtime_state_hash
            )
        # Keep the Runtime commit lock through registry revalidation and sink.
        with guard as runtime_valid:
            if not runtime_valid:
                return False, ("RUNTIME_CHANGED_AFTER_PREPARE",)
            current_digest = hashlib.sha256(prepared.turn.text.encode("utf-8")).hexdigest()
            if current_digest != prepared.dialogue_sha256:
                return False, ("PREPARED_DIALOGUE_TAMPERED",)
            live_requests = tuple(
                replace(request, now=emission_time)
                for request in prepared.approved_requests
            )
            if not live_requests:
                sink(prepared.turn.text)
                return True, ()
            return self.registry.emit_if_authorized(
                live_requests, prepared.approved_texts, prepared.turn.text, sink
            )
