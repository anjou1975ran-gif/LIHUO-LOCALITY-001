"""Zero-effect equipment custody integration; fixture inputs only."""
from pilot import checkpoint,restore,digest
import l9_receipt as l9, lamp_receipt as lamp, trace_receipt as trace, radar_receipt as radar

def build(state,method,retrieval,observation,radar_status,signals):
    if method!='PREPARED_NOT_CONSUMED': raise ValueError('method standing')
    c,l=l9.attach(state,retrieval)
    c,o=lamp.attach(c['state'],observation)
    cycle=observation['cycle']; n=observation['round']
    t=trace.render(c,c['sha256'],o,o['sha256'],cycle,n)
    r=radar.record(cycle,radar_status,signals)
    body=dict(method=method,l9=l,lamp=o,trace=t,radar=r,cycle=cycle,round=n)
    c=checkpoint({**c['state'],'sources':[*c['state']['sources'],'EQ:'+digest(body)]})
    return dict(save=c,equipment=body)

def reopen(packet,pin):
    c=packet['save']; b=packet['equipment']; out=restore(c,pin)
    if 'EQ:'+digest(b) not in out['state']['sources']: raise ValueError('equipment pin')
    l9.replay(c,pin,b['l9'],b['l9']['sha256'])
    expected=trace.render(c,pin,b['lamp'],b['lamp']['sha256'],b['cycle'],b['round'])
    if expected!=b['trace']: raise ValueError('trace linkage')
    return dict(dispatch=False,grant=None,binding='RECHECK_REQUIRED',method=b['method'],trace=trace.next_round(b['trace'],b['trace']['sha256'],b['cycle'],b['round']+1),radar=radar.consume(b['radar'],b['radar']['sha256'],b['cycle']))
