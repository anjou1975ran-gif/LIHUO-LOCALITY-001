"""PARALLAX adversarial probes for exact PR #185/#186 Frozen Source copies."""
import ast, json, pathlib, time, tracemalloc, unittest
from unittest.mock import patch
import cognitive_port as cp
SOURCE = pathlib.Path(__file__).resolve().parent / "cognitive_port.py"

class ParallaxRepairContractAttackTests(unittest.TestCase):
    def test_f01_deterministic_nested_mutation_between_validation_and_hash(self):
        nested = {"payload": "ok"}
        old_limit, original, observed = cp.MAX_CANONICAL_JSON_STRING_CHARS, cp.json.dumps, {}
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 16
        def mutate_before_writer(value, *args, **kwargs):
            nested["payload"] = "X" * 256
            rendered = original(value, *args, **kwargs)
            observed["rendered"] = rendered
            return rendered
        try:
            with patch.object(cp.json, "dumps", side_effect=mutate_before_writer):
                digest = cp.compute_integrity_ref({"nested": nested})
        finally:
            cp.MAX_CANONICAL_JSON_STRING_CHARS = old_limit
        self.assertEqual(len(nested["payload"]), 256)
        self.assertIn("X" * 256, observed["rendered"])
        self.assertEqual(digest, "sha256:" + cp.hashlib.sha256(observed["rendered"].encode("utf-8")).hexdigest())
        print("F01=REPRODUCED; validated under 16 chars, writer hashed 256-char mutated nested value")

    def test_f02_root_shallow_copy_precedes_node_budget(self):
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "compute_integrity_ref")
        assignment_line = next(n.lineno for n in ast.walk(fn) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "canonical" for t in n.targets))
        validate_line = next(n.lineno for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "_validate_canonical_json_tree")
        self.assertLess(assignment_line, validate_line)
        value = {f"root-{i:05d}": i for i in range(20000)}
        old_nodes = cp.MAX_CANONICAL_JSON_NODES
        try:
            cp.MAX_CANONICAL_JSON_NODES = 8
            tracemalloc.start()
            started = time.perf_counter()
            with self.assertRaisesRegex(cp.PortError, "INTEGRITY_NODE_LIMIT"):
                cp.compute_integrity_ref(value)
            elapsed = time.perf_counter() - started
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
        finally:
            cp.MAX_CANONICAL_JSON_NODES = old_nodes
            if tracemalloc.is_tracing(): tracemalloc.stop()
        self.assertGreater(peak, 100000)
        print(f"F02=REPRODUCED; shallow-copy line {assignment_line} < budget walk line {validate_line}; peak={peak}; seconds={elapsed:.6f}")

    def test_f03_large_integer_serialization_not_charged_to_string_budget(self):
        digits, huge = 4200, int("9" * 4200)
        value = {f"k{i:04d}": huge for i in range(1000)}
        old_string, observed, original = cp.MAX_CANONICAL_JSON_STRING_CHARS, {}, cp.json.dumps
        def record_writer(obj, *args, **kwargs):
            result = original(obj, *args, **kwargs)
            observed["chars"] = len(result)
            return result
        try:
            cp.MAX_CANONICAL_JSON_STRING_CHARS = 1000000
            tracemalloc.start()
            started = time.perf_counter()
            with patch.object(cp.json, "dumps", side_effect=record_writer):
                digest = cp.compute_integrity_ref(value)
            elapsed = time.perf_counter() - started
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
        finally:
            cp.MAX_CANONICAL_JSON_STRING_CHARS = old_string
            if tracemalloc.is_tracing(): tracemalloc.stop()
        self.assertTrue(digest.startswith("sha256:"))
        self.assertGreater(observed["chars"], 4000000)
        print(f"F03=REPRODUCED; fields=1000; integer_digits={digits}; canonical_chars={observed['chars']}; peak={peak}; seconds={elapsed:.6f}")

    def test_g3_wide_key_sorting_has_no_declared_sort_or_output_cap(self):
        value = {f"key-{i:05d}-" + ("k" * 80): i for i in range(4000)}
        old_nodes = cp.MAX_CANONICAL_JSON_NODES
        try:
            cp.MAX_CANONICAL_JSON_NODES = 100000
            tracemalloc.start()
            started = time.perf_counter()
            digest = cp.compute_integrity_ref(value)
            elapsed = time.perf_counter() - started
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
        finally:
            cp.MAX_CANONICAL_JSON_NODES = old_nodes
            if tracemalloc.is_tracing(): tracemalloc.stop()
        self.assertTrue(digest.startswith("sha256:"))
        self.assertFalse(hasattr(cp, "MAX_CANONICAL_JSON_BYTES"))
        print(f"G3=OBSERVED; members=4000; key_chars={sum(map(len,value))}; peak={peak}; seconds={elapsed:.6f}; output_cap=NOT_IMPLEMENTED")

    def test_g6_unknown_key_diagnostic_materializes_full_sorted_join(self):
        value = {"required": 1}
        for i in range(3000): value[f"unknown-{i:05d}-" + ("z" * 110)] = i
        tracemalloc.start()
        started = time.perf_counter()
        with self.assertRaises(cp.PortError) as caught: cp._required_fields(value, {"required"}, "PROBE")
        elapsed = time.perf_counter() - started
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        message = str(caught.exception)
        self.assertIn("PROBE_UNKNOWN_FIELDS:", message)
        self.assertGreater(len(message), 300000)
        print(f"G6=REPRODUCED; unknown_keys=3000; diagnostic_chars={len(message)}; peak={peak}; seconds={elapsed:.6f}")

    def test_g2_default_stdlib_json_parser_collapses_duplicate_keys(self):
        parsed = json.loads('{"same":1,"same":2}')
        self.assertEqual(parsed, {"same": 2})
        print("G2=REFERENCE-ONLY; stdlib default parser silently keeps last duplicate; source has no JSON ingress parser API")

    def test_g1_g2_bytes_ingress_and_parser_are_not_implemented_in_source_module(self):
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
        names = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        parser_names = {n for n in names if any(t in n.lower() for t in ("parse_json", "canonicalize_bytes", "decode_json", "ingest_bytes"))}
        self.assertFalse(parser_names)
        self.assertIn("compute_integrity_ref", names)
        print("G1/G2=NOT IMPLEMENTED in this module; upstream ingress/parser behavior not testable from prototype")

    def test_g5_exact_container_and_string_subclasses_are_rejected(self):
        class EvilDict(dict):
            def items(self): raise AssertionError("items side effect")
        class EvilList(list):
            def __iter__(self): raise AssertionError("iter side effect")
        class EvilStr(str):
            def __str__(self): raise AssertionError("str side effect")
        for bad in (EvilDict({"x": 1}), EvilList([1]), EvilStr("x")):
            with self.subTest(kind=type(bad).__name__):
                with self.assertRaises(cp.PortError): cp.compute_integrity_ref({"nested": bad})
        print("G5=OBSERVED; exact-type checks reject dict/list/str subclasses without invoking overridden methods")

    def test_g2_lone_surrogate_rejected_at_utf8_serialization(self):
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_SERIALIZATION_FAILED"):
            cp.compute_integrity_ref({"s": chr(0xD800)})
        print("G2/G4=OBSERVED; lone surrogate reaches serialization/UTF-8 encode failure, no explicit parser/profile gate")

    def test_g2_nonfinite_float_rejected_by_json_writer(self):
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_SERIALIZATION_FAILED"):
            cp.compute_integrity_ref({"n": float("nan")})
        print("G2/G4=OBSERVED; NaN passes tree type walk and is rejected by json.dumps allow_nan=False")


    def test_cr08_profile_identity_and_digest_envelope_are_not_implemented(self):
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
        names = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        constants = {n.targets[0].id for n in tree.body if isinstance(n, ast.Assign)
                     for _ in [0] if n.targets and isinstance(n.targets[0], ast.Name)}
        self.assertIn("compute_integrity_ref", names)
        self.assertFalse(any("profile" in name.lower() or "envelope" in name.lower()
                             for name in names | constants))
        print("CR-08=NOT IMPLEMENTED in frozen source; digest is fixed sha256 over V0.1 json.dumps bytes, no profile/version envelope or domain-separated framing")

if __name__ == "__main__":
    unittest.main(verbosity=2)
