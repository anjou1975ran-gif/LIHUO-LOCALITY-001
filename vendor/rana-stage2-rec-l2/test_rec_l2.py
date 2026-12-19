import os, sqlite3, tempfile, threading, unittest
from rec_l2 import RECL2, RECError, digest

class RECL2Tests(unittest.TestCase):
    def setUp(self):
        fd,self.path=tempfile.mkstemp(suffix=".sqlite"); os.close(fd)
        self.r=RECL2(self.path,max_l1_snapshot_age_ms=1000); self.r.init()
        self.r.seed_fixtures("T","READY","S","PENDING","A",True,1,"W")
    def tearDown(self):
        for p in (self.path,self.path+"-wal",self.path+"-shm"):
            try: os.remove(p)
            except FileNotFoundError: pass
    def activate_attempt(self,claim_id="C1"):
        self.r.fixture_task_state("T","ACTIVE")
        self.r.fixture_segment_state("S","CLAIMED")
        self.r.create_attempt("AT-"+claim_id,claim_id,110)
        self.r.start_attempt("AT-"+claim_id,110)
        self.r.fixture_l1_snapshot("L1",1,"E1","a"*64,"T","S",110,"ACTIVE","IN_PROGRESS","RUNNING","AT-"+claim_id,"scope","WRITE","K",True)
        return "AT-"+claim_id
    def test_actual_connection_pragmas(self):
        c=self.r.connect()
        try:
            actual={"journal_mode":c.execute("PRAGMA journal_mode").fetchone()[0],
                    "synchronous":c.execute("PRAGMA synchronous").fetchone()[0],
                    "foreign_keys":c.execute("PRAGMA foreign_keys").fetchone()[0],
                    "busy_timeout":c.execute("PRAGMA busy_timeout").fetchone()[0]}
            self.assertEqual(actual,{"journal_mode":"wal","synchronous":2,"foreign_keys":1,"busy_timeout":5000})
        finally: c.close()
    def test_active_lease_excludes_second_claim(self):
        self.r.acquire_claim("C1","T","S","A","W",100,200)
        with self.assertRaises(RECError) as e: self.r.acquire_claim("C2","T","S","A","W",110,210)
        self.assertEqual(e.exception.code,"LEASE_ACTIVE")
    def test_expiry_equality_and_reclaim_increment_fence(self):
        first=self.r.acquire_claim("C1","T","S","A","W",100,200)
        second=self.r.acquire_claim("C2","T","S","A","W",200,300)
        self.assertEqual((first["task_fence"],second["task_fence"]),(1,2))
        with self.r.session() as c:
            self.assertEqual(c.execute("SELECT status FROM claim WHERE claim_id='C1'").fetchone()[0],"EXPIRED")
    def test_stale_active_claim_is_superseded_atomically(self):
        self.r.acquire_claim("C1","T","S","A","W",100,500)
        with self.r.session() as c:
            c.execute("UPDATE task_fence SET current_fence=2 WHERE task_id='T'")
        result=self.r.acquire_claim("C2","T","S","A","W",120,600)
        self.assertEqual(result["task_fence"],3)
        with self.r.session() as c:
            self.assertEqual(c.execute("SELECT status FROM claim WHERE claim_id='C1'").fetchone()[0],"SUPERSEDED")
            self.assertEqual(c.execute("SELECT status FROM claim WHERE claim_id='C2'").fetchone()[0],"ACTIVE")
            self.assertEqual(c.execute("SELECT current_fence FROM task_fence WHERE task_id='T'").fetchone()[0],3)

    def test_future_fence_claim_is_store_corrupt_without_mutation(self):
        self.r.acquire_claim("C1","T","S","A","W",100,500)
        with self.r.session() as c:
            c.execute("UPDATE task_fence SET current_fence=0 WHERE task_id='T'")
        with self.assertRaises(RECError) as e:
            self.r.acquire_claim("C2","T","S","A","W",120,600)
        self.assertEqual(e.exception.code,"STORE_CORRUPT")
        with self.r.session() as c:
            self.assertEqual(c.execute("SELECT status FROM claim WHERE claim_id='C1'").fetchone()[0],"ACTIVE")
            self.assertEqual(c.execute("SELECT current_fence FROM task_fence WHERE task_id='T'").fetchone()[0],0)
            self.assertEqual(c.execute("SELECT count(*) FROM claim WHERE claim_id='C2'").fetchone()[0],0)

    def test_m8_fence_update_failure_rolls_back_stale_claim_update(self):
        self.r.acquire_claim("C1","T","S","A","W",100,500)
        with self.r.session() as c:
            c.execute("UPDATE task_fence SET current_fence=2 WHERE task_id='T'")
            c.execute("""CREATE TRIGGER reject_fence_update BEFORE UPDATE ON task_fence
                         BEGIN SELECT RAISE(ABORT,'injected fence update failure'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.r.acquire_claim("C2","T","S","A","W",120,600)
        with self.r.session() as c:
            self.assertEqual(c.execute("SELECT status FROM claim WHERE claim_id='C1'").fetchone()[0],"ACTIVE")
            self.assertEqual(c.execute("SELECT current_fence FROM task_fence WHERE task_id='T'").fetchone()[0],2)
            self.assertEqual(c.execute("SELECT count(*) FROM claim WHERE claim_id='C2'").fetchone()[0],0)

    def test_m8_new_claim_insert_failure_rolls_back_fence_and_supersession(self):
        self.r.acquire_claim("C1","T","S","A","W",100,500)
        with self.r.session() as c:
            c.execute("UPDATE task_fence SET current_fence=2 WHERE task_id='T'")
            c.execute("""CREATE TRIGGER reject_new_claim BEFORE INSERT ON claim
                         WHEN NEW.claim_id='C2'
                         BEGIN SELECT RAISE(ABORT,'injected new claim failure'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.r.acquire_claim("C2","T","S","A","W",120,600)
        with self.r.session() as c:
            self.assertEqual(c.execute("SELECT status FROM claim WHERE claim_id='C1'").fetchone()[0],"ACTIVE")
            self.assertEqual(c.execute("SELECT current_fence FROM task_fence WHERE task_id='T'").fetchone()[0],2)
            self.assertEqual(c.execute("SELECT count(*) FROM claim WHERE claim_id='C2'").fetchone()[0],0)

    def test_renew_compare_and_set_and_release_terminal(self):
        q=self.r.acquire_claim("C1","T","S","A","W",100,200)
        self.assertEqual(self.r.renew_claim("C1","W","A",1,0,110,250),1)
        with self.assertRaises(RECError) as e: self.r.renew_claim("C1","W","A",1,0,120,300)
        self.assertEqual(e.exception.code,"STALE_REVISION")
        self.r.release_claim("C1","W","A",1,1,130)
        with self.assertRaises(RECError) as e: self.r.renew_claim("C1","W","A",1,1,140,350)
        self.assertEqual(e.exception.code,"TERMINAL_CLAIM")
    def test_grant_revoke_reactivate_invalidates_old_claim(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        self.activate_attempt()
        self.assertEqual(self.r.change_grant("A",1,False),2)
        self.assertEqual(self.r.change_grant("A",2,True),3)
        with self.assertRaises(RECError) as e:
            self.r.apply_effect("AT-C1","scope","WRITE","K",{"x":1},120)
        self.assertEqual(e.exception.code,"DENIED_REVOKED")
    def test_idempotent_effect_replay_and_conflict(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300); attempt=self.activate_attempt()
        first=self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        replay=self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},121)
        self.assertEqual(first["code"],"EFFECT_APPLIED")
        self.assertEqual(replay["code"],"REPLAY_EXISTING_RECEIPT")
        self.assertFalse(replay["effect_created"])
        with self.assertRaises(RECError) as e: self.r.apply_effect(attempt,"scope","WRITE","K",{"x":2},122)
        self.assertEqual(e.exception.code,"CONFLICT")
        with self.r.session() as c: self.assertEqual(c.execute("SELECT count(*) FROM local_effect").fetchone()[0],1)
    def test_m7_stale_snapshot_fails_closed(self):
        self.r.acquire_claim("C1","T","S","A","W",100,2000)
        attempt=self.activate_attempt()
        self.r.fixture_l1_snapshot("L1",1,"E1","a"*64,"T","S",0,"ACTIVE","IN_PROGRESS","RUNNING",attempt,"scope","WRITE","K",True)
        with self.assertRaises(RECError) as e:
            self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},1200)
        self.assertEqual(e.exception.code,"L1_SNAPSHOT_STALE")
        with self.r.session() as c:
            self.assertEqual(c.execute("SELECT count(*) FROM local_effect").fetchone()[0],0)

    def test_m7_future_dated_snapshot_fails_closed(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        self.r.fixture_l1_snapshot("L1",1,"E1","a"*64,"T","S",121,"ACTIVE","IN_PROGRESS","RUNNING",attempt,"scope","WRITE","K",True)
        with self.assertRaises(RECError) as e:
            self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        self.assertEqual(e.exception.code,"L1_SNAPSHOT_STALE")

    def test_m7_missing_snapshot_fails_closed(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        with self.r.session() as c:
            c.execute("DELETE FROM l1_snapshot_fixture WHERE singleton=1")
        with self.assertRaises(RECError) as e:
            self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        self.assertEqual(e.exception.code,"L1_STATE_UNAVAILABLE")

    def test_m7_revision_regression_fails_closed(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        with self.r.session() as c:
            c.execute("INSERT INTO l1_stream_checkpoint VALUES(?,?,?,?,?)",("L1",2,"E2","b"*64,"c"*64))
        with self.assertRaises(RECError) as e:
            self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        self.assertEqual(e.exception.code,"L1_REVISION_REGRESSION")

    def test_m7_same_sequence_equivocation_fails_closed(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        with self.r.session() as c:
            c.execute("INSERT INTO l1_stream_checkpoint VALUES(?,?,?,?,?)",("L1",1,"E1","b"*64,"c"*64))
        with self.assertRaises(RECError) as e:
            self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        self.assertEqual(e.exception.code,"L1_STATE_INVALID")

    def test_m7_semantic_snapshot_mismatch_fails_closed(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        self.r.fixture_l1_snapshot("L1",1,"E1","a"*64,"T","S",110,"ACTIVE","CLAIMED","RUNNING",attempt,"scope","WRITE","K",True)
        with self.assertRaises(RECError) as e:
            self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        self.assertEqual(e.exception.code,"L1_STATE_INVALID")

    def test_owner_delegation_revocation_blocks_effect(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300); attempt=self.activate_attempt()
        self.r.set_delegation("A","W",False)
        with self.assertRaises(RECError) as e: self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        self.assertEqual(e.exception.code,"DENIED_OWNER")
    def test_crash_close_rolls_back_uncommitted_epoch_and_claim(self):
        c=self.r.connect(); c.execute("BEGIN IMMEDIATE")
        c.execute("UPDATE task_fence SET current_fence=99 WHERE task_id='T'")
        c.execute("INSERT INTO claim VALUES('CRASH','T','S','A','W',99,1,500,0,'ACTIVE')")
        c.close()
        with self.r.session() as d:
            self.assertEqual(d.execute("SELECT current_fence FROM task_fence WHERE task_id='T'").fetchone()[0],0)
            self.assertEqual(d.execute("SELECT count(*) FROM claim").fetchone()[0],0)
    def test_two_independent_connections_one_claim_wins(self):
        barrier=threading.Barrier(2); results=[]; errors=[]
        def worker(cid):
            try:
                barrier.wait()
                results.append(self.r.acquire_claim(cid,"T","S","A","W",100,300)["task_fence"])
            except RECError as e: errors.append(e.code)
        a=threading.Thread(target=worker,args=("C-A",)); b=threading.Thread(target=worker,args=("C-B",))
        a.start(); b.start(); a.join(); b.join()
        self.assertEqual(len(results),1); self.assertEqual(errors,["LEASE_ACTIVE"])
    def test_known_pre_effect_rejection_consumes_key(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        self.r.set_delegation("A","W",False)
        with self.assertRaises(RECError) as e:
            self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        self.assertEqual(e.exception.code,"DENIED_OWNER")
        with self.r.session() as c:
            self.assertEqual(c.execute("SELECT state FROM idempotency WHERE idem_key='K'").fetchone()[0],"REJECTED")
        self.r.set_delegation("A","W",True)
        with self.assertRaises(RECError) as e:
            self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},121)
        self.assertEqual(e.exception.code,"REJECTED")
    def test_t3_failure_rolls_back_reservation_and_effect_atomically(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        with self.r.session() as c:
            c.execute("""CREATE TRIGGER reject_local_effect BEFORE INSERT ON local_effect
                         BEGIN SELECT RAISE(ABORT,'injected local effect failure'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        with self.r.session() as c:
            self.assertEqual(c.execute("SELECT count(*) FROM idempotency WHERE idem_key='K'").fetchone()[0],0)
            self.assertEqual(c.execute("SELECT count(*) FROM local_effect").fetchone()[0],0)

    def test_reconcile_absent_t3_commit_consumes_key_as_rejected(self):
        result=self.r.reconcile("scope","T","S","A","WRITE","K",{"x":1})
        self.assertEqual(result["state"],"REJECTED")
        self.assertEqual(result["resolution"],"RECONCILED_NOT_APPLIED")
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        with self.assertRaises(RECError) as e:
            self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        self.assertEqual(e.exception.code,"REJECTED")

    def test_f01_committed_reserved_is_store_corrupt_and_unchanged(self):
        payload={"x":1}; dg=digest(payload)
        with self.r.session() as c:
            c.execute("INSERT INTO idempotency(scope,task_id,segment_id,actor_id,operation,idem_key,request_digest,state) VALUES(?,?,?,?,?,?,?,'RESERVED')",("scope","T","S","A","WRITE","K",dg))
        with self.assertRaises(RECError) as e:
            self.r.reconcile("scope","T","S","A","WRITE","K",payload)
        self.assertEqual(e.exception.code,"STORE_CORRUPT")
        with self.r.session() as c:
            row=c.execute("SELECT state FROM idempotency WHERE idem_key='K'").fetchone()
            self.assertEqual(row["state"],"RESERVED")
            self.assertEqual(c.execute("SELECT count(*) FROM local_effect").fetchone()[0],0)

    def test_f02_absence_requires_integrity_and_authority_evidence_before_retry(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        result=self.r.reconcile("scope","T","S","A","WRITE","K",{"x":1})
        self.assertEqual(result["state"],"NOT_COMMITTED_VERIFIED")
        self.assertEqual(result["evidence"]["integrity_check"],"ok")
        self.assertEqual(result["evidence"]["foreign_key_check"],"clean")
        self.assertEqual(result["evidence"]["authoritative_db"],"verified")
        self.assertEqual(result["evidence"]["stable_key"],"absent")
        self.assertEqual(result["evidence"]["matching_effect"],"absent")
        applied=self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        self.assertEqual(applied["code"],"EFFECT_APPLIED")

    def test_f02_database_unavailable_keeps_absence_unknown(self):
        original=self.r.connect
        self.r.connect=lambda: (_ for _ in ()).throw(sqlite3.OperationalError("database unavailable"))
        try:
            result=self.r.reconcile("scope","T","S","A","WRITE","K",{"x":1})
        finally:
            self.r.connect=original
        self.assertEqual(result["state"],"UNKNOWN")
        self.assertEqual(result["resolution"],"RECONCILIATION_REQUIRED")

    def test_f02_integrity_failure_keeps_absence_unknown(self):
        original=self.r.connect
        class FakeCursor:
            def fetchall(self): return [("database disk image is malformed",)]
        class IntegrityFault:
            def __init__(self,inner): self.inner=inner
            @property
            def in_transaction(self): return self.inner.in_transaction
            def execute(self,sql,*args):
                if sql=="PRAGMA integrity_check": return FakeCursor()
                return self.inner.execute(sql,*args)
            def close(self): self.inner.close()
        self.r.connect=lambda: IntegrityFault(original())
        try:
            result=self.r.reconcile("scope","T","S","A","WRITE","K",{"x":1})
        finally:
            self.r.connect=original
        self.assertEqual(result["state"],"UNKNOWN")
        self.assertEqual(result["reason"],"RECONCILIATION_REQUIRED")

    def test_f03_commit_success_response_lost_reconciles_applied_receipt(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        original=self.r.connect
        class CommitResponseLost:
            def __init__(self,inner): self.inner=inner
            @property
            def in_transaction(self): return self.inner.in_transaction
            def execute(self,sql,*args):
                if sql=="COMMIT":
                    self.inner.execute(sql,*args)
                    raise sqlite3.OperationalError("simulated response lost after durable COMMIT")
                return self.inner.execute(sql,*args)
            def close(self): self.inner.close()
        self.r.connect=lambda: CommitResponseLost(original())
        try:
            with self.assertRaises(RECError) as e:
                self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
            self.assertEqual(e.exception.code,"RECONCILIATION_REQUIRED")
        finally:
            self.r.connect=original
        result=self.r.reconcile("scope","T","S","A","WRITE","K",{"x":1})
        self.assertEqual(result["state"],"APPLIED")
        replay=self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},121)
        self.assertEqual(replay["code"],"REPLAY_EXISTING_RECEIPT")
        self.assertEqual(replay["receipt"],result["receipt"])
        with self.r.session() as c:
            self.assertEqual(c.execute("SELECT count(*) FROM local_effect").fetchone()[0],1)

    def test_f03_commit_failure_before_commit_reconciles_verified_absence(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        original=self.r.connect
        class CommitFailure:
            def __init__(self,inner): self.inner=inner
            @property
            def in_transaction(self): return self.inner.in_transaction
            def execute(self,sql,*args):
                if sql=="COMMIT": raise sqlite3.OperationalError("simulated COMMIT failure before commit")
                return self.inner.execute(sql,*args)
            def close(self): self.inner.close()
        self.r.connect=lambda: CommitFailure(original())
        try:
            with self.assertRaises(RECError) as e:
                self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
            self.assertEqual(e.exception.code,"RECONCILIATION_REQUIRED")
        finally:
            self.r.connect=original
        result=self.r.reconcile("scope","T","S","A","WRITE","K",{"x":1})
        self.assertEqual(result["state"],"NOT_COMMITTED_VERIFIED")
        retry=self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},121)
        self.assertEqual(retry["code"],"EFFECT_APPLIED")

    def test_f03_inconsistent_applied_effect_pair_is_store_corrupt(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        with self.r.session() as c:
            c.execute("DELETE FROM local_effect")
        with self.assertRaises(RECError) as e:
            self.r.reconcile("scope","T","S","A","WRITE","K",{"x":1})
        self.assertEqual(e.exception.code,"STORE_CORRUPT")

    def test_f03_two_connections_same_stable_key_create_one_effect(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        barrier=threading.Barrier(2); results=[]; errors=[]
        def worker(now):
            try:
                barrier.wait()
                results.append(self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},now))
            except Exception as e:
                errors.append(e)
        a=threading.Thread(target=worker,args=(120,))
        b=threading.Thread(target=worker,args=(121,))
        a.start(); b.start(); a.join(); b.join()
        self.assertEqual(errors,[])
        self.assertEqual(sorted(x["code"] for x in results),["EFFECT_APPLIED","REPLAY_EXISTING_RECEIPT"])
        self.assertEqual(results[0]["receipt"],results[1]["receipt"])
        with self.r.session() as c:
            self.assertEqual(c.execute("SELECT count(*) FROM local_effect").fetchone()[0],1)

    def test_session_closes_connection(self):
        class TrackingRECL2(RECL2):
            last=None
            def connect(self):
                self.last=super().connect()
                return self.last
        r=TrackingRECL2(self.path,max_l1_snapshot_age_ms=1000)
        with r.session() as c:
            self.assertIsNotNone(c.execute("SELECT 1").fetchone())
        with self.assertRaises(sqlite3.ProgrammingError):
            r.last.execute("SELECT 1")
    def test_applied_receipt_replay_survives_claim_expiry_but_checks_grant(self):
        self.r.acquire_claim("C1","T","S","A","W",100,200)
        attempt=self.activate_attempt()
        first=self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        self.r.fixture_segment_state("S","PENDING")
        self.r.acquire_claim("C2","T","S","A","W",200,300)
        replay=self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},210)
        self.assertEqual(replay["code"],"REPLAY_EXISTING_RECEIPT")
        self.assertEqual(replay["receipt"],first["receipt"])
        self.r.change_grant("A",1,False)
        with self.assertRaises(RECError) as e:
            self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},211)
        self.assertEqual(e.exception.code,"DENIED_REVOKED")
    def test_claim_attempt_reference_binding_is_checked_at_effect_boundary(self):
        self.r.acquire_claim("C1","T","S","A","W",100,300)
        attempt=self.activate_attempt()
        with self.r.session() as c:
            c.execute("UPDATE claim SET segment_id='OTHER' WHERE claim_id='C1'")
        with self.assertRaises(RECError) as e:
            self.r.apply_effect(attempt,"scope","WRITE","K",{"x":1},120)
        self.assertEqual(e.exception.code,"INVALID_REFERENCE")
    def test_busy_timeout_waits_then_connection_recovers(self):
        import time
        holder=self.r.connect()
        holder.execute("BEGIN IMMEDIATE")
        started=time.monotonic()
        try:
            with self.assertRaises(sqlite3.OperationalError) as e:
                self.r.acquire_claim("C1","T","S","A","W",100,300)
            self.assertIn("locked",str(e.exception).lower())
        finally:
            elapsed=time.monotonic()-started
            holder.execute("ROLLBACK")
            holder.close()
        self.assertGreaterEqual(elapsed,4.5)
        self.assertLess(elapsed,10.0)
        q=self.r.acquire_claim("C2","T","S","A","W",100,300)
        self.assertEqual(q["task_fence"],1)
    def test_grant_version_overflow_fails_without_mutation(self):
        with self.r.session() as c:
            c.execute("UPDATE grant_fixture SET version=? WHERE actor_id='A'",((1<<63)-1,))
        with self.assertRaises(RECError) as e:
            self.r.change_grant("A",(1<<63)-1,False)
        self.assertEqual(e.exception.code,"EPOCH_OVERFLOW")
        with self.r.session() as c:
            row=c.execute("SELECT active,version FROM grant_fixture WHERE actor_id='A'").fetchone()
            self.assertEqual((row["active"],row["version"]),(1,(1<<63)-1))
    def test_lease_revision_overflow_fails_without_extension(self):
        self.r.acquire_claim("C1","T","S","A","W",100,200)
        with self.r.session() as c:
            c.execute("UPDATE claim SET lease_revision=? WHERE claim_id='C1'",((1<<63)-1,))
        with self.assertRaises(RECError) as e:
            self.r.renew_claim("C1","W","A",1,(1<<63)-1,110,250)
        self.assertEqual(e.exception.code,"EPOCH_OVERFLOW")
        with self.r.session() as c:
            row=c.execute("SELECT lease_until_ms,lease_revision FROM claim WHERE claim_id='C1'").fetchone()
            self.assertEqual((row["lease_until_ms"],row["lease_revision"]),(200,(1<<63)-1))
    def test_epoch_overflow_fails_without_mutation(self):
        with self.r.session() as c: c.execute("UPDATE task_fence SET current_fence=? WHERE task_id='T'",((1<<63)-1,))
        with self.assertRaises(RECError) as e: self.r.acquire_claim("C1","T","S","A","W",100,200)
        self.assertEqual(e.exception.code,"EPOCH_OVERFLOW")
        with self.r.session() as c: self.assertEqual(c.execute("SELECT current_fence FROM task_fence WHERE task_id='T'").fetchone()[0],(1<<63)-1)

if __name__=="__main__": unittest.main(verbosity=2)
