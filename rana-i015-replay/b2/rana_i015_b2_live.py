"""Finite actual public GETs. Raw bodies held in explicitly supplied evidence file.
Never feeds external text into model or executes it. Failed environment -> UNKNOWN."""
import argparse,json
from pathlib import Path
from test_rana_i015_b2 import calls,seed,engine
from rana_i015_b2_external import HTTPSGet
def authority(actor,scope,domain,tool,version,cap):
    return (actor,scope,domain,version)==("actor-a","project-1","SYNTHETIC_WORK","1.0.0") and (tool,cap) in {
        ("github.public","metadata"),("github.public","issue"),("github.public","commit"),("github.public","file"),("web.public","get")}
def run(root,output,resume=False):
    if not resume:seed(root)
    with engine(root,HTTPSGet(),authority) as e:
        results=[]
        for r in calls():
            v=e.run(r);results.append({"request":r,"result":v})
    output.write_text(json.dumps(results,sort_keys=True),encoding="utf-8")
    summary=[]
    for r in results:
        result=dict(r["result"]);out=result.get("output")
        if out:result["output"]={k:v for k,v in out.items() if k!="body_b64"};result["output"]["base64_len"]=len(out["body_b64"])
        summary.append({"id":r["request"]["id"],"result":result})
    print(json.dumps({"resume":resume,"results":summary},sort_keys=True),flush=True)
    if resume:return all(r["result"]["state"]=="RECORDED_METADATA" for r in results)
    return all(r["result"]["state"]=="CONFIRMED" for r in results)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--resume",action="store_true");a=p.parse_args()
    raise SystemExit(0 if run(a.root,a.output,a.resume) else 3)
