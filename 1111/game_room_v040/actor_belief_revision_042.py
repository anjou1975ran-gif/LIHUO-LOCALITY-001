"""Actor-owned belief revision in response to rumor notices (042).

Belief revisions append a recipient's assessment of a rumor/correction. They
never rewrite verified observations, canonical Runtime facts, or another
actor's belief state.
"""
from dataclasses import dataclass
from enum import Enum

from character_knowledge import RumorNoticeType


class BeliefRevisionError042(ValueError):
    pass


class NoticeAssessment042(str, Enum):
    ACCEPT_CORRECTION = "ACCEPT_CORRECTION"
    REJECT_CORRECTION = "REJECT_CORRECTION"
    SUSPEND_JUDGMENT = "SUSPEND_JUDGMENT"


@dataclass(frozen=True)
class ActorBeliefRevision042:
    revision_id: str
    actor_id: str
    rumor_id: str
    notice_id: str
    assessment: NoticeAssessment042
    belief_statement: str
    uncertainty_label: str
    version_number: int
    supersedes_revision_id: str | None
    recorded_at_world_version: int


class ActorBeliefRevisionLedger042:
    def __init__(self, runtime, knowledge_ledger):
        self.runtime = runtime
        self.knowledge = knowledge_ledger
        self._revisions: dict[tuple[str, str], list[ActorBeliefRevision042]] = {}
        self._revision_ids: set[str] = set()

    def revise(self, *, actor_id: str, rumor_id: str, notice_id: str,
               revision_id: str, assessment: NoticeAssessment042,
               uncertainty_label: str,
               supersedes_revision_id: str | None = None) -> ActorBeliefRevision042:
        if actor_id not in self.runtime.state:
            raise BeliefRevisionError042("ACTOR_NOT_IN_WORLD")
        if not isinstance(assessment, NoticeAssessment042):
            raise BeliefRevisionError042("ASSESSMENT_ENUM_REQUIRED")
        if not revision_id.strip() or revision_id in self._revision_ids:
            raise BeliefRevisionError042("REVISION_ID_INVALID_OR_DUPLICATE")
        if not uncertainty_label.strip():
            raise BeliefRevisionError042("UNCERTAINTY_LABEL_REQUIRED")

        rumor = next((x for x in self.knowledge.rumors_for(actor_id)
                      if x.rumor_id == rumor_id), None)
        if rumor is None:
            raise BeliefRevisionError042("ACTOR_DOES_NOT_HOLD_RUMOR")
        notice = next((x for x in self.knowledge.notices_for(actor_id)
                       if x.notice_id == notice_id), None)
        if notice is None:
            raise BeliefRevisionError042("ACTOR_DOES_NOT_HOLD_NOTICE")
        if notice.target_rumor_id != rumor_id:
            raise BeliefRevisionError042("NOTICE_RUMOR_MISMATCH")
        if notice.original_source_event_id != rumor.original_source_event_id:
            raise BeliefRevisionError042("NOTICE_SOURCE_MISMATCH")
        if assessment is NoticeAssessment042.ACCEPT_CORRECTION:
            if notice.notice_type is not RumorNoticeType.CORRECT or not notice.corrected_claim:
                raise BeliefRevisionError042("ACCEPT_REQUIRES_CORRECTION_NOTICE")
            statement = notice.corrected_claim
        elif assessment is NoticeAssessment042.REJECT_CORRECTION:
            if notice.notice_type is not RumorNoticeType.CORRECT:
                raise BeliefRevisionError042("REJECT_REQUIRES_CORRECTION_NOTICE")
            statement = f"Recipient rejects correction; retains prior rumor as unverified: {rumor.transmitted_claim}"
        else:
            statement = f"Recipient suspends judgment; unresolved rumor: {rumor.transmitted_claim}"

        key=(actor_id,rumor_id)
        history=self._revisions.get(key,())
        if history:
            if supersedes_revision_id != history[-1].revision_id:
                raise BeliefRevisionError042("STALE_BELIEF_REVISION")
        elif supersedes_revision_id is not None:
            raise BeliefRevisionError042("BELIEF_REVISION_SUPERSEDES_MISSING_HISTORY")

        revision=ActorBeliefRevision042(
            revision_id,actor_id,rumor_id,notice_id,assessment,statement,
            uncertainty_label,len(history)+1,supersedes_revision_id,self.runtime.version,
        )
        self._revisions.setdefault(key,[]).append(revision)
        self._revision_ids.add(revision_id)
        return revision

    def history(self, actor_id: str, rumor_id: str) -> tuple[ActorBeliefRevision042, ...]:
        if actor_id not in self.runtime.state:
            raise BeliefRevisionError042("ACTOR_NOT_IN_WORLD")
        return tuple(self._revisions.get((actor_id,rumor_id),()))

    def rumor_ids_for_actor(self, actor_id: str) -> tuple[str, ...]:
        if actor_id not in self.runtime.state:
            raise BeliefRevisionError042("ACTOR_NOT_IN_WORLD")
        return tuple(rumor_id for owner, rumor_id in self._revisions if owner == actor_id)
