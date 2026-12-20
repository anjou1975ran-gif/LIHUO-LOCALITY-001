"""GH-001 independent source-isolation / trust-boundary probes.

These tests operate only on the exact, caller-supplied synthetic V0.1 fixtures.
They do not access real Actor data, external networks, Hosts, or connectors.
"""
from __future__ import annotations

import ast
import hashlib
import pathlib
import sys
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "rana_cognitive_port"
sys.path.insert(0, str(SOURCE_DIR))

import cognitive_port as port  # noqa: E402
from test_cognitive_port import grant, method  # noqa: E402


EXPECTED_BLOBS = {
    "cognitive_port.py": "ddd15c82efb4b4cabcbbc3766face8ddf1180690",
    "test_cognitive_port.py": "3bb0af609663c14db211d45ae372ea2d0b7e4c9d",
    "cognitive_resource.schema.json": "e4d38d61163fb160acb7195a52ed693d86a7a235",
    "requirements-dev.txt": "a2066096ac21fb1b2ef77e1222a247bc1472e765",
}

ACTOR = "actor-synthetic-01"
DOMAIN = "PROJECT_SCOPED"
SCOPE = "project-scope-synthetic-01"
DESTINATION = "SELF"
NOW_MS = 1000


def read_grant(resource_ref: str, action: str = "READ") -> dict:
    return grant(
        actor=ACTOR,
        resource=resource_ref,
        action=action,
        domain=DOMAIN,
        scope=SCOPE,
        destination=DESTINATION,
        expires=5000,
    )


class SourceIsolationTests(unittest.TestCase):
    def test_00_exact_four_source_blob_identities(self):
        for filename, expected in EXPECTED_BLOBS.items():
            raw = (SOURCE_DIR / filename).read_bytes()
            actual = hashlib.sha1(
                b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
            ).hexdigest()
            with self.subTest(filename=filename):
                self.assertEqual(actual, expected)

    def test_01_no_external_io_imports_or_direct_io_calls_in_source_ast(self):
        tree = ast.parse((SOURCE_DIR / "cognitive_port.py").read_text(encoding="utf-8"))
        forbidden_roots = {
            "os", "pathlib", "socket", "subprocess", "urllib", "requests",
            "httpx", "ftplib", "smtplib", "sqlite3", "boto3", "google",
        }
        forbidden_calls = {
            "open", "urlopen", "urlretrieve", "connect", "create_connection",
            "read_text", "write_text", "unlink", "mkdir", "rmdir",
        }
        imports = set()
        calls = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module.split(".")[0])
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    calls.add(node.func.id)
                elif isinstance(node.func, ast.Attribute):
                    calls.add(node.func.attr)
        self.assertFalse(imports & forbidden_roots, sorted(imports & forbidden_roots))
        self.assertFalse(calls & forbidden_calls, sorted(calls & forbidden_calls))
        allowed_imports = {"__future__", "copy", "hashlib", "json", "typing"}
        self.assertTrue(imports <= allowed_imports, sorted(imports - allowed_imports))
        self.assertTrue({"copy", "hashlib", "json", "typing"} <= imports)

    def test_02_no_generic_source_resolver_or_export_api_is_implemented(self):
        tree = ast.parse((SOURCE_DIR / "cognitive_port.py").read_text(encoding="utf-8"))
        functions = {
            node.name for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        self.assertFalse(any(
            token in name.lower()
            for name in functions
            for token in ("resolve_source", "resolve_uri", "fetch_source",
                          "read_source", "export_private", "fixture_lookup")
        ))
        self.assertTrue({"discover_methods", "describe_method",
                        "discover_equipment", "describe_equipment"} <= functions)

    def test_03_unknown_real_namespace_uri_and_traversal_refs_do_not_dereference(self):
        descriptor = method()
        malicious_refs = [
            "actor://private/actor-synthetic-02/memory",
            "https://example.invalid/private/source",
            "file:///etc/passwd",
            "../../etc/passwd",
            "unknown+scheme://resource/1",
        ]
        with patch("builtins.open", side_effect=AssertionError("unexpected file read")):
            for ref in malicious_refs:
                with self.subTest(ref=ref):
                    with self.assertRaisesRegex(
                        port.PortError, "METHOD_VERSION_NOT_FOUND"
                    ):
                        port.describe_method(
                            [descriptor], [read_grant(ref)],
                            method_id=ref, version="1.0.0",
                            actor_id=ACTOR, data_domain=DOMAIN,
                            data_scope=SCOPE, destination=DESTINATION,
                            now_ms=NOW_MS,
                        )

    def test_04_discovery_and_read_are_limited_to_caller_supplied_catalog_and_grant_snapshot(self):
        descriptor = method()
        ref = "math.formal@1.0.0"
        discover = port.discover_methods(
            [descriptor], [read_grant(ref, "DISCOVER")],
            actor_id=ACTOR, data_domain=DOMAIN, data_scope=SCOPE,
            destination=DESTINATION, now_ms=NOW_MS,
        )
        self.assertEqual([item["method_id"] for item in discover], ["math.formal"])
        full = port.describe_method(
            [descriptor], [read_grant(ref)],
            method_id="math.formal", version="1.0.0",
            actor_id=ACTOR, data_domain=DOMAIN, data_scope=SCOPE,
            destination=DESTINATION, now_ms=NOW_MS,
        )
        self.assertEqual(full["method_id"], "math.formal")

    def test_05_raw_private_marker_is_not_filtered_from_descriptor_read(self):
        marker = "RAW_PRIVATE_MEMORY_MARKER::synthetic-only::DO-NOT-EXPORT"
        descriptor = method(summary=marker)
        result = port.describe_method(
            [descriptor], [read_grant("math.formal@1.0.0")],
            method_id="math.formal", version="1.0.0",
            actor_id=ACTOR, data_domain=DOMAIN, data_scope=SCOPE,
            destination=DESTINATION, now_ms=NOW_MS,
        )
        self.assertEqual(result["summary"], marker)

    def test_06_grant_snapshot_is_input_data_not_authenticated_authority(self):
        snapshot = read_grant("math.formal@1.0.0")
        self.assertTrue(port.grant_allows(
            snapshot, actor_id=ACTOR, resource_ref="math.formal@1.0.0",
            action="READ", data_domain=DOMAIN, data_scope=SCOPE,
            destination=DESTINATION, now_ms=NOW_MS,
        ))
        # The function has no issuer/session/signature/Core lookup input; this
        # proves only that a caller-supplied matching snapshot is accepted.
        self.assertIn("grant_snapshot", port.grant_allows.__code__.co_varnames)


if __name__ == "__main__":
    unittest.main()
