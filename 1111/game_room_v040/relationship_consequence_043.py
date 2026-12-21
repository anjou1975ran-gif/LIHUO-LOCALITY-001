"""Actor-owned relationship consequence ledger 043.

Relationship deltas require the actor's own authorized action observation.
Rumors alone are never admissible evidence. Revisions are append-only and
retain confidence/uncertainty rather than asserting objective relationship truth.
"""
from dataclasses import dataclass


class RelationshipConsequenceError043(ValueError):
    pass


@dataclass(frozen=True)
class RelationshipState043:
    actor_id: str
    counterpart_id: str
    familiarity: float
    trust: float
    respect: float
    version_number: int
    basis_observation_id: str
    basis_belief_revision_id: str | None
    confidence: float
    uncertainty_label: str
    interpretation: str
    supersedes_revision_id: str | None
    revision_id: str


class RelationshipConsequenceLedger043:
    def __init__(self, runtime, aftermath_ledger, belief_revision_ledger=None):
        self.runtime=runtime
        self.aftermath=aftermath_ledger
        self.beliefs=belief_revision_ledger
        self._history={}
        self._ids=set()

    def revise(self, *, actor_id, counterpart_id, revision_id,
               basis_observation_id, familiarity_delta, trust_delta,
               respect_delta, confidence, uncertainty_label, interpretation,
               basis_belief_revision_id=None, supersedes_revision_id=None):
        if actor_id not in self.runtime.state or counterpart_id not in self.runtime.state:
            raise RelationshipConsequenceError043("CHARACTER_NOT_IN_WORLD")
        if actor_id==counterpart_id:
            raise RelationshipConsequenceError043("SELF_RELATIONSHIP_NOT_ALLOWED")
        if not revision_id.strip() or revision_id in self._ids:
            raise RelationshipConsequenceError043("REVISION_ID_INVALID_OR_DUPLICATE")
        if not uncertainty_label.strip() or not interpretation.strip():
            raise RelationshipConsequenceError043("INTERPRETATION_AND_UNCERTAINTY_REQUIRED")
        numeric=(familiarity_delta,trust_delta,respect_delta,confidence)
        if any(not isinstance(x,(int,float)) for x in numeric) or not 0<=confidence<=1:
            raise RelationshipConsequenceError043("NUMERIC_INPUT_INVALID")
        observation=next((x for x in self.aftermath.observations_for(actor_id)
                          if x.observation_id==basis_observation_id),None)
        if observation is None:
            raise RelationshipConsequenceError043("BASIS_OBSERVATION_NOT_OWNED")
        counterpart=observation.observed_entity_id
        if counterpart!=counterpart_id:
            raise RelationshipConsequenceError043("OBSERVATION_COUNTERPART_MISMATCH")
        if basis_belief_revision_id is not None:
            if self.beliefs is None:
                raise RelationshipConsequenceError043("BELIEF_LEDGER_NOT_CONFIGURED")
            owned=False
            for rumor_id in {x.rumor_id for x in self.beliefs._all_actor_rumor_keys(actor_id)}:
                owned = owned or any(x.revision_id==basis_belief_revision_id
                                     for x in self.beliefs.history(actor_id,rumor_id))
            if not owned:
                raise RelationshipConsequenceError043("BELIEF_REVISION_NOT_OWNED")

        key=(actor_id,counterpart_id)
        history=self._history.get(key,())
        previous=history[-1] if history else None
        if previous:
            if supersedes_revision_id!=previous.revision_id:
                raise RelationshipConsequenceError043("STALE_RELATIONSHIP_REVISION")
            base=(previous.familiarity,previous.trust,previous.respect)
        else:
            if supersedes_revision_id is not None:
                raise RelationshipConsequenceError043("RELATIONSHIP_HISTORY_MISSING")
            base=(0.5,0.5,0.5)
        values=tuple(round(x+d,6) for x,d in zip(base,(familiarity_delta,trust_delta,respect_delta)))
        if any(not 0<=x<=1 for x in values):
            raise RelationshipConsequenceError043("RELATIONSHIP_SCORE_OUT_OF_RANGE")
        row=RelationshipState043(
            actor_id,counterpart_id,*values,len(history)+1,basis_observation_id,
            basis_belief_revision_id,float(confidence),uncertainty_label,interpretation,
            supersedes_revision_id,revision_id,
        )
        self._history.setdefault(key,[]).append(row)
        self._ids.add(revision_id)
        return row

    def history(self, actor_id, counterpart_id):
        if actor_id not in self.runtime.state:
            raise RelationshipConsequenceError043("ACTOR_NOT_IN_WORLD")
        return tuple(self._history.get((actor_id,counterpart_id),()))
