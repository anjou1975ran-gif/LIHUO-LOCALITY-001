"""Independent E3 probe: canonical integer output depends on mutable interpreter policy.

The probe temporarily disables CPython's process-wide int-to-string digit guard,
then restores it. It demonstrates that the guard is not a product-level budget.
"""
import sys
import tracemalloc
import unittest
from unittest.mock import patch

import cognitive_port as cp


class IntegerDigitGuardProbe(unittest.TestCase):
    def test_disabling_interpreter_digit_guard_allows_large_json_integer_output(self):
        large_integer = 10 ** 99_999  # exactly 100,000 decimal digits
        descriptor = {f"n{i:03d}": large_integer for i in range(100)}
        original_limit = sys.get_int_max_str_digits()
        original_dumps = cp.json.dumps
        observed = {}

        def measure_dumps(obj, **kwargs):
            encoded_text = original_dumps(obj, **kwargs)
            observed["json_characters"] = len(encoded_text)
            return encoded_text

        tracemalloc.start()
        try:
            sys.set_int_max_str_digits(0)
            with patch.object(cp.json, "dumps", side_effect=measure_dumps):
                digest = cp.compute_integrity_ref(descriptor)
            current, peak = tracemalloc.get_traced_memory()
        finally:
            sys.set_int_max_str_digits(original_limit)
            tracemalloc.stop()

        observed["tracemalloc_current_bytes"] = current
        observed["tracemalloc_peak_bytes"] = peak
        observed["integer_digits_per_value"] = 100_000
        observed["integer_fields"] = len(descriptor)
        observed["configured_string_budget"] = cp.MAX_CANONICAL_JSON_STRING_CHARS
        observed["configured_node_budget"] = cp.MAX_CANONICAL_JSON_NODES
        observed["digest_returned"] = digest.startswith("sha256:")
        observed["restored_int_max_str_digits"] = sys.get_int_max_str_digits()

        self.assertTrue(observed["digest_returned"])
        self.assertEqual(observed["restored_int_max_str_digits"], original_limit)
        self.assertLess(len(descriptor) * 4, cp.MAX_CANONICAL_JSON_STRING_CHARS)
        self.assertLess(len(descriptor) * 2 + 1, cp.MAX_CANONICAL_JSON_NODES)
        self.assertGreater(observed["json_characters"], 9_900_000)
        self.assertLess(observed["json_characters"], 10_100_000)
        self.assertGreater(observed["tracemalloc_peak_bytes"], 10_000_000)
        print("F07_INTEGER_DIGIT_GUARD_METRICS", observed)


if __name__ == "__main__":
    unittest.main(verbosity=2)
