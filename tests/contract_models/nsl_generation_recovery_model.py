"""Research-only model: generation rollback, consumer freshness, challenge ordering."""
from itertools import permutations

class GenerationModel:
    def __init__(self):
        self.generation=0
        self.states={"n1":"ACTIVE"}
        self.events=[]
        self.accept_token=None
        self.consumer_generation=0
        self.consumer_accept=False
        self.authority_epoch=1
        self.challenge_ids=set()
        self.event_seq=0
    def event(self,name,**kw):
        self.event_seq+=1
        self.events.append({"seq":self.event_seq,"event":name,**kw})
    def advance(self,name,**kw):
        self.generation+=1
        self.event(name,generation=self.generation,**kw)
    def clear(self,sid):
        if self.states[sid] not in ("ACTIVE","REMEDIATION_PROPOSED"): return False
        self.states[sid]="CLEAR_AUTHORIZED"; self.advance("CLEAR",sid=sid); return True
    def challenge(self,sid,cid):
        if cid in self.challenge_ids:
            self.event("CHALLENGE_REPLAY_REJECTED",sid=sid,cid=cid); return False
        self.challenge_ids.add(cid)
        if self.states[sid]!="CLEAR_AUTHORIZED":
            self.event("CHALLENGE_REJECTED",sid=sid,cid=cid); return False
        self.states[sid]="CLEAR_UNDER_CHALLENGE"; self.advance("CHALLENGE",sid=sid,cid=cid); return True
    def accept(self):
        if not all(v=="CLEAR_AUTHORIZED" for v in self.states.values()): return False
        self.accept_token=(self.generation,self.authority_epoch)
        self.advance("ACCEPT_COMMITTED",token=self.accept_token)
        return True
    def restore_naive(self,snapshot):
        self.generation=snapshot["generation"]
        self.states=dict(snapshot["states"])
        self.event("RESTORE_NAIVE",generation=self.generation)
    def restore_fenced(self,snapshot,external_fence,recovery_events=None,lineage_verified=False,expected_event_seq=None):
        if external_fence<=self.generation:
            self.event("RESTORE_REJECTED_STALE_FENCE",fence=external_fence)
            return False
        self.generation=external_fence
        self.authority_epoch+=1
        self.accept_token=None
        seqs=[ev.get("seq") for ev in (recovery_events or [])]
        expected=list(range(snapshot["event_seq"]+1,(expected_event_seq or snapshot["event_seq"])+1))
        complete=(lineage_verified and recovery_events is not None and seqs==expected
                  and expected_event_seq is not None)
        if not complete:
            self.states={sid:"UNKNOWN" for sid in snapshot["states"]}
            self.advance("RESTORE_FENCED_UNKNOWN",authority_epoch=self.authority_epoch)
            return True
        self.states=dict(snapshot["states"])
        for ev in recovery_events:
            if ev.get("event")=="CHALLENGE" and ev.get("sid") in self.states:
                self.states[ev["sid"]]="CLEAR_UNDER_CHALLENGE"
        self.advance("RESTORE_FENCED_RECONCILED",authority_epoch=self.authority_epoch)
        return True
    def consumer_receive(self,token,policy):
        token_generation,token_epoch=token
        if policy=="naive":
            self.consumer_accept=True
            self.consumer_generation=token_generation
            return True
        ok=(token_epoch==self.authority_epoch and token_generation==self.generation
            and all(v=="CLEAR_AUTHORIZED" for v in self.states.values()))
        if ok:
            self.consumer_accept=True; self.consumer_generation=token_generation
        else:
            self.consumer_accept=False
        return ok

def snapshot(m):
    return {"generation":m.generation,"states":dict(m.states),"event_seq":m.event_seq}

def run():
    out={}
    # Recovery rollback can resurrect a cleared snapshot and reuse an old generation.
    m=GenerationModel(); m.clear("n1"); snap=snapshot(m); m.challenge("n1","c1")
    m.restore_naive(snap)
    out["R3-001_NAIVE_RESTORE_ROLLBACK"]=(
        m.generation==snap["generation"] and m.states["n1"]=="CLEAR_AUTHORIZED"
    )
    # Fencing epoch must be newer than every observed generation.
    m=GenerationModel(); m.clear("n1"); snap=snapshot(m); m.challenge("n1","c1")
    old=m.generation
    ok=m.restore_fenced(snap,external_fence=old+1)
    out["R3-002_FENCED_RESTORE_UNKNOWN_WITHOUT_LINEAGE"]=(
        ok and m.authority_epoch==2 and m.generation>old and m.states["n1"]=="UNKNOWN"
    )
    # An old consumer token must fail after a generation change.
    m=GenerationModel(); m.clear("n1"); m.accept(); token=m.accept_token
    m.challenge("n1","c2")
    out["R3-003_STALE_CONSUMER_TOKEN_REJECTED"]=not m.consumer_receive(token,"strict")
    # Naive consumer demonstrates resurrection.
    m=GenerationModel(); m.clear("n1"); m.accept(); token=m.accept_token
    m.challenge("n1","c2")
    out["R3-004_NAIVE_CONSUMER_ACCEPTS_STALE_TOKEN"]=m.consumer_receive(token,"naive")
    # A consumer with no current authority epoch cannot accept.
    m=GenerationModel(); m.clear("n1"); m.accept(); token=(m.generation,0)
    out["R3-005_WRONG_AUTHORITY_EPOCH_REJECTED"]=not m.consumer_receive(token,"strict")
    # Competing challenge IDs on one state: only first can change state; second rejected.
    m=GenerationModel(); m.clear("n1")
    a=m.challenge("n1","cA"); b=m.challenge("n1","cB")
    out["R3-006_COMPETING_CHALLENGES_NO_DOUBLE_TRANSITION"]=a and not b and m.states["n1"]=="CLEAR_UNDER_CHALLENGE"
    # Check all six orders for clear1, clear2, two challenges against n1.
    valid=0
    for order in permutations(("clear1","clear2","challengeA","challengeB")):
        m=GenerationModel(); m.states["n2"]="ACTIVE"
        for op in order:
            if op=="clear1": m.clear("n1")
            elif op=="clear2": m.clear("n2")
            elif op=="challengeA": m.challenge("n1","A")
            else: m.challenge("n1","B")
        # At most one challenge may transition a given clear state.
        accepted_challenges=sum(1 for e in m.events if e["event"]=="CHALLENGE")
        assert accepted_challenges<=1
        valid+=1
    out["R3-007_ALL_24_EVENT_ORDERS"]=valid==24
    # A restored branch with generation <= observed external high-water mark must be rejected.
    m=GenerationModel(); m.clear("n1"); snap=snapshot(m); m.challenge("n1","c")
    out["R3-008_STALE_RESTORE_FENCE_REJECTED"]=not m.restore_fenced(snap,external_fence=1)
    m=GenerationModel(); m.clear("n1"); snap=snapshot(m); m.challenge("n1","c")
    replay=[{"seq":snap["event_seq"]+1,"event":"CHALLENGE","sid":"n1","cid":"c"}]
    ok=m.restore_fenced(snap,m.generation+1,recovery_events=replay,lineage_verified=True,expected_event_seq=snap["event_seq"]+1)
    out["R3-009_VERIFIED_REPLAY_RESTORES_CHALLENGE"]=ok and m.states["n1"]=="CLEAR_UNDER_CHALLENGE"
    m=GenerationModel(); m.clear("n1"); snap=snapshot(m); m.challenge("n1","c")
    ok=m.restore_fenced(snap,m.generation+1,recovery_events=[],lineage_verified=True,expected_event_seq=snap["event_seq"]+1)
    out["R3-010_INCOMPLETE_REPLAY_FORCES_UNKNOWN"]=ok and m.states["n1"]=="UNKNOWN"
    return out

if __name__=="__main__":
    results=run()
    print(f"R3 TESTS {sum(results.values())}/{len(results)} PASS")
    for key,value in results.items(): print(key,"PASS" if value else "FAIL")
    if not all(results.values()): raise SystemExit(1)
