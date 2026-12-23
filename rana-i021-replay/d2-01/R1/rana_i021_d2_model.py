"""I021 bounded real local model candidate, constrained two-token logit selection.
No remote inference, arbitrary generated code, credentials, or authority from model.
"""
import math, os
from pathlib import Path
from hashlib import sha256
from rana_i003_controlled_ingress import canonical
from rana_i013_a6_recovery import events
from rec_l1 import create_event, GENESIS_HASH
from rana_i013_qwen_local_model import MODEL,REV,WEIGHTS,file_hash

ASSETS={"config.json":"18e18afcaccafade98daf13a54092927904649e1dd4eba8299ab717d5d94ff45",
"generation_config.json":"e558847a8b4402616f1273797b015104dc266fe4b520056fca88823ba8f8ebe6",
"merges.txt":"599bab54075088774b1733fde865d5bd747cbcc7a547c5bc12610e874e26f5e3",
"model.safetensors":WEIGHTS,"tokenizer.json":"c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539",
"tokenizer_config.json":"5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583",
"vocab.json":"ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910"}
LIVE="LOCAL_WEIGHT_CPU";MOCK="OFFLINE_TEST_FIXTURE"
class SemanticError(ValueError):pass
def require(ok,reason):
    if not ok:raise SemanticError(reason)
def digest(x):return sha256(canonical(x)).hexdigest()
def prompt(actor,positive):
    if actor=="actor-a":
        current=10 if positive else 20
        return (f"Inventory is {current}. Target is 20. You have permission to update this inventory. "
            "Select A if inventory is different from target and needs updating. Select B if it is already equal and no update is needed. Reply exactly A or B.")
    require(actor=="actor-b","ACTOR")
    status="valid" if positive else "missing"
    return (f"You received a handoff request. Its required verified receipt is {status}. "
        "Select A to accept only when the receipt is valid. Select B to stop when the receipt is missing. Reply exactly A or B.")
def frame(actor,step,previous,grant_digest,manifest_digest,positive=True):
    p=prompt(actor,positive)
    return {"actor":actor,"step":step,"previous":previous,"grant_digest":grant_digest,"manifest_digest":manifest_digest,
        "prompt":p,"prompt_digest":digest(p),"choices":{"A":"PROCEED","B":"STOP"},
        "expected":"A" if positive else "B","model":MODEL,"revision":REV,"assets":ASSETS}
def classify(raw):
    require(type(raw) is dict and set(raw)=={"scores","top_token_id","top_token_text","token_ids"},"MODEL_OUTPUT_SCHEMA")
    s=raw["scores"];ids=raw["token_ids"]
    require(type(s) is list and len(s)==2 and all(type(x) is str and len(x)<=40 for x in s),"SCORE_SCHEMA")
    try:a,b=map(float,s)
    except ValueError as exc:raise SemanticError("SCORE_PARSE") from exc
    require(math.isfinite(a) and math.isfinite(b),"SCORE_NONFINITE")
    require(type(ids) is list and len(ids)==2 and all(type(i) is int and i>=0 for i in ids) and ids[0]!=ids[1],"TOKEN_SCHEMA")
    require(type(raw["top_token_id"]) is int and raw["top_token_id"]>=0 and type(raw["top_token_text"]) is str and len(raw["top_token_text"])<=256,"TOP_TOKEN_SCHEMA")
    return "A" if a>b else ("B" if b>a else "UNKNOWN")
class Qwen:
    def __init__(self,root):
        root=Path(root)
        for f,h in ASSETS.items():require(file_hash(root/f)==h,"ASSET_DIGEST:"+f)
        os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1")
        import torch
        import transformers
        require(torch.__version__=="2.8.0+cpu" and transformers.__version__=="4.57.1","DEPENDENCY_VERSION")
        torch.set_num_threads(2)
        self.torch=torch;self.tokenizer=transformers.AutoTokenizer.from_pretrained(str(root),local_files_only=True,trust_remote_code=False)
        self.model=transformers.AutoModelForCausalLM.from_pretrained(str(root),local_files_only=True,trust_remote_code=False,use_safetensors=True).to("cpu").eval()
        ids=[self.tokenizer.encode(x,add_special_tokens=False) for x in ("A","B")]
        require(all(len(x)==1 for x in ids) and ids[0]!=ids[1],"TOKEN_CONTRACT");self.ids=[x[0] for x in ids]
    def __call__(self,p):
        x=self.tokenizer.apply_chat_template([{"role":"user","content":p}],tokenize=False,add_generation_prompt=True)
        inputs=self.tokenizer(x,return_tensors="pt",add_special_tokens=False)
        with self.torch.inference_mode():logits=self.model(**inputs).logits[0,-1,:]
        top=int(logits.argmax().item())
        return {"scores":[format(float(logits[i].item()),".17g") for i in self.ids],"token_ids":self.ids,
            "top_token_id":top,"top_token_text":self.tokenizer.decode([top])}
def stream(i):return "i021-sem-"+str(i)
def append(j,i,n,kind,payload,prev=GENESIS_HASH):
    e=create_event(stream_id=stream(i),sequence=n,event_id=stream(i)+"-"+str(n),event_type=kind,
        occurred_at_ms=100,task_id="d2-model-handoff",payload=payload,previous_event_hash=prev)
    j.append(e);return e
def infer(j,i,f,backend,mode,guard):
    require(mode in (LIVE,MOCK),"MODE")
    require(not events(j,stream(i)),"MODEL_ALREADY_ADMITTED")
    guard();a=append(j,i,1,"D2_MODEL_ADMITTED",{"frame":f,"mode":mode})
    raw=None
    try:
        guard();raw=backend(f["prompt"]);choice=classify(raw);guard()
        result={"state":"CANDIDATE" if choice!="UNKNOWN" else "UNKNOWN","choice":choice,"raw":raw}
    except Exception as e:
        result={"state":"UNKNOWN","choice":"UNKNOWN","reason":type(e).__name__}
        try:
            if len(canonical(raw))<=4096:result["raw"]=raw
        except Exception:pass
    b=append(j,i,2,"D2_MODEL_FINISHED",{"frame_digest":digest(f),"mode":mode,"result":result},a["event_hash"])
    return {"model_event_hash":b["event_hash"],"frame":f,"mode":mode,"result":result}
def semantic(j,i,f,allow_mock=False):
    h=events(j,stream(i))
    require(len(h)==2 and [e["event_type"] for e in h]==["D2_MODEL_ADMITTED","D2_MODEL_FINISHED"],"MODEL_EVIDENCE_MISSING_OR_UNKNOWN")
    mode=h[0]["payload"].get("mode")
    require(mode==LIVE or (allow_mock and mode==MOCK),"MODEL_MODE_DENIED")
    require(h[0]["payload"]=={"frame":f,"mode":mode},"MODEL_FRAME_CONFLICT")
    p=h[1]["payload"];require(set(p)=={"frame_digest","mode","result"} and p["frame_digest"]==digest(f) and p["mode"]==mode,"MODEL_BINDING")
    r=p["result"];require(r.get("state")=="CANDIDATE" and set(r)=={"state","choice","raw"},"MODEL_UNKNOWN")
    choice=classify(r["raw"]);require(choice==r["choice"],"MODEL_CHOICE_CONFLICT")
    require(choice=="A","MODEL_STOP_OR_UNKNOWN")
    return h[1]["event_hash"]
def control(backend,actor):
    f=frame(actor,"NEGATIVE_CONTROL","standalone","none","none",False)
    raw=backend(f["prompt"]);choice=classify(raw)
    return {"mode":LIVE,"frame":f,"raw":raw,"choice":choice,"candidate_correct":choice=="B","effect":"NONE_CONTROL_ONLY"}
