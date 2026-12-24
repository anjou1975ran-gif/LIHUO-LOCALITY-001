import tempfile
import multiprocessing
import threading
import time
import unittest
from pathlib import Path

from ranace_runtime import (
    Grant, GateError, TaskEnvelope, build_fixture_runtime, fixture_request, REGISTRY, dbconnect, TaskCoordinator, EvidenceLedger,
)



def _cross_process_blocking_dispatch(root_text: str, entered_path: str, release_path: str, result_path: str):
    root = Path(root_text)
    runtime, _ = build_fixture_runtime(root, now=1000)

    class FileSignalAdapter:
        def execute(self, contract, args):
            Path(entered_path).write_text("entered", encoding="utf-8")
            deadline = time.time() + 10
            while not Path(release_path).exists() and time.time() < deadline:
                time.sleep(0.01)
            if not Path(release_path).exists():
                raise RuntimeError("cross-process test release timeout")
            target = root / "workspace" / args["name"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(args["content"], encoding="utf-8")
            import hashlib
            return {"content_digest": hashlib.sha256(args["content"].encode()).hexdigest()}

        def verify(self, contract, args, output):
            import hashlib
            target = root / "workspace" / args["name"]
            return target.read_text(encoding="utf-8") == args["content"] and output["content_digest"] == hashlib.sha256(args["content"].encode()).hexdigest()

    adapters = dict(runtime.adapters)
    adapters["file.workspace"] = FileSignalAdapter()
    runtime = TaskCoordinator(runtime.profile, runtime.grants, runtime.ledger, adapters, clock=lambda: 1000, allow_fixture_direct_steps=True)
    request = fixture_request("crossproc-inflight", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "crossproc.txt", "content": "one in-flight effect"}, task_id="crossproc-task", execution_mode="FIXTURE_DIRECT")
    result = runtime.run_step(request)
    Path(result_path).write_text(result["state"], encoding="utf-8")


def _cross_process_append_events(ledger_path: str, worker: int, count: int, barrier):
    ledger = EvidenceLedger(Path(ledger_path))
    barrier.wait(timeout=10)
    for i in range(count):
        ledger._append(f"worker-{worker}-{i}", "TEST", {"worker": worker, "index": i})



def _cross_process_duplicate_request(root_text: str, worker: int, barrier, result_dir: str):
    root = Path(root_text)
    runtime, _ = build_fixture_runtime(root, now=1000)
    barrier.wait(timeout=10)
    request = fixture_request("same-crossproc-request", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "same-request.txt", "content": "must happen once"}, task_id="same-request-task", execution_mode="FIXTURE_DIRECT")
    result = runtime.run_step(request)
    Path(result_dir, f"worker-{worker}.txt").write_text(result["state"], encoding="utf-8")


def _hold_gate_then_wait_for_termination(ledger_path: str, entered_path: str):
    ledger = EvidenceLedger(Path(ledger_path))
    with ledger.process_gate():
        Path(entered_path).write_text("locked", encoding="utf-8")
        while True:
            time.sleep(0.05)


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.rt, self.grants = build_fixture_runtime(self.root, now=1000)

    def tearDown(self):
        self.tmp.cleanup()

    def test_file_create_and_independent_readback(self):
        req = fixture_request("file-001", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "alpha.txt", "content": "RANACE alpha test\n"})
        result = self.rt.run_step(req)
        self.assertEqual(result["state"], "CONFIRMED")
        read = fixture_request("file-002", "LH-N-140", "fixture-grant", "file.workspace", "read",
                               {"name": "alpha.txt"})
        self.assertEqual(self.rt.run_step(read)["output"]["content"], "RANACE alpha test\n")
        self.assertTrue(self.rt.ledger.verify_chain())

    def test_inventory_update_requires_exact_precondition(self):
        req = fixture_request("sql-001", "LH-N-140", "fixture-inventory", "sqlite.inventory", "update",
                              {"expected": 10, "target": 20})
        result = self.rt.run_step(req)
        self.assertEqual(result["state"], "CONFIRMED")
        conflict = fixture_request("sql-002", "LH-N-140", "fixture-inventory", "sqlite.inventory", "update",
                                   {"expected": 10, "target": 30})
        self.assertEqual(self.rt.run_step(conflict)["state"], "UNKNOWN")

    def test_actor_mismatch_rejected_before_dispatch(self):
        req = fixture_request("actor-001", "LH-N-010", "fixture-grant", "file.workspace", "create",
                              {"name": "bad.txt", "content": "no"})
        with self.assertRaisesRegex(GateError, "ACTOR_MISMATCH"):
            self.rt.run_step(req)
        self.assertFalse((self.root / "workspace" / "bad.txt").exists())

    def test_revoked_grant_denied(self):
        self.grants.revoke("fixture-grant")
        req = fixture_request("revoke-001", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "revoked.txt", "content": "no"})
        self.assertEqual(self.rt.run_step(req)["state"], "DENIED")
        self.assertFalse((self.root / "workspace" / "revoked.txt").exists())

    def test_unknown_grant_holds(self):
        req = fixture_request("unknown-001", "LH-N-140", "missing-grant", "file.workspace", "create",
                              {"name": "unknown.txt", "content": "no"})
        self.assertEqual(self.rt.run_step(req)["state"], "HOLD")
        self.assertFalse((self.root / "workspace" / "unknown.txt").exists())

    def test_admitted_without_finish_is_unknown_and_never_redispatched(self):
        req = fixture_request("crash-001", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "crash.txt", "content": "uncertain"})
        contract = REGISTRY["file.workspace/1.0.0/create"]
        from ranace_runtime import digest
        self.rt.ledger.admit(req["request_id"], digest(req), contract.contract_digest)
        result = self.rt.run_step(req)
        self.assertEqual(result["state"], "UNKNOWN")
        self.assertFalse((self.root / "workspace" / "crash.txt").exists())
        self.assertEqual(len(self.rt.ledger.events_for("crash-001")), 1)

    def test_request_id_cannot_be_reused_for_different_payload(self):
        req = fixture_request("reuse-001", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "one.txt", "content": "one"})
        self.rt.run_step(req)
        changed = fixture_request("reuse-001", "LH-N-140", "fixture-grant", "file.workspace", "create",
                                  {"name": "two.txt", "content": "two"})
        with self.assertRaisesRegex(GateError, "REQUEST_ID_CONFLICT"):
            self.rt.run_step(changed)
        self.assertFalse((self.root / "workspace" / "two.txt").exists())

    def test_path_traversal_denied(self):
        req = fixture_request("path-001", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "../escape.txt", "content": "no"})
        self.assertEqual(self.rt.run_step(req)["state"], "UNKNOWN")
        self.assertFalse((self.root.parent / "escape.txt").exists())

    def test_fixed_python_only(self):
        req = fixture_request("py-001", "LH-N-140", "fixture-compute", "python.fixed", "statistics",
                              {"values": [2, 3, 5]})
        self.assertEqual(self.rt.run_step(req)["output"], {"count": 3, "sum": 10, "min": 2, "max": 5})

    def test_registry_is_immutable(self):
        with self.assertRaises(TypeError):
            REGISTRY["evil/1.0.0/run"] = object()

    def test_expired_grant_denied(self):
        self.grants.add(Grant("expired-grant", "LH-N-140", "local:workspace",
                              frozenset({"file.workspace/1.0.0/create"}), 1, 999))
        req = fixture_request("expired-001", "LH-N-140", "expired-grant", "file.workspace", "create",
                              {"name": "expired.txt", "content": "no"})
        self.assertEqual(self.rt.run_step(req)["state"], "DENIED")
        self.assertFalse((self.root / "workspace" / "expired.txt").exists())

    def test_wrong_scope_grant_denied(self):
        self.grants.add(Grant("wrong-scope", "LH-N-140", "local:inventory",
                              frozenset({"file.workspace/1.0.0/create"}), 900, 2000))
        req = fixture_request("scope-001", "LH-N-140", "wrong-scope", "file.workspace", "create",
                              {"name": "scope.txt", "content": "no"})
        self.assertEqual(self.rt.run_step(req)["state"], "DENIED")
        self.assertFalse((self.root / "workspace" / "scope.txt").exists())

    def test_tampered_ledger_blocks_new_effect(self):
        req = fixture_request("ledger-001", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "ledger.txt", "content": "first"})
        self.rt.run_step(req)
        with dbconnect(self.root / "ledger.sqlite3") as db:
            db.execute("UPDATE events SET payload='{}' WHERE request_id='ledger-001' AND event_type='FINISHED'")
        second = fixture_request("ledger-002", "LH-N-140", "fixture-grant", "file.workspace", "create",
                                 {"name": "ledger2.txt", "content": "second"})
        with self.assertRaisesRegex(GateError, "LEDGER_INTEGRITY_FAILURE"):
            self.rt.run_step(second)
        self.assertFalse((self.root / "workspace" / "ledger2.txt").exists())

    def test_invalid_argument_schema_rejected_before_admission(self):
        req = fixture_request("args-001", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "args.txt", "content": "no", "extra": True})
        with self.assertRaisesRegex(GateError, "ARGUMENT_SCHEMA"):
            self.rt.run_step(req)
        self.assertEqual(self.rt.ledger.events_for("args-001"), [])

    def test_revocation_between_admission_and_effect_blocks_adapter(self):
        class RevokeOnSecondCheck:
            def __init__(self, provider):
                self.provider = provider
                self.calls = 0
            def check_current(self, *args):
                self.calls += 1
                if self.calls == 2:
                    self.provider.revoke("fixture-grant")
                return self.provider.check_current(*args)
        guarded = TaskCoordinator(self.rt.profile, RevokeOnSecondCheck(self.grants),
                                  self.rt.ledger, self.rt.adapters, clock=lambda: 1000, allow_fixture_direct_steps=True)
        req = fixture_request("race-001", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "race.txt", "content": "must not be written"})
        result = guarded.run_step(req)
        self.assertEqual(result["state"], "DENIED")
        self.assertFalse((self.root / "workspace" / "race.txt").exists())

    def test_adapter_exception_after_admission_becomes_unknown(self):
        class BrokenAdapter:
            def execute(self, contract, args):
                raise RuntimeError("synthetic adapter interruption")
            def verify(self, contract, args, output):
                return False
        adapters = dict(self.rt.adapters)
        adapters["file.workspace"] = BrokenAdapter()
        broken = TaskCoordinator(self.rt.profile, self.grants, self.rt.ledger, adapters, clock=lambda: 1000, allow_fixture_direct_steps=True)
        req = fixture_request("exception-001", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "exception.txt", "content": "uncertain"})
        result = broken.run_step(req)
        self.assertEqual(result["state"], "UNKNOWN")
        self.assertEqual(len(self.rt.ledger.events_for("exception-001")), 2)


    def test_stop_task_blocks_later_dispatch(self):
        first = fixture_request("stop-before", "LH-N-140", "fixture-grant", "file.workspace", "create",
                                {"name": "before-stop.txt", "content": "allowed"}, task_id="task-stop", execution_mode="FIXTURE_DIRECT")
        self.assertEqual(self.rt.run_step(first)["state"], "CONFIRMED")
        self.assertEqual(self.rt.stop_task("task-stop", "operator stop")["state"], "STOPPED")
        second = fixture_request("stop-after", "LH-N-140", "fixture-grant", "file.workspace", "create",
                                 {"name": "after-stop.txt", "content": "blocked"}, task_id="task-stop", execution_mode="FIXTURE_DIRECT")
        self.assertEqual(self.rt.run_step(second)["state"], "STOPPED")
        self.assertFalse((self.root / "workspace" / "after-stop.txt").exists())

    def test_stop_task_is_idempotent(self):
        first = self.rt.stop_task("task-idempotent", "stop requested")
        second = self.rt.stop_task("task-idempotent", "stop requested again")
        self.assertFalse(first["idempotent"])
        self.assertTrue(second["idempotent"])

    def test_stop_serializes_after_inflight_effect_and_blocks_next_step(self):
        entered = threading.Event()
        release = threading.Event()
        class BlockingAdapter:
            def execute(self, contract, args):
                entered.set()
                if not release.wait(3):
                    raise RuntimeError("test release timeout")
                target = self.root_file
                target.write_text(args["content"], encoding="utf-8")
                import hashlib
                return {"content_digest": hashlib.sha256(args["content"].encode()).hexdigest()}
            def verify(self, contract, args, output):
                import hashlib
                return self.root_file.read_text(encoding="utf-8") == args["content"] and output["content_digest"] == hashlib.sha256(args["content"].encode()).hexdigest()
        adapter = BlockingAdapter()
        adapter.root_file = self.root / "workspace" / "inflight.txt"
        adapters = dict(self.rt.adapters)
        adapters["file.workspace"] = adapter
        runtime = TaskCoordinator(self.rt.profile, self.grants, self.rt.ledger, adapters, clock=lambda: 1000, allow_fixture_direct_steps=True)
        req = fixture_request("inflight-001", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "inflight.txt", "content": "in-flight"}, task_id="task-inflight", execution_mode="FIXTURE_DIRECT")
        outcome = {}
        worker = threading.Thread(target=lambda: outcome.setdefault("run", runtime.run_step(req)))
        worker.start()
        self.assertTrue(entered.wait(2))
        stopped = threading.Event()
        stopper = threading.Thread(target=lambda: (runtime.stop_task("task-inflight", "stop while active"), stopped.set()))
        stopper.start()
        time.sleep(0.05)
        self.assertFalse(stopped.is_set(), "STOP must serialize behind the active synchronous step")
        release.set()
        worker.join(3)
        stopper.join(3)
        self.assertEqual(outcome["run"]["state"], "CONFIRMED")
        self.assertTrue(stopped.is_set())
        later = fixture_request("inflight-002", "LH-N-140", "fixture-grant", "file.workspace", "create",
                                {"name": "later.txt", "content": "blocked"}, task_id="task-inflight", execution_mode="FIXTURE_DIRECT")
        self.assertEqual(runtime.run_step(later)["state"], "STOPPED")
        self.assertFalse((self.root / "workspace" / "later.txt").exists())

    def test_task_envelope_is_proposal_only_and_scoped(self):
        cap = "file.workspace/1.0.0/create"
        envelope = TaskEnvelope("task-envelope", "LH-N-140", "LH-N-140", "Create a local note",
                                (cap,), constraints=("local workspace only",),
                                proposed_steps=({"step_id": "s1", "capability": cap,
                                                "grant_id": "fixture-grant",
                                                "args": {"name": "task.txt", "content": "hello"}},),
                                created_at=1000)
        result = self.rt.create_task(envelope)
        self.assertEqual(result["state"], "CREATED")
        self.assertTrue(result["proposal_only"])
        self.assertEqual(self.rt.run_next_step("task-envelope")["state"], "CONFIRMED")
        self.assertEqual(self.rt.run_next_step("task-envelope")["state"], "COMPLETE")

    def test_task_envelope_rejects_other_actor_and_unlisted_capability(self):
        cap = "file.workspace/1.0.0/create"
        wrong_actor = TaskEnvelope("task-wrong-actor", "LH-N-010", "LH-N-010", "bad",
                                   (cap,), created_at=1000)
        with self.assertRaisesRegex(GateError, "TASK_ACTOR_MISMATCH"):
            self.rt.create_task(wrong_actor)
        envelope = TaskEnvelope("task-narrow", "LH-N-140", "LH-N-140", "only compute",
                                ("python.fixed/1.0.0/statistics",), created_at=1000)
        self.rt.create_task(envelope)
        req = fixture_request("task-narrow-step", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "forbidden.txt", "content": "no"}, task_id="task-narrow")
        with self.assertRaisesRegex(GateError, "TASK_CAPABILITY_NOT_ALLOWED"):
            self.rt.run_step(req)
        self.assertFalse((self.root / "workspace" / "forbidden.txt").exists())

    def test_bounded_workflow_runs_one_step_per_call(self):
        create = "file.workspace/1.0.0/create"
        read = "file.workspace/1.0.0/read"
        envelope = TaskEnvelope("task-two-step", "LH-N-140", "LH-N-140", "Create then verify a note",
            (create, read), proposed_steps=(
                {"step_id": "create", "capability": create, "grant_id": "fixture-grant",
                 "args": {"name": "two-step.txt", "content": "two steps"}},
                {"step_id": "verify", "capability": read, "grant_id": "fixture-grant",
                 "args": {"name": "two-step.txt"}},
            ), created_at=1000)
        self.rt.create_task(envelope)
        first = self.rt.run_next_step("task-two-step")
        self.assertEqual((first["state"], first["step_id"]), ("CONFIRMED", "create"))
        second = self.rt.run_next_step("task-two-step")
        self.assertEqual((second["state"], second["step_id"]), ("CONFIRMED", "verify"))
        complete = self.rt.run_next_step("task-two-step")
        self.assertEqual(complete["state"], "COMPLETE")
        self.assertEqual(complete["confirmed_steps"], 2)

    def test_par_a1_001_unknown_task_denied_before_effect(self):
        req = fixture_request("par-a1-001", "LH-N-140", "fixture-inventory", "sqlite.inventory", "update",
                              {"expected": 10, "target": 11}, task_id="nonexistent-task")
        self.assertIsNone(self.rt.ledger.task_record("nonexistent-task"))
        with self.assertRaisesRegex(GateError, "TASK_NOT_FOUND"):
            self.rt.run_step(req)
        with dbconnect(self.root / "inventory.sqlite3") as db:
            self.assertEqual(db.execute("SELECT quantity FROM inventory WHERE item='tea'").fetchone()[0], 10)
        self.assertEqual(self.rt.ledger.events_for("par-a1-001"), [])

    def test_par_a1_001_task_step_must_match_exact_proposal(self):
        cap = "file.workspace/1.0.0/create"
        env = TaskEnvelope("par-bound", "LH-N-140", "LH-N-140", "Exact proposal",
                           (cap,), proposed_steps=({"step_id": "one", "capability": cap,
                           "grant_id": "fixture-grant", "args": {"name": "allowed.txt", "content": "yes"}},), created_at=1000)
        self.rt.create_task(env)
        bad = fixture_request("par-unproposed", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "not-allowed.txt", "content": "no"}, task_id="par-bound")
        with self.assertRaisesRegex(GateError, "TASK_STEP_NOT_PROPOSED"):
            self.rt.run_step(bad)
        self.assertFalse((self.root / "workspace" / "not-allowed.txt").exists())
        self.assertEqual(self.rt.run_next_step("par-bound")["state"], "CONFIRMED")

    def test_par_a1_001_task_step_cannot_skip_unconfirmed_prior(self):
        cap = "file.workspace/1.0.0/create"
        env = TaskEnvelope("par-order", "LH-N-140", "LH-N-140", "Must be ordered",
                           (cap,), proposed_steps=(
                               {"step_id": "one", "capability": cap, "grant_id": "fixture-grant",
                                "args": {"name": "first.txt", "content": "one"}},
                               {"step_id": "two", "capability": cap, "grant_id": "fixture-grant",
                                "args": {"name": "second.txt", "content": "two"}},), created_at=1000)
        self.rt.create_task(env)
        from ranace_runtime import digest
        rid = "step-" + digest({"task_id": "par-order", "step_id": "two"})[:32]
        req = fixture_request(rid, "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "second.txt", "content": "two"}, task_id="par-order")
        with self.assertRaisesRegex(GateError, "TASK_STEP_ORDER_REQUIRED"):
            self.rt.run_step(req)
        self.assertFalse((self.root / "workspace" / "second.txt").exists())
        self.assertEqual(self.rt.run_next_step("par-order")["state"], "CONFIRMED")
        self.assertEqual(self.rt.run_next_step("par-order")["state"], "CONFIRMED")

    def test_par_a1_001_direct_fixture_requires_explicit_opt_in(self):
        generic = TaskCoordinator(self.rt.profile, self.grants, self.rt.ledger,
                                  self.rt.adapters, clock=lambda: 1000)
        req = fixture_request("par-closed", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "closed.txt", "content": "no"})
        with self.assertRaisesRegex(GateError, "FIXTURE_DIRECT_DISABLED"):
            generic.run_step(req)
        self.assertFalse((self.root / "workspace" / "closed.txt").exists())
        req["execution_mode"] = "TASK_BOUND"
        with self.assertRaisesRegex(GateError, "TASK_NOT_FOUND"):
            generic.run_step(req)

    def test_par_a1_001_direct_fixture_cannot_impersonate_existing_task(self):
        cap = "file.workspace/1.0.0/create"
        env = TaskEnvelope("par-collision", "LH-N-140", "LH-N-140", "Isolation",
                           (cap,), created_at=1000)
        self.rt.create_task(env)
        req = fixture_request("par-collision-request", "LH-N-140", "fixture-grant", "file.workspace", "create",
                              {"name": "collision.txt", "content": "no"},
                              task_id="par-collision", execution_mode="FIXTURE_DIRECT")
        with self.assertRaisesRegex(GateError, "FIXTURE_DIRECT_COLLIDES_WITH_TASK"):
            self.rt.run_step(req)
        self.assertFalse((self.root / "workspace" / "collision.txt").exists())

    def test_report_is_explicitly_fixture_only(self):
        report = self.rt.report("missing")
        self.assertEqual(report["mode"], "TEST_FIXTURE_ONLY")
        self.assertTrue(report["ledger_chain_valid"])



    def test_cross_process_stop_waits_for_inflight_dispatch(self):
        ctx = multiprocessing.get_context("spawn")
        entered = self.root / "entered.signal"
        release = self.root / "release.signal"
        child_result = self.root / "child.result"
        proc = ctx.Process(target=_cross_process_blocking_dispatch,
                           args=(str(self.root), str(entered), str(release), str(child_result)))
        proc.start()
        deadline = time.time() + 10
        while not entered.exists() and time.time() < deadline:
            time.sleep(0.01)
        self.assertTrue(entered.exists(), "child process did not enter adapter")
        stopped = threading.Event()
        stop_result = {}
        stopper = threading.Thread(target=lambda: (stop_result.setdefault("result", self.rt.stop_task("crossproc-task", "cross-process stop")), stopped.set()))
        stopper.start()
        time.sleep(0.15)
        self.assertFalse(stopped.is_set(), "STOP must wait for a dispatch in another process")
        release.write_text("release", encoding="utf-8")
        proc.join(10)
        stopper.join(10)
        self.assertEqual(proc.exitcode, 0)
        self.assertTrue(stopped.is_set())
        self.assertEqual(child_result.read_text(encoding="utf-8"), "CONFIRMED")
        later = fixture_request("crossproc-after-stop", "LH-N-140", "fixture-grant", "file.workspace", "create",
                                {"name": "blocked-after-crossproc-stop.txt", "content": "no"}, task_id="crossproc-task", execution_mode="FIXTURE_DIRECT")
        self.assertEqual(self.rt.run_step(later)["state"], "STOPPED")
        self.assertFalse((self.root / "workspace" / "blocked-after-crossproc-stop.txt").exists())

    def test_cross_process_ledger_appends_preserve_one_hash_chain(self):
        ctx = multiprocessing.get_context("spawn")
        barrier = ctx.Barrier(4)
        processes = [ctx.Process(target=_cross_process_append_events,
                                 args=(str(self.root / "ledger.sqlite3"), worker, 12, barrier))
                     for worker in range(4)]
        for process in processes:
            process.start()
        for process in processes:
            process.join(20)
        self.assertTrue(all(process.exitcode == 0 for process in processes))
        self.assertTrue(self.rt.ledger.verify_chain())
        with dbconnect(self.root / "ledger.sqlite3") as db:
            count = db.execute("SELECT COUNT(*) FROM events WHERE event_type='TEST'").fetchone()[0]
        self.assertEqual(count, 48)

    def test_cross_process_duplicate_request_dispatches_effect_once(self):
        ctx = multiprocessing.get_context("spawn")
        barrier = ctx.Barrier(2)
        result_dir = self.root / "duplicate-results"
        result_dir.mkdir()
        processes = [ctx.Process(target=_cross_process_duplicate_request,
                                 args=(str(self.root), worker, barrier, str(result_dir)))
                     for worker in range(2)]
        for process in processes:
            process.start()
        for process in processes:
            process.join(15)
        self.assertTrue(all(process.exitcode == 0 for process in processes))
        states = sorted((result_dir / f"worker-{i}.txt").read_text(encoding="utf-8") for i in range(2))
        self.assertEqual(states, ["CONFIRMED", "RECORDED"])
        self.assertEqual((self.root / "workspace" / "same-request.txt").read_text(encoding="utf-8"), "must happen once")
        self.assertEqual(len(self.rt.ledger.events_for("same-crossproc-request")), 2)
        self.assertTrue(self.rt.ledger.verify_chain())

    def test_process_gate_released_after_owner_process_crash(self):
        ctx = multiprocessing.get_context("spawn")
        entered = self.root / "gate-held.signal"
        proc = ctx.Process(target=_hold_gate_then_wait_for_termination,
                           args=(str(self.root / "ledger.sqlite3"), str(entered)))
        proc.start()
        deadline = time.time() + 10
        while not entered.exists() and time.time() < deadline:
            time.sleep(0.01)
        self.assertTrue(entered.exists(), "child did not acquire process gate")
        acquired = threading.Event()
        def acquire_and_release():
            with self.rt.ledger.process_gate():
                acquired.set()
        waiter = threading.Thread(target=acquire_and_release)
        waiter.start()
        time.sleep(0.15)
        self.assertFalse(acquired.is_set(), "gate must remain held while owner process lives")
        proc.terminate()
        proc.join(5)
        waiter.join(10)
        self.assertTrue(acquired.is_set(), "SQLite must release the process gate after owner death")
        self.assertNotEqual(proc.exitcode, 0)



if __name__ == "__main__":
    unittest.main(verbosity=2)
