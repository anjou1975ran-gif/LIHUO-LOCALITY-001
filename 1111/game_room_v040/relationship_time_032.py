"""Walkthrough 032: immutable relationship history, actor-local memories, time and renegotiation."""
from dataclasses import dataclass
from enum import Enum


class RelationshipTimeError(ValueError):
    pass


class Status(str, Enum):
    OFFERED="OFFERED"; ACTIVE="ACTIVE"; FULFILLED="FULFILLED"
    RELEASED="RELEASED"; EXPIRED="EXPIRED"; SUPERSEDED="SUPERSEDED"; DECLINED="DECLINED"


@dataclass(frozen=True)
class History:
    history_id:str; event_id:str; actor_ids:tuple[str,...]; label:str; world_version:int


@dataclass(frozen=True)
class Memory:
    memory_id:str; actor_id:str; history_id:str; account:str; confidence:float; world_version:int


@dataclass(frozen=True)
class Commitment:
    commitment_id:str; proposer_id:str; counterparty_id:str; scope:str; terms:str
    status:Status; created_version:int; review_after:int|None; expires_at:int|None
    supersedes:str|None=None


@dataclass(frozen=True)
class Renegotiation:
    offer_id:str; original_id:str; proposer_id:str; counterparty_id:str
    scope:str; terms:str; status:Status


class RelationshipTimeLedger:
    def __init__(self,runtime):
        self.runtime=runtime; self.histories={}; self.memories={}; self.commitments={}; self.offers={}

    def _actor(self,actor):
        if actor not in self.runtime.state: raise RelationshipTimeError("CHARACTER_NOT_IN_WORLD")

    def record_history(self,*,history_id,event_id,actor_ids,label):
        if not history_id.strip() or history_id in self.histories: raise RelationshipTimeError("HISTORY_ID_REQUIRED_OR_DUPLICATE")
        event=next((e for e in self.runtime.events if e.event_id==event_id),None)
        if event is None: raise RelationshipTimeError("WORLD_EVENT_NOT_FOUND")
        actors=tuple(actor_ids)
        if len(actors)<2 or len(set(actors))!=len(actors): raise RelationshipTimeError("DISTINCT_PARTICIPANTS_REQUIRED")
        for a in actors: self._actor(a)
        if not label.strip(): raise RelationshipTimeError("HISTORY_LABEL_REQUIRED")
        item=History(history_id,event_id,actors,label,event.sequence); self.histories[history_id]=item; return item

    def remember(self,*,memory_id,actor_id,history_id,account,confidence):
        self._actor(actor_id); h=self.histories.get(history_id)
        if h is None: raise RelationshipTimeError("HISTORY_NOT_FOUND")
        if actor_id not in h.actor_ids: raise RelationshipTimeError("ACTOR_NOT_PARTY_TO_HISTORY")
        if not memory_id.strip() or memory_id in self.memories: raise RelationshipTimeError("MEMORY_ID_REQUIRED_OR_DUPLICATE")
        if not account.strip(): raise RelationshipTimeError("MEMORY_ACCOUNT_REQUIRED")
        if isinstance(confidence,bool) or not isinstance(confidence,(int,float)) or not 0<=confidence<=1:
            raise RelationshipTimeError("MEMORY_CONFIDENCE_OUT_OF_RANGE")
        m=Memory(memory_id,actor_id,history_id,account,float(confidence),self.runtime.version)
        self.memories[memory_id]=m; return m

    def memories_for(self,actor_id):
        self._actor(actor_id); return tuple(m for m in self.memories.values() if m.actor_id==actor_id)

    def propose(self,*,commitment_id,proposer_id,counterparty_id,scope,terms,review_after=None,expires_at=None):
        self._actor(proposer_id); self._actor(counterparty_id)
        if proposer_id==counterparty_id: raise RelationshipTimeError("COMMITMENT_PARTIES_MUST_DIFFER")
        if not commitment_id.strip() or commitment_id in self.commitments: raise RelationshipTimeError("COMMITMENT_ID_REQUIRED_OR_DUPLICATE")
        if not scope.strip() or not terms.strip(): raise RelationshipTimeError("SCOPE_AND_TERMS_REQUIRED")
        if review_after is not None and review_after<0: raise RelationshipTimeError("INVALID_REVIEW_INTERVAL")
        if expires_at is not None and expires_at<=self.runtime.version: raise RelationshipTimeError("EXPIRY_MUST_BE_IN_FUTURE")
        c=Commitment(commitment_id,proposer_id,counterparty_id,scope,terms,Status.OFFERED,self.runtime.version,review_after,expires_at)
        self.commitments[commitment_id]=c; return c

    def accept(self,commitment_id,*,actor_id):
        c=self.commitments.get(commitment_id)
        if c is None: raise RelationshipTimeError("COMMITMENT_NOT_FOUND")
        if actor_id!=c.counterparty_id: raise RelationshipTimeError("ONLY_COUNTERPARTY_MAY_ACCEPT")
        if c.status is not Status.OFFERED: raise RelationshipTimeError("COMMITMENT_NOT_OFFERED")
        n=Commitment(c.commitment_id,c.proposer_id,c.counterparty_id,c.scope,c.terms,Status.ACTIVE,c.created_version,c.review_after,c.expires_at,c.supersedes)
        self.commitments[commitment_id]=n; return n

    def propose_renegotiation(self,*,offer_id,original_id,proposer_id,scope,terms):
        c=self.commitments.get(original_id)
        if c is None: raise RelationshipTimeError("ORIGINAL_COMMITMENT_NOT_FOUND")
        if c.status is not Status.ACTIVE: raise RelationshipTimeError("ORIGINAL_COMMITMENT_NOT_ACTIVE")
        if proposer_id not in (c.proposer_id,c.counterparty_id): raise RelationshipTimeError("PROPOSER_NOT_PARTY")
        if not offer_id.strip() or offer_id in self.offers: raise RelationshipTimeError("OFFER_ID_REQUIRED_OR_DUPLICATE")
        if not scope.strip() or not terms.strip(): raise RelationshipTimeError("NEW_SCOPE_AND_TERMS_REQUIRED")
        other=c.counterparty_id if proposer_id==c.proposer_id else c.proposer_id
        o=Renegotiation(offer_id,original_id,proposer_id,other,scope,terms,Status.OFFERED)
        self.offers[offer_id]=o; return o

    def respond_renegotiation(self,offer_id,*,actor_id,accept):
        o=self.offers.get(offer_id)
        if o is None: raise RelationshipTimeError("OFFER_NOT_FOUND")
        if actor_id!=o.counterparty_id: raise RelationshipTimeError("ONLY_COUNTERPARTY_MAY_RESPOND")
        if o.status is not Status.OFFERED: raise RelationshipTimeError("OFFER_NOT_AWAITING_RESPONSE")
        old=self.commitments[o.original_id]
        if old.status is not Status.ACTIVE: raise RelationshipTimeError("ORIGINAL_COMMITMENT_NOT_ACTIVE")
        if not accept:
            n=Renegotiation(o.offer_id,o.original_id,o.proposer_id,o.counterparty_id,o.scope,o.terms,Status.DECLINED)
            self.offers[offer_id]=n; return n
        new_id=f"renegotiated:{offer_id}"
        if new_id in self.commitments: raise RelationshipTimeError("REPLACEMENT_ALREADY_EXISTS")
        self.commitments[o.original_id]=Commitment(old.commitment_id,old.proposer_id,old.counterparty_id,old.scope,old.terms,Status.SUPERSEDED,old.created_version,old.review_after,old.expires_at,old.supersedes)
        self.commitments[new_id]=Commitment(new_id,o.proposer_id,o.counterparty_id,o.scope,o.terms,Status.ACTIVE,self.runtime.version,old.review_after,old.expires_at,o.original_id)
        n=Renegotiation(o.offer_id,o.original_id,o.proposer_id,o.counterparty_id,o.scope,o.terms,Status.ACTIVE)
        self.offers[offer_id]=n; return n

    def review_due(self,commitment_id):
        c=self.commitments.get(commitment_id)
        if c is None: raise RelationshipTimeError("COMMITMENT_NOT_FOUND")
        return c.status is Status.ACTIVE and c.review_after is not None and self.runtime.version>=c.created_version+c.review_after

    def expire(self,commitment_id):
        c=self.commitments.get(commitment_id)
        if c is None: raise RelationshipTimeError("COMMITMENT_NOT_FOUND")
        if c.status is not Status.ACTIVE: raise RelationshipTimeError("COMMITMENT_NOT_ACTIVE")
        if c.expires_at is None or self.runtime.version<c.expires_at: raise RelationshipTimeError("NOT_EXPIRED_BY_EXPLICIT_TERM")
        n=Commitment(c.commitment_id,c.proposer_id,c.counterparty_id,c.scope,c.terms,Status.EXPIRED,c.created_version,c.review_after,c.expires_at,c.supersedes)
        self.commitments[commitment_id]=n; return n

    def commitment(self,commitment_id): return self.commitments.get(commitment_id)
