"""Bounded design experiment: immutable JSON bytes can expand during json.loads.

This does not modify or test production code. It measures why a raw-byte cap
alone cannot prove parser allocation is bounded by the same byte count.
"""
import json
import tracemalloc
import unittest


class JsonParserAllocationProbe(unittest.TestCase):
    def test_small_json_input_materializes_large_object_graph_before_node_check(self):
        item_count = 100_000
        raw = b"[" + (b"{}, " * (item_count - 1)) + b"{}]"
        parsed = None

        tracemalloc.start()
        try:
            parsed = json.loads(raw)
            current, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()

        observed = {
            "raw_input_bytes": len(raw),
            "materialized_items": len(parsed),
            "materialized_dict_nodes": sum(type(item) is dict for item in parsed),
            "tracemalloc_current_bytes": current,
            "tracemalloc_peak_bytes": peak,
            "node_budget_reference": 100_000,
            "root_plus_child_nodes": 1 + len(parsed),
            "python_json_parser": json.__name__,
        }

        self.assertEqual(observed["materialized_items"], item_count)
        self.assertEqual(observed["materialized_dict_nodes"], item_count)
        self.assertGreater(observed["root_plus_child_nodes"],
                           observed["node_budget_reference"])
        self.assertGreater(observed["tracemalloc_peak_bytes"],
                           observed["raw_input_bytes"] * 10)
        print("F06_JSON_PARSER_ALLOCATION_METRICS", observed)


if __name__ == "__main__":
    unittest.main(verbosity=2)
