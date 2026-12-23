"""DEMO semantic boundary: translator proposes; runtime alone commits.
No provider binding or execution authority is granted here.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class SemanticIntent:
    actor_id: str
    action: str
    target: str
    private_intent: str

def translate_candidate(actor_id, utterance, translator):
    if not isinstance(utterance, str) or not utterance.strip():
        raise ValueError("EMPTY_INPUT")
    # Actor identity is supplied by the session, not by the translator.
    proposal = translator(utterance)
    if type(proposal) is not dict or set(proposal) != {"action", "target", "private_intent"}:
        raise ValueError("INVALID_PROPOSAL_FIELDS")
    if any(type(v) is not str for v in proposal.values()):
        raise ValueError("INVALID_PROPOSAL_TYPE")
    if not proposal["action"].strip():
        raise ValueError("EMPTY_ACTION")
    return SemanticIntent(actor_id, proposal["action"], proposal["target"], proposal["private_intent"])
