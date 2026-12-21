"""Actor-owned selective contextual memory recall 046.

Retrieval is scoped to one actor and one counterpart. It searches only that
actor's observations and directed relationship history. Keyword matching is
deterministic lexical overlap, not semantic inference or a truth oracle.
"""
from dataclasses import dataclass
import re


class SelectiveRecallError046(ValueError):
    pass


@dataclass(frozen=True)
class RecallItem046:
    source_id: str
    source_kind: str
    actor_id: str
    counterpart_id: str
    action_id: str
    recorded_at_world_version: int
    confidence: float
    uncertainty_label: str
    summary: str
    relevance_score: int
    basis_observation_id: str | None = None
    event_type: str | None = None
    observed_attribute: str | None = None
    relationship_scores: tuple[float, float, float] | None = None


class SelectiveContextualRecall046:
    def __init__(self, runtime, aftermath_ledger, relationship_memory):
        self.runtime=runtime
        self.aftermath=aftermath_ledger
        self.relationship_memory=relationship_memory

    @staticmethod
    def _tokens(value):
        return set(re.findall(r"[a-z0-9_]+|[\u3400-\u9fff]+",str(value).lower()))

    def recall(self, *, actor_id, counterpart_id, context_keywords=(),
               event_types=(), min_confidence=0.0, max_items=20,
               include_relationship_revisions=True):
        if actor_id not in self.runtime.state:
            raise SelectiveRecallError046("ACTOR_NOT_IN_WORLD")
        if counterpart_id not in self.runtime.state:
            raise SelectiveRecallError046("COUNTERPART_NOT_IN_WORLD")
        if actor_id==counterpart_id:
            raise SelectiveRecallError046("SELF_RECALL_NOT_ALLOWED")
        if not isinstance(min_confidence,(int,float)) or not 0<=min_confidence<=1:
            raise SelectiveRecallError046("MIN_CONFIDENCE_OUT_OF_RANGE")
        if not isinstance(max_items,int) or isinstance(max_items,bool) or max_items<1:
            raise SelectiveRecallError046("MAX_ITEMS_INVALID")
        if isinstance(context_keywords,str):
            context_keywords=(context_keywords,)
        if isinstance(event_types,str):
            event_types=(event_types,)
        if any(not isinstance(x,str) or not x.strip() for x in context_keywords):
            raise SelectiveRecallError046("CONTEXT_KEYWORD_INVALID")
        if any(not isinstance(x,str) or not x.strip() for x in event_types):
            raise SelectiveRecallError046("EVENT_TYPE_FILTER_INVALID")
        query=set()
        for term in context_keywords:
            query.update(self._tokens(term))
        allowed_types=set(event_types)
        candidates=[]

        # The observer-owned index is the only observation source.
        for obs in self.aftermath.observations_for(actor_id):
            if obs.observed_entity_id != counterpart_id:
                continue
            if obs.confidence < min_confidence:
                continue
            if allowed_types and obs.event_type not in allowed_types:
                continue
            searchable=self._tokens(" ".join((
                obs.interpretation,obs.uncertainty_label,obs.event_type,
                obs.observed_attribute,obs.action_id,
            )))
            score=len(query & searchable)
            if query and score==0:
                continue
            candidates.append(RecallItem046(
                source_id=obs.observation_id,source_kind="ACTION_OBSERVATION",
                actor_id=actor_id,counterpart_id=counterpart_id,
                action_id=obs.action_id,
                recorded_at_world_version=obs.recorded_at_world_version,
                confidence=obs.confidence,uncertainty_label=obs.uncertainty_label,
                summary=obs.interpretation,relevance_score=score,
                event_type=obs.event_type,observed_attribute=obs.observed_attribute,
            ))

        if include_relationship_revisions:
            actor_observations={x.observation_id:x for x in self.aftermath.observations_for(actor_id)}
            for revision in self.relationship_memory.own_history(actor_id,counterpart_id):
                if revision.confidence < min_confidence:
                    continue
                basis=actor_observations.get(revision.basis_observation_id)
                if basis is None or basis.observed_entity_id != counterpart_id:
                    continue
                if allowed_types and basis.event_type not in allowed_types:
                    continue
                searchable=self._tokens(" ".join((
                    revision.interpretation,revision.uncertainty_label,
                    basis.action_id,basis.event_type,basis.observed_attribute,
                )))
                score=len(query & searchable)
                if query and score==0:
                    continue
                candidates.append(RecallItem046(
                    source_id=revision.revision_id,source_kind="RELATIONSHIP_REVISION",
                    actor_id=actor_id,counterpart_id=counterpart_id,
                    action_id=basis.action_id,
                    recorded_at_world_version=basis.recorded_at_world_version,
                    confidence=revision.confidence,
                    uncertainty_label=revision.uncertainty_label,
                    summary=revision.interpretation,relevance_score=score,
                    basis_observation_id=revision.basis_observation_id,
                    event_type=basis.event_type,
                    relationship_scores=(revision.familiarity,revision.trust,revision.respect),
                ))

        # If capped, retain the most recent relevant records, then restore
        # chronological order for the caller's narrative reconstruction.
        candidates.sort(key=lambda x:(x.recorded_at_world_version,x.source_id))
        if len(candidates)>max_items:
            candidates=candidates[-max_items:]
        return tuple(candidates)
