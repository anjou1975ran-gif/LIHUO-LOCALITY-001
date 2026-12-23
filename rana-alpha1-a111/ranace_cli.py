"""Operator CLI for the RANACE ALPHA-1 TEST_FIXTURE_ONLY package."""
from __future__ import annotations

import argparse
import json
import platform
import sqlite3
import sys
import tempfile
from pathlib import Path

from ranace_runtime import MODE, REGISTRY, VERSION, TaskEnvelope, build_fixture_runtime


def doctor(root: Path) -> dict:
    root = root.expanduser().resolve()
    report = {
        "runtime_version": VERSION,
        "mode": MODE,
        "python_version": platform.python_version(),
        "python_supported": sys.version_info >= (3, 12),
        "platform": platform.platform(),
        "sqlite_version": sqlite3.sqlite_version,
        "sqlite_supported": tuple(int(x) for x in sqlite3.sqlite_version.split(".")[:3]) >= (3, 35, 0),
        "root": str(root),
        "root_writable": False,
        "capability_count": len(REGISTRY),
        "live_host_binding": False,
        "production_grant_provider": False,
    }
    try:
        root.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(prefix=".ranace-doctor-", dir=root, delete=True) as f:
            f.write(b"ranace-doctor")
            f.flush()
        report["root_writable"] = True
    except OSError as exc:
        report["root_error"] = type(exc).__name__
    report["ready_for_fixture_tests"] = bool(
        report["python_supported"] and report["sqlite_supported"] and report["root_writable"]
    )
    return report


def run_demo(root: Path) -> dict:
    runtime, _ = build_fixture_runtime(root)
    create = "file.workspace/1.0.0/create"
    read = "file.workspace/1.0.0/read"
    task = TaskEnvelope(
        task_id="cli-demo", requester_actor="LH-N-140", owner_actor="LH-N-140",
        goal="Create a local demonstration note and independently read it back",
        allowed_capabilities=(create, read),
        constraints=("synthetic data", "local workspace only", "fixture authority only"),
        proposed_steps=(
            {"step_id": "create", "capability": create, "grant_id": "fixture-grant",
             "args": {"name": "ranace-demo.txt", "content": "RANACE ALPHA-1 fixture demo\n"}},
            {"step_id": "verify", "capability": read, "grant_id": "fixture-grant",
             "args": {"name": "ranace-demo.txt"}},
        ),
    )
    created = runtime.create_task(task)
    steps = [runtime.run_next_step(task.task_id), runtime.run_next_step(task.task_id)]
    complete = runtime.run_next_step(task.task_id)
    return {
        "mode": MODE,
        "task_created": created,
        "steps": steps,
        "completion": complete,
        "evidence": runtime.report("step-" + __import__("ranace_runtime").digest({"task_id": task.task_id, "step_id": "verify"})[:32]),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ranace", description="RANACE ALPHA-1 fixture-only operator CLI")
    parser.add_argument("--root", type=Path, default=Path.home() / ".ranace-alpha1-fixture")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="check local fixture prerequisites")
    sub.add_parser("capabilities", help="list fixed fixture capabilities")
    sub.add_parser("demo", help="run a synthetic two-step local workflow")
    args = parser.parse_args(argv)

    if args.command == "doctor":
        result = doctor(args.root)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ready_for_fixture_tests"] else 2
    if args.command == "capabilities":
        print(json.dumps({"mode": MODE, "capabilities": [
            {"key": k, "scope": v.scope, "effect_class": v.effect_class}
            for k, v in REGISTRY.items()
        ]}, ensure_ascii=False, indent=2))
        return 0
    if args.command == "demo":
        print(json.dumps(run_demo(args.root), ensure_ascii=False, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
