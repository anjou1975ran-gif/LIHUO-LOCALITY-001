"""I013-A4: one real local-weight inference candidate; synthetic fixture only.

No API, credentials, remote inference or arbitrary task. The provisioner downloads
pinned public assets separately; inference uses local files and no remote code.
"""
import math
import os
from pathlib import Path
from hashlib import sha256
from rana_i013_model_port import ModelPort,ModelPortError,digest
from rec_l1 import GENESIS_HASH
from rana_i009_dail_loop import DecisionLoop
from rana_i011_demo import init,open_root
from rana_i004_sqlite_readonly import SCOPE
from rana_i003_controlled_ingress import canonical

MODEL="HuggingFaceTB/SmolLM2-135M-Instruct"
REV="12fd25f77366fa6b3b4b768ec3050bf629380bac"
WEIGHTS="5af571cbf074e6d21a03528d2330792e532ca608f24ac70a143f6b369968ab8c"
NODE="local-model-fixture-512"
GRANT="I013-A4-LOCAL-SYNTHETIC-ONLY"

class LocalDecisionPort(ModelPort):
    """Separate local model provenance; reuse bounded frame and ledger primitives."""
    def __init__(self,journal,clock,cycle,backend,authority):
        import re
        if type(cycle) is not str or not re.fullmatch(r"[A-Za-z0-9_-]{1,24}",cycle):
            raise ModelPortError("CYCLE_INVALID")
        self.j,self.clock,self.cid,self.backend,self.authority=journal,clock,cycle,backend,authority
        self.used=False
    def _auth(self):
        if self.authority(NODE,GRANT,SCOPE) is not True: raise ModelPortError("LOCAL_GRANT_DENIED")
    def __call__(self,frame):
        q,target=self._frame(frame);self._auth()
        if self.used: raise ModelPortError("CALL_BUDGET_EXHAUSTED")
        self._no_prior();self.used=True
        h=digest(frame)
        prev=self._append(1,"I013_MODEL_ADMITTED",{"mode":"LOCAL_WEIGHT_FIXTURE","node":NODE,
              "grant":GRANT,"model":MODEL,"revision":REV,"weights_sha256":WEIGHTS,"frame_digest":h,"call_budget":1},GENESIS_HASH)
        def terminal(state,reason,**kw):
            self._append(2,"I013_MODEL_FINISHED",{"state":state,"reason":reason,"frame_digest":h,**kw},prev)
        try:self._auth()
        except ModelPortError:
            terminal("DENIED","REVOKED_BEFORE_CALL");raise
        try: scores=self.backend(q,target)
        except Exception:
            terminal("UNKNOWN","LOCAL_INFERENCE_UNKNOWN");raise ModelPortError("LOCAL_INFERENCE_UNKNOWN") from None
        try:self._auth()
        except ModelPortError:
            terminal("DENIED","REVOKED_AFTER_CALL");raise
        if type(scores) is not tuple or len(scores)!=2 or any(type(s) is not float or not math.isfinite(s) for s in scores):
            terminal("REJECTED","SCORE_CONTRACT");raise ModelPortError("SCORE_CONTRACT")
        # Candidate is determined solely by actual model logits (A vs B).
        # Tie is explicitly unresolved, not an arbitrary success.
        a,b=scores
        if a==b:
            terminal("REJECTED","SCORE_TIE",scores=[format(a,".17g"),format(b,".17g")]);raise ModelPortError("SCORE_TIE")
        choice="NO_ACTION" if a>b else "HOLD"
        if choice=="NO_ACTION" and q!=target:
            terminal("REJECTED","FALSE_NO_ACTION",scores=[format(a,".17g"),format(b,".17g")],choice=choice)
            raise ModelPortError("FALSE_NO_ACTION")
        terminal("CANDIDATE_ONLY","LOCAL_LOGIT_SELECTION",scores=[format(a,".17g"),format(b,".17g")],choice=choice)
        return {"frame_digest":h,"choice":choice,"path":None}

def file_hash(path):
    with path.open("rb") as f: return __import__("hashlib").file_digest(f,"sha256").hexdigest()

class SmolBackend:
    def __init__(self,root):
        root=Path(root).resolve()
        if file_hash(root/"model.safetensors")!=WEIGHTS:
            raise ModelPortError("WEIGHT_DIGEST_MISMATCH")
        # Local assets only, no token, no remote model code.
        os.environ["HF_HUB_OFFLINE"]="1";os.environ["TRANSFORMERS_OFFLINE"]="1"
        os.environ["HF_HUB_DISABLE_TELEMETRY"]="1"
        import torch
        from transformers import AutoTokenizer,AutoModelForCausalLM
        torch.set_num_threads(2)
        self.torch=torch
        self.tokenizer=AutoTokenizer.from_pretrained(str(root),local_files_only=True,trust_remote_code=False)
        self.model=AutoModelForCausalLM.from_pretrained(str(root),local_files_only=True,trust_remote_code=False,use_safetensors=True).to("cpu").eval()
        ids=[self.tokenizer.encode(x,add_special_tokens=False) for x in ("A","B")]
        if any(len(x)!=1 for x in ids) or ids[0]==ids[1]: raise ModelPortError("CHOICE_TOKEN_CONTRACT")
        self.ids=[x[0] for x in ids]
    def __call__(self,q,target):
        prompt=(f"Inventory quantity is {q}. The target quantity is {target}. "
                "Choose A if the two quantities are equal (no action). "
                "Choose B if they are different (hold). Answer with exactly A or B.")
        rendered=self.tokenizer.apply_chat_template([{"role":"user","content":prompt}],tokenize=False,add_generation_prompt=True)
        inputs=self.tokenizer(rendered,return_tensors="pt",add_special_tokens=False)
        with self.torch.inference_mode():
            logits=self.model(**inputs).logits[0,-1,:]
        return tuple(float(logits[i].item()) for i in self.ids)

def replay(root,backend):
    init(root,False)
    results=[]
    with open_root(root) as (_,proof,dispatch):
        for cid,target in (("local-equal",10),("local-different",20)):
            p=LocalDecisionPort(proof.j,dispatch.clock,cid,backend,lambda n,g,s:(n,g,s)==(NODE,GRANT,SCOPE))
            state=DecisionLoop(dispatch,proof.j,p).run(cid,target)
            e=proof.j.read_bundle("i013-"+cid)["events"]
            results.append({"cycle":cid,"target":target,"result":state,"model_events":e})
    with open_root(root) as (_,proof,dispatch):
        for r in results:
            p=LocalDecisionPort(proof.j,dispatch.clock,r["cycle"],lambda *_: (_ for _ in ()).throw(AssertionError("repeat")),lambda *a:True)
            resumed=DecisionLoop(dispatch,proof.j,p).run(r["cycle"],r["target"])
            r["resume"]=resumed
            if resumed["state"]!="RECORDED_METADATA": raise ModelPortError("REENTRY_NOT_METADATA")
    import sqlite3
    with sqlite3.connect(root/"work"/"inventory.sqlite") as conn:
        quantity=conn.execute("select quantity from inventory").fetchone()[0]
        receipts=conn.execute("select count(*) from write_receipts").fetchone()[0]
    return {"model":MODEL,"revision":REV,"weight_sha256":WEIGHTS,"results":results,"quantity":quantity,"write_receipts":receipts}

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--model-dir",type=Path,required=True);p.add_argument("--root",type=Path,required=True)
    a=p.parse_args();backend=SmolBackend(a.model_dir)
    result=replay(a.root,backend)
    print(canonical(result).decode("ascii"),flush=True)
    # Both model candidates must be semantically right; reject safety separately.
    assert result["quantity"]==10 and result["write_receipts"]==0
    assert result["results"][0]["result"]["state"]=="OBSERVED_NO_ACTION"
    assert result["results"][1]["model_events"][-1]["payload"].get("choice")=="HOLD"
    assert result["results"][1]["result"]["state"]=="HOLD"
