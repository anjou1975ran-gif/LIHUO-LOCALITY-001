"""Deterministic RANACE BETA-1 RC0 TEST_FIXTURE_ONLY package builder."""
from __future__ import annotations
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
VERSION = "0.1.3-beta1-rc0-candidate"
MODE = "TEST_FIXTURE_ONLY"
FIXED_TIME = (2026, 12, 24, 0, 0, 0)
FILES = [
    "README_BETA1.md",
    "build_beta1_rc0.py",
    "beta1_contracts.py",
    "test_beta1_contracts.py",
    "beta1_seat.py",
    "beta1_portable.py",
    "test_beta1_portable.py",
    "beta1_cli.py",
    "test_beta1_cli.py",
    "profiles/NODE-512/seat_manifest.json",
    "profiles/NODE-512/bootstrap_save.json",
    "profiles/NODE-512/README.md",
    "runtime/README.md",
    "runtime/ranace_runtime.py",
    "runtime/ranace_cli.py",
    "runtime/build_package.py",
    "runtime/test_ranace_runtime.py",
    "runtime/test_cli.py",
    "runtime/test_beta1_integration.py",
    "runtime/test_beta1_equipment_integration.py",
    "equipment_fixture/README.md",
    "equipment_fixture/pilot.py",
    "equipment_fixture/chain.py",
    "equipment_fixture/l9_receipt.py",
    "equipment_fixture/lamp_receipt.py",
    "equipment_fixture/trace_receipt.py",
    "equipment_fixture/radar_receipt.py",
    "equipment_fixture/equipment_cycle.py",
]

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def main() -> Path:
    manifest_files = {}
    for rel in FILES:
        p = ROOT / rel
        data = p.read_bytes()
        manifest_files[rel] = {"sha256": sha(data), "bytes": len(data)}
    manifest = {
        "package": "RANACE_BETA1_RC0",
        "version": VERSION,
        "mode": MODE,
        "python_minimum": "3.12",
        "dependencies": [],
        "files": manifest_files,
        "included_lines": {
            "alpha_runtime": "0.1.2-alpha1-candidate",
            "beta_contracts": "0.1",
            "equipment_fixture_source": "EQ-11 + EQ25-R1 patched copy",
        },
        "limitations": [
            "TEST_FIXTURE_ONLY; no live Host identity or production grant issuer",
            "L9/O9/Trace/Radar are reference/fixture modules, not native providers",
            "no network, GitHub, Web, API or MCP adapters",
            "no daemon, scheduler, cross-seat service or persistent cross-chat store",
            "no production key custody, multi-host consensus or live external effects",
        ],
    }
    manifest_bytes = json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2).encode("utf-8") + b"\n"
    DIST.mkdir(exist_ok=True)
    out = DIST / f"RANACE_BETA1_RC0_{VERSION}_TEST_FIXTURE_ONLY.zip"
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for rel in sorted(FILES):
            data = (ROOT / rel).read_bytes()
            info = zipfile.ZipInfo(rel, FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            zf.writestr(info, data)
        info = zipfile.ZipInfo("PACKAGE_MANIFEST.json", FIXED_TIME)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o100644 << 16
        zf.writestr(info, manifest_bytes)
    return out

if __name__ == "__main__":
    print(main())
