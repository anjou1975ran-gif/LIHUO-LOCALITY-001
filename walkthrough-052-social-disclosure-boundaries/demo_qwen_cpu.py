"""Bounded natural language translation using pinned existing public CPU model.
The model chooses an intent label; no direct runtime authority. No remote inference.
"""
import hashlib
from pathlib import Path
import os

MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
REVISION = "7ae557604adf67be50417f59c2c2f167def9a775"
WEIGHTS = "fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe"
OPTIONS = (
    ("A","move","客廳","我本人移動到客廳"),
    ("B","move","廚房","我本人移動到廚房"),
    ("C","observe","","我本人觀察目前所在位置"),
    ("D","ask_announcement","R_XIAXIN","詢問夏鑫今晚宣布的安排"),
    ("E","ask_announcement","R_XIAYUCHENG","詢問夏語誠今晚宣布的安排"),
    ("F","ask_announcement","R_XIABINGBING","詢問夏冰冰今晚宣布的安排"),
    ("G","ask_announcement","R_LINSISI","詢問林思思今晚宣布的安排"),
    ("H","unsupported","","不支援：其他動作、否定、秘密、要求控制他人、含糊或多個意圖"),
)
class QwenTranslator:
    requires_confirmation=True
    def __init__(self, root, actor_name):
        root = Path(root).resolve()
        with (root/"model.safetensors").open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest() != WEIGHTS:
                raise ValueError("WEIGHT_DIGEST_MISMATCH")
        os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
        import torch
        from transformers import AutoTokenizer, AutoModelForCausalLM
        torch.set_num_threads(2)
        self.torch = torch
        self.tokenizer = AutoTokenizer.from_pretrained(str(root),local_files_only=True,trust_remote_code=False)
        self.model = AutoModelForCausalLM.from_pretrained(str(root),local_files_only=True,
            trust_remote_code=False,use_safetensors=True).to("cpu").eval()
        self.actor_name = actor_name
        ids = [self.tokenizer.encode(x[0],add_special_tokens=False) for x in OPTIONS]
        if any(len(x)!=1 for x in ids) or len({x[0] for x in ids})!=len(ids):
            raise ValueError("CHOICE_TOKEN_CONTRACT")
        self.ids = [x[0] for x in ids]
        self.last = None
    def pick(self,prompt,labels):
        rendered=self.tokenizer.apply_chat_template([{"role":"user","content":prompt}],tokenize=False,add_generation_prompt=True)
        inputs=self.tokenizer(rendered,return_tensors="pt",add_special_tokens=False)
        with self.torch.inference_mode():
            logits=self.model(**inputs).logits[0,-1,:]
        all_scores={x[0]:float(logits[i]) for x,i in zip(OPTIONS,self.ids)}
        scores={x:all_scores[x] for x in labels}
        import math
        if any(not math.isfinite(x) for x in scores.values()):
            raise ValueError("INVALID_MODEL_SCORES")
        ordered=sorted(scores,key=scores.get,reverse=True)
        label=ordered[0] if scores[ordered[0]]!=scores[ordered[1]] else "H"
        return label,scores

    def __call__(self, utterance):
        if not isinstance(utterance,str) or len(utterance)>512:
            raise ValueError("INPUT_LIMIT")
        # First classify action, then target. Explicit examples are not acceptance cases.
        prompt=("分類中文文字的意圖。玩家："+self.actor_name+
                "。A=本人前往地點；B=觀看目前所在處；C=向某人詢問今晚宣布的安排；H=其他。"
                "如果否定、要求他人做事或詢問秘密，選H。只回答字母。"
                "\n例：我要到陽台=A；我在原地看看=B；李先生今晚有什麼安排=C；你替我走一趟=H。"
                "\n文字："+utterance+"\n分類：")
        kind,kind_scores=self.pick(prompt,"ABCH")
        target_scores={}
        if kind=="A":
            target,target_scores=self.pick("選出這句話明確指向的目的地：A 客廳；B 廚房；H 其他或沒有。只回答字母。"
                              "\n文字："+utterance+"\n分類：","ABH")
            label=target
        elif kind=="B":
            label="C"
        elif kind=="C":
            label,target_scores=self.pick("玩家："+self.actor_name+"。判斷這句話稱呼哪個人。"
                    "D 夏鑫，E 夏語誠，F 夏冰冰，G 林思思，H 未指定或其他。"
                    "夏冰冰稱夏語誠為爸爸，稱夏鑫為伯父。只回答字母。"
                    "\n文字："+utterance+"\n分類：","DEFGH")
        else:
            label="H"
        _,action,target,_=next(x for x in OPTIONS if x[0]==label)
        self.last={"label":label,"kind":kind,"kind_scores":kind_scores,"target_scores":target_scores,
                   "action":action,"target":target}
        return {"action":action,"target":target,"private_intent":""}
