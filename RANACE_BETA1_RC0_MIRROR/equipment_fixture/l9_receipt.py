import copy
"""Reference-only L9 return custody; never invokes a connector or imports authority."""
from pilot import digest,checkpoint,restore
from chain import append
import re

def record(r):
    if set(r)!=set('capability version caller source blob status binding interface_ref gap'.split()): raise ValueError('shape')
    if (r['capability'],r['version'],r['caller'])!=('RETRIEVAL_MODULE','L9REG-1.3.2','NODE-512'): raise ValueError('identity')
    if not r['source'] or not r['interface_ref']: raise ValueError('reference')
    if r['status']=='SUCCESS':
        if r['binding']!='CONNECTOR_BOUND' or not re.fullmatch('[0-9a-f]{40}',r['blob']) or r['gap']: raise ValueError('success evidence')
    elif r['status'] in ('UNAVAILABLE','FAILED','PARTIAL'):
        if not r['gap']: raise ValueError('missing gap')
    else: raise ValueError('status')
    snapshot=copy.deepcopy(r)
    return {'body':snapshot,'sha256':digest(snapshot)}

def attach(state,r):
    e=record(r); s={**state,'sources':list(state['sources'])+[ 'L9:'+e['sha256']]}; return checkpoint(s),e

def replay(c,pin,e,receipt_pin):
    out=restore(c,pin)
    if record(e['body'])!=e or e['sha256']!=receipt_pin or 'L9:'+receipt_pin not in out['state']['sources']: raise ValueError('receipt pin')
    return {**out,'binding':'RECHECK_REQUIRED','historical_return':e['body']['status']}
