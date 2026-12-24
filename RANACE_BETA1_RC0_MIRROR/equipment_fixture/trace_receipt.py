"""Fixture renderer of existing O9 material; no SAC or qualification authority."""
from lamp_receipt import consume
from pilot import digest

def render(c,pin,e,epin,cycle,round_no):
    o=consume(c,pin,e,epin,cycle,round_no); r=o['observation']
    body={'mode':'INTER_ROUND_COMPETITION_TRACE','cycle':cycle,'round':round_no,'lamp_ref':epin,'standing':'REFERENCE_ONLY' if o['trace_dependency']=='REFERENCE_READY' else 'PARTIAL','content':{k:r[k] for k in ('visibility','dark_zones','suppression','closure','observation_ref')},'provider_receipt':None,'dispatch':False,'grant':None}
    return {'body':body,'sha256':digest(body)}

def next_round(t,pin,cycle,round_no):
    b=t['body']
    if digest(b)!=pin or t['sha256']!=pin or b['cycle']!=cycle or b['round']+1!=round_no: raise ValueError('trace pin or round')
    return 'REFERENCE_READY' if b['standing']=='REFERENCE_ONLY' else 'HOLD'
