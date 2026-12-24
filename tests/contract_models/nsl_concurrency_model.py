"""Research-only interleaving model for NSL claim-level acceptance."""
from itertools import permutations

class Claim:
    def __init__(self):
        self.states={"n1":"ACTIVE","n2":"ACTIVE"}
        self.version=0
        self.accepted=False
        self.events=[]
        self.used_challenge_ids=set()

    def _commit(self,event):
        self.version+=1
        self.events.append((self.version,event))

    def clear(self,sid):
        if self.states[sid] not in ("ACTIVE","REMEDIATION_PROPOSED"):
            self._commit(("CLEAR_REJECTED",sid)); return False
        self.states[sid]="CLEAR_AUTHORIZED"
        self._commit(("CLEAR",sid)); return True

    def challenge(self,sid,cid):
        if cid in self.used_challenge_ids:
            self._commit(("CHALLENGE_REPLAY_REJECTED",sid,cid)); return False
        self.used_challenge_ids.add(cid)
        if self.states[sid]!="CLEAR_AUTHORIZED":
            self._commit(("CHALLENGE_REJECTED_NO_PRIOR_CLEAR",sid,cid)); return False
        self.states[sid]="CLEAR_UNDER_CHALLENGE"
        self._commit(("CHALLENGE",sid,cid)); return True

    def read_accept_snapshot(self):
        snap=tuple(sorted(self.states.items()))
        return self.version,snap,all(v=="CLEAR_AUTHORIZED" for _,v in snap)

    def commit_accept_naive(self,snapshot_result):
        _,_,eligible=snapshot_result
        if eligible:
            self.accepted=True
            self._commit(("ACCEPT_NAIVE_STALE_READ_POSSIBLE",))
            return True
        return False

    def commit_accept_versioned(self,snapshot_result):
        version,snapshot,eligible=snapshot_result
        current=tuple(sorted(self.states.items()))
        if not eligible or self.version!=version or current!=snapshot:
            self._commit(("ACCEPT_REJECTED_STALE_OR_INELIGIBLE",))
            return False
        # The comparison and state write are assumed to be one atomic transaction.
        self.accepted=True
        self._commit(("ACCEPT_VERSIONED_ATOMIC",))
        return True

def run_tests():
    tests={}
    m=Claim(); m.clear("n1")
    tests["R2-001_MULTI_NEGATIVE_GATE"]=(
        m.states["n2"]=="ACTIVE" and
        not all(s=="CLEAR_AUTHORIZED" for s in m.states.values())
    )

    m=Claim(); m.clear("n1"); m.clear("n2")
    snap=m.read_accept_snapshot()
    m.challenge("n2","challenge-1")
    tests["R2-002_STALE_ACCEPT_REJECTED"]=(
        not m.commit_accept_versioned(snap) and not m.accepted
    )

    m=Claim(); m.clear("n1"); m.clear("n2")
    snap=m.read_accept_snapshot()
    m.challenge("n2","challenge-1")
    tests["R2-003_NAIVE_STALE_READ_COUNTEREXAMPLE"]=(
        m.commit_accept_naive(snap) and m.accepted
    )

    outcomes={}
    for order in permutations(("clear1","clear2","challenge2")):
        m=Claim()
        for op in order:
            if op=="clear1": m.clear("n1")
            elif op=="clear2": m.clear("n2")
            else: m.challenge("n2","ch-1")
        eligible=all(s=="CLEAR_AUTHORIZED" for s in m.states.values())
        assert eligible==(m.states["n1"]=="CLEAR_AUTHORIZED" and m.states["n2"]=="CLEAR_AUTHORIZED")
        outcomes[order]=eligible
    tests["R2-004_SIX_SERIALIZATIONS"]=len(outcomes)==6

    m=Claim(); m.clear("n1")
    first=m.challenge("n1","claim-scoped-id")
    second=m.challenge("n2","claim-scoped-id")
    tests["R2-005_CLAIM_LEVEL_ID_REPLAY"]=first and not second

    outcomes2={}
    for order in permutations(("clear","challenge")):
        m=Claim()
        for op in order:
            if op=="clear": m.clear("n1")
            else: m.challenge("n1","race-id")
        outcomes2[order]=m.states["n1"]
    tests["R2-006_CLEAR_CHALLENGE_SERIALIZATION"]=(
        outcomes2[("clear","challenge")]=="CLEAR_UNDER_CHALLENGE" and
        outcomes2[("challenge","clear")]=="CLEAR_AUTHORIZED"
    )

    m=Claim(); m.clear("n1"); m.clear("n2")
    tests["R2-007_ALL_NEGATIVES_CLEAR"]=m.commit_accept_versioned(m.read_accept_snapshot())
    return tests,outcomes,outcomes2

if __name__=="__main__":
    tests,orders,clear_challenge=run_tests()
    print(f"R2 TESTS {sum(tests.values())}/{len(tests)} PASS")
    for k,v in tests.items(): print(k,"PASS" if v else "FAIL")
    print("CLEAR/CHALLENGE ORDERS",clear_challenge)
    if not all(tests.values()): raise SystemExit(1)
