import copy
from contextlib import closing
import json, hashlib, sqlite3, pathlib, sys

def canonical(x): return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def digest(x): return hashlib.sha256(canonical(x)).hexdigest()
def checkpoint(state):
    validate(state)
    snapshot=copy.deepcopy(state)
    return {'state':snapshot,'sha256':digest(snapshot)}
def validate(s):
    if set(s)!= {'schema','owner','host','tasks','constraints','sources'} or s['schema']!=1 or s['owner']!='NODE-512' or s['host']!='EPHEMERAL': raise ValueError('profile/schema')
    if not isinstance(s['tasks'],list) or not isinstance(s['sources'],list) or not isinstance(s['constraints'],list): raise ValueError('shape')
    ids=set()
    for t in s['tasks']:
        if set(t)!= {'id','state','next','effect'} or t['id'] in ids or t['state'] not in ('ACTIVE','HOLD','OPEN','PENDING') or t['effect'] not in ('NONE','UNKNOWN'): raise ValueError('task')
        ids.add(t['id'])
def restore(envelope,expected):
    if set(envelope)!= {'state','sha256'} or digest(envelope['state'])!=envelope['sha256'] or envelope['sha256']!=expected: raise ValueError('digest')
    validate(envelope['state'])
    return {'state':copy.deepcopy(envelope['state']),'grant':None,'dispatch':False,'host_verified':False,'mode':'REFERENCE_ONLY','recheck_required':True}
def ledger(path,envelope):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS checkpoints (sha TEXT PRIMARY KEY, body BLOB NOT NULL)')
        db.execute('INSERT OR IGNORE INTO checkpoints VALUES (?,?)',(envelope['sha256'],canonical(envelope)))
        row=db.execute('SELECT body FROM checkpoints WHERE sha=?',(envelope['sha256'],)).fetchone()
        if row[0]!=canonical(envelope): raise ValueError('ledger mismatch')
    return envelope['sha256']
