import copy
"""Local advisory intake fixture, not a Radar semantic scanner."""
from pilot import digest

def record(cycle, status, signals):
    if status not in ('AVAILABLE','UNAVAILABLE','GAP'): raise ValueError('status')
    if status!='AVAILABLE' and signals: raise ValueError('fabricated signals')
    for s in signals:
        if set(s)!= {'target_ref','tension_level','reason_refs','suggested_direction'} or not s['target_ref'] or not s['reason_refs']: raise ValueError('signal contract')
    b=dict(cycle=cycle,status=status,signals=copy.deepcopy(signals),standing='ADVISORY_ONLY',grant=None,dispatch=False,owner_review_required=True)
    return dict(body=b,sha256=digest(b))

def consume(r,pin,cycle):
    b=r['body']
    if digest(b)!=pin or r['sha256']!=pin or b['cycle']!=cycle: raise ValueError('pin or cycle')
    if b['standing']!='ADVISORY_ONLY' or b['grant'] is not None or b['dispatch'] is not False or b['owner_review_required'] is not True: raise ValueError('authority escalation')
    return 'OWNER_REVIEW' if b['status']=='AVAILABLE' else 'RADAR_GAP'
