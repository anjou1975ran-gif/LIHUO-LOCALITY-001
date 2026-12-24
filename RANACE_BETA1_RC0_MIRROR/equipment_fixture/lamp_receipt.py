import copy
"""Fixture-only O9 observation custody; not a SAC implementation."""
from pilot import digest,checkpoint,restore

def record(r):
    if set(r)!=set('cycle round owner competition_ref observation_ref visibility dark_zones suppression closure status'.split()): raise ValueError('shape')
    if r['owner']!='MAIN_SAC_O9' or type(r['round']) is not int or r['round']<1 or not r['cycle'] or not r['competition_ref']: raise ValueError('identity')
    if r['status']=='OBSERVED':
        if not r['observation_ref'] or not isinstance(r['visibility'],dict) or not r['visibility'] or not isinstance(r['dark_zones'],list) or not isinstance(r['suppression'],list) or not r['closure']: raise ValueError('observation')
    elif r['status']=='MISSING':
        if r['observation_ref'] or r['visibility'] or r['dark_zones'] or r['suppression'] or r['closure']: raise ValueError('fabricated observation')
    else: raise ValueError('status')
    snapshot=copy.deepcopy(r)
    return {'body':snapshot,'sha256':digest(snapshot)}

def attach(state,r):
    e=record(r); return checkpoint({**state,'sources':[*state['sources'],'O9:'+e['sha256']]}),e

def consume(c,pin,e,epin,cycle,round_no):
    out=restore(c,pin)
    if record(e['body'])!=e or e['sha256']!=epin or 'O9:'+epin not in out['state']['sources']: raise ValueError('pin')
    r=e['body']
    if (r['cycle'],r['round'])!=(cycle,round_no): raise ValueError('round mismatch')
    return {'trace_dependency':'REFERENCE_READY' if r['status']=='OBSERVED' else 'HOLD','observation':r,'dispatch':False,'grant':None,'qualification':None}
