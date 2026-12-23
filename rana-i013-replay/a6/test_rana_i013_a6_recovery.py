import os,sys,tempfile,unittest,subprocess,json
from pathlib import Path
from rana_i013_a6_recovery import CheckpointLoop,recover
from rana_i009_dail_loop import reference_provider
from rana_i011_demo import init,open_root
from rana_i013_qwen_local_model import observe_db

CID="crash"; TARGET=20; EXIT=77
def crash(root,point):
    init(root,True)
    with open_root(root) as (_,p,d):
        original=p.j.append
        def append(e):
            if point=="before-intent" and e["event_type"]=="A6_INTENT":os._exit(EXIT)
            ret=original(e)
            if (point,e["event_type"]) in (("intent","A6_INTENT"),("outer","FIXTURE_DISPATCH_ADMITTED"),("child","FIXTURE_DB_WRITE_ADMITTED"),("outer-result","FIXTURE_DISPATCH_OBSERVED")):
                if point not in ("outer","outer-result") or e["payload"].get("route")=="db_write" or e["stream_id"]=="i006-i9-crash-act":os._exit(EXIT)
            return ret
        p.j.append=append
        original_apply=d.writer.apply
        def apply(*a,**kw):
            r=original_apply(*a,**kw)
            if point=="commit":os._exit(EXIT)
            return r
        d.writer.apply=apply
        CheckpointLoop(d,p.j,reference_provider).run(CID,TARGET)
    raise AssertionError("crash injection missed")
def run_recovery(root,kill=False):
    with open_root(root) as (_,p,d):
        if kill:
            original=d.writer.apply
            def apply(*a,**kw):
                original(*a,**kw);os._exit(EXIT)
            d.writer.apply=apply
        return recover(d,CID,TARGET)
class RecoveryTests(unittest.TestCase):
    def matrix(self,point,before,after,expected):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/"root"
            r=subprocess.run([sys.executable,"-B",__file__,"crash",str(root),point],capture_output=True,timeout=20)
            self.assertEqual(r.returncode,EXIT,r.stderr.decode())
            self.assertEqual(observe_db(root),before)
            r=subprocess.run([sys.executable,"-B",__file__,"recover",str(root)],capture_output=True,timeout=20)
            self.assertEqual(r.returncode,0,r.stderr.decode())
            result=json.loads(r.stdout);self.assertEqual(result["state"],expected)
            self.assertEqual(observe_db(root),after)
            again=run_recovery(root)
            self.assertEqual(again["state"],"RECORDED_METADATA" if expected=="CONFIRMED" else expected)
            self.assertEqual(observe_db(root),after)
            print(json.dumps({"point":point,"before":before,"after":after,"result":result,"repeat":again},sort_keys=True),flush=True)
    def test_no_intent(self):self.matrix("before-intent",(10,0),(10,0),"UNKNOWN")
    def test_never_admitted(self):self.matrix("intent",(10,0),(20,1),"CONFIRMED")
    def test_outer_admitted(self):self.matrix("outer",(10,0),(10,0),"UNKNOWN")
    def test_child_admitted(self):self.matrix("child",(10,0),(10,0),"UNKNOWN")
    def test_commit_gap(self):self.matrix("commit",(20,1),(20,1),"CONFIRMED")
    def test_outer_result_gap(self):self.matrix("outer-result",(20,1),(20,1),"CONFIRMED")
    def test_conflict(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/"root"
            self.assertEqual(subprocess.run([sys.executable,"-B",__file__,"crash",str(root),"intent"],timeout=20).returncode,EXIT)
            with open_root(root) as (_,p,d):
                self.assertEqual(recover(d,CID,21)["state"],"UNKNOWN")
                d.authority=lambda *a:False
                with self.assertRaisesRegex(ValueError,"CURRENT_WRITE_AUTHORITY"):recover(d,CID,TARGET)
            self.assertEqual(observe_db(root),(10,0))
    def seeded_crash(self,root,point):
        self.assertEqual(subprocess.run([sys.executable,"-B",__file__,"crash",str(root),point],timeout=20).returncode,EXIT)
    def test_recovery_crash_after_commit(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/"root";self.seeded_crash(root,"intent")
            self.assertEqual(subprocess.run([sys.executable,"-B",__file__,"recover-crash",str(root)],timeout=20).returncode,EXIT)
            self.assertEqual(observe_db(root),(20,1))
            self.assertEqual(run_recovery(root)["state"],"CONFIRMED")
            self.assertEqual(run_recovery(root)["state"],"RECORDED_METADATA")
            self.assertEqual(observe_db(root),(20,1))
    def test_precondition_drift(self):
        import sqlite3
        from contextlib import closing
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/"root";self.seeded_crash(root,"intent")
            with closing(sqlite3.connect(root/"work"/"inventory.sqlite")) as c,c:
                c.execute("update inventory set quantity=11 where item_id=1")
            self.assertEqual(run_recovery(root),{"state":"HOLD","reason":"PRECONDITION_CHANGED"})
            self.assertEqual(observe_db(root),(11,0))
    def test_after_commit_drift(self):
        import sqlite3
        from contextlib import closing
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/"root";self.seeded_crash(root,"commit")
            with closing(sqlite3.connect(root/"work"/"inventory.sqlite")) as c,c:
                c.execute("update inventory set quantity=21 where item_id=1")
            self.assertEqual(run_recovery(root)["state"],"APPLIED_UNCONFIRMED")
            self.assertEqual(observe_db(root),(21,1))
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="crash":crash(Path(sys.argv[2]),sys.argv[3])
    elif len(sys.argv)>1 and sys.argv[1]=="recover-crash":run_recovery(Path(sys.argv[2]),True)
    elif len(sys.argv)>1 and sys.argv[1]=="recover":print(json.dumps(run_recovery(Path(sys.argv[2]))))
    else:unittest.main()
