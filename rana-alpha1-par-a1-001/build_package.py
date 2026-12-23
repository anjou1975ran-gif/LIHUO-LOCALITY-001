"""Build a deterministic, standard-library-only ALPHA-1 fixture ZIP."""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
FILES = ["ranace_runtime.py", "ranace_cli.py", "test_ranace_runtime.py", "test_cli.py", "build_package.py", "README.md"]
VERSION = "0.1.2-alpha1-candidate"
MODE = "TEST_FIXTURE_ONLY"
FIXED_TIME = (2026, 12, 23, 0, 0, 0)


def main() -> Path:
    DIST.mkdir(exist_ok=True)
    manifest_files = {}
    for name in FILES:
        data = (ROOT / name).read_bytes()
        manifest_files[name] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
    manifest = {
        "package": "RANACE_ALPHA_1",
        "version": VERSION,
        "mode": MODE,
        "python_minimum": "3.12",
        "dependencies": [],
        "files": manifest_files,
        "limitations": [
            "TEST_FIXTURE_ONLY; no live Host identity or production grant issuer",
            "no network, GitHub, Web, API or MCP adapters",
            "no daemon, scheduler, cross-seat service or production deployment",
        ],
    }
    manifest_bytes = json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2).encode("utf-8") + b"\n"
    out = DIST / f"RANACE_ALPHA_1_{VERSION}_TEST_FIXTURE_ONLY.zip"
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name in sorted(FILES):
            data = (ROOT / name).read_bytes()
            info = zipfile.ZipInfo(name, FIXED_TIME)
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
