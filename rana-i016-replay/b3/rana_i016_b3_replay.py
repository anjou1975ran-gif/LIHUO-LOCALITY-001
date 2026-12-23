"""Finite B3 proof: local fixed Python execution; API and MCP offline mock only."""
import argparse,json
from pathlib import Path
from test_rana_i016_b3 import cases,seed,engine
from rana_i013_a6_recovery import events
from rana_i011_demo import open_root
def auth(actor,scope,domain,tool,version,cap):
    return (actor,scope,domain,version)==("actor-a","project-1","SYNTHETIC_WORK","1.0.0") and (tool,cap) in {
        ("python.fixed","statistics"),("python.fixed","scale"),("api.mock","lookup"),("mcp.mock","lookup")}
def run(root,output,resume):
    if not resume:seed(root)
    if resume:
        with open_root(root) as (_,p,d):
            for r in cases():
                h=events(p.j,"i014-"+r["id"])
                if len(h)!=2 or h[-1]["payload"].get("state")!="CONFIRMED":raise ValueError("NOT_COMPLETED_REPLAY")
    def no_reexecute(a):
        def forbidden(*x):raise AssertionError("REEXECUTION")
        for t in ("python.fixed","api.mock","mcp.mock"):a[t].execute=forbidden
    with engine(root,auth,wrap=no_reexecute if resume else None) as e:
        rows=[{"request":r,"result":e.run(r)} for r in cases()]
    output.write_text(json.dumps(rows,sort_keys=True),encoding="utf-8")
    print(json.dumps({"resume":resume,"results":rows},sort_keys=True),flush=True)
    assert all(x["result"]["state"]==("RECORDED_METADATA" if resume else "CONFIRMED") for x in rows)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--resume",action="store_true");a=p.parse_args();run(a.root,a.output,a.resume)
