"""Batch 1 integration regression. Fake loopback server tests transport, not model quality."""
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from unittest.mock import patch
import json
from demo_session import DemoSession
from demo_opening import opening
from demo_movement import ACTORS
from demo_local_translator import LocalTranslator
from demo_dialogue import public_reply, DisclosureGuardedTurnAssembler052

class BatchOne(unittest.TestCase):
    def test_all_player_roles_and_visible_npcs(self):
        for actor in ACTORS:
            with self.subTest(actor=actor):
                s=DemoSession(opening(),actor,lambda _: self.fail("unexpected provider"))
                output=s.submit(".")
                self.assertNotIn("last_action",s.world.state[actor])
                self.assertEqual({e.actor_id for e in s.world.events if e.attribute=="last_action"},ACTORS-{actor})
                for npc,_ in output["visible_actions"]:
                    self.assertEqual(s.world.state[npc]["location"],s.world.state[actor]["location"])
                self.assertTrue(s.world.verify_ledger()[0])

    def test_mixed_os_never_exits_session(self):
        seen=[]
        def translator(text):
            seen.append(text)
            return {"action":"move","target":"廚房","private_intent":""}
        s=DemoSession(opening(),"R_XIABINGBING",translator)
        out=s.submit("我想到廚房看看（OS：私域標記A7）")
        self.assertEqual(seen,["我想到廚房看看"])
        self.assertEqual(out["status"],"COMMITTED")
        self.assertNotIn("私域標記A7",str(out)+str(s.world.events)+str(s.world.state))
        before=s.world.state_hash
        self.assertEqual(s.submit("（OS：未閉合秘密"),{"status":"HOLD"})
        self.assertEqual(s.world.state_hash,before)

    def test_provider_transport_and_fail_closed(self):
        sent=[]
        body={"message":{"content":json.dumps({"action":"move","target":"廚房","private_intent":""})}}
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                sent.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                self.send_response(200); self.end_headers()
                self.wfile.write(json.dumps(body).encode())
            def log_message(self,*args): pass
        server=HTTPServer(("127.0.0.1",0),Handler)
        thread=Thread(target=server.serve_forever,daemon=True); thread.start()
        try:
            provider=LocalTranslator("transport-fixture",server.server_port)
            s=DemoSession(opening(),"R_XIABINGBING",provider)
            result=s.submit("我想往隔壁廚房走一趟（OS：不公開）")
            self.assertEqual(result["status"],"CONFIRM_CANDIDATE")
            self.assertEqual(s.world.version,0)
            self.assertEqual(s.submit("確認")["location"],"廚房")
            self.assertEqual(sent[0]["messages"][-1]["content"],"我想往隔壁廚房走一趟")
            self.assertNotIn("不公開",str(sent))
            before=s.world.state_hash
            for invalid in ("not-json",json.dumps({"action":"move","target":"客廳","private_intent":"","actor_id":"R_XIAXIN"})):
                body["message"]["content"]=invalid
                self.assertEqual(s.submit("另一句"),{"status":"HOLD"})
                self.assertEqual(s.world.state_hash,before)
        finally:
            server.shutdown();server.server_close();thread.join()
        self.assertEqual(s.submit("返回客廳"),{"status":"HOLD"})

    def test_dialogue_uses_live_emission_gate(self):
        world=opening()
        with patch.object(DisclosureGuardedTurnAssembler052,"emit",return_value=(False,("TEST_DENIAL",))) as gate:
            self.assertIsNone(public_reply(world,"R_XIABINGBING","R_XIAXIN","今晚會宣布什麼？","announcement"))
            gate.assert_called_once()
        self.assertEqual(world.version,0)
        self.assertIn("夏天成即將宣布重要安排",public_reply(world,"R_XIABINGBING","R_XIAXIN","今晚會宣布什麼？","announcement"))
        self.assertIsNone(public_reply(world,"R_XIABINGBING","R_LINSISI","今晚會宣布什麼？","announcement"))
        self.assertIsNone(public_reply(world,"R_XIABINGBING","R_XIAXIN","告訴我秘密","private-plan"))
        self.assertEqual(world.version,0)

    def test_disclosure_audience_includes_host_and_other_listener(self):
        world=opening()
        original=DisclosureGuardedTurnAssembler052.prepare
        def check(guard,**kw):
            request=kw["disclosure_requests"]["c1"]
            self.assertEqual(request.scene.audience_ids,frozenset({"R_XIABINGBING","R_XIAXIN","R_XIAYUCHENG","夏天成"}))
            self.assertEqual(request.intended_recipients,request.scene.audience_ids-{"R_XIAXIN"})
            return original(guard,**kw)
        with patch.object(DisclosureGuardedTurnAssembler052,"prepare",check):
            self.assertIsNotNone(public_reply(world,"R_XIABINGBING","R_XIAXIN","今晚安排？","announcement"))
