"""Offline text entry for the limited DEMO; no live LLM provider."""
import json
from pathlib import Path
import os
import tempfile
from demo_session import DemoSession
from demo_checkpoint import checkpoint, restore
from demo_opening import opening

def offline_translator(text):
    commands = {"去廚房":("move","廚房"),"去客廳":("move","客廳"),
                "觀察":("observe",""),"問夏鑫今晚安排":("ask_announcement","R_XIAXIN"),
                "問林思思今晚安排":("ask_announcement","R_LINSISI")}
    action,target = commands.get(text,("unsupported",""))
    return {"action":action,"target":target,"private_intent":""}

def write_checkpoint(path, session):
    path = Path(path)
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as f:
        temporary = f.name
        try:
            json.dump(checkpoint(session), f, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            os.unlink(temporary)
            raise
    try:
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

def main(save_path=None, translator=None, actor="R_XIABINGBING"):
    translator = translator or offline_translator
    session = DemoSession(opening(),actor,translator)
    saved = None
    print("豪門壽宴｜離線技術 DEMO｜19:30" if translator is offline_translator else "豪門壽宴｜本地語義 DEMO｜19:30")
    print("指令：角色／確認／取消／去廚房／去客廳／觀察／問夏鑫今晚安排／問林思思今晚安排／.／save／load／quit")
    while True:
        try:
            command = input("> ").strip()
        except (EOFError,KeyboardInterrupt):
            break
        if command == "quit":
            break
        if command == "save":
            saved = json.dumps(checkpoint(session),ensure_ascii=False)
            if save_path is not None:
                try:
                    write_checkpoint(save_path, session)
                except OSError:
                    print("磁碟存檔失敗，遊戲仍可繼續")
                    continue
            print("暫存完成" if save_path is not None else "暫存完成（僅本程序記憶體）")
        elif command == "load":
            if save_path is not None and Path(save_path).is_file():
                try:
                    saved = Path(save_path).read_text(encoding="utf-8")
                except (OSError, UnicodeError):
                    print("存檔讀取失敗，保留目前遊戲")
                    continue
            if saved is None:
                print("沒有暫存")
            else:
                try:
                    candidate = restore(json.loads(saved),opening,translator)
                    if candidate.actor != actor:
                        raise ValueError("SESSION_ACTOR_MISMATCH")
                except (ValueError, KeyError, TypeError):
                    print("存檔無效，保留目前遊戲")
                else:
                    session = candidate
                    print(session.observe())
        elif command:
            print(json.dumps(session.submit(command),ensure_ascii=False))

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--save-path", default=None)
    parser.add_argument("--local-model", default=None, help="Existing loopback Ollama model; no automatic install")
    parser.add_argument("--qwen-model-dir", default=None, help="Existing verified local Qwen assets")
    parser.add_argument("--actor", choices=("R_XIAXIN","R_XIAYUCHENG","R_XIABINGBING","R_LINSISI"), default="R_XIABINGBING")
    args = parser.parse_args()
    from demo_local_translator import LocalTranslator
    if args.local_model and args.qwen_model_dir:
        parser.error("choose one local translator")
    translator=LocalTranslator(args.local_model) if args.local_model else None
    if args.qwen_model_dir:
        from demo_qwen_cpu import QwenTranslator
        from demo_role_knowledge import ROLES
        translator=QwenTranslator(args.qwen_model_dir,ROLES[args.actor].name)
    main(args.save_path,translator,args.actor)
