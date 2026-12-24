"""BETA-1 fixture-only CLI for per-seat manifest and Portable SAVE inspection."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from beta1_seat import create_seat_manifest, import_seat_manifest
from beta1_portable import export_portable_save, inspect_portable_save

def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")

def main(argv=None):
    p = argparse.ArgumentParser(prog="beta1", description="RANACE BETA-1 TEST_FIXTURE_ONLY utility")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("version")
    mc = sub.add_parser("manifest-create")
    mc.add_argument("--input", type=Path, required=True)
    mc.add_argument("--output", type=Path, required=True)
    mi = sub.add_parser("manifest-inspect")
    mi.add_argument("--input", type=Path, required=True)
    mi.add_argument("--expected-seat")
    mi.add_argument("--expected-owner")
    mi.add_argument("--output", type=Path)
    se = sub.add_parser("save-export")
    se.add_argument("--input", type=Path, required=True)
    se.add_argument("--output", type=Path, required=True)
    se.add_argument("--exported-at", required=True)
    si = sub.add_parser("save-inspect")
    si.add_argument("--input", type=Path, required=True)
    si.add_argument("--expected-owner")
    si.add_argument("--expected-namespace")
    si.add_argument("--output", type=Path)
    args = p.parse_args(argv)
    if args.command == "version":
        print(json.dumps({"package":"RANACE_BETA1_RC0","version":"0.1.3-beta1-rc0-candidate","mode":"TEST_FIXTURE_ONLY"}))
        return 0
    if args.command == "manifest-create":
        manifest = create_seat_manifest(**read_json(args.input))
        write_json(args.output, manifest)
        print(json.dumps({"created":True,"manifest_digest":manifest["manifest_digest"],"authority":"NOT_CREATED"}))
        return 0
    if args.command == "manifest-inspect":
        result = import_seat_manifest(read_json(args.input), expected_seat=args.expected_seat, expected_owner=args.expected_owner)
        out = {"standing":result["standing"],"seat_id":result["profile"]["seat_id"],
               "manifest_digest":result["profile"]["manifest_digest"],
               "identity_authenticated":False,"host_verified":False,"grant":None,"dispatch":False,
               "authority_recheck_required":True}
        if args.output: write_json(args.output, out)
        print(json.dumps(out, ensure_ascii=False))
        return 0
    if args.command == "save-export":
        bundle = export_portable_save(read_json(args.input), exported_at=args.exported_at)
        write_json(args.output, bundle)
        print(json.dumps({"exported":True,"bundle_digest":bundle["bundle_digest"],"authority":"NOT_CARRIED"}))
        return 0
    if args.command == "save-inspect":
        result = inspect_portable_save(read_json(args.input), expected_owner=args.expected_owner,
                                       expected_namespace=args.expected_namespace)
        out = {"standing":result["standing"],"checkpoint_id":result["checkpoint"]["checkpoint_id"],
               "payload_digest":result["checkpoint"]["payload_digest"],"authority":"NOT_CARRIED",
               "grant":None,"host_verified":False,"dispatch":False,"authority_recheck_required":True}
        if args.output: write_json(args.output, out)
        print(json.dumps(out, ensure_ascii=False))
        return 0
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
