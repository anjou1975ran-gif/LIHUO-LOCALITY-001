"""Append-only actor memory revision, correction, and forgetting ledger."""
from dataclasses import dataclass
from enum import Enum


class MemoryRevisionError(ValueError):
    pass


class MemoryState(str, Enum):
    ACTIVE="ACTIVE"
    SUPERSEDED="SUPERSEDED"
    FORGOTTEN="FORGOTTEN"


@dataclass(frozen=True)
class MemoryRevision:
    revision_id:str
    actor_id:str
    history_id:str
    account:str
    confidence:float
    state:MemoryState
    revision_number:int
    previous_revision_id:str|None
    evidence_observation_ids:tuple[str,...]
    reason:str
    world_version:int


class MemoryRevisionLedger:
    def __init__(self,runtime,knowledge,history_ledger):
        self.runtime=runtime; self.knowledge=knowledge; self.history_ledger=history_ledger
        self.revisions={}; self.latest={}

    def _actor(self,actor):
        if actor not in self.runtime.state: raise MemoryRevisionError("CHARACTER_NOT_IN_WORLD")

    def _evidence(self,actor,history_id,ids):
        history=self.history_ledger.histories.get(history_id)
        if history is None: raise MemoryRevisionError("HISTORY_NOT_FOUND")
        if actor not in history.actor_ids: raise MemoryRevisionError("ACTOR_NOT_PARTY_TO_HISTORY")
        observations={o.observation_id:o for o in self.knowledge.view_for(actor)[0]}
        ids=tuple(ids)
        if len(set(ids))!=len(ids): raise MemoryRevisionError("DUPLICATE_EVIDENCE")
        for oid in ids:
            o=observations.get(oid)
            if o is None: raise MemoryRevisionError("EVIDENCE_NOT_OWNED")
            if o.source_event_id!=history.event_id: raise MemoryRevisionError("EVIDENCE_HISTORY_MISMATCH")
        return ids

    def create(self,*,revision_id,actor_id,history_id,account,confidence):
        self._actor(actor_id)
        if not revision_id.strip() or revision_id in self.revisions: raise MemoryRevisionError("REVISION_ID_REQUIRED_OR_DUPLICATE")
        if not account.strip(): raise MemoryRevisionError("MEMORY_ACCOUNT_REQUIRED")
        if isinstance(confidence,bool) or not isinstance(confidence,(int,float)) or not 0<=confidence<=1:
            raise MemoryRevisionError("CONFIDENCE_OUT_OF_RANGE")
        self._evidence(actor_id,history_id,())
        key=(actor_id,history_id)
        if key in self.latest: raise MemoryRevisionError("INITIAL_MEMORY_ALREADY_EXISTS")
        item=MemoryRevision(revision_id,actor_id,history_id,account,float(confidence),MemoryState.ACTIVE,1,None,(),"initial account",self.runtime.version)
        self.revisions[revision_id]=item; self.latest[key]=revision_id; return item

    def correct(self,*,revision_id,actor_id,history_id,account,confidence,evidence_observation_ids,reason):
        self._actor(actor_id); key=(actor_id,history_id); prior_id=self.latest.get(key)
        if prior_id is None: raise MemoryRevisionError("MEMORY_NOT_FOUND")
        prior=self.revisions[prior_id]
        if prior.state is MemoryState.FORGOTTEN: raise MemoryRevisionError("MEMORY_ALREADY_FORGOTTEN")
        if not revision_id.strip() or revision_id in self.revisions: raise MemoryRevisionError("REVISION_ID_REQUIRED_OR_DUPLICATE")
        if not account.strip() or not reason.strip(): raise MemoryRevisionError("CORRECTION_ACCOUNT_AND_REASON_REQUIRED")
        if isinstance(confidence,bool) or not isinstance(confidence,(int,float)) or not 0<=confidence<=1:
            raise MemoryRevisionError("CONFIDENCE_OUT_OF_RANGE")
        evidence=self._evidence(actor_id,history_id,evidence_observation_ids)
        self.revisions[prior_id]=MemoryRevision(prior.revision_id,prior.actor_id,prior.history_id,prior.account,prior.confidence,MemoryState.SUPERSEDED,prior.revision_number,prior.previous_revision_id,prior.evidence_observation_ids,prior.reason,prior.world_version)
        item=MemoryRevision(revision_id,actor_id,history_id,account,float(confidence),MemoryState.ACTIVE,prior.revision_number+1,prior_id,evidence,reason,self.runtime.version)
        self.revisions[revision_id]=item; self.latest[key]=revision_id; return item

    def forget(self,*,revision_id,actor_id,history_id,reason):
        self._actor(actor_id); key=(actor_id,history_id); prior_id=self.latest.get(key)
        if prior_id is None: raise MemoryRevisionError("MEMORY_NOT_FOUND")
        prior=self.revisions[prior_id]
        if prior.state is MemoryState.FORGOTTEN: raise MemoryRevisionError("MEMORY_ALREADY_FORGOTTEN")
        if not revision_id.strip() or revision_id in self.revisions: raise MemoryRevisionError("REVISION_ID_REQUIRED_OR_DUPLICATE")
        if not reason.strip(): raise MemoryRevisionError("FORGET_REASON_REQUIRED")
        self.revisions[prior_id]=MemoryRevision(prior.revision_id,prior.actor_id,prior.history_id,prior.account,prior.confidence,MemoryState.SUPERSEDED,prior.revision_number,prior.previous_revision_id,prior.evidence_observation_ids,prior.reason,prior.world_version)
        item=MemoryRevision(revision_id,actor_id,history_id,"",0.0,MemoryState.FORGOTTEN,prior.revision_number+1,prior_id,(),reason,self.runtime.version)
        self.revisions[revision_id]=item; self.latest[key]=revision_id; return item

    def current(self,actor_id,history_id):
        rid=self.latest.get((actor_id,history_id)); return self.revisions.get(rid) if rid else None

    def history(self,actor_id,history_id):
        current=self.current(actor_id,history_id); out=[]
        while current:
            out.append(current)
            current=self.revisions.get(current.previous_revision_id) if current.previous_revision_id else None
        return tuple(out)
