"""Actor-perspective, relationship-aware dialogue turn assembly 051.

Consumes the audited 050 dispositions. It does not generate unconstrained text,
expose source IDs/private memory, infer objective relationship truth, or mutate
World Runtime. Relationship metrics must be the speaking actor's directed view.
"""
from dataclasses import dataclass


class DialogueTurnAssemblyError051(ValueError):
    pass


@dataclass(frozen=True)
class ActorVoice051:
    formality: str = "neutral"       # formal | neutral | casual
    warmth: str = "warm"             # reserved | neutral | warm
    directness: str = "balanced"     # indirect | balanced | direct


@dataclass(frozen=True)
class DirectedRelationshipContext051:
    actor_id: str
    counterpart_id: str
    familiarity: float
    trust: float
    respect: float
    source_revision_id: str | None = None


@dataclass(frozen=True)
class DialogueTurn051:
    speaker_id: str
    addressee_id: str
    text: str
    accepted_clause_ids: tuple[str, ...]
    held_clause_ids: tuple[str, ...]
    accepted_source_ids: tuple[str, ...]
    voice_profile: ActorVoice051
    relationship_register: str
    world_version: int
    write_performed: bool
    private_memory_disclosed: bool


class ActorPerspectiveTurnAssembler051:
    def __init__(self, runtime):
        self.runtime=runtime

    @staticmethod
    def _validate_voice(voice):
        if not isinstance(voice,ActorVoice051):
            raise DialogueTurnAssemblyError051("VOICE_PROFILE_TYPE_INVALID")
        if voice.formality not in {"formal","neutral","casual"}:
            raise DialogueTurnAssemblyError051("VOICE_FORMALITY_INVALID")
        if voice.warmth not in {"reserved","neutral","warm"}:
            raise DialogueTurnAssemblyError051("VOICE_WARMTH_INVALID")
        if voice.directness not in {"indirect","balanced","direct"}:
            raise DialogueTurnAssemblyError051("VOICE_DIRECTNESS_INVALID")

    def assemble(self, *, disposition, voice, relationship):
        self._validate_voice(voice)
        if disposition.actor_id not in self.runtime.state:
            raise DialogueTurnAssemblyError051("SPEAKER_NOT_IN_WORLD")
        if disposition.counterpart_id not in self.runtime.state:
            raise DialogueTurnAssemblyError051("ADDRESSEE_NOT_IN_WORLD")
        if disposition.actor_id==disposition.counterpart_id:
            raise DialogueTurnAssemblyError051("SELF_DIALOGUE_NOT_ALLOWED")
        if relationship.actor_id!=disposition.actor_id or relationship.counterpart_id!=disposition.counterpart_id:
            raise DialogueTurnAssemblyError051("RELATIONSHIP_DIRECTION_MISMATCH")
        metrics=(relationship.familiarity,relationship.trust,relationship.respect)
        if any(not isinstance(x,(int,float)) or not 0<=x<=1 for x in metrics):
            raise DialogueTurnAssemblyError051("RELATIONSHIP_METRIC_OUT_OF_RANGE")
        if not disposition.original_utterance.strip():
            raise DialogueTurnAssemblyError051("ORIGINAL_UTTERANCE_EMPTY")

        before=(self.runtime.version,tuple(self.runtime.events),self.runtime.state_hash)
        accepted=[]
        held=[]
        sources=[]
        for clause in disposition.clauses:
            if clause.status=="SUPPORTED_ACCEPTED":
                if not clause.accepted_source_ids:
                    raise DialogueTurnAssemblyError051("ACCEPTED_CLAUSE_WITHOUT_PROVENANCE")
                accepted.append(clause)
                sources.extend(clause.accepted_source_ids)
            else:
                held.append(clause)

        # The directed relationship affects register only, never factual content.
        if relationship.familiarity>=0.7 and relationship.trust>=0.6:
            register="familiar"
        elif relationship.respect>=0.7:
            register="respectful"
        else:
            register="formal_distance"

        if voice.formality=="formal" or register=="respectful":
            opening="我明白。"
            acknowledgement="這部分我有印象"
            clarification="有一點我想再確認"
        elif voice.warmth=="warm" and register=="familiar":
            opening="嗯，我記得。"
            acknowledgement="這部分我有印象"
            clarification="有件事想跟你再對一下"
        elif voice.directness=="direct":
            opening="我直接說。"
            acknowledgement="這部分有記錄可核對"
            clarification="這一點目前還不能確認"
        else:
            opening="我知道你的意思。"
            acknowledgement="這部分我有印象"
            clarification="有一點還需要確認"

        segments=[]
        if accepted:
            quoted="；".join(f"「{x.source_text}」" for x in accepted)
            segments.append(f"{opening}{acknowledgement}：{quoted}。")
        if held:
            # Ask about the first held clause only: one focused clarification per turn.
            target=held[0]
            if voice.directness=="indirect":
                question=f"{clarification}，你方便再說明一下「{target.source_text}」嗎？"
            else:
                question=f"{clarification}：「{target.source_text}」當時具體是怎麼回事？"
            segments.append(question)
        if not segments:
            segments.append("這件事我目前沒有足夠的把握，你可以再提醒我一下嗎？")

        after=(self.runtime.version,tuple(self.runtime.events),self.runtime.state_hash)
        if before!=after:
            raise DialogueTurnAssemblyError051("READ_ONLY_INVARIANT_BROKEN")
        return DialogueTurn051(
            speaker_id=disposition.actor_id,addressee_id=disposition.counterpart_id,
            text=" ".join(segments),
            accepted_clause_ids=tuple(x.candidate_id for x in accepted),
            held_clause_ids=tuple(x.candidate_id for x in held),
            accepted_source_ids=tuple(dict.fromkeys(sources)),
            voice_profile=voice,relationship_register=register,
            world_version=self.runtime.version,write_performed=False,
            private_memory_disclosed=False,
        )
