import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from beta1_contracts import create_checkpoint
from beta1_seat import import_seat_manifest
from beta1_portable import inspect_portable_save

ROOT = Path(__file__).resolve().parent

class Beta1CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "beta1_cli.py"), *map(str,args)],
                              cwd=ROOT, capture_output=True, text=True)

    def test_version_is_fixture_only(self):
        r=self.run_cli("version")
        self.assertEqual(r.returncode,0)
        self.assertIn("TEST_FIXTURE_ONLY",r.stdout)
        self.assertEqual(json.loads(r.stdout)["version"], "0.1.3-beta1-rc0-candidate")

    def test_manifest_create_and_inspect(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); src=root/"profile.json"; manifest=root/"manifest.json"; out=root/"inspect.json"
            src.write_text(json.dumps({
                "seat_id":"LH-N-140","owner_id":"NODE-512","namespace":"LH-N-140/BETA1",
                "profile_version":"0.1","runtime_version":"0.1.1-beta1-rc0-candidate",
                "equipment_refs":["EQ25-R1:L9"],"source_refs":["#189","#202"],
                "constraints":["NO-WORK","TEST_FIXTURE_ONLY"],"created_at":"fixture-time",
                "host_mode":"EPHEMERAL"
            }),encoding="utf-8")
            made=self.run_cli("manifest-create","--input",src,"--output",manifest)
            self.assertEqual(made.returncode,0,made.stderr)
            read=self.run_cli("manifest-inspect","--input",manifest,"--expected-seat","LH-N-140",
                              "--expected-owner","NODE-512","--output",out)
            self.assertEqual(read.returncode,0,read.stderr)
            result=json.loads(out.read_text())
            self.assertEqual(result["standing"],"QUARANTINED_REFERENCE")
            self.assertFalse(result["identity_authenticated"])
            self.assertFalse(result["dispatch"])
            self.assertIsNone(result["grant"])

    def test_portable_save_export_and_inspect(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); src=root/"checkpoint.json"; bundle=root/"save.json"; out=root/"inspect.json"
            cp=create_checkpoint(checkpoint_id="cli-cp",owner_id="NODE-512",namespace="LH-N-140/BETA1",
                schema_version="1",captured_at="fixture-time",
                payload={"schema":1,"owner":"NODE-512","host":"EPHEMERAL","constraints":["NO-WORK"],
                         "sources":["#202"],"tasks":[{"id":"T1","state":"ACTIVE","effect":"NONE","next":"resume"}]})
            src.write_text(json.dumps(cp),encoding="utf-8")
            exp=self.run_cli("save-export","--input",src,"--output",bundle,"--exported-at","fixture-time")
            self.assertEqual(exp.returncode,0,exp.stderr)
            ins=self.run_cli("save-inspect","--input",bundle,"--expected-owner","NODE-512",
                             "--expected-namespace","LH-N-140/BETA1","--output",out)
            self.assertEqual(ins.returncode,0,ins.stderr)
            result=json.loads(out.read_text())
            self.assertEqual(result["standing"],"QUARANTINED_REFERENCE")
            self.assertFalse(result["dispatch"])
            self.assertIsNone(result["grant"])

    def test_wrong_seat_manifest_fails(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); src=root/"profile.json"; manifest=root/"manifest.json"
            src.write_text(json.dumps({
                "seat_id":"LH-N-140","owner_id":"NODE-512","namespace":"LH-N-140/BETA1",
                "profile_version":"0.1","runtime_version":"0.1.1-beta1-rc0-candidate",
                "equipment_refs":[],"source_refs":["#202"],"constraints":["NO-WORK"],
                "created_at":"fixture-time"
            }),encoding="utf-8")
            self.assertEqual(self.run_cli("manifest-create","--input",src,"--output",manifest).returncode,0)
            bad=self.run_cli("manifest-inspect","--input",manifest,"--expected-seat","LH-N-020")
            self.assertNotEqual(bad.returncode,0)

    def test_bundled_node512_profile_and_eq15_bootstrap_save(self):
        profile_dir = ROOT / "profiles" / "NODE-512"
        manifest = json.loads((profile_dir / "seat_manifest.json").read_text(encoding="utf-8"))
        loaded_manifest = import_seat_manifest(manifest, expected_seat="LH-N-140", expected_owner="NODE-512")
        self.assertEqual(loaded_manifest["standing"], "QUARANTINED_REFERENCE")
        self.assertFalse(loaded_manifest["dispatch"])
        self.assertIsNone(loaded_manifest["grant"])
        portable = json.loads((profile_dir / "bootstrap_save.json").read_text(encoding="utf-8"))
        loaded_save = inspect_portable_save(portable, expected_owner="NODE-512", expected_namespace="LH-N-140/BETA1")
        tasks = loaded_save["checkpoint"]["payload"]["tasks"]
        self.assertEqual([(t["id"], t["state"]) for t in tasks],
                         [("PAR-A1-001","OPEN"),("ALPHA11-GATE-A","ACTIVE"),("BASE-ROLLOUT","HOLD")])
        self.assertFalse(loaded_save["dispatch"])
        self.assertIsNone(loaded_save["grant"])
        self.assertEqual(loaded_save["checkpoint"]["captured_at"], "UNKNOWN_EQ15_ORIGINAL_TIMESTAMP")

if __name__ == "__main__":
    unittest.main()
