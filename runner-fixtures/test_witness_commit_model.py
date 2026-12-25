import shutil, tempfile, threading, unittest
from pathlib import Path
from witness_commit_model import WitnessCommitModel, MemoryIndependentAnchor, ProtocolConflict, ProtocolHold

class WitnessCommitProtocolModelTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"witness.db"; self.anchor=MemoryIndependentAnchor()
        self.model=WitnessCommitModel(self.path,self.anchor)
        self.model.register_subject("S1","workload-A",{"scope:save","scope:admin"})
        self.model.register_subject("S2","workload-A",{"scope:save"})
    def challenge(self,cid="c1",subject="S1",scope="scope:save",submitter="workload-A"):
        self.model.issue_challenge(cid,"nonce-"+cid,submitter,subject,scope)
        return {"cid":cid,"nonce":"nonce-"+cid,"submitter":submitter,"subject":subject,"scope":scope}
    def submit(self,ch,envelope="e1",payload=b"exact original bytes",**kw):
        scope=kw.pop("scope",ch["scope"])
        return self.model.submit(cid=ch["cid"],nonce=ch["nonce"],submitter=ch["submitter"],
            subject=ch["subject"],scope=scope,envelope_id=envelope,payload=payload,**kw)

    def test_same_idempotency_key_and_digest_returns_identical_receipt(self):
        ch=self.challenge(); first=self.submit(ch); second=self.submit(ch)
        self.assertEqual(first,second); self.assertEqual(first["sequence"],1)
        self.assertEqual(len(self.anchor.records),1)

    def test_same_idempotency_key_different_digest_is_hard_conflict(self):
        ch=self.challenge(); self.submit(ch)
        with self.assertRaisesRegex(ProtocolConflict,"IDEMPOTENCY_KEY_REBOUND"):
            self.submit(ch,payload=b"different bytes")

    def test_precommit_crash_rolls_back_event_sequence_and_challenge_consumption(self):
        ch=self.challenge()
        with self.assertRaisesRegex(RuntimeError,"INJECTED_PRECOMMIT_CRASH"):
            self.submit(ch,failpoint="before_commit")
        receipt=self.submit(ch)
        self.assertEqual(receipt["sequence"],1)

    def test_postcommit_response_loss_recovers_same_receipt_without_duplicate(self):
        ch=self.challenge()
        with self.assertRaisesRegex(RuntimeError,"INJECTED_RESPONSE_LOSS_AFTER_LOCAL_COMMIT"):
            self.submit(ch,failpoint="after_local_commit")
        receipt=self.submit(ch)
        self.assertEqual(receipt["sequence"],1)
        self.assertEqual(len(self.anchor.records),1)

    def test_anchor_outage_never_returns_external_success_and_retry_recovers(self):
        ch=self.challenge(); self.anchor.available=False
        with self.assertRaisesRegex(ProtocolHold,"ANCHOR_UNAVAILABLE"):
            self.submit(ch)
        self.anchor.available=True
        receipt=self.submit(ch)
        self.assertEqual(receipt["status"],"EXTERNALLY_ANCHORED")
        self.assertEqual(receipt["sequence"],1)

    def test_concurrent_duplicate_submission_has_one_logical_commit(self):
        ch=self.challenge(); barrier=threading.Barrier(8); results=[]; errors=[]
        def worker():
            try:
                barrier.wait()
                results.append(self.submit(ch))
            except Exception as exc: errors.append(exc)
        threads=[threading.Thread(target=worker) for _ in range(8)]
        for t in threads:t.start()
        for t in threads:t.join()
        self.assertEqual(errors,[])
        self.assertEqual(len(results),8)
        self.assertTrue(all(x==results[0] for x in results))
        self.assertEqual(results[0]["sequence"],1)
        self.assertEqual(len(self.anchor.records),1)

    def test_unregistered_scope_cannot_be_self_declared_by_client(self):
        with self.assertRaisesRegex(ProtocolConflict,"SUBMITTER_SCOPE_NOT_REGISTERED"):
            self.challenge(scope="scope:root")

    def test_idempotency_namespace_separates_subjects(self):
        a=self.challenge("ca","S1"); b=self.challenge("cb","S2")
        ra=self.submit(a,envelope="same-envelope",payload=b"same")
        rb=self.submit(b,envelope="same-envelope",payload=b"same")
        self.assertNotEqual(ra["subject"],rb["subject"])
        self.assertEqual(ra["sequence"],1); self.assertEqual(rb["sequence"],1)

    def test_external_anchor_detects_restored_local_snapshot_fork(self):
        snapshot=Path(self.tmp.name)/"before.db"
        # Snapshot is taken before any event is committed.
        shutil.copy2(self.path,snapshot)
        ch=self.challenge(); first=self.submit(ch,envelope="first",payload=b"original")
        self.assertEqual(first["sequence"],1)
        # Restore only the local Witness DB. The external anchor retains the prior leaf.
        shutil.copy2(snapshot,self.path)
        ch2=self.challenge("after-restore")
        with self.assertRaisesRegex(ProtocolConflict,"ANCHOR_FORK_CONFLICT"):
            self.submit(ch2,envelope="fork",payload=b"rewritten-history")

    def test_anchor_same_position_cannot_be_rebound_to_other_leaf(self):
        self.anchor.append_once("S1",1,"a"*64)
        with self.assertRaisesRegex(ProtocolConflict,"ANCHOR_FORK_CONFLICT"):
            self.anchor.append_once("S1",1,"b"*64)

    def test_A05_same_payload_same_key_different_scope_is_hard_conflict(self):
        first_ch=self.challenge("c1",scope="scope:save")
        self.submit(first_ch,envelope="same-key",payload=b"same-bytes")
        second_ch=self.challenge("c2",scope="scope:admin")
        with self.assertRaisesRegex(ProtocolConflict,"IDEMPOTENCY_KEY_REBOUND"):
            self.submit(second_ch,envelope="same-key",payload=b"same-bytes")

    def test_A05_same_payload_same_key_different_schema_is_hard_conflict(self):
        ch=self.challenge()
        self.submit(ch,envelope="same-key",payload=b"same-bytes",schema_id="ranace.checkpoint")
        with self.assertRaisesRegex(ProtocolConflict,"IDEMPOTENCY_KEY_REBOUND"):
            self.submit(ch,envelope="same-key",payload=b"same-bytes",schema_id="ranace.receipt")

    def test_A05_same_payload_same_key_different_event_type_is_hard_conflict(self):
        ch=self.challenge()
        self.submit(ch,envelope="same-key",payload=b"same-bytes",event_type="CHECKPOINT")
        with self.assertRaisesRegex(ProtocolConflict,"IDEMPOTENCY_KEY_REBOUND"):
            self.submit(ch,envelope="same-key",payload=b"same-bytes",event_type="RECEIPT")

    def test_A05_same_payload_same_key_different_challenge_is_hard_conflict(self):
        first_ch=self.challenge("c1")
        self.submit(first_ch,envelope="same-key",payload=b"same-bytes")
        second_ch=self.challenge("c2")
        with self.assertRaisesRegex(ProtocolConflict,"IDEMPOTENCY_KEY_REBOUND"):
            self.submit(second_ch,envelope="same-key",payload=b"same-bytes")


    def test_A06_startup_reconciliation_detects_anchor_ahead_without_new_write(self):
        snapshot=Path(self.tmp.name)/"pre-event.db"
        shutil.copy2(self.path,snapshot)
        ch=self.challenge("before-restore")
        self.submit(ch,envelope="committed",payload=b"anchored-history")
        shutil.copy2(snapshot,self.path)
        restored=WitnessCommitModel(self.path,self.anchor)
        with self.assertRaisesRegex(ProtocolHold,"RECOVERY_HOLD:ANCHOR_AHEAD_OF_LOCAL"):
            restored.startup_reconcile("S1")
        self.assertEqual(restored.recovery_status("S1"),
                         {"status":"RECOVERY_HOLD","reason":"ANCHOR_AHEAD_OF_LOCAL"})
        self.assertEqual(len(self.anchor.records),1)

    def test_A06_healthy_startup_requires_exact_anchor_head_match(self):
        ch=self.challenge("healthy")
        receipt=self.submit(ch)
        result=self.model.startup_reconcile("S1")
        self.assertEqual(result["status"],"ACTIVE")
        self.assertEqual(result["sequence"],receipt["sequence"])
        self.assertEqual(self.model.recovery_status("S1")["status"],"ACTIVE")

    def test_A07_unregistered_replacement_instance_is_rejected(self):
        self.anchor.register_instance("S1","witness-instance-A",0)
        with self.assertRaisesRegex(ProtocolHold,"INSTANCE_MIGRATION_UNAUTHORIZED"):
            self.anchor.register_instance("S1","witness-instance-B",1,
                predecessor="witness-instance-A",checkpoint={"sequence":0,"leaf_digest":None},
                authorization_id="missing-grant")
        with self.assertRaisesRegex(ProtocolHold,"WITNESS_INSTANCE_IDENTITY_MISMATCH"):
            self.anchor.validate_instance("S1","witness-instance-B",1)

    def test_A07_authorized_migration_requires_exact_predecessor_checkpoint(self):
        self.anchor.register_instance("S1","witness-instance-A",0)
        ch=self.challenge("identity-checkpoint")
        receipt=self.submit(ch,envelope="migration-head",payload=b"prior-history")
        checkpoint={"sequence":receipt["sequence"],"leaf_digest":receipt["leaf_digest"]}
        self.anchor.authorize_instance_migration("S1","witness-instance-A","witness-instance-B",1,
            checkpoint,"migration-grant-1")
        with self.assertRaisesRegex(ProtocolHold,"INSTANCE_MIGRATION_UNAUTHORIZED"):
            self.anchor.register_instance("S1","witness-instance-B",1,
                predecessor="witness-instance-A",checkpoint={"sequence":0,"leaf_digest":None},
                authorization_id="migration-grant-1")
        migrated=self.anchor.register_instance("S1","witness-instance-B",1,
            predecessor="witness-instance-A",checkpoint=checkpoint,authorization_id="migration-grant-1")
        self.assertEqual(migrated["instance_id"],"witness-instance-B")
        self.assertEqual(migrated["epoch"],1)
        with self.assertRaisesRegex(ProtocolHold,"WITNESS_INSTANCE_IDENTITY_MISMATCH"):
            self.anchor.validate_instance("S1","witness-instance-A",0)
        self.assertTrue(self.anchor.validate_instance("S1","witness-instance-B",1))

    def test_A07_epoch_cannot_skip_or_reuse_predecessor(self):
        self.anchor.register_instance("S1","witness-instance-A",0)
        with self.assertRaisesRegex(ProtocolHold,"INSTANCE_MIGRATION_UNAUTHORIZED"):
            self.anchor.register_instance("S1","witness-instance-C",2,
                predecessor="witness-instance-A",checkpoint={"sequence":0,"leaf_digest":None},
                authorization_id="missing-grant")

if __name__=="__main__":unittest.main()
