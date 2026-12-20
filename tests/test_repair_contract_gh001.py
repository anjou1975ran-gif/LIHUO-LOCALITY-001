"""GH-001 independent Repair Contract oracle/boundary probes.

Green tests mean the observations below were reproduced as expected; they do NOT
mean the tested security property passed. See the seat report for classifications.
"""
from __future__ import annotations

import ast
import builtins
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import tracemalloc
import unittest

FROZEN_ROOT = Path(os.environ["FROZEN_ROOT"])
SOURCE_PATH = "cognitive_port.py"
MANIFESTS = {
    "pr185": {
        "commit": "ff71fa29809a0f67c8cbbf5ab56d7e4ee1b310f4",
        "blobs": {
            "cognitive_port.py": "948d2c1d7aa6acf74bd587593e6171fc5ae81549",
            "test_cognitive_port.py": "c5e491b9ca0f6d664e9c5c66606ed6c305d6e773",
            "cognitive_resource.schema.json": "e4d38d61163fb160acb7195a52ed693d86a7a235",
            "requirements-dev.txt": "a2066096ac21fb1b2ef77e1222a247bc1472e765",
        },
    },
    "pr186": {
        "commit": "e6923b36fae1fefb66c11cd8155584b04d4e2fc8",
        "blobs": {
            "cognitive_port.py": "ddd15c82efb4b4cabcbbc3766face8ddf1180690",
            "test_cognitive_port.py": "3bb0af609663c14db211d45ae372ea2d0b7e4c9d",
            "cognitive_resource.schema.json": "e4d38d61163fb160acb7195a52ed693d86a7a235",
            "requirements-dev.txt": "a2066096ac21fb1b2ef77e1222a247bc1472e765",
        },
    },
}


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def load_module(snapshot: str):
    path = FROZEN_ROOT / snapshot / SOURCE_PATH
    name = f"gh001_frozen_{snapshot}"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class RepairContractOracleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modules = {name: load_module(name) for name in MANIFESTS}

    def test_exact_four_blob_manifests_for_both_frozen_heads(self):
        for snapshot, manifest in MANIFESTS.items():
            for filename, expected in manifest["blobs"].items():
                with self.subTest(snapshot=snapshot, filename=filename):
                    data = (FROZEN_ROOT / snapshot / filename).read_bytes()
                    self.assertEqual(git_blob_sha1(data), expected)

    def test_import_surface_is_source_only_not_host_isolation_proof(self):
        allowed_import_roots = {"__future__", "copy", "hashlib", "json", "typing"}
        forbidden = {"socket", "subprocess", "requests", "urllib", "http", "ftplib"}
        for snapshot in MANIFESTS:
            source = (FROZEN_ROOT / snapshot / SOURCE_PATH).read_text(encoding="utf-8")
            tree = ast.parse(source)
            roots = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    roots.update(alias.name.split(".")[0] for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    roots.add(node.module.split(".")[0])
            self.assertTrue(roots <= allowed_import_roots, (snapshot, roots))
            self.assertFalse(roots & forbidden, (snapshot, roots & forbidden))
            # This is a bounded source inspection. It does not prove transitive
            # runtime isolation, Host sandboxing, or safety of future bindings.

    def test_g1_raw_bytes_ingress_is_not_implemented(self):
        for snapshot, module in self.modules.items():
            with self.subTest(snapshot=snapshot):
                with self.assertRaises(module.PortError) as caught:
                    module.compute_integrity_ref(b'{"x":1}')
                self.assertEqual(caught.exception.code, "INTEGRITY_DESCRIPTOR_NOT_OBJECT")
                self.assertFalse(hasattr(module, "parse_canonical_json_bytes"))
                self.assertFalse(hasattr(module, "canonicalize_bytes"))

    def test_g5_f01_validation_then_nested_mutation_changes_hashed_bytes(self):
        for snapshot, module in self.modules.items():
            with self.subTest(snapshot=snapshot):
                descriptor = {"nested": {"value": "validated-value"}}
                validated_value = []
                original_validate = module._validate_canonical_json_tree
                original_dumps = module.json.dumps

                def observe_validation(canonical):
                    validated_value.append(canonical["nested"]["value"])
                    return original_validate(canonical)

                def mutate_at_serializer_boundary(obj, *args, **kwargs):
                    descriptor["nested"]["value"] = "mutated-after-validation"
                    return original_dumps(obj, *args, **kwargs)

                module._validate_canonical_json_tree = observe_validation
                module.json.dumps = mutate_at_serializer_boundary
                try:
                    actual = module.compute_integrity_ref(descriptor)
                finally:
                    module._validate_canonical_json_tree = original_validate
                    module.json.dumps = original_dumps

                self.assertEqual(validated_value, ["validated-value"])
                expected_payload = original_dumps(
                    {"nested": {"value": "mutated-after-validation"}},
                    ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False,
                ).encode("utf-8")
                expected = "sha256:" + hashlib.sha256(expected_payload).hexdigest()
                self.assertEqual(actual, expected)
                # Expected reproduction: validation saw A, serializer/hash saw B.

    def test_g5_f02_top_level_shallow_copy_precedes_budget_validator(self):
        for snapshot, module in self.modules.items():
            with self.subTest(snapshot=snapshot):
                descriptor = {f"member-{i:05d}": i for i in range(8000)}
                observed = {}
                original_validate = module._validate_canonical_json_tree

                def observe_validator(canonical):
                    observed["same_object"] = canonical is descriptor
                    observed["member_count"] = len(canonical)
                    observed["current_bytes"], observed["peak_bytes"] = tracemalloc.get_traced_memory()
                    return original_validate(canonical)

                module._validate_canonical_json_tree = observe_validator
                tracemalloc.start()
                try:
                    module.compute_integrity_ref(descriptor)
                finally:
                    _, final_peak = tracemalloc.get_traced_memory()
                    tracemalloc.stop()
                    module._validate_canonical_json_tree = original_validate

                self.assertFalse(observed["same_object"])
                self.assertEqual(observed["member_count"], 8000)
                self.assertGreater(observed["peak_bytes"], 0)
                self.assertGreaterEqual(final_peak, observed["peak_bytes"])
                # Object identity/order is the primary oracle; allocator numbers
                # are supporting measurements, not a universal memory bound.

    def test_g6_unknown_field_error_path_sorts_and_joins_all_unknown_keys(self):
        for snapshot, module in self.modules.items():
            with self.subTest(snapshot=snapshot):
                count = 2500
                value = {"required": "ok"}
                value.update({f"unexpected-field-{i:05d}": "x" for i in range(count)})
                original_sorted = builtins.sorted
                sorted_sizes = []

                def sorted_spy(iterable, *args, **kwargs):
                    materialized = list(iterable)
                    sorted_sizes.append(len(materialized))
                    return original_sorted(materialized, *args, **kwargs)

                builtins.sorted = sorted_spy
                try:
                    with self.assertRaises(module.PortError) as caught:
                        module._required_fields(value, {"required"}, "ORACLE")
                finally:
                    builtins.sorted = original_sorted

                self.assertIn(count, sorted_sizes)
                self.assertGreater(len(str(caught.exception)), count * 10)
                # Reproduces unbounded-in-proportion-to-field-count diagnostics;
                # does not establish remote reachability or production DoS.

    def test_g7_caller_supplied_grant_snapshot_is_not_authenticated_authority(self):
        for snapshot, module in self.modules.items():
            with self.subTest(snapshot=snapshot):
                fabricated = {
                    "actor_id": "actor-A",
                    "resource_ref": "method:private-1",
                    "action": "READ",
                    "data_domain": "PUBLIC_EXTERNAL",
                    "data_scope": "caller-asserted-scope",
                    "destination": "caller-asserted-destination",
                    "expires_at_ms": 999999,
                    "revoked": False,
                }
                self.assertTrue(module.grant_allows(
                    fabricated, actor_id="actor-A", resource_ref="method:private-1",
                    action="READ", data_domain="PUBLIC_EXTERNAL",
                    data_scope="caller-asserted-scope",
                    destination="caller-asserted-destination", now_ms=1,
                ))
                self.assertIn("NOT a grant authority", module.grant_allows.__doc__)
                # Correctly interpreted as local snapshot evaluation only.

    def test_g7_caller_boolean_can_satisfy_prototype_share_transition(self):
        for snapshot, module in self.modules.items():
            with self.subTest(snapshot=snapshot):
                result = module.transition_cultivation(
                    "VALIDATED_WITHIN_SCOPE", "SHAREABLE_WITH_AUTHORIZATION",
                    evidence_refs=["caller-invented-evidence-ref"],
                    reviewer_ref="caller-invented-reviewer-ref",
                    sharing_authorized=True,
                )
                self.assertEqual(result, "SHAREABLE_WITH_AUTHORIZATION")
                self.assertIn("caller-supplied prototype flag", module.transition_cultivation.__doc__)

    def test_rc13_truthiness_side_effect_differs_between_pr185_and_pr186(self):
        for snapshot, module in self.modules.items():
            with self.subTest(snapshot=snapshot):
                effects = []

                class ExplosiveList(list):
                    def __bool__(self):
                        effects.append("evidence.__bool__")
                        raise RuntimeError("caller-controlled truthiness executed")

                class ExplosiveReviewer:
                    def __bool__(self):
                        effects.append("reviewer.__bool__")
                        raise RuntimeError("caller-controlled truthiness executed")

                if snapshot == "pr185":
                    with self.assertRaisesRegex(RuntimeError, "truthiness executed"):
                        module.transition_cultivation(
                            "VALIDATION_PENDING", "VALIDATED_WITHIN_SCOPE",
                            evidence_refs=ExplosiveList(["evidence"]),
                            reviewer_ref="reviewer",
                        )
                    self.assertEqual(effects, ["evidence.__bool__"])
                    effects.clear()
                    with self.assertRaisesRegex(RuntimeError, "truthiness executed"):
                        module.transition_cultivation(
                            "VALIDATION_PENDING", "VALIDATED_WITHIN_SCOPE",
                            evidence_refs=["evidence"],
                            reviewer_ref=ExplosiveReviewer(),
                        )
                    self.assertEqual(effects, ["reviewer.__bool__"])
                else:
                    with self.assertRaises(module.PortError):
                        module.transition_cultivation(
                            "VALIDATION_PENDING", "VALIDATED_WITHIN_SCOPE",
                            evidence_refs=ExplosiveList(["evidence"]),
                            reviewer_ref="reviewer",
                        )
                    self.assertEqual(effects, [])
                    with self.assertRaises(module.PortError):
                        module.transition_cultivation(
                            "VALIDATION_PENDING", "VALIDATED_WITHIN_SCOPE",
                            evidence_refs=["evidence"],
                            reviewer_ref=ExplosiveReviewer(),
                        )
                    self.assertEqual(effects, [])
                # PR186 closes these two truthiness-before-type-check cases.
                # This does not prove all caller-controlled methods are inert.


if __name__ == "__main__":
    unittest.main(verbosity=2)
