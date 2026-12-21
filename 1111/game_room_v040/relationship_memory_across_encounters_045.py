"""Cross-encounter, actor-owned relationship memory fixture 045.

A single actor/counterpart relationship carries forward across distinct social
action encounters. Every new delta is grounded in the actor's own observation.
The underlying append-only ledger preserves prior versions and directed-pair
asymmetry.
"""
from relationship_consequence_043 import (
    RelationshipConsequenceLedger043, RelationshipConsequenceError043,
)


class RelationshipMemoryError045(ValueError):
    pass


class RelationshipMemoryAcrossEncounters045:
    def __init__(self, runtime, aftermath_ledger, belief_revision_ledger=None):
        self.runtime=runtime
        self.ledger=RelationshipConsequenceLedger043(
            runtime,aftermath_ledger,belief_revision_ledger
        )
        self._encounters_by_pair={}

    def assess_encounter(self, *, actor_id, counterpart_id, revision_id,
                         observation_id, familiarity_delta=0.0,
                         trust_delta=0.0, respect_delta=0.0,
                         confidence=0.5, uncertainty_label,
                         interpretation, basis_belief_revision_id=None):
        observation=next((x for x in self.ledger.aftermath.observations_for(actor_id)
                          if x.observation_id==observation_id),None)
        if observation is None:
            raise RelationshipMemoryError045("BASIS_OBSERVATION_NOT_OWNED")
        if observation.observed_entity_id != counterpart_id:
            raise RelationshipMemoryError045("OBSERVATION_COUNTERPART_MISMATCH")
        key=(actor_id,counterpart_id)
        used=self._encounters_by_pair.setdefault(key,set())
        if observation.action_id in used:
            raise RelationshipMemoryError045("ENCOUNTER_ALREADY_ASSESSED")
        history=self.ledger.history(actor_id,counterpart_id)
        previous=history[-1] if history else None
        row=self.ledger.revise(
            actor_id=actor_id,counterpart_id=counterpart_id,
            revision_id=revision_id,basis_observation_id=observation_id,
            familiarity_delta=familiarity_delta,trust_delta=trust_delta,
            respect_delta=respect_delta,confidence=confidence,
            uncertainty_label=uncertainty_label,interpretation=interpretation,
            basis_belief_revision_id=basis_belief_revision_id,
            supersedes_revision_id=previous.revision_id if previous else None,
        )
        used.add(observation.action_id)
        return row

    def own_history(self, actor_id, counterpart_id):
        return self.ledger.history(actor_id,counterpart_id)

    def current_state(self, actor_id, counterpart_id):
        history=self.own_history(actor_id,counterpart_id)
        return history[-1] if history else None
