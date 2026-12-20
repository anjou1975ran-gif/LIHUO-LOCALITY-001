"""Third-party PyMerkle 7.0.0 differential adapter for the RFC 9162 reference.

The harness runs in a clean GitHub Actions runner and deliberately pins the
third-party dependency. PyMerkle uses 1-based leaf indexes and a proof object
format with explicit rule/subset metadata. The adapter maps proof nodes by
their leaf ranges before comparing them with RFC 9162's SUBPROOF ordering.

This is a research test harness, not a production integration.
"""
from __future__ import annotations

import importlib.util
import pathlib
import unittest

from pymerkle import (
    InmemoryTree,
    InclusionProof,
    ConsistencyProof,
    verify_inclusion,
    verify_consistency,
    InvalidProof,
)
from pymerkle.core import _inclusion_path_layout, _consistency_path_layout

HERE = pathlib.Path(__file__).resolve().parent
REFERENCE_PATH = HERE / "rfc9162_merkle_reference.py"
SPEC = importlib.util.spec_from_file_location("lihuo_rfc9162_reference", REFERENCE_PATH)
REF = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(REF)


def entries(size: int) -> list[bytes]:
    return [f"lihuo-entry-{i}".encode("utf-8") for i in range(size)]


def rfc_subproof_ranges(first_size: int, tree_size: int, offset: int = 0,
                        complete: bool = True) -> list[tuple[int, int]]:
    """Return RFC SUBPROOF node ranges in the exact output order."""
    if first_size == tree_size:
        return [] if complete else [(offset, offset + tree_size)]
    k = REF.largest_power_of_two_less_than(tree_size)
    if first_size <= k:
        return (
            rfc_subproof_ranges(first_size, k, offset, complete)
            + [(offset + k, offset + tree_size)]
        )
    return (
        rfc_subproof_ranges(first_size - k, tree_size - k, offset + k, False)
        + [(offset, offset + k)]
    )


class PyMerkleDifferentialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.max_size = 40
        cls.data = entries(cls.max_size)
        cls.tree = InmemoryTree(algorithm="sha256", disable_cache=True)
        cls.tree.append_entries(cls.data)

    def test_01_third_party_roots_match_reference_for_sizes_1_to_40(self):
        for size in range(1, self.max_size + 1):
            expected = REF.merkle_tree_hash(self.data[:size])
            actual = self.tree.get_root(size)
            self.assertEqual(actual, expected, f"root mismatch size={size}")

    def test_02_inclusion_proofs_cross_verify_both_directions(self):
        count = 0
        for size in range(1, self.max_size + 1):
            root = REF.merkle_tree_hash(self.data[:size])
            for index0 in range(size):
                index1 = index0 + 1
                leaf_hash = REF.hash_leaf(self.data[index0])
                rfc_path = REF.inclusion_proof(index0, self.data[:size])

                third_party = self.tree.prove_inclusion(index1, size)
                self.assertEqual(third_party.path[0], leaf_hash)
                self.assertEqual(third_party.path[1:], rfc_path,
                                 f"node order mismatch size={size} index={index0}")
                verify_inclusion(leaf_hash, root, third_party,
                                 index=index1, size=size, algorithm="sha256")

                rule, _ranges = _inclusion_path_layout(index1, size)
                adapted = InclusionProof(
                    "sha256", True, size, index1, rule,
                    [leaf_hash, *rfc_path],
                )
                verify_inclusion(leaf_hash, root, adapted,
                                 index=index1, size=size, algorithm="sha256")
                self.assertTrue(REF.verify_inclusion_proof(
                    leaf_hash, index0, size, third_party.path[1:], root
                ))
                count += 1
        self.assertEqual(count, 820)

    def test_03_consistency_proofs_cross_verify_both_directions(self):
        count = 0
        for later_size in range(2, self.max_size + 1):
            later_entries = self.data[:later_size]
            later_root = REF.merkle_tree_hash(later_entries)
            for prior_size in range(1, later_size):
                prior_root = REF.merkle_tree_hash(later_entries[:prior_size])
                rfc_path = REF.consistency_proof(prior_size, later_entries)
                rfc_ranges = rfc_subproof_ranges(prior_size, later_size)
                self.assertEqual(len(rfc_ranges), len(rfc_path))

                third_party = self.tree.prove_consistency(prior_size, later_size)
                verify_consistency(
                    prior_root, later_root, third_party,
                    prior_size=prior_size, later_size=later_size,
                    algorithm="sha256",
                )

                rule, subset, py_ranges = _consistency_path_layout(
                    prior_size, later_size
                )
                # PyMerkle includes the complete prior root as an explicit
                # path node when prior_size is a power of two. RFC 9162's
                # SUBPROOF omits that node because the verifier already has
                # first_root. Keep this representation difference explicit.
                prior_is_power_of_two = (prior_size & (prior_size - 1)) == 0
                prior_root_range = (0, prior_size)
                rfc_expected_py_ranges = set(rfc_ranges)
                if prior_is_power_of_two:
                    rfc_expected_py_ranges.add(prior_root_range)
                self.assertEqual(set(py_ranges), rfc_expected_py_ranges,
                                 f"range coverage mismatch {prior_size}->{later_size}")

                rfc_by_range = dict(zip(rfc_ranges, rfc_path))
                adapted_path = [
                    prior_root if prior_is_power_of_two and r == prior_root_range
                    else rfc_by_range[r]
                    for r in py_ranges
                ]
                adapted = ConsistencyProof(
                    "sha256", True, later_size, prior_size,
                    rule, subset, adapted_path,
                )
                verify_consistency(
                    prior_root, later_root, adapted,
                    prior_size=prior_size, later_size=later_size,
                    algorithm="sha256",
                )

                third_party_by_range = dict(zip(py_ranges, third_party.path))
                third_party_as_rfc = [third_party_by_range[r] for r in rfc_ranges]
                self.assertEqual(third_party_as_rfc, rfc_path,
                                 f"proof node mismatch {prior_size}->{later_size}")
                self.assertTrue(REF.verify_consistency_proof(
                    prior_size, later_size, prior_root, later_root,
                    third_party_as_rfc,
                ))
                count += 1
        self.assertEqual(count, 780)

    def test_04_third_party_inclusion_verifier_rejects_tampered_node(self):
        size, index0 = 7, 2
        leaf_hash = REF.hash_leaf(self.data[index0])
        root = REF.merkle_tree_hash(self.data[:size])
        path = REF.inclusion_proof(index0, self.data[:size])
        path[0] = b"\xff" * 32
        rule, _ = _inclusion_path_layout(index0 + 1, size)
        malformed = InclusionProof(
            "sha256", True, size, index0 + 1, rule, [leaf_hash, *path]
        )
        with self.assertRaises(InvalidProof):
            verify_inclusion(leaf_hash, root, malformed,
                             index=index0 + 1, size=size, algorithm="sha256")
        self.assertFalse(REF.verify_inclusion_proof(
            leaf_hash, index0, size, path, root
        ))

    def test_05_third_party_consistency_verifier_rejects_tampered_node(self):
        prior_size, later_size = 3, 7
        old_root = REF.merkle_tree_hash(self.data[:prior_size])
        new_root = REF.merkle_tree_hash(self.data[:later_size])
        rfc_path = REF.consistency_proof(prior_size, self.data[:later_size])
        rfc_ranges = rfc_subproof_ranges(prior_size, later_size)
        rule, subset, py_ranges = _consistency_path_layout(prior_size, later_size)
        by_range = dict(zip(rfc_ranges, rfc_path))
        adapted_path = [by_range[r] for r in py_ranges]
        adapted_path[0] = b"\xee" * 32
        malformed = ConsistencyProof(
            "sha256", True, later_size, prior_size,
            rule, subset, adapted_path,
        )
        with self.assertRaises(InvalidProof):
            verify_consistency(
                old_root, new_root, malformed,
                prior_size=prior_size, later_size=later_size,
                algorithm="sha256",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
