"""Consumer-side contract checks for 050 dispositions entering native 051.

This module does not implement or impersonate the missing 050 producer. It
validates only the fields that the checked-in 051 assembler consumes.
"""
from __future__ import annotations

from typing import Any, Tuple

SUPPORTED_ACCEPTED = "SUPPORTED_ACCEPTED"


def validate_disposition_for_051(disposition: Any) -> Tuple[str, ...]:
    errors = []
    actor_id = getattr(disposition, "actor_id", None)
    counterpart_id = getattr(disposition, "counterpart_id", None)
    utterance = getattr(disposition, "original_utterance", None)
    clauses = getattr(disposition, "clauses", None)

    if not isinstance(actor_id, str) or not actor_id.strip():
        errors.append("DISPOSITION_ACTOR_ID_INVALID")
    if not isinstance(counterpart_id, str) or not counterpart_id.strip():
        errors.append("DISPOSITION_COUNTERPART_ID_INVALID")
    if isinstance(actor_id, str) and isinstance(counterpart_id, str) and actor_id == counterpart_id:
        errors.append("DISPOSITION_SELF_DIALOGUE_NOT_ALLOWED")
    if not isinstance(utterance, str) or not utterance.strip():
        errors.append("DISPOSITION_ORIGINAL_UTTERANCE_INVALID")
    if not isinstance(clauses, (tuple, list)):
        errors.append("DISPOSITION_CLAUSES_NOT_SEQUENCE")
        return tuple(errors)

    seen_ids = set()
    for index, clause in enumerate(clauses):
        candidate_id = getattr(clause, "candidate_id", None)
        source_text = getattr(clause, "source_text", None)
        status = getattr(clause, "status", None)
        source_ids = getattr(clause, "accepted_source_ids", None)

        if not isinstance(candidate_id, str) or not candidate_id.strip():
            errors.append(f"CLAUSE_{index}_CANDIDATE_ID_INVALID")
        elif candidate_id in seen_ids:
            errors.append(f"CLAUSE_{index}_CANDIDATE_ID_DUPLICATE")
        else:
            seen_ids.add(candidate_id)

        if not isinstance(source_text, str) or not source_text.strip():
            errors.append(f"CLAUSE_{index}_SOURCE_TEXT_INVALID")
        if not isinstance(status, str) or not status.strip():
            errors.append(f"CLAUSE_{index}_STATUS_INVALID")

        if status == SUPPORTED_ACCEPTED:
            if not isinstance(source_ids, (tuple, list)) or not source_ids:
                errors.append(f"CLAUSE_{index}_ACCEPTED_PROVENANCE_MISSING")
            elif any(not isinstance(source_id, str) or not source_id.strip()
                     for source_id in source_ids):
                errors.append(f"CLAUSE_{index}_ACCEPTED_PROVENANCE_INVALID")

    return tuple(errors)
