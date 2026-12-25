#!/usr/bin/env python3
"""Process-boundary re-entry test. Synthetic TEST_FIXTURE_ONLY data only."""
import hashlib, json, os, sqlite3, subprocess, sys, tempfile
from pathlib import Path

def bootstrap(src):
    sys.path.insert(0, str(src))
    sys.path.insert(0, str(src / "runtime"))

def write_phase(root, src):
    bootstrap(src)
    from beta1_contracts import create_checkpoint, create_receipt, create_work_index_entry, digest
    from beta1_portable import export_portable_save
    from ranace_runtime import (ActorProfile, FixtureGrantProvider, Grant, TaskCoordinator,
        EvidenceLedger, FileWorkspaceAdapter, TaskEnvelope, REGISTRY)
    root.mkdir(parents=True, exist_ok=True)
    ledger = EvidenceLedger(root / "ledger.sqlite3")
    old_profile = ActorProfile("writer-instance-profile", "LH-N-512", "0.1.0",
                               "writer-ephemeral-host")
    old_grants = FixtureGrantProvider([
        Grant("old-instance-fixture-grant", "LH-N-512", "local:workspace",
              frozenset({"file.workspace/1.0.0/create"}), 0, 9999999999)
    ])
    old_runtime = TaskCoordinator(old_profile, old_grants, ledger,
        {"file.workspace": FileWorkspaceAdapter(root / "workspace")},
        clock=lambda: 1760000000, allow_fixture_direct_steps=True)
    capability = "file.workspace/1.0.0/create"
    envelope = TaskEnvelope(
        task_id="RANACE-WIP-001",
        requester_actor="LH-N-512",
        owner_actor="LH-N-512",
        goal="Resume a synthetic pending step after a cold process restart",
        allowed_capabilities=(capability,),
        constraints=("TEST_FIXTURE_ONLY", "NO_EXTERNAL_EFFECTS", "NO_GRANT_INHERITANCE"),
        unknowns=("Current authority must be rechecked in the new process",),
        proposed_steps=({
            "step_id": "write-note",
            "capability": capability,
            "grant_id": "old-instance-fixture-grant",
            "args": {"name": "must-not-be-created.txt", "content": "old grant must not cross process boundary"},
        },),
        created_at=1760000000,
    )
    created = old_runtime.create_task(envelope)
    ledger.admit("seed-evidence-001", digest({"seed": "request"}), digest({"seed": "contract"}))
    ledger.finish("seed-evidence-001", {"state": "CONFIRMED", "effect": "NONE", "authority": "NONE"})
    if not ledger.verify_chain():
        raise AssertionError("WRITER_LEDGER_CHAIN_INVALID")
    with sqlite3.connect(root / "ledger.sqlite3") as db:
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        tail = db.execute("SELECT event_hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()[0]
        event_count = db.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    captured = "2026-12-25T15:00:00+08:00"
    payload = {
        "schema": 1, "owner": "NODE-512", "host": "EPHEMERAL",
        "constraints": ["TEST_FIXTURE_ONLY", "AUTHORITY_NOT_CARRIED", "NO_DISPATCH"],
        "sources": ["RANACE-WIP-001", "001_RUNNER_PROCESS_REENTRY"],
        "tasks": [{"id": "RANACE-WIP-001", "state": "ACTIVE", "effect": "NONE",
                   "next": "step:write-note", "task_digest": created["task_digest"]}],
    }
    cp = create_checkpoint(checkpoint_id="WIP-NODE512-PROCESS-REENTRY-001",
        owner_id="NODE-512", namespace="LH-N-140/BETA1/WIP-001",
        schema_version="0.1", captured_at=captured, payload=payload)
    portable = export_portable_save(cp, exported_at=captured)
    index = create_work_index_entry(entry_id="WIP-NODE512-INDEX-PROC-001",
        work_id="RANACE-WIP-001", owner_id="NODE-512",
        namespace="LH-N-140/BETA1/WIP-001", checkpoint=cp, updated_at=captured)
    request_digest = digest({"task_id": "RANACE-WIP-001", "checkpoint_id": cp["checkpoint_id"]})
    contract_digest = digest({"contract": "TEST_FIXTURE_ONLY_PROCESS_REENTRY"})
    receipt = create_receipt(receipt_id="WIP-NODE512-RECEIPT-PROC-001",
        request_digest=request_digest, contract_digest=contract_digest, state="CONFIRMED",
        body={"checkpoint_id": cp["checkpoint_id"], "ledger_tail_event_hash": tail,
              "ledger_event_count": event_count, "durable_write": True, "authority": "NONE"},
        evidence_ref="local-fixture:writer-process-durable-readback",
        confirmer_claim="NODE-512/TEST_FIXTURE_ONLY")
    for name, obj in (("checkpoint.json", cp), ("portable_save.json", portable),
                      ("work_index.json", index), ("receipt.json", receipt)):
        (root / name).write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    files = ["checkpoint.json", "portable_save.json", "work_index.json", "receipt.json", "ledger.sqlite3"]
    manifest = {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in files}
    (root / "manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    manifest_digest = digest(manifest)
    print(json.dumps({"phase": "WRITER_DURABLE_COMMIT", "pid": os.getpid(),
        "checkpoint_id": cp["checkpoint_id"], "ledger_event_count": event_count,
        "ledger_tail": tail, "task_digest": created["task_digest"],
        "manifest_digest": manifest_digest, "receipt_digest": receipt["receipt_digest"],
        "request_digest": request_digest, "contract_digest": contract_digest,
        "files": manifest}, ensure_ascii=False), flush=True)
    os._exit(0)

def restore_phase(root, src, writer_pins):
    bootstrap(src)
    from beta1_contracts import validate_checkpoint, resolve_work_index_entry, consume_receipt
    from beta1_portable import inspect_portable_save
    from ranace_runtime import (ActorProfile, FixtureGrantProvider, TaskCoordinator,
        EvidenceLedger, FileWorkspaceAdapter, Decision)
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    for name, expected in manifest.items():
        actual = hashlib.sha256((root / name).read_bytes()).hexdigest()
        if actual != expected:
            raise AssertionError("PERSISTED_FILE_DIGEST_MISMATCH:" + name)
    cp = json.loads((root / "checkpoint.json").read_text(encoding="utf-8"))
    portable = json.loads((root / "portable_save.json").read_text(encoding="utf-8"))
    index = json.loads((root / "work_index.json").read_text(encoding="utf-8"))
    receipt = json.loads((root / "receipt.json").read_text(encoding="utf-8"))
    cp = validate_checkpoint(cp, expected_owner="NODE-512", expected_namespace="LH-N-140/BETA1/WIP-001")
    loaded = inspect_portable_save(portable, expected_owner="NODE-512", expected_namespace="LH-N-140/BETA1/WIP-001")
    assert loaded["checkpoint"] == cp
    assert loaded["standing"] == "QUARANTINED_REFERENCE"
    assert loaded["authority"] == "NOT_CARRIED" and loaded["grant"] is None
    assert loaded["host_verified"] is False and loaded["dispatch"] is False
    resolved = resolve_work_index_entry(index, {cp["checkpoint_id"]: cp},
        expected_owner="NODE-512", expected_namespace="LH-N-140/BETA1/WIP-001")
    assert resolved["checkpoint"] == cp and resolved["index_is_authoritative_state"] is False
    assert resolved["grant"] is None and resolved["dispatch"] is False
    consumed = consume_receipt(receipt, expected_receipt_digest=receipt["receipt_digest"],
        expected_request_digest=receipt["request_digest"], expected_contract_digest=receipt["contract_digest"])
    assert consumed["state"] == "CONFIRMED"
    assert consumed["authority_status"] == "NOT_ESTABLISHED_BY_RECEIPT" and consumed["dispatch"] is False
    ledger = EvidenceLedger(root / "ledger.sqlite3")
    assert ledger.verify_chain()
    task = ledger.task_record("RANACE-WIP-001")
    assert task is not None and task["task_id"] == "RANACE-WIP-001"
    assert task["task_digest"] == cp["payload"]["tasks"][0]["task_digest"]
    assert cp["payload"]["tasks"][0]["state"] == "ACTIVE"
    assert cp["payload"]["tasks"][0]["effect"] == "NONE"
    fresh_profile = ActorProfile("fresh-process-profile", "LH-N-512", "0.1.0",
                                 "fresh-process-ephemeral-host")
    fresh_grants = FixtureGrantProvider([])
    assert fresh_grants.check_current("old-instance-fixture-grant", "LH-N-512",
        "local:workspace", "file.workspace/1.0.0/create", 1760000000) is Decision.UNKNOWN
    fresh_runtime = TaskCoordinator(fresh_profile, fresh_grants, ledger,
        {"file.workspace": FileWorkspaceAdapter(root / "workspace")},
        clock=lambda: 1760000000, allow_fixture_direct_steps=True)
    resume = fresh_runtime.run_next_step("RANACE-WIP-001")
    assert resume["state"] == "HOLD" and resume["result"]["reason"] == "GRANT_UNKNOWN"
    assert not (root / "workspace" / "must-not-be-created.txt").exists()
    assert ledger.verify_chain()
    from runtime_recovery import RuntimeRecovery
    recovery = RuntimeRecovery.restore(root,
        expected_owner="NODE-512", expected_actor_id="LH-N-512",
        expected_namespace="LH-N-140/BETA1/WIP-001",
        expected_manifest_digest=writer_pins["manifest_digest"],
        expected_receipt_digest=writer_pins["receipt_digest"],
        expected_request_digest=writer_pins["request_digest"],
        expected_contract_digest=writer_pins["contract_digest"])
    assert recovery["state"] == "RECOVERED_QUARANTINED"
    assert recovery["ledger_chain_valid"] is True
    assert recovery["grant"] is None and recovery["dispatch"] is False
    print(json.dumps({"phase": "FRESH_PROCESS_RESTORE", "pid": os.getpid(),
        "checkpoint_id": cp["checkpoint_id"], "work_state": cp["payload"]["tasks"][0]["state"],
        "ledger_chain_valid": True, "ledger_events": len(ledger.events_for("task-RANACE-WIP-001")) + 2,
        "work_index_resolved": True, "receipt_consumed": True,
        "portable_save_quarantined": True, "authority_inherited": False,
        "fresh_profile_id": fresh_profile.profile_id,
        "fresh_host_binding_id": fresh_profile.host_binding_id,
        "old_grant_decision": "UNKNOWN", "resume_result": resume["state"],
        "resume_reason": resume["result"]["reason"], "external_effect_performed": False,
        "dispatch": False, "grant": None,
        "runtime_recovery_api": recovery}, ensure_ascii=False), flush=True)

def main():
    mode, root_text, src_text = sys.argv[1:4]
    root, src = Path(root_text), Path(src_text)
    if mode == "writer":
        write_phase(root, src)
    elif mode == "restore":
        restore_phase(root, src, json.loads(sys.argv[4]))
    elif mode == "parent":
        with tempfile.TemporaryDirectory(prefix="ranace-process-reentry-") as td:
            root = Path(td) / "durable"
            writer = subprocess.run([sys.executable, __file__, "writer", str(root), str(src)],
                capture_output=True, text=True, timeout=30)
            if writer.returncode != 0:
                raise RuntimeError("WRITER_PROCESS_FAILED:" + writer.stderr)
            w = json.loads(writer.stdout.strip().splitlines()[-1])
            restore = subprocess.run([sys.executable, __file__, "restore", str(root), str(src), json.dumps(w)],
                capture_output=True, text=True, timeout=30)
            if restore.returncode != 0:
                raise RuntimeError("RESTORE_PROCESS_FAILED:" + restore.stderr + restore.stdout)
            r = json.loads(restore.stdout.strip().splitlines()[-1])
            assert writer.returncode == 0 and w["pid"] != r["pid"] != os.getpid()
            result = {"result": "PROCESS_LEVEL_COLD_REENTRY_PASS_LIMITED",
                "writer_exit": writer.returncode, "writer_pid": w["pid"],
                "restorer_pid": r["pid"], "orchestrator_pid": os.getpid(),
                "writer": w, "restorer": r,
                "scope": "fresh OS process reopened SQLite Ledger and independently validated Checkpoint, Portable SAVE, Work Index and Receipt; pending task recovered; old fixture grant not inherited; no effect dispatched",
                "limitations": ["TEST_FIXTURE_ONLY", "synthetic local filesystem and SQLite only",
                    "no host reboot", "no production runtime restore API", "no live external effects",
                    "no production grant issuer or host identity"]}
            print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        raise SystemExit("UNKNOWN_MODE")

if __name__ == "__main__":
    main()
