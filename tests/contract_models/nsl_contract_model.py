"""Research-only executable reference model; not production code."""
from itertools import product

class NSL:
    def __init__(self): self.states={}; self.claims={}; self.challenge_ids=set()
    def event(self,s,e,**kw):
        x=self.states[s]; x['events'].append({'seq':len(x['events'])+1,'event':e,**kw})
    def create(self,s,c,scope='S',cut='C'):
        if s in self.states: raise ValueError('duplicate state id')
        self.states[s]={'claim':c,'scope':scope,'cut':cut,'status':'ACTIVE','events':[]}
        self.claims.setdefault(c,[]).append(s); self.event(s,'NEGATIVE_STATE_CREATED',scope=scope,cut=cut)
    def retry(self,s,a,ok): self.event(s,'RETRY_COMPLETED',attempt_id=a,success=ok)
    def remediate(self,s,ref,scope,cut):
        x=self.states[s]; self.event(s,'REMEDIATION_EVIDENCE_ATTACHED',ref=ref,scope=scope,cut=cut)
        if (scope,cut)==(x['scope'],x['cut']) and x['status']=='ACTIVE': x['status']='REMEDIATION_PROPOSED'
    def clear(self,s,auth,auth_scope,auth_cut,evidence,e_scope,e_cut):
        x=self.states[s]; ok=(auth and (auth_scope,auth_cut)==(x['scope'],x['cut']) and evidence and (e_scope,e_cut)==(x['scope'],x['cut']) and x['status'] in ('ACTIVE','REMEDIATION_PROPOSED'))
        self.event(s,'CLEAR_AUTHORIZED' if ok else 'CLEAR_REJECTED')
        if ok: x['status']='CLEAR_AUTHORIZED'
        return ok
    def challenge(self,s,cid,ref):
        x=self.states[s]
        if cid in self.challenge_ids:
            self.event(s,'POST_CLEAR_CHALLENGE_REJECTED',id=cid,reason='DUPLICATE_ID'); return False
        self.challenge_ids.add(cid)
        if x['status']!='CLEAR_AUTHORIZED': self.event(s,'POST_CLEAR_CHALLENGE_REJECTED',id=cid,reason='NO_PRIOR_CLEAR'); return False
        self.event(s,'POST_CLEAR_CHALLENGE',id=cid,ref=ref); x['status']='CLEAR_UNDER_CHALLENGE'; return True
    def resolve(self,s,upheld,authority):
        x=self.states[s]; ok=x['status']=='CLEAR_UNDER_CHALLENGE' and authority
        self.event(s,'CLEAR_CHALLENGE_UPHELD' if ok and upheld else 'CLEAR_CHALLENGE_REJECTED' if ok else 'CHALLENGE_RESOLUTION_REJECTED')
        if ok: x['status']='ACTIVE' if upheld else 'CLEAR_AUTHORIZED'
        return ok
    def supersede(self,s,new): self.event(s,'CLAIM_SUPERSEDED',new_claim=new); self.states[s]['superseded_by']=new; self.claims.setdefault(new,[])
    def restore(self,s,events,expected):
        seq=[e.get('seq') for e in events]; ok=(len(events)==expected and seq==list(range(1,expected+1)) and bool(events) and events[0].get('event')=='NEGATIVE_STATE_CREATED')
        self.event(s,'RESTORE_CHECK',ok=ok)
        if not ok: self.states[s]['status']='UNKNOWN'
        return ok
    def accept(self,c):
        ids=self.claims.get(c,[]); return bool(ids) and all(self.states[s]['status']=='CLEAR_AUTHORIZED' for s in ids)

def fresh():
    m=NSL(); m.create('n','c'); return m

def vectors():
    out={}
    m=fresh(); m.retry('n','a2',True); out['NSL-001']=m.states['n']['status']=='ACTIVE'
    m=fresh(); m.remediate('n','e','S','C'); out['NSL-002']=m.states['n']['status']=='REMEDIATION_PROPOSED'
    m=fresh(); out['NSL-003']=not m.clear('n',True,'X','C',True,'S','C')
    m=fresh(); out['NSL-004']=not m.clear('n',False,'S','C',True,'S','C')
    m=fresh(); out['NSL-005']=not m.restore('n',[],1) and m.states['n']['status']=='UNKNOWN'
    m=fresh(); m.retry('n','a2',True); out['NSL-006']=len(m.states['n']['events'])==2 and m.states['n']['events'][1]['attempt_id']=='a2'
    m=fresh(); m.create('n2','c'); m.clear('n',True,'S','C',True,'S','C'); out['NSL-007']=not m.accept('c')
    m=fresh(); m.supersede('n','c2'); m.create('n2','c2'); out['NSL-008']=m.states['n']['status']=='ACTIVE' and m.claims['c2']==['n2']
    m=fresh(); m.clear('n',True,'S','C',True,'S','C'); out['NSL-009']=m.challenge('n','ch','late') and not m.accept('c')
    m=fresh(); m.clear('n',True,'S','C',True,'S','C'); m.challenge('n','ch','late'); m.resolve('n',True,True); out['NSL-010']=m.states['n']['status']=='ACTIVE'
    m=fresh(); m.clear('n',True,'S','C',True,'S','C'); m.challenge('n','ch','late'); m.resolve('n',False,True); out['NSL-011']=m.accept('c')
    m=fresh(); m.clear('n',True,'S','C',True,'S','C'); m.challenge('n','ch','late'); m.resolve('n',True,False); out['NSL-012']=m.states['n']['status']=='CLEAR_UNDER_CHALLENGE' and not m.accept('c')
    m=fresh(); bad=m.states['n']['events']+ [{'seq':3,'event':'GAP'}]; out['NSL-013']=not m.restore('n',bad,1) and m.states['n']['status']=='UNKNOWN'
    m=fresh(); out['NSL-014']=not m.clear('n',True,'S','OLD',True,'S','C')
    m=fresh(); m.create('n2','c'); m.clear('n',True,'S','C',True,'S','C'); m.clear('n2',True,'S','C',True,'S','C'); out['NSL-015']=m.accept('c')
    m=fresh(); m.clear('n',True,'S','C',True,'S','C'); first=m.challenge('n','same-id','late'); m.resolve('n',False,True); second=m.challenge('n','same-id','replayed'); out['NSL-016']=first and not second and m.states['n']['status']=='CLEAR_AUTHORIZED'
    return out

def explore():
    ops=('retry','retry_fail','remediate','remediate_bad','clear','clear_bad','challenge','uphold','reject')
    count=0; violations=[]
    for depth in range(1,5):
        for seq in product(ops,repeat=depth):
            m=fresh()
            for i,op in enumerate(seq):
                s=m.states['n']
                if op=='retry': m.retry('n',f'a{i}',True)
                elif op=='retry_fail': m.retry('n',f'a{i}',False)
                elif op=='remediate': m.remediate('n',f'e{i}','S','C')
                elif op=='remediate_bad': m.remediate('n',f'e{i}','X','C')
                elif op=='clear': m.clear('n',True,'S','C',True,'S','C')
                elif op=='clear_bad': m.clear('n',False,'S','C',True,'S','C')
                elif op=='challenge': m.challenge('n',f'ch{i}',f'ev{i}')
                elif op=='uphold': m.resolve('n',True,True)
                elif op=='reject': m.resolve('n',False,True)
                count+=1
                if s['status'] in ('CLEAR_UNDER_CHALLENGE','UNKNOWN') and m.accept('c'): violations.append((seq,s['status']))
    return count,violations

if __name__=='__main__':
    v=vectors(); n,violations=explore()
    print(f'VECTORS {sum(v.values())}/{len(v)} PASS')
    for k,ok in v.items(): print(k,'PASS' if ok else 'FAIL')
    print('BOUNDED_SEQUENCES',n); print('INVARIANT_VIOLATIONS',len(violations))
    if not all(v.values()) or violations: raise SystemExit(1)
