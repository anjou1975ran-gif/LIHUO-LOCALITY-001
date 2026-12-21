"""Banquet scene information-flow fixture 040.

This fixture makes public and private scene facts explicit, then observes them
through the existing CharacterKnowledgeLedger. It does not copy hidden facts
into character views and does not treat rumors as verified observations.
"""
from dataclasses import dataclass

from character_knowledge import (
    CharacterKnowledgeLedger, FactSourcePolicy, KnowledgeError, Visibility,
)


@dataclass(frozen=True)
class BanquetFact040:
    fact_id: str
    source_event_id: str
    canonical_claim: str
    visibility: Visibility
    authorized_observers: tuple[str, ...]
    authorized_relays: tuple[tuple[str, str], ...] = ()


class BanquetInformationFlow040:
    def __init__(self, runtime, facts: tuple[BanquetFact040, ...]):
        policies = tuple(FactSourcePolicy(
            source_event_id=f.source_event_id,
            fact_id=f.fact_id,
            canonical_claim=f.canonical_claim,
            visibility=f.visibility,
            authorized_observers=f.authorized_observers,
            authorized_relays=f.authorized_relays,
        ) for f in facts)
        self.runtime = runtime
        self.ledger = CharacterKnowledgeLedger(runtime, policies)
        self.facts = {f.fact_id: f for f in facts}

    def observe_public_scene_fact(self, fact_id: str, actor_ids: tuple[str, ...]):
        fact = self._fact(fact_id)
        if fact.visibility is not Visibility.PUBLIC:
            raise KnowledgeError("FACT_IS_NOT_PUBLIC")
        return tuple(self.ledger.observe(
            actor, fact.source_event_id, fact.fact_id, fact.canonical_claim
        ) for actor in actor_ids)

    def observe_private_scene_fact(self, fact_id: str, actor_id: str):
        fact = self._fact(fact_id)
        if fact.visibility is not Visibility.PRIVATE:
            raise KnowledgeError("FACT_IS_NOT_PRIVATE")
        return self.ledger.observe(
            actor_id, fact.source_event_id, fact.fact_id, fact.canonical_claim
        )

    def relay_exact(self, relay_actor_id: str, recipient_id: str, fact_id: str):
        fact = self._fact(fact_id)
        return self.ledger.relay(
            relay_actor_id, recipient_id, fact_id, fact.canonical_claim,
            transformation="exact",
        )

    def relay_as_rumor(self, relay_actor_id: str, recipient_id: str,
                       fact_id: str, claim: str, uncertainty: str):
        self._fact(fact_id)
        return self.ledger.relay(
            relay_actor_id, recipient_id, fact_id, claim,
            transformation="paraphrase", uncertainty_label=uncertainty,
        )

    def actor_fact_ids(self, actor_id: str) -> tuple[str, ...]:
        observations, _ = self.ledger.view_for(actor_id)
        return tuple(x.fact_id for x in observations)

    def _fact(self, fact_id: str) -> BanquetFact040:
        try:
            return self.facts[fact_id]
        except KeyError as exc:
            raise KnowledgeError("FACT_NOT_IN_BANQUET_FIXTURE") from exc
