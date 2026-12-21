"""Reciprocal relationship asymmetry fixture 044.

One shared banquet event pair may produce separate relationship assessments.
Each assessment remains keyed by the observing actor and their counterpart.
"""
from relationship_consequence_043 import (
    RelationshipConsequenceLedger043, RelationshipConsequenceError043,
)


class ReciprocalRelationshipFixture044:
    def __init__(self, runtime, aftermath_ledger):
        self.ledger=RelationshipConsequenceLedger043(runtime,aftermath_ledger)

    def assess(self, *, actor_id, counterpart_id, revision_id,
               observation_id, trust_delta, respect_delta,
               familiarity_delta=0.0, confidence=.5, uncertainty="limited view",
               interpretation=""):
        return self.ledger.revise(
            actor_id=actor_id,counterpart_id=counterpart_id,revision_id=revision_id,
            basis_observation_id=observation_id,
            familiarity_delta=familiarity_delta,trust_delta=trust_delta,
            respect_delta=respect_delta,confidence=confidence,
            uncertainty_label=uncertainty,interpretation=interpretation,
        )

    def own_history(self, actor_id, counterpart_id):
        return self.ledger.history(actor_id,counterpart_id)
