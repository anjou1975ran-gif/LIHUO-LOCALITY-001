"""Actual A5 local model candidate -> B0 registry -> SQLite -> fixed File report.
File follow-up is a trusted task continuation, not a second model decision.
"""
from pathlib import Path
from rana_i014_b0_registry import Registry,request,digest
from rana_i014_b1_adapters import FileAdapter,SQLiteAdapter
from rana_i013_a5_action import ActionPort,ActionBackend,grant
from rana_i013_a6_recovery import events
from rana_i013_qwen_local_model import observe_db,MODEL,REV,WEIGHTS
from rana_i011_demo import init,open_root
from rana_i004_sqlite_readonly import ACTOR,SCOPE
from rana_i003_controlled_ingress import canonical
CID="b1-model"
def authorized(actor,scope,domain,tool,version,cap):
    return (actor,scope,domain,version)==(ACTOR,SCOPE,"SYNTHETIC_WORK","1.0.0") and (tool,cap) in {
        ("sqlite.inventory","select"),("sqlite.inventory","update"),("file.workspace","create"),("file.workspace","read"),("file.workspace","search")}
def frame(q,h):
    return {"WORLD":{"fixture":"inventory","scope":SCOPE},"RELATION":{"goal":"set_quantity","resource":"tea:1"},
        "STATE":{"item_id":1,"category":"tea","quantity":q,"observation_digest":h},
        "UNKNOWN":[],"OWNER":{"actor":ACTOR},"CONSTRAINT":{"target":20,"allowed_choice":["HOLD","NO_ACTION","UPDATE"],"authority":"RUNTIME_RECHECK","scope":SCOPE}}
def requests(candidate):
    return [request("b1-sql-update","sqlite.inventory","update",{"expected":10,"target":20},digest(candidate)),
            request("b1-file-create","file.workspace","create",{"name":"inventory.txt","content":"inventory quantity: 20\n"}),
            request("b1-file-read","file.workspace","read",{"name":"inventory.txt"}),
            request("b1-file-search","file.workspace","search",{"prefix":"inventory"})]
def execute(root,backend):
    init(root,True);(root/"files").mkdir(mode=0o700)
    with open_root(root) as (_,p,d):
        f=FileAdapter(root/"files")
        try:
            e=Registry(p.j,{"sqlite.inventory":SQLiteAdapter(d),"file.workspace":f},authorized)
            read=e.run(request("b1-sql-read","sqlite.inventory","select",{}))
            if read["state"]!="CONFIRMED":raise ValueError("READ_UNKNOWN")
            port=ActionPort(p.j,d.clock,CID,backend,grant(True),True)
            candidate=port(frame(read["output"]["quantity"],read["receipt_digest"]))
            result={"model":MODEL,"rev":REV,"weights":WEIGHTS,"read":read,"candidate":candidate,"model_events":events(p.j,"i013-"+CID),"results":[]}
            if candidate["choice"]!="UPDATE":return result
            for r in requests(candidate):
                out=e.run(r);result["results"].append(out)
                if out["state"]!="CONFIRMED":break
            return result
        finally:f.close()
def resume(root):
    with open_root(root) as (_,p,d):
        f=FileAdapter(root/"files")
        try:
            e=Registry(p.j,{"sqlite.inventory":SQLiteAdapter(d),"file.workspace":f},authorized)
            m=events(p.j,"i013-"+CID);terminal=m[-1]["payload"]
            assert terminal["choice"]=="UPDATE" and terminal["state"]=="CANDIDATE_ONLY"
            candidate={"frame_digest":terminal["frame_digest"],"choice":"UPDATE","path":{"operation":"update","item_id":1,"category":"tea","expected_quantity":10,"quantity":20}}
            planned=requests(candidate)
            for r in planned:
                h=events(p.j,"i014-"+r["id"])
                if len(h)!=2 or h[-1]["payload"].get("state")!="CONFIRMED":raise ValueError("NOT_COMPLETED_REPLAY")
            rs=[e.run(r) for r in planned]
            assert all(x["state"]=="RECORDED_METADATA" and x["prior_state"]=="CONFIRMED" for x in rs)
            assert observe_db(root)==(20,1)
            assert (root/"files/inventory.txt").read_text()=="inventory quantity: 20\n"
            return {"reentry":rs,"model_hashes":[x["event_hash"] for x in m],"quantity_receipts":observe_db(root)}
        finally:f.close()
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--model-dir",type=Path);p.add_argument("--resume",action="store_true")
    a=p.parse_args()
    if a.resume:print(canonical(resume(a.root)).decode("ascii"),flush=True)
    else:
        r=execute(a.root,ActionBackend(a.model_dir));print(canonical(r).decode("ascii"),flush=True)
        assert len(r["results"])==4 and all(x["state"]=="CONFIRMED" for x in r["results"])
