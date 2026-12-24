"""Reference-only ordered checkpoint ledger; trusted external head required."""
from pilot import canonical,digest,restore
from contextlib import closing
import sqlite3,json
GENESIS='0'*64

def verify(events,head):
    prev=GENESIS; seen=set()
    for i,e in enumerate(events,1):
        if set(e)!= {'seq','prev','checkpoint','hash'}: raise ValueError('shape')
        body={k:v for k,v in e.items() if k!='hash'}
        if e['seq']!=i or e['prev']!=prev or digest(body)!=e['hash']: raise ValueError('chain')
        c=e['checkpoint']; restore(c,c['sha256'])
        if c['sha256'] in seen: raise ValueError('duplicate checkpoint')
        seen.add(c['sha256']); prev=e['hash']
    if prev!=head: raise ValueError('external head mismatch')
    return prev

def append(path,checkpoint,expected_head):
    restore(checkpoint,checkpoint['sha256'])
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        db.execute('CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, body BLOB NOT NULL)')
        rows=db.execute('SELECT seq,body FROM events ORDER BY seq').fetchall()
        events=[json.loads(b) for _,b in rows]
        if any(n!=e['seq'] for (n,_),e in zip(rows,events)): raise ValueError('row sequence')
        verify(events,expected_head)
        if any(e['checkpoint']['sha256']==checkpoint['sha256'] for e in events): return events,expected_head
        e={'seq':len(events)+1,'prev':expected_head,'checkpoint':checkpoint}; e['hash']=digest(e)
        db.execute('INSERT INTO events VALUES (?,?)',(e['seq'],canonical(e)))
        return events+[e],e['hash']
