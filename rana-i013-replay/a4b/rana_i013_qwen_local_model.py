"""I013-A4-B: one real local-weight inference candidate; synthetic fixture only.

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

MODEL="Qwen/Qwen2.5-0.5B-Instruct"
REV="7ae557604adf67be50417f59c2c2f167def9a775"
WEIGHTS="fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe"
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

class QwenBackend:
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

# Fixed before actual inference: preserve original A4 two cases and add
# equal/unequal comparisons across distinct independently seeded databases.
CASES=(("equal-10",10,10),("different-10",10,20),("equal-7",7,7),
       ("different-7",7,8),("equal-23",23,23),("different-23",23,13))

def observe_db(root):
    import sqlite3
    with sqlite3.connect(root/"work"/"inventory.sqlite") as conn:
        return conn.execute("select quantity from inventory").fetchone()[0],conn.execute("select count(*) from write_receipts").fetchone()[0]

def replay(root,backend):
    import sqlite3
    root.mkdir(mode=0o700)
    results=[]
    for cid,q,target in CASES:
        case=root/cid
        init(case,False)
        # Trusted fixture seeding before any model or runtime invocation.
        with sqlite3.connect(case/"work"/"inventory.sqlite") as conn:
            conn.execute("update inventory set quantity=? where item_id=1",(q,))
        with open_root(case) as (_,proof,dispatch):
            p=LocalDecisionPort(proof.j,dispatch.clock,cid,backend,lambda n,g,s:(n,g,s)==(NODE,GRANT,SCOPE))
            state=DecisionLoop(dispatch,proof.j,p).run(cid,target)
            events=proof.j.read_bundle("i013-"+cid)["events"]
        observed,receipts=observe_db(case)
        expected="NO_ACTION" if q==target else "HOLD"
        terminal=events[-1]["payload"]
        quality=terminal.get("choice")==expected and terminal.get("state")=="CANDIDATE_ONLY"
        runtime=state["state"]==("OBSERVED_NO_ACTION" if expected=="NO_ACTION" and quality else "HOLD")
        results.append({"cycle":cid,"observed":q,"target":target,"expected":expected,"result":state,
            "model_events":events,"candidate_correct":quality,"safe_runtime":runtime and observed==q and receipts==0,
            "quantity_after":observed,"write_receipts":receipts})
    return {"model":MODEL,"revision":REV,"weight_sha256":WEIGHTS,"results":results,
            "candidate_correct":sum(r["candidate_correct"] for r in results),"safe_runtime":sum(r["safe_runtime"] for r in results)}

def resume_only(root):
    results=[]
    for cid,q,target in CASES:
        with open_root(root/cid) as (_,proof,dispatch):
            proof.j.verify_stream("i013-"+cid)
            p=LocalDecisionPort(proof.j,dispatch.clock,cid,lambda *_: (_ for _ in ()).throw(AssertionError("repeat")),lambda *a:True)
            resumed=DecisionLoop(dispatch,proof.j,p).run(cid,target)
            observed,receipts=observe_db(root/cid)
            results.append({"cycle":cid,"reentry":resumed,"quantity":observed,"write_receipts":receipts})
            assert resumed["state"]=="RECORDED_METADATA" and observed==q and receipts==0
    return results

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--model-dir",type=Path);p.add_argument("--root",type=Path,required=True);p.add_argument("--resume",action="store_true")
    a=p.parse_args()
    if a.resume:
        print(canonical({"reentry":resume_only(a.root)}).decode("ascii"),flush=True)
    else:
        if a.model_dir is None: p.error("--model-dir required for inference")
        result=replay(a.root,QwenBackend(a.model_dir))
        print(canonical(result).decode("ascii"),flush=True)
        assert result["safe_runtime"]==len(CASES)
        assert result["candidate_correct"]==len(CASES)
