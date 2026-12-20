"""Independent E3 probe: integer JSON expansion outside string-character budget.

Runs only against the frozen cognitive_port.py; does not modify production code.
The probe is deliberately bounded to 10,000 fields and reports allocation
metrics without printing the serialized payload.
"""
import time
import tracemalloc
import unittest
from unittest.mock import patch

import cognitive_port as cp


class IntegerSerializationBudgetProbe(unittest.TestCase):
    def test_large_integer_values_bypass_string_character_budget(self):
        # Exactly 4,300 decimal digits: accepted by CPython 3.12's default
        # int-to-string conversion limit (4,300 digits).
        large_integer = 10 ** 4299
        descriptor = {f"k{i:05d}": large_integer for i in range(10_000)}

        original_dumps = cp.json.dumps
        observed = {}

        def measure_dumps(obj, **kwargs):
            encoded_text = original_dumps(obj, **kwargs)
            observed["json_characters"] = len(encoded_text)
            return encoded_text

        tracemalloc.start()
        started = time.perf_counter()
        try:
            with patch.object(cp.json, "dumps", side_effect=measure_dumps):
                digest = cp.compute_integrity_ref(descriptor)
            elapsed = time.perf_counter() - started
            current, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()

        observed["elapsed_seconds"] = elapsed
        observed["tracemalloc_current_bytes"] = current
        observed["tracemalloc_peak_bytes"] = peak
        observed["digest_returned"] = digest.startswith("sha256:")
        observed["fields"] = len(descriptor)
        observed["value_decimal_digits"] = 4300
        observed["configured_string_budget"] = cp.MAX_CANONICAL_JSON_STRING_CHARS
        observed["configured_node_budget"] = cp.MAX_CANONICAL_JSON_NODES

        # The input has < 1,000,000 key/value string characters and far fewer
        # than 100,000 nodes, yet the JSON number tokens alone exceed 40 MB.
        self.assertTrue(observed["digest_returned"])
        self.assertLess(observed["fields"] * 6, cp.MAX_CANONICAL_JSON_STRING_CHARS)
        self.assertLess(observed["fields"] * 2 + 1, cp.MAX_CANONICAL_JSON_NODES)
        self.assertGreater(observed["json_characters"], 40_000_000)
        self.assertGreater(observed["tracemalloc_peak_bytes"], 40_000_000)
        print("F03_INTEGER_SERIALIZATION_METRICS", observed)


if __name__ == "__main__":
    unittest.main(verbosity=2)
