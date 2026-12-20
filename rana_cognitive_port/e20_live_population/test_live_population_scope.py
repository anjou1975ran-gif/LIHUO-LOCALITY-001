"""F20 checks the numeric surface of the current synthetic method/equipment fixtures."""
import unittest

from test_cognitive_port import equipment, method


def _numeric_leaves(value, path="$"):
    found = []
    if type(value) is dict:
        for key, child in value.items():
            found.extend(_numeric_leaves(child, f"{path}.{key}"))
    elif type(value) is list:
        for index, child in enumerate(value):
            found.extend(_numeric_leaves(child, f"{path}[{index}]"))
    elif type(value) in (int, float) and type(value) is not bool:
        found.append((path, type(value).__name__, value))
    return found


class LivePopulationScopeTests(unittest.TestCase):
    def test_current_method_fixture_has_no_numeric_leaf_values(self):
        descriptor = method()
        self.assertEqual(_numeric_leaves(descriptor), [])

    def test_current_equipment_fixture_uses_integer_capacity_only(self):
        descriptor = equipment()
        numbers = _numeric_leaves(descriptor)
        self.assertEqual(numbers, [("$.capacity.concurrency", "int", 1)])
        self.assertIs(type(descriptor["capacity"]["concurrency"]), int)

    def test_fixture_inventory_is_synthetic_not_a_live_descriptor_catalog(self):
        # The only method/equipment constructors imported here are the explicit
        # test fixture factories from test_cognitive_port.py. This assertion
        # prevents this test from silently treating them as production records.
        self.assertEqual(method()["method_id"], "math.formal")
        self.assertEqual(equipment()["equipment_id"], "lean")
        self.assertEqual(method()["provenance"]["creation_method"], "human-authored")
        self.assertEqual(equipment()["capacity"]["concurrency"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
