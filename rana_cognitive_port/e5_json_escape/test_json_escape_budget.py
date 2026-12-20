"""Independent E3 probe: JSON control-character escaping expands output beyond 4x UTF-8.

This is a bounded one-million-code-point probe against the unchanged Frozen
Source. It measures serialized JSON text and peak traced allocations.
"""
import tracemalloc
import unittest
from unittest.mock import patch

import cognitive_port as cp


class JsonEscapeBudgetProbe(unittest.TestCase):
    def test_control_characters_expand_to_six_json_chars_each(self):
        # The validator counts both the key and value strings.
        payload = "\x00" * (cp.MAX_CANONICAL_JSON_STRING_CHARS - len("payload"))
        descriptor = {"payload": payload}
        observed = {}
        original_dumps = cp.json.dumps

        def measure_dumps(obj, **kwargs):
            encoded_text = original_dumps(obj, **kwargs)
            observed["json_characters"] = len(encoded_text)
            observed["json_prefix"] = encoded_text[:16]
            return encoded_text

        tracemalloc.start()
        try:
            with patch.object(cp.json, "dumps", side_effect=measure_dumps):
                digest = cp.compute_integrity_ref(descriptor)
            current, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()

        observed["tracemalloc_current_bytes"] = current
        observed["tracemalloc_peak_bytes"] = peak
        observed["input_string_characters"] = len(payload)
        observed["key_string_characters"] = len("payload")
        observed["aggregate_string_budget"] = (
            len(payload) + len("payload")
        )
        observed["configured_string_budget"] = cp.MAX_CANONICAL_JSON_STRING_CHARS
        observed["digest_returned"] = digest.startswith("sha256:")

        self.assertTrue(observed["digest_returned"])
        self.assertEqual(observed["aggregate_string_budget"],
                         observed["configured_string_budget"])
        self.assertGreater(observed["json_characters"], 5_900_000)
        self.assertLess(observed["json_characters"], 6_100_000)
        self.assertGreater(observed["json_characters"],
                           observed["aggregate_string_budget"] * 5)
        self.assertGreater(observed["tracemalloc_peak_bytes"], 6_000_000)
        print("F05_JSON_ESCAPE_METRICS", observed)


if __name__ == "__main__":
    unittest.main(verbosity=2)
