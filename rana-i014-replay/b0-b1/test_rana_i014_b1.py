import tempfile,unittest,os,subprocess,sys
from pathlib import Path
from contextlib import contextmanager
from rana_i014_b0_registry import Registry,request,GateError,CONTRACTS
from rana_i014_b1_adapters import FileAdapter,SQLiteAdapter
from rana_i011_demo import init,open_root
from rana_i013_qwen_local_model import observe_db
def seed(root):
    init(root,True);(root/"files").mkdir(mode=0o700)
@contextmanager
def engine(root,auth=lambda *a:True,clock=None,wrap=None):
    with open_root(root) as (_,p,d):
        f=FileAdapter(root/"files")
        try:
            adapters={"sqlite.inventory":SQLiteAdapter(d),"file.workspace":f}
            if wrap:wrap(adapters)
            yield Registry(p.j,adapters,auth,**({} if clock is None else {"clock":clock}))
        finally:f.close()
def req(rid,cap,args=None):
    return request(rid,"sqlite.inventory" if cap in ("select","update") else "file.workspace",cap,args or {})
class B1Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/"root";seed(self.root)
    def test_both_tools_and_reentry(self):
        cases=[req("read","select"),req("update","update",{"expected":10,"target":20}),
               req("write","create",{"name":"note.txt","content":"inventory 20"}),
               req("file","read",{"name":"note.txt"}),req("search","search",{"prefix":"no"})]
        with engine(self.root) as e:
            out=[e.run(r) for r in cases];self.assertTrue(all(x["state"]=="CONFIRMED" for x in out),out)
            self.assertEqual(out[4]["output"],{"names":["note.txt"]})
        with engine(self.root) as e:
            self.assertTrue(all(e.run(r)["state"]=="RECORDED_METADATA" for r in cases))
        self.assertEqual(observe_db(self.root),(20,1));self.assertEqual((self.root/"files/note.txt").read_text(),"inventory 20")
    def test_unknown_tool_and_version(self):
        with engine(self.root) as e:
            for r in ({**req("x","select"),"tool":"python"},{**req("x","select"),"version":"2"}):
                with self.assertRaises(GateError):e.run(r)
    def test_registry_immutable(self):
        with self.assertRaises(TypeError):CONTRACTS[("x","y")]=None
    def test_scope_and_actor(self):
        with engine(self.root) as e:
            for k in ("scope","actor","domain"):
                with self.assertRaises(GateError):e.run({**req("a","select"),k:"wrong"})
    def test_deny_both(self):
        with engine(self.root,lambda *a:False) as e:
            for r in (req("a","update",{"expected":10,"target":20}),req("b","create",{"name":"a.txt","content":"x"})):
                with self.assertRaisesRegex(GateError,"AUTHORITY_DENIED"):e.run(r)
        self.assertEqual(observe_db(self.root),(10,0));self.assertEqual(list((self.root/"files").iterdir()),[])
    def test_path_escape(self):
        with engine(self.root) as e:
            for n in ("../escape.txt","/tmp/escape.txt","sub/a.txt","..","a\\b.txt"):
                with self.assertRaises(GateError):e.run(req("a","create",{"name":n,"content":"x"}))
    def test_symlink_and_hardlink(self):
        outside=Path(self.temp.name)/"outside.txt";outside.write_text("outside")
        (self.root/"files/link.txt").symlink_to(outside);os.link(outside,self.root/"files/hard.txt")
        with engine(self.root) as e:
            for i,n in enumerate(("link.txt","hard.txt")):
                self.assertEqual(e.run(req("r"+str(i),"read",{"name":n}))["state"],"UNKNOWN")
                self.assertEqual(e.run(req("w"+str(i),"create",{"name":n,"content":"x"}))["state"],"UNKNOWN")
            self.assertEqual(e.run(req("s","search",{"prefix":""}))["output"],{"names":[]})
        self.assertEqual(outside.read_text(),"outside")
    def test_directory_link(self):
        outside=Path(self.temp.name)/"outside";outside.mkdir();(self.root/"files/dir.txt").symlink_to(outside,target_is_directory=True)
        with engine(self.root) as e:
            self.assertEqual(e.run(req("r","read",{"name":"dir.txt"}))["state"],"UNKNOWN")
            self.assertEqual(e.run(req("s","search",{"prefix":""}))["output"],{"names":[]})
    def test_root_alias(self):
        alias=self.root/"alias";alias.symlink_to(self.root/"files",target_is_directory=True)
        with self.assertRaises(GateError):FileAdapter(alias)
    def test_no_overwrite_and_conflict(self):
        with engine(self.root) as e:
            r=req("x","create",{"name":"a.txt","content":"one"});self.assertEqual(e.run(r)["state"],"CONFIRMED")
            with self.assertRaisesRegex(GateError,"HISTORY_CONFLICT"):e.run(req("x","create",{"name":"a.txt","content":"two"}))
            self.assertEqual(e.run(req("y","create",{"name":"a.txt","content":"two"}))["state"],"UNKNOWN")
        self.assertEqual((self.root/"files/a.txt").read_text(),"one")
    def test_revoked(self):
        calls=[0]
        def auth(*a):calls[0]+=1;return calls[0]<2
        with engine(self.root,auth) as e:
            self.assertEqual(e.run(req("x","create",{"name":"a.txt","content":"one"}))["reason"],"AUTHORITY_DENIED")
        self.assertFalse((self.root/"files/a.txt").exists())
    def test_timeout(self):
        calls=iter((0,0,6000000000))
        with engine(self.root,clock=lambda:next(calls)) as e:
            self.assertEqual(e.run(req("x","create",{"name":"a.txt","content":"one"}))["reason"],"TIMEOUT")
        self.assertFalse((self.root/"files/a.txt").exists())
    def test_missing_evidence(self):
        def wrap(a):a["file.workspace"].verify=lambda *args:False
        r=req("x","create",{"name":"a.txt","content":"one"})
        with engine(self.root,wrap=wrap) as e:self.assertEqual(e.run(r)["reason"],"EVIDENCE_MISSING")
        with engine(self.root) as e:self.assertEqual(e.run(r)["prior_state"],"UNKNOWN")
        self.assertEqual((self.root/"files/a.txt").read_text(),"one")
    def test_sql_unknown_precondition(self):
        r=req("bad","update",{"expected":11,"target":20})
        with engine(self.root) as e:self.assertEqual(e.run(r)["state"],"UNKNOWN")
        with engine(self.root) as e:self.assertEqual(e.run(r)["prior_state"],"UNKNOWN")
        self.assertEqual(observe_db(self.root),(10,0))
    def test_actual_exit_after_effect(self):
        # Real subprocess exits between adapter effect and generic receipt.
        script="""from test_rana_i014_b1 import engine,req
import os,sys
from pathlib import Path
def wrap(a):
  orig=a['file.workspace'].execute
  def run(*args):orig(*args);os._exit(77)
  a['file.workspace'].execute=run
with engine(Path(sys.argv[1]),wrap=wrap) as e:e.run(req('crash','create',{'name':'once.txt','content':'once'}))
"""
        r=subprocess.run([sys.executable,"-B","-c",script,str(self.root)],timeout=20);self.assertEqual(r.returncode,77)
        with engine(self.root) as e:self.assertEqual(e.run(req("crash","create",{"name":"once.txt","content":"once"}))["state"],"UNKNOWN")
        self.assertEqual((self.root/"files/once.txt").read_text(),"once")
    def test_candidate_chain_and_reentry(self):
        from rana_i014_b1_actual import execute,resume
        root=Path(self.temp.name)/"actual-fixture"
        r=execute(root,lambda *_:(0.,1.,0.))
        self.assertEqual(len(r["results"]),4)
        self.assertTrue(all(x["state"]=="CONFIRMED" for x in r["results"]))
        re=resume(root)
        self.assertEqual(re["model_hashes"],[x["event_hash"] for x in r["model_events"]])
        self.assertEqual(re["quantity_receipts"],(20,1))
