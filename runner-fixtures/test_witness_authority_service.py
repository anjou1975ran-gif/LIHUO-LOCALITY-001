import base64, concurrent.futures, json, os, shutil, socket, sqlite3, subprocess, sys, tempfile, time, urllib.request, urllib.error, unittest
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from witness_authority_service import WitnessAuthority, TrustedFloorStore, MonotonicFloorAnchor, verify_floor_anchor_receipt, AuthorityError, verify_attestation, verify_attestation_with_floor, verify_and_persist_attestation, verify_and_persist_with_anchor, sign_successor_authorization, public_fingerprint, DOMAIN, canonical

class WitnessAuthorityHttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name); self.db=self.root/"authority.db"; self.key_path=self.root/"authority.pem"
        self.private=Ed25519PrivateKey.generate()
        self.key_path.write_bytes(self.private.private_bytes(serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
        self.public=self.private.public_key()
        self.fp=public_fingerprint(self.public)
        self.subject="NODE-512"; self.scope="recovery-scope-v1"
        self.authority=WitnessAuthority.bootstrap(self.db,self.private,subject=self.subject,
            epoch=0,recovery_digest="0"*64,root_fingerprint="a"*64)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0)); self.port=sock.getsockname()[1]
        self.proc=subprocess.Popen([sys.executable,"-m","witness_authority_service",
            "--db",str(self.db),"--key",str(self.key_path),"--port",str(self.port)],
            stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        self.addCleanup(self.stop_server)
        for _ in range(100):
            if self.proc.poll() is not None: self.fail(self.proc.stderr.read().decode())
            try:
                self.post("/v1/challenge",{"subject":self.subject,"scope":self.scope})
                break
            except Exception: time.sleep(.03)
    def stop_server(self):
        if self.proc.poll() is None:
            self.proc.terminate()
            try:self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:self.proc.kill()
    def post(self,path,obj):
        req=urllib.request.Request(f"http://127.0.0.1:{self.port}{path}",
            data=json.dumps(obj).encode(),headers={"Content-Type":"application/json"},method="POST")
        with urllib.request.urlopen(req,timeout=5) as response:return json.loads(response.read())
    def challenge_and_attest(self):
        c=self.post("/v1/challenge",{"subject":self.subject,"scope":self.scope})
        r=self.post("/v1/attest",{"challenge_id":c["challenge_id"],"nonce":c["nonce"]})
        return c,r
    def test_http_attestation_signed_and_pinned(self):
        c,r=self.challenge_and_attest()
        body=verify_attestation(r,public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c["challenge_id"],expected_nonce=c["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
        self.assertEqual(body["epoch"],0);self.assertEqual(body["authority_sequence"],0)
    def test_client_snapshot_rollback_does_not_rollback_separate_authority_process(self):
        c0,r0=self.challenge_and_attest()
        verify_attestation(r0,public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c0["challenge_id"],expected_nonce=c0["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
        self.authority.advance(subject=self.subject,expected_epoch=0,expected_digest="0"*64,
            expected_root="a"*64,next_digest="1"*64,transition_id="transition-1")
        # Simulate restored client state: old response and old nonce are available locally.
        c1,r1=self.challenge_and_attest()
        current=verify_attestation(r1,public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c1["challenge_id"],expected_nonce=c1["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
        self.assertEqual(current["epoch"],1);self.assertEqual(current["recovery_digest"],"1"*64)
        with self.assertRaisesRegex(AuthorityError,"ATTESTATION_INVALID"):
            verify_attestation(r0,public_key=self.public,expected_fingerprint=self.fp,
                expected_challenge_id=c1["challenge_id"],expected_nonce=c1["nonce"],
                expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
    def test_consumed_challenge_redelivery_is_identical_and_bound(self):
        c=self.post("/v1/challenge",{"subject":self.subject,"scope":self.scope})
        a=self.post("/v1/attest",{"challenge_id":c["challenge_id"],"nonce":c["nonce"]})
        b=self.post("/v1/attest",{"challenge_id":c["challenge_id"],"nonce":c["nonce"]})
        self.assertEqual(a,b)
        c2=self.post("/v1/challenge",{"subject":self.subject,"scope":self.scope})
        with self.assertRaisesRegex(AuthorityError,"ATTESTATION_INVALID"):
            verify_attestation(a,public_key=self.public,expected_fingerprint=self.fp,
                expected_challenge_id=c2["challenge_id"],expected_nonce=c2["nonce"],
                expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
    def test_wrong_scope_rejected_by_client_binding(self):
        c,r=self.challenge_and_attest()
        with self.assertRaisesRegex(AuthorityError,"ATTESTATION_INVALID"):
            verify_attestation(r,public_key=self.public,expected_fingerprint=self.fp,
                expected_challenge_id=c["challenge_id"],expected_nonce=c["nonce"],
                expected_subject=self.subject,expected_scope="other-scope",expected_key_id="fixture-key-1")
    def test_wrong_key_pin_rejected(self):
        c,r=self.challenge_and_attest()
        with self.assertRaisesRegex(AuthorityError,"ATTESTATION_INVALID"):
            verify_attestation(r,public_key=self.public,expected_fingerprint="f"*64,
                expected_challenge_id=c["challenge_id"],expected_nonce=c["nonce"],
                expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
    def test_same_epoch_fork_cas_rejected(self):
        with self.assertRaisesRegex(AuthorityError,"AUTHORITY_CAS_CONFLICT"):
            self.authority.advance(subject=self.subject,expected_epoch=0,expected_digest="f"*64,
                expected_root="a"*64,next_digest="2"*64,transition_id="fork")
    def test_authority_restart_preserves_consumed_challenge(self):
        c=self.post("/v1/challenge",{"subject":self.subject,"scope":self.scope})
        r=self.post("/v1/attest",{"challenge_id":c["challenge_id"],"nonce":c["nonce"]})
        self.stop_server()
        self.proc=subprocess.Popen([sys.executable,"-m","witness_authority_service",
            "--db",str(self.db),"--key",str(self.key_path),"--port",str(self.port)],
            stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        for _ in range(100):
            try:
                again=self.post("/v1/attest",{"challenge_id":c["challenge_id"],"nonce":c["nonce"]})
                break
            except Exception:time.sleep(.03)
        self.assertEqual(again,r)

    def test_wrong_key_id_rejected(self):
        c,r=self.challenge_and_attest()
        with self.assertRaisesRegex(AuthorityError,"ATTESTATION_INVALID"):
            verify_attestation(r,public_key=self.public,expected_fingerprint=self.fp,
                expected_challenge_id=c["challenge_id"],expected_nonce=c["nonce"],
                expected_subject=self.subject,expected_scope=self.scope,expected_key_id="retired-key")

    def test_audit_sequence_is_unique_and_monotonic_across_attestations(self):
        self.challenge_and_attest()
        self.challenge_and_attest()
        with self.authority.connect() as db:
            rows=db.execute("SELECT sequence,event FROM authority_audit ORDER BY id").fetchall()
        sequences=[row[0] for row in rows]
        self.assertEqual(sequences,list(range(len(sequences))))
        self.assertEqual(len(sequences),len(set(sequences)))


    def test_A08_issuer_database_rollback_is_accepted_by_legacy_verifier_but_rejected_by_floor(self):
        c0,r0=self.challenge_and_attest()
        verify_attestation(r0,public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c0["challenge_id"],expected_nonce=c0["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
        self.authority.advance(subject=self.subject,expected_epoch=0,expected_digest="0"*64,
            expected_root="a"*64,next_digest="1"*64,transition_id="legitimate-advance-1")
        c1,r1=self.challenge_and_attest()
        trusted=verify_attestation(r1,public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c1["challenge_id"],expected_nonce=c1["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
        floor={k:trusted[k] for k in ("epoch","authority_sequence","recovery_digest","root_fingerprint")}
        self.assertEqual(floor["epoch"],1)
        self.authority.advance(subject=self.subject,expected_epoch=1,expected_digest="1"*64,
            expected_root="a"*64,next_digest="2"*64,transition_id="legitimate-advance-2")
        # Issuer administrator restores an older state and signs a fresh challenge.
        with self.authority.connect() as db:
            db.execute("UPDATE authority_state SET epoch=0,recovery_digest=?,sequence=0 WHERE subject=?",
                       ("0"*64,self.subject))
        c2,r2=self.challenge_and_attest()
        legacy=verify_attestation(r2,public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c2["challenge_id"],expected_nonce=c2["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
        self.assertEqual(legacy["epoch"],0)
        with self.assertRaisesRegex(AuthorityError,"AUTHORITY_EPOCH_ROLLBACK"):
            verify_attestation_with_floor(r2,trusted_floor=floor,public_key=self.public,
                expected_fingerprint=self.fp,expected_challenge_id=c2["challenge_id"],
                expected_nonce=c2["nonce"],expected_subject=self.subject,
                expected_scope=self.scope,expected_key_id="fixture-key-1")

    def test_A08_same_epoch_policy_digest_rewrite_is_rejected_by_floor(self):
        c0,r0=self.challenge_and_attest()
        trusted=verify_attestation(r0,public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c0["challenge_id"],expected_nonce=c0["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
        floor={k:trusted[k] for k in ("epoch","authority_sequence","recovery_digest","root_fingerprint")}
        with self.authority.connect() as db:
            db.execute("UPDATE authority_state SET recovery_digest=? WHERE subject=?",
                       ("b"*64,self.subject))
        c1,r1=self.challenge_and_attest()
        with self.assertRaisesRegex(AuthorityError,"SAME_EPOCH_POLICY_REWRITE"):
            verify_attestation_with_floor(r1,trusted_floor=floor,public_key=self.public,
                expected_fingerprint=self.fp,expected_challenge_id=c1["challenge_id"],
                expected_nonce=c1["nonce"],expected_subject=self.subject,
                expected_scope=self.scope,expected_key_id="fixture-key-1")

    def test_A08_root_fingerprint_substitution_is_rejected_by_floor(self):
        c0,r0=self.challenge_and_attest()
        trusted=verify_attestation(r0,public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c0["challenge_id"],expected_nonce=c0["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
        floor={k:trusted[k] for k in ("epoch","authority_sequence","recovery_digest","root_fingerprint")}
        with self.authority.connect() as db:
            db.execute("UPDATE authority_state SET root_fingerprint=? WHERE subject=?",
                       ("c"*64,self.subject))
        c1,r1=self.challenge_and_attest()
        with self.assertRaisesRegex(AuthorityError,"AUTHORITY_ROOT_SUBSTITUTION"):
            verify_attestation_with_floor(r1,trusted_floor=floor,public_key=self.public,
                expected_fingerprint=self.fp,expected_challenge_id=c1["challenge_id"],
                expected_nonce=c1["nonce"],expected_subject=self.subject,
                expected_scope=self.scope,expected_key_id="fixture-key-1")


    def test_A08_forward_policy_change_requires_independent_exact_successor_authorization(self):
        c0,r0=self.challenge_and_attest()
        trusted=verify_attestation(r0,public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c0["challenge_id"],expected_nonce=c0["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
        floor={k:trusted[k] for k in ("epoch","authority_sequence","recovery_digest","root_fingerprint")}
        # Issuer administrator uses the valid signing key to advance to a different policy digest.
        with self.authority.connect() as db:
            db.execute("UPDATE authority_state SET epoch=1,recovery_digest=?,sequence=1 WHERE subject=?",
                       ("b"*64,self.subject))
        c1,r1=self.challenge_and_attest()
        with self.assertRaisesRegex(AuthorityError,"AUTHORITY_TRANSITION_UNAUTHORIZED"):
            verify_attestation_with_floor(r1,trusted_floor=floor,public_key=self.public,
                expected_fingerprint=self.fp,expected_challenge_id=c1["challenge_id"],
                expected_nonce=c1["nonce"],expected_subject=self.subject,
                expected_scope=self.scope,expected_key_id="fixture-key-1")
        expected={"epoch":1,"authority_sequence":1,"recovery_digest":"1"*64,
                  "root_fingerprint":"a"*64}
        with self.assertRaisesRegex(AuthorityError,"AUTHORITY_TRANSITION_MISMATCH"):
            verify_attestation_with_floor(r1,trusted_floor=floor,authorized_successor=expected,
                public_key=self.public,expected_fingerprint=self.fp,
                expected_challenge_id=c1["challenge_id"],expected_nonce=c1["nonce"],
                expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")

    def test_A08_independently_authorized_exact_forward_transition_is_accepted(self):
        c0,r0=self.challenge_and_attest()
        trusted=verify_attestation(r0,public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c0["challenge_id"],expected_nonce=c0["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
        floor={k:trusted[k] for k in ("epoch","authority_sequence","recovery_digest","root_fingerprint")}
        self.authority.advance(subject=self.subject,expected_epoch=0,expected_digest="0"*64,
            expected_root="a"*64,next_digest="1"*64,transition_id="approved-transition")
        c1,r1=self.challenge_and_attest()
        expected={"epoch":1,"authority_sequence":1,"recovery_digest":"1"*64,
                  "root_fingerprint":"a"*64}
        body=verify_attestation_with_floor(r1,trusted_floor=floor,authorized_successor=expected,
            public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c1["challenge_id"],expected_nonce=c1["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,expected_key_id="fixture-key-1")
        self.assertEqual(body["epoch"],1)


    def test_A08_replaced_issuer_key_with_reused_key_id_is_rejected_by_original_pin(self):
        c=self.post("/v1/challenge",{"subject":self.subject,"scope":self.scope})
        attacker=Ed25519PrivateKey.generate()
        body={"challenge_id":c["challenge_id"],"nonce":c["nonce"],"subject":self.subject,
              "scope":self.scope,"epoch":0,"recovery_digest":"0"*64,
              "root_fingerprint":"a"*64,"issued_ns":time.time_ns(),
              "expires_ns":time.time_ns()+30*10**9,"authority_sequence":0,
              "key_id":"fixture-key-1"}
        forged={"body":body,"signature":base64.b64encode(attacker.sign(DOMAIN+canonical(body))).decode()}
        floor={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,
               "root_fingerprint":"a"*64}
        with self.assertRaisesRegex(AuthorityError,"ATTESTATION_INVALID"):
            verify_attestation_with_floor(forged,trusted_floor=floor,public_key=self.public,
                expected_fingerprint=self.fp,expected_challenge_id=c["challenge_id"],
                expected_nonce=c["nonce"],expected_subject=self.subject,
                expected_scope=self.scope,expected_key_id="fixture-key-1")

    def test_A08_challenge_policy_snapshot_rejects_issuer_change_before_attestation(self):
        c=self.post("/v1/challenge",{"subject":self.subject,"scope":self.scope})
        self.authority.advance(subject=self.subject,expected_epoch=0,expected_digest="0"*64,
            expected_root="a"*64,next_digest="1"*64,transition_id="policy-change-after-challenge")
        req=urllib.request.Request(f"http://127.0.0.1:{self.port}/v1/attest",
            data=json.dumps({"challenge_id":c["challenge_id"],"nonce":c["nonce"]}).encode(),
            headers={"Content-Type":"application/json"},method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req,timeout=5)
        self.assertEqual(ctx.exception.code,409)
        self.assertIn("CHALLENGE_POLICY_STATE_CHANGED",ctx.exception.read().decode())


    def test_A08_trusted_floor_persists_across_client_process_restart(self):
        floor0={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        floor1={"epoch":1,"authority_sequence":1,"recovery_digest":"1"*64,"root_fingerprint":"a"*64}
        path=self.root/"client-trusted-floor.db"
        store=TrustedFloorStore(path)
        self.assertEqual(store.commit_verified(self.subject,floor0),floor0)
        self.assertEqual(store.commit_verified(self.subject,floor1,expected_previous=floor0),floor1)
        reopened=TrustedFloorStore(path)
        self.assertEqual(reopened.get(self.subject),floor1)

    def test_A08_trusted_floor_rejects_issuer_rollback_after_durable_client_commit(self):
        floor0={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        floor1={"epoch":1,"authority_sequence":1,"recovery_digest":"1"*64,"root_fingerprint":"a"*64}
        store=TrustedFloorStore(self.root/"client-trusted-floor.db")
        store.commit_verified(self.subject,floor0)
        store.commit_verified(self.subject,floor1,expected_previous=floor0)
        with self.assertRaisesRegex(AuthorityError,"TRUSTED_FLOOR_ROLLBACK"):
            store.commit_verified(self.subject,floor0,expected_previous=floor1)
        self.assertEqual(TrustedFloorStore(self.root/"client-trusted-floor.db").get(self.subject),floor1)

    def test_A08_trusted_floor_hash_chain_detects_local_record_tampering(self):
        floor0={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        path=self.root/"client-trusted-floor.db"
        store=TrustedFloorStore(path)
        store.commit_verified(self.subject,floor0)
        with sqlite3.connect(path) as db:
            db.execute("UPDATE trusted_floor_events SET floor_json=? WHERE subject=?",
                       (json.dumps({**floor0,"epoch":7}),self.subject))
        with self.assertRaisesRegex(AuthorityError,"TRUSTED_FLOOR_CHAIN_INVALID"):
            TrustedFloorStore(path).get(self.subject)


    def test_A08_mandatory_client_path_requires_pinned_genesis_not_trust_on_first_use(self):
        c,r=self.challenge_and_attest()
        store=TrustedFloorStore(self.root/"client-floor.db")
        with self.assertRaisesRegex(AuthorityError,"TRUSTED_FLOOR_UNINITIALIZED"):
            verify_and_persist_attestation(r,store=store,subject=self.subject,
                public_key=self.public,expected_fingerprint=self.fp,
                expected_challenge_id=c["challenge_id"],expected_nonce=c["nonce"],
                expected_subject=self.subject,expected_scope=self.scope,
                expected_key_id="fixture-key-1")

    def test_A08_mandatory_client_path_persists_only_pinned_genesis_and_authorized_successor(self):
        store=TrustedFloorStore(self.root/"client-floor.db")
        genesis={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        c0,r0=self.challenge_and_attest()
        first=verify_and_persist_attestation(r0,store=store,subject=self.subject,
            public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c0["challenge_id"],expected_nonce=c0["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,
            expected_key_id="fixture-key-1",trusted_genesis=genesis)
        self.assertEqual(first["epoch"],0)
        self.authority.advance(subject=self.subject,expected_epoch=0,expected_digest="0"*64,
            expected_root="a"*64,next_digest="1"*64,transition_id="durable-floor-successor")
        c1,r1=self.challenge_and_attest()
        successor={"epoch":1,"authority_sequence":1,"recovery_digest":"1"*64,"root_fingerprint":"a"*64}
        governance_private=Ed25519PrivateKey.generate()
        governance_public=governance_private.public_key()
        governance_fp=public_fingerprint(governance_public)
        auth_body={"subject":self.subject,"from_floor":genesis,"to_floor":successor,
            "transition_id":"gov-approved-transition-1","issued_ns":time.time_ns(),
            "expires_ns":time.time_ns()+60*10**9,"key_id":"governance-key-1"}
        auth=sign_successor_authorization(governance_private,auth_body)
        second=verify_and_persist_attestation(r1,store=store,subject=self.subject,
            public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c1["challenge_id"],expected_nonce=c1["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,
            expected_key_id="fixture-key-1",successor_authorization=auth,
            successor_public_key=governance_public,successor_fingerprint=governance_fp,
            successor_key_id="governance-key-1")
        self.assertEqual(second["epoch"],1)
        self.assertEqual(TrustedFloorStore(self.root/"client-floor.db").get(self.subject),successor)


    def test_A08_forward_transition_without_independent_governance_signature_is_rejected(self):
        store=TrustedFloorStore(self.root/"client-floor.db")
        genesis={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        c0,r0=self.challenge_and_attest()
        verify_and_persist_attestation(r0,store=store,subject=self.subject,
            public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c0["challenge_id"],expected_nonce=c0["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,
            expected_key_id="fixture-key-1",trusted_genesis=genesis)
        self.authority.advance(subject=self.subject,expected_epoch=0,expected_digest="0"*64,
            expected_root="a"*64,next_digest="1"*64,transition_id="unsigned-transition")
        c1,r1=self.challenge_and_attest()
        with self.assertRaisesRegex(AuthorityError,"SUCCESSOR_AUTH_REQUIRED"):
            verify_and_persist_attestation(r1,store=store,subject=self.subject,
                public_key=self.public,expected_fingerprint=self.fp,
                expected_challenge_id=c1["challenge_id"],expected_nonce=c1["nonce"],
                expected_subject=self.subject,expected_scope=self.scope,
                expected_key_id="fixture-key-1")
        self.assertEqual(store.get(self.subject),genesis)

    def test_A08_successor_authorization_rejects_wrong_governance_key_pin(self):
        store=TrustedFloorStore(self.root/"client-floor.db")
        genesis={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        c0,r0=self.challenge_and_attest()
        verify_and_persist_attestation(r0,store=store,subject=self.subject,
            public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c0["challenge_id"],expected_nonce=c0["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,
            expected_key_id="fixture-key-1",trusted_genesis=genesis)
        self.authority.advance(subject=self.subject,expected_epoch=0,expected_digest="0"*64,
            expected_root="a"*64,next_digest="1"*64,transition_id="pinned-key-transition")
        c1,r1=self.challenge_and_attest()
        successor={"epoch":1,"authority_sequence":1,"recovery_digest":"1"*64,"root_fingerprint":"a"*64}
        gov=Ed25519PrivateKey.generate()
        auth=sign_successor_authorization(gov,{"subject":self.subject,"from_floor":genesis,
            "to_floor":successor,"transition_id":"gov-transition","issued_ns":time.time_ns(),
            "expires_ns":time.time_ns()+60*10**9,"key_id":"governance-key-1"})
        with self.assertRaisesRegex(AuthorityError,"SUCCESSOR_AUTH_INVALID"):
            verify_and_persist_attestation(r1,store=store,subject=self.subject,
                public_key=self.public,expected_fingerprint=self.fp,
                expected_challenge_id=c1["challenge_id"],expected_nonce=c1["nonce"],
                expected_subject=self.subject,expected_scope=self.scope,
                expected_key_id="fixture-key-1",successor_authorization=auth,
                successor_public_key=gov.public_key(),successor_fingerprint="f"*64,
                successor_key_id="governance-key-1")
        self.assertEqual(store.get(self.subject),genesis)

    def test_A08_successor_authorization_rejects_expired_signed_transition(self):
        from witness_authority_service import verify_successor_authorization
        gov=Ed25519PrivateKey.generate()
        floor0={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        floor1={"epoch":1,"authority_sequence":1,"recovery_digest":"1"*64,"root_fingerprint":"a"*64}
        now=time.time_ns()
        auth=sign_successor_authorization(gov,{"subject":self.subject,"from_floor":floor0,
            "to_floor":floor1,"transition_id":"expired","issued_ns":now-10**9,
            "expires_ns":now-1,"key_id":"governance-key-1"})
        with self.assertRaisesRegex(AuthorityError,"SUCCESSOR_AUTH_INVALID"):
            verify_successor_authorization(auth,public_key=gov.public_key(),
                expected_fingerprint=public_fingerprint(gov.public_key()),
                expected_key_id="governance-key-1",expected_subject=self.subject,
                expected_from_floor=floor0,expected_to_floor=floor1,now_ns=now)


    def test_A08_independent_anchor_detects_restored_old_client_floor_snapshot(self):
        floor0={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        floor1={"epoch":1,"authority_sequence":1,"recovery_digest":"1"*64,"root_fingerprint":"a"*64}
        client_path=self.root/"client-floor.db"
        anchor_path=self.root/"anchor-floor.db"
        client=TrustedFloorStore(client_path)
        anchor_key=Ed25519PrivateKey.generate()
        anchor=MonotonicFloorAnchor(anchor_path,anchor_key,key_id="anchor-key-1")
        client.commit_verified(self.subject,floor0)
        receipt0=anchor.commit(self.subject,floor0)
        verify_floor_anchor_receipt(receipt0,public_key=anchor_key.public_key(),
            expected_fingerprint=public_fingerprint(anchor_key.public_key()),
            expected_key_id="anchor-key-1",expected_subject=self.subject,expected_local_floor=floor0,expected_challenge_nonce=receipt0["body"]["challenge_nonce"])
        snapshot=self.root/"old-client-floor.db"
        shutil.copy2(client_path,snapshot)
        client.commit_verified(self.subject,floor1,expected_previous=floor0)
        receipt1=anchor.commit(self.subject,floor1,expected_previous=floor0)
        verify_floor_anchor_receipt(receipt1,public_key=anchor_key.public_key(),
            expected_fingerprint=public_fingerprint(anchor_key.public_key()),
            expected_key_id="anchor-key-1",expected_subject=self.subject,expected_local_floor=floor1,expected_challenge_nonce=receipt1["body"]["challenge_nonce"])
        # Restore only the client DB; the separately stored anchor remains at floor1.
        shutil.copy2(snapshot,client_path)
        restored=TrustedFloorStore(client_path).get(self.subject)
        self.assertEqual(restored,floor0)
        with self.assertRaisesRegex(AuthorityError,"ANCHOR_RECEIPT_INVALID"):
            anchor_nonce="c"*64
            stale=anchor.read_receipt(self.subject,challenge_nonce=anchor_nonce)
            verify_floor_anchor_receipt(stale,
                public_key=anchor_key.public_key(),
                expected_fingerprint=public_fingerprint(anchor_key.public_key()),
                expected_key_id="anchor-key-1",expected_subject=self.subject,
                expected_local_floor=restored,expected_challenge_nonce=anchor_nonce)

    def test_A08_anchor_rejects_same_epoch_policy_rewrite(self):
        floor0={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        altered={**floor0,"recovery_digest":"b"*64}
        anchor=MonotonicFloorAnchor(self.root/"anchor-floor.db",Ed25519PrivateKey.generate())
        anchor.commit(self.subject,floor0)
        with self.assertRaisesRegex(AuthorityError,"ANCHOR_SAME_EPOCH_REWRITE"):
            anchor.commit(self.subject,altered,expected_previous=floor0)


    def test_A08_mandatory_anchored_client_path_blocks_restored_local_floor(self):
        genesis={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        successor={"epoch":1,"authority_sequence":1,"recovery_digest":"1"*64,"root_fingerprint":"a"*64}
        client_path=self.root/"anchored-client-floor.db"
        store=TrustedFloorStore(client_path)
        anchor_key=Ed25519PrivateKey.generate()
        anchor=MonotonicFloorAnchor(self.root/"remote-anchor-fixture.db",anchor_key,key_id="anchor-key-1")
        anchor.commit(self.subject,genesis)
        c0,r0=self.challenge_and_attest()
        verify_and_persist_with_anchor(r0,store=store,anchor=anchor,
            anchor_public_key=anchor_key.public_key(),
            anchor_fingerprint=public_fingerprint(anchor_key.public_key()),
            anchor_key_id="anchor-key-1",subject=self.subject,
            public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c0["challenge_id"],expected_nonce=c0["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,
            expected_key_id="fixture-key-1",trusted_genesis=genesis)
        snapshot=self.root/"anchored-client-floor-epoch0.db"
        shutil.copy2(client_path,snapshot)
        self.authority.advance(subject=self.subject,expected_epoch=0,expected_digest="0"*64,
            expected_root="a"*64,next_digest="1"*64,transition_id="anchor-backed-transition")
        c1,r1=self.challenge_and_attest()
        gov=Ed25519PrivateKey.generate()
        auth=sign_successor_authorization(gov,{"subject":self.subject,"from_floor":genesis,
            "to_floor":successor,"transition_id":"governance-anchor-transition",
            "issued_ns":time.time_ns(),"expires_ns":time.time_ns()+60*10**9,
            "key_id":"governance-key-1"})
        verify_and_persist_with_anchor(r1,store=store,anchor=anchor,
            anchor_public_key=anchor_key.public_key(),
            anchor_fingerprint=public_fingerprint(anchor_key.public_key()),
            anchor_key_id="anchor-key-1",subject=self.subject,
            public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c1["challenge_id"],expected_nonce=c1["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,
            expected_key_id="fixture-key-1",successor_authorization=auth,
            successor_public_key=gov.public_key(),
            successor_fingerprint=public_fingerprint(gov.public_key()),
            successor_key_id="governance-key-1")
        self.assertEqual(store.get(self.subject),successor)
        shutil.copy2(snapshot,client_path)
        restored=TrustedFloorStore(client_path)
        c2,r2=self.challenge_and_attest()
        reconciled=verify_and_persist_with_anchor(r2,store=restored,anchor=anchor,
            anchor_public_key=anchor_key.public_key(),
            anchor_fingerprint=public_fingerprint(anchor_key.public_key()),
            anchor_key_id="anchor-key-1",subject=self.subject,
            public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c2["challenge_id"],expected_nonce=c2["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,
            expected_key_id="fixture-key-1")
        self.assertEqual(reconciled["epoch"],1)
        self.assertEqual(restored.get(self.subject),successor)


    def test_A08_anchor_receipt_replay_with_old_nonce_is_rejected(self):
        floor={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        key=Ed25519PrivateKey.generate()
        anchor=MonotonicFloorAnchor(self.root/"anchor-replay.db",key)
        anchor.commit(self.subject,floor)
        old_nonce="1"*64
        old=anchor.read_receipt(self.subject,challenge_nonce=old_nonce)
        with self.assertRaisesRegex(AuthorityError,"ANCHOR_RECEIPT_INVALID"):
            verify_floor_anchor_receipt(old,public_key=key.public_key(),
                expected_fingerprint=public_fingerprint(key.public_key()),
                expected_key_id="anchor-key-1",expected_subject=self.subject,
                expected_local_floor=floor,expected_challenge_nonce="2"*64)

    def test_A08_anchor_receipt_expiry_is_rejected(self):
        floor={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        key=Ed25519PrivateKey.generate()
        anchor=MonotonicFloorAnchor(self.root/"anchor-expiry.db",key,ttl_seconds=1)
        anchor.commit(self.subject,floor)
        nonce="3"*64
        receipt=anchor.read_receipt(self.subject,challenge_nonce=nonce)
        with self.assertRaisesRegex(AuthorityError,"ANCHOR_RECEIPT_INVALID"):
            verify_floor_anchor_receipt(receipt,public_key=key.public_key(),
                expected_fingerprint=public_fingerprint(key.public_key()),
                expected_key_id="anchor-key-1",expected_subject=self.subject,
                expected_local_floor=floor,expected_challenge_nonce=nonce,
                now_ns=receipt["body"]["expires_ns"])


    def test_A08_anchor_idempotent_same_floor_returns_valid_current_receipt(self):
        floor={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        key=Ed25519PrivateKey.generate()
        anchor=MonotonicFloorAnchor(self.root/"anchor-idempotent.db",key)
        first=anchor.commit(self.subject,floor)
        second=anchor.commit(self.subject,floor,expected_previous=floor)
        verify_floor_anchor_receipt(second,public_key=key.public_key(),
            expected_fingerprint=public_fingerprint(key.public_key()),
            expected_key_id="anchor-key-1",expected_subject=self.subject,
            expected_local_floor=floor,expected_challenge_nonce=second["body"]["challenge_nonce"])
        self.assertEqual(first["body"]["event_hash"],second["body"]["event_hash"])

    def test_A08_anchor_concurrent_successors_have_single_cas_winner(self):
        floor0={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        floor1={"epoch":1,"authority_sequence":1,"recovery_digest":"1"*64,"root_fingerprint":"a"*64}
        floor2={"epoch":1,"authority_sequence":1,"recovery_digest":"2"*64,"root_fingerprint":"a"*64}
        anchor=MonotonicFloorAnchor(self.root/"anchor-concurrent.db",Ed25519PrivateKey.generate())
        anchor.commit(self.subject,floor0)
        def advance(candidate):
            try:
                anchor.commit(self.subject,candidate,expected_previous=floor0)
                return "PASS"
            except AuthorityError as exc:
                return str(exc)
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(advance,[floor1,floor2]))
        self.assertEqual(results.count("PASS"),1)
        self.assertEqual(results.count("ANCHOR_CAS_CONFLICT"),1)
        self.assertIn(anchor.read_receipt(self.subject,challenge_nonce="4"*64)["body"]["floor"],[floor1,floor2])

    def test_A08_anchor_unavailable_before_verification_leaves_local_floor_unchanged(self):
        floor0={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        store=TrustedFloorStore(self.root/"offline-client.db")
        store.commit_verified(self.subject,floor0)
        class OfflineAnchor:
            def read_receipt(self,*_args,**_kwargs):
                raise AuthorityError("ANCHOR_UNAVAILABLE")
        c,r=self.challenge_and_attest()
        with self.assertRaisesRegex(AuthorityError,"ANCHOR_UNAVAILABLE"):
            verify_and_persist_with_anchor(r,store=store,anchor=OfflineAnchor(),
                anchor_public_key=self.public,anchor_fingerprint=self.fp,
                anchor_key_id="anchor-key-1",subject=self.subject,
                public_key=self.public,expected_fingerprint=self.fp,
                expected_challenge_id=c["challenge_id"],expected_nonce=c["nonce"],
                expected_subject=self.subject,expected_scope=self.scope,
                expected_key_id="fixture-key-1")
        self.assertEqual(store.get(self.subject),floor0)

    def test_A08_anchor_commit_failure_before_local_commit_leaves_local_unchanged_and_retryable(self):
        floor0={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        floor1={"epoch":1,"authority_sequence":1,"recovery_digest":"1"*64,"root_fingerprint":"a"*64}
        store=TrustedFloorStore(self.root/"commit-failure-client.db")
        store.commit_verified(self.subject,floor0)
        anchor_key=Ed25519PrivateKey.generate()
        real=MonotonicFloorAnchor(self.root/"commit-failure-anchor.db",anchor_key)
        real.commit(self.subject,floor0)
        self.authority.advance(subject=self.subject,expected_epoch=0,expected_digest="0"*64,
            expected_root="a"*64,next_digest="1"*64,transition_id="commit-failure")
        c,r=self.challenge_and_attest()
        gov=Ed25519PrivateKey.generate()
        auth=sign_successor_authorization(gov,{"subject":self.subject,"from_floor":floor0,
            "to_floor":floor1,"transition_id":"commit-failure-governance",
            "issued_ns":time.time_ns(),"expires_ns":time.time_ns()+60*10**9,
            "key_id":"governance-key-1"})
        class CommitUnavailable:
            def read_receipt(self,*args,**kwargs): return real.read_receipt(*args,**kwargs)
            def commit(self,*args,**kwargs): raise AuthorityError("ANCHOR_UNAVAILABLE")
        with self.assertRaisesRegex(AuthorityError,"ANCHOR_UNAVAILABLE"):
            verify_and_persist_with_anchor(r,store=store,anchor=CommitUnavailable(),
                anchor_public_key=anchor_key.public_key(),
                anchor_fingerprint=public_fingerprint(anchor_key.public_key()),
                anchor_key_id="anchor-key-1",subject=self.subject,
                public_key=self.public,expected_fingerprint=self.fp,
                expected_challenge_id=c["challenge_id"],expected_nonce=c["nonce"],
                expected_subject=self.subject,expected_scope=self.scope,
                expected_key_id="fixture-key-1",successor_authorization=auth,
                successor_public_key=gov.public_key(),
                successor_fingerprint=public_fingerprint(gov.public_key()),
                successor_key_id="governance-key-1")
        self.assertEqual(store.get(self.subject),floor0)
        c2,r2=self.challenge_and_attest()
        retried=verify_and_persist_with_anchor(r2,store=store,anchor=real,
            anchor_public_key=anchor_key.public_key(),
            anchor_fingerprint=public_fingerprint(anchor_key.public_key()),
            anchor_key_id="anchor-key-1",subject=self.subject,
            public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c2["challenge_id"],expected_nonce=c2["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,
            expected_key_id="fixture-key-1",successor_authorization=auth,
            successor_public_key=gov.public_key(),
            successor_fingerprint=public_fingerprint(gov.public_key()),
            successor_key_id="governance-key-1")
        self.assertEqual(retried["epoch"],1)
        self.assertEqual(store.get(self.subject),floor1)

    def test_A08_lost_anchor_commit_response_is_idempotently_recoverable(self):
        floor0={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        floor1={"epoch":1,"authority_sequence":1,"recovery_digest":"1"*64,"root_fingerprint":"a"*64}
        store=TrustedFloorStore(self.root/"lost-response-client.db")
        store.commit_verified(self.subject,floor0)
        anchor_key=Ed25519PrivateKey.generate()
        real=MonotonicFloorAnchor(self.root/"lost-response-anchor.db",anchor_key)
        real.commit(self.subject,floor0)
        self.authority.advance(subject=self.subject,expected_epoch=0,expected_digest="0"*64,
            expected_root="a"*64,next_digest="1"*64,transition_id="lost-response")
        c,r=self.challenge_and_attest()
        gov=Ed25519PrivateKey.generate()
        auth=sign_successor_authorization(gov,{"subject":self.subject,"from_floor":floor0,
            "to_floor":floor1,"transition_id":"lost-response-governance",
            "issued_ns":time.time_ns(),"expires_ns":time.time_ns()+60*10**9,
            "key_id":"governance-key-1"})
        class LoseCommitResponse:
            def read_receipt(self,*args,**kwargs): return real.read_receipt(*args,**kwargs)
            def commit(self,*args,**kwargs):
                real.commit(*args,**kwargs)
                raise AuthorityError("ANCHOR_RESPONSE_LOST")
        with self.assertRaisesRegex(AuthorityError,"ANCHOR_RESPONSE_LOST"):
            verify_and_persist_with_anchor(r,store=store,anchor=LoseCommitResponse(),
                anchor_public_key=anchor_key.public_key(),
                anchor_fingerprint=public_fingerprint(anchor_key.public_key()),
                anchor_key_id="anchor-key-1",subject=self.subject,
                public_key=self.public,expected_fingerprint=self.fp,
                expected_challenge_id=c["challenge_id"],expected_nonce=c["nonce"],
                expected_subject=self.subject,expected_scope=self.scope,
                expected_key_id="fixture-key-1",successor_authorization=auth,
                successor_public_key=gov.public_key(),
                successor_fingerprint=public_fingerprint(gov.public_key()),
                successor_key_id="governance-key-1")
        self.assertEqual(store.get(self.subject),floor0)
        c2,r2=self.challenge_and_attest()
        recovered=verify_and_persist_with_anchor(r2,store=store,anchor=real,
            anchor_public_key=anchor_key.public_key(),
            anchor_fingerprint=public_fingerprint(anchor_key.public_key()),
            anchor_key_id="anchor-key-1",subject=self.subject,
            public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c2["challenge_id"],expected_nonce=c2["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,
            expected_key_id="fixture-key-1")
        self.assertEqual(recovered["epoch"],1)


    def test_A08_local_store_failure_after_anchor_commit_recovers_from_signed_previous_floor(self):
        floor0={"epoch":0,"authority_sequence":0,"recovery_digest":"0"*64,"root_fingerprint":"a"*64}
        floor1={"epoch":1,"authority_sequence":1,"recovery_digest":"1"*64,"root_fingerprint":"a"*64}
        store=TrustedFloorStore(self.root/"local-write-failure.db")
        store.commit_verified(self.subject,floor0)
        anchor_key=Ed25519PrivateKey.generate()
        anchor=MonotonicFloorAnchor(self.root/"anchor-local-write-failure.db",anchor_key)
        anchor.commit(self.subject,floor0)
        self.authority.advance(subject=self.subject,expected_epoch=0,expected_digest="0"*64,
            expected_root="a"*64,next_digest="1"*64,transition_id="local-write-failure")
        c,r=self.challenge_and_attest()
        gov=Ed25519PrivateKey.generate()
        auth=sign_successor_authorization(gov,{"subject":self.subject,"from_floor":floor0,
            "to_floor":floor1,"transition_id":"local-write-failure-governance",
            "issued_ns":time.time_ns(),"expires_ns":time.time_ns()+60*10**9,
            "key_id":"governance-key-1"})
        class LocalWriteFails:
            def get(self,subject): return store.get(subject)
            def get_event_index(self,subject): return store.get_event_index(subject)
            def commit_verified(self,subject,floor,*,expected_previous=None):
                if floor==floor1: raise AuthorityError("CLIENT_STORE_WRITE_FAILED")
                return store.commit_verified(subject,floor,expected_previous=expected_previous)
        with self.assertRaisesRegex(AuthorityError,"CLIENT_STORE_WRITE_FAILED"):
            verify_and_persist_with_anchor(r,store=LocalWriteFails(),anchor=anchor,
                anchor_public_key=anchor_key.public_key(),
                anchor_fingerprint=public_fingerprint(anchor_key.public_key()),
                anchor_key_id="anchor-key-1",subject=self.subject,
                public_key=self.public,expected_fingerprint=self.fp,
                expected_challenge_id=c["challenge_id"],expected_nonce=c["nonce"],
                expected_subject=self.subject,expected_scope=self.scope,
                expected_key_id="fixture-key-1",successor_authorization=auth,
                successor_public_key=gov.public_key(),
                successor_fingerprint=public_fingerprint(gov.public_key()),
                successor_key_id="governance-key-1")
        self.assertEqual(store.get(self.subject),floor0)
        c2,r2=self.challenge_and_attest()
        recovered=verify_and_persist_with_anchor(r2,store=store,anchor=anchor,
            anchor_public_key=anchor_key.public_key(),
            anchor_fingerprint=public_fingerprint(anchor_key.public_key()),
            anchor_key_id="anchor-key-1",subject=self.subject,
            public_key=self.public,expected_fingerprint=self.fp,
            expected_challenge_id=c2["challenge_id"],expected_nonce=c2["nonce"],
            expected_subject=self.subject,expected_scope=self.scope,
            expected_key_id="fixture-key-1")
        self.assertEqual(recovered["epoch"],1)
        self.assertEqual(store.get(self.subject),floor1)

if __name__=="__main__":unittest.main()
