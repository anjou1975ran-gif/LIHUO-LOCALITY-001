"""Memory-grounded dialogue context packet 047.

This module does not call an LLM or generate unconstrained dialogue. It creates
a provenance-checked response packet and conservative reply seed. Every memory
claim is linked to an actor-owned observation or relationship revision.
"""
from dataclasses import dataclass


class DialogueGroundingError047(ValueError):
    pass


@dataclass(frozen=True)
class GroundedMemoryClaim047:
    source_id: str
    source_kind: str
    action_id: str
    summary: str
    confidence: float
    uncertainty_label: str
    recorded_at_world_version: int
    basis_observation_id: str | None


@dataclass(frozen=True)
class DialogueContextPacket047:
    actor_id: str
    counterpart_id: str
    context_keywords: tuple[str, ...]
    claims: tuple[GroundedMemoryClaim047, ...]
    reply_seed: str
    grounding_mode: str
    must_not_assert: tuple[str, ...]
    no_memory_fallback: str
    world_version_at_build: int


class MemoryGroundedDialogue047:
    def __init__(self, runtime, aftermath_ledger, relationship_memory, recall_service):
        self.runtime=runtime
        self.aftermath=aftermath_ledger
        self.relationship_memory=relationship_memory
        self.recall_service=recall_service

    def build_packet(self, *, actor_id, counterpart_id, context_keywords=(),
                     min_confidence=0.0, max_items=8):
        if actor_id not in self.runtime.state:
            raise DialogueGroundingError047("ACTOR_NOT_IN_WORLD")
        if counterpart_id not in self.runtime.state:
            raise DialogueGroundingError047("COUNTERPART_NOT_IN_WORLD")
        if actor_id==counterpart_id:
            raise DialogueGroundingError047("SELF_DIALOGUE_NOT_ALLOWED")
        if isinstance(context_keywords,str):
            context_keywords=(context_keywords,)
        if any(not isinstance(x,str) or not x.strip() for x in context_keywords):
            raise DialogueGroundingError047("CONTEXT_KEYWORD_INVALID")

        recalled=self.recall_service.recall(
            actor_id=actor_id,counterpart_id=counterpart_id,
            context_keywords=context_keywords,min_confidence=min_confidence,
            max_items=max_items,
        )
        own_observations={x.observation_id:x for x in self.aftermath.observations_for(actor_id)}
        own_revisions={x.revision_id:x for x in self.relationship_memory.own_history(actor_id,counterpart_id)}
        claims=[]
        for item in recalled:
            if item.actor_id!=actor_id or item.counterpart_id!=counterpart_id:
                raise DialogueGroundingError047("RECALLED_ITEM_SCOPE_MISMATCH")
            if item.source_kind=="ACTION_OBSERVATION":
                source=own_observations.get(item.source_id)
                if source is None or source.observed_entity_id!=counterpart_id:
                    raise DialogueGroundingError047("OBSERVATION_SOURCE_NOT_OWNED")
                claims.append(GroundedMemoryClaim047(
                    source_id=source.observation_id,source_kind=item.source_kind,
                    action_id=source.action_id,summary=source.interpretation,
                    confidence=source.confidence,uncertainty_label=source.uncertainty_label,
                    recorded_at_world_version=source.recorded_at_world_version,
                    basis_observation_id=source.observation_id,
                ))
            elif item.source_kind=="RELATIONSHIP_REVISION":
                source=own_revisions.get(item.source_id)
                if source is None:
                    raise DialogueGroundingError047("RELATIONSHIP_SOURCE_NOT_OWNED")
                basis=own_observations.get(source.basis_observation_id)
                if basis is None or basis.observed_entity_id!=counterpart_id:
                    raise DialogueGroundingError047("RELATIONSHIP_BASIS_NOT_OWNED")
                claims.append(GroundedMemoryClaim047(
                    source_id=source.revision_id,source_kind=item.source_kind,
                    action_id=basis.action_id,summary=source.interpretation,
                    confidence=source.confidence,uncertainty_label=source.uncertainty_label,
                    recorded_at_world_version=basis.recorded_at_world_version,
                    basis_observation_id=basis.observation_id,
                ))
            else:
                raise DialogueGroundingError047("RECALL_SOURCE_KIND_UNSUPPORTED")

        claims.sort(key=lambda x:(x.recorded_at_world_version,x.source_id))
        if claims:
            strongest=max(claims,key=lambda x:(x.confidence,x.recorded_at_world_version))
            if strongest.confidence>=0.75:
                seed=f"我記得一件相關的事：{strongest.summary}（記憶來源：{strongest.source_id}）"
                mode="GROUNDED_MEMORY"
            else:
                seed=f"我印象中有這麼一回事，但不敢說準：{strongest.summary}（記憶來源：{strongest.source_id}；{strongest.uncertainty_label}）"
                mode="TENTATIVE_MEMORY"
        else:
            seed="這件事我現在想不起來，你再提醒我一下？"
            mode="NO_RELEVANT_MEMORY"

        return DialogueContextPacket047(
            actor_id=actor_id,counterpart_id=counterpart_id,
            context_keywords=tuple(context_keywords),claims=tuple(claims),
            reply_seed=seed,grounding_mode=mode,
            must_not_assert=(
                "Do not invent shared events or details absent from cited claims.",
                "Do not state uncertain interpretations as objective facts.",
                "Do not reveal the counterpart's private observations or relationship history.",
                "Do not infer acceptance, promises, motives, or outcomes not present in the cited source.",
            ),
            no_memory_fallback="這件事我現在想不起來，你再提醒我一下？",
            world_version_at_build=self.runtime.version,
        )
