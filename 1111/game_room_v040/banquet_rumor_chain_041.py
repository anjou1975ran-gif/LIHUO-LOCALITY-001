"""Rumor propagation and correction fixture 041.

All rumor and notice records remain separate from verified observations and
World Runtime events. This module exposes a small multi-hop banquet scenario.
"""
from dataclasses import dataclass

from character_knowledge import (
    CharacterKnowledgeLedger, FactSourcePolicy, KnowledgeError,
    RumorNoticeType, Visibility,
)


@dataclass(frozen=True)
class RumorSource041:
    source_event_id: str
    fact_id: str
    canonical_claim: str
    authorized_observers: tuple[str, ...]
    authorized_relays: tuple[tuple[str, str], ...]


class BanquetRumorChain041:
    def __init__(self, runtime, source: RumorSource041):
        self.runtime = runtime
        self.source = source
        self.ledger = CharacterKnowledgeLedger(runtime, (
            FactSourcePolicy(
                source_event_id=source.source_event_id,
                fact_id=source.fact_id,
                canonical_claim=source.canonical_claim,
                visibility=Visibility.PRIVATE,
                authorized_observers=source.authorized_observers,
                authorized_relays=source.authorized_relays,
            ),
        ))

    def observe_source(self, actor_id: str):
        return self.ledger.observe(
            actor_id, self.source.source_event_id,
            self.source.fact_id, self.source.canonical_claim,
        )

    def start_rumor(self, relay_actor_id: str, recipient_id: str,
                    claim: str, uncertainty: str):
        return self.ledger.relay(
            relay_actor_id, recipient_id, self.source.fact_id, claim,
            transformation="paraphrase", uncertainty_label=uncertainty,
        )

    def forward_rumor(self, relay_actor_id: str, recipient_id: str,
                      rumor_id: str):
        rumor = next((x for x in self.ledger.rumors_for(relay_actor_id)
                      if x.rumor_id == rumor_id), None)
        if rumor is None:
            raise KnowledgeError("RUMOR_NOT_RECEIVED_BY_RELAY_ACTOR")
        return self.ledger.relay_rumor(
            relay_actor_id, recipient_id, rumor_id,
            rumor.transmitted_claim, transformation="exact",
            uncertainty_label=rumor.uncertainty_label,
        )

    def correct_rumor(self, issuer_id: str, recipient_id: str,
                      rumor_id: str, corrected_claim: str, explanation: str):
        return self.ledger.issue_rumor_notice(
            issuer_id, recipient_id, rumor_id, RumorNoticeType.CORRECT,
            explanation, corrected_claim=corrected_claim,
        )

    def retract_rumor(self, issuer_id: str, recipient_id: str,
                      rumor_id: str, explanation: str):
        return self.ledger.issue_rumor_notice(
            issuer_id, recipient_id, rumor_id, RumorNoticeType.RETRACT,
            explanation,
        )

    def forward_notice(self, relay_actor_id: str, recipient_id: str,
                       notice_id: str, child_rumor_id: str):
        return self.ledger.forward_rumor_notice(
            relay_actor_id, recipient_id, notice_id, child_rumor_id,
        )
