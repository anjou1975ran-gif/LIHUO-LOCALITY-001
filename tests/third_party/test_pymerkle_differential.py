"""Third-party PyMerkle 7.0.0 differential adapter for the RFC 9162 reference.

The harness runs in a clean GitHub Actions runner and deliberately pins the
third-party dependency. PyMerkle uses 1-based leaf indexes and a proof object
format with explicit rule/subset metadata. The adapter maps proof nodes by
their leaf ranges before comparing them with RFC 9162's SUBPROOF ordering.

This is a research test harness, not a production integration.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

from hypothesis import assume, given, settings, strategies as st
from pymerkle import (
    InmemoryTree,
    SqliteTree,
    MerkleProof,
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


def aggregate_hash(target: tuple[int, int], source: dict[tuple[int, int], bytes]) -> bytes:
    """Reconstruct a target subtree root from exact or finer-grained proof nodes."""
    if target in source:
        return source[target]
    start, end = target
    width = end - start
    if width <= 1:
        raise KeyError(target)
    split = REF.largest_power_of_two_less_than(width)
    left = aggregate_hash((start, start + split), source)
    right = aggregate_hash((start + split, end), source)
    return REF.hash_node(left, right)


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

    def test_03_consistency_proofs_cross_verify_and_measure_reverse_compatibility(self):
        count = 0
        reverse_compatible = 0
        reverse_incompatible = 0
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
                py_source = dict(zip(py_ranges, third_party.path))

                # Third-party proof -> RFC verifier. PyMerkle may split an
                # RFC subtree into finer nodes; aggregate those exact ranges
                # with RFC node hashing before invoking the RFC verifier.
                third_party_as_rfc = [
                    aggregate_hash(r, py_source) for r in rfc_ranges
                ]
                self.assertEqual(third_party_as_rfc, rfc_path,
                                 f"third-party proof differs from RFC {prior_size}->{later_size}")
                self.assertTrue(REF.verify_consistency_proof(
                    prior_size, later_size, prior_root, later_root,
                    third_party_as_rfc,
                ))

                # RFC proof -> PyMerkle verifier is only possible when the
                # RFC proof contains enough granularity to reconstruct every
                # PyMerkle path node. Do not invent hashes or use tree internals
                # to fill missing proof material; measure incompatible layouts.
                rfc_source = dict(zip(rfc_ranges, rfc_path))
                prior_is_power_of_two = (prior_size & (prior_size - 1)) == 0
                if prior_is_power_of_two:
                    rfc_source[(0, prior_size)] = prior_root
                try:
                    adapted_path = [aggregate_hash(r, rfc_source) for r in py_ranges]
                except KeyError:
                    reverse_incompatible += 1
                else:
                    adapted = ConsistencyProof(
                        "sha256", True, later_size, prior_size,
                        rule, subset, adapted_path,
                    )
                    verify_consistency(
                        prior_root, later_root, adapted,
                        prior_size=prior_size, later_size=later_size,
                        algorithm="sha256",
                    )
                    reverse_compatible += 1
                count += 1

        self.assertEqual(count, 780)
        self.assertEqual(reverse_compatible + reverse_incompatible, 780)
        self.assertGreater(reverse_compatible, 0)
        print(
            f"consistency_cases={count}; "
            f"third_party_to_rfc=780/780; "
            f"rfc_to_third_party_compatible={reverse_compatible}; "
            f"rfc_to_third_party_incompatible_layouts={reverse_incompatible}"
        )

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


    def test_06_inclusion_and_consistency_json_serialization_round_trip(self):
        # Exercise the actual JSON boundary, not only in-memory dict copying.
        inclusion_size, inclusion_index0 = 7, 3
        inclusion_leaf = REF.hash_leaf(self.data[inclusion_index0])
        inclusion_root = REF.merkle_tree_hash(self.data[:inclusion_size])
        inclusion = self.tree.prove_inclusion(inclusion_index0 + 1, inclusion_size)
        inclusion_wire = json.loads(json.dumps(inclusion.serialize()))
        inclusion_copy = MerkleProof.deserialize(inclusion_wire)
        self.assertIsInstance(inclusion_copy, InclusionProof)
        self.assertEqual(inclusion_copy.serialize(), inclusion_wire)
        verify_inclusion(
            inclusion_leaf, inclusion_root, inclusion_copy,
            index=inclusion_index0 + 1, size=inclusion_size, algorithm="sha256",
        )

        prior_size, later_size = 3, 7
        prior_root = REF.merkle_tree_hash(self.data[:prior_size])
        later_root = REF.merkle_tree_hash(self.data[:later_size])
        consistency = self.tree.prove_consistency(prior_size, later_size)
        consistency_wire = json.loads(json.dumps(consistency.serialize()))
        consistency_copy = MerkleProof.deserialize(consistency_wire)
        self.assertIsInstance(consistency_copy, ConsistencyProof)
        self.assertEqual(consistency_copy.serialize(), consistency_wire)
        verify_consistency(
            prior_root, later_root, consistency_copy,
            prior_size=prior_size, later_size=later_size, algorithm="sha256",
        )

    def test_07_deserializer_rejects_malformed_or_oversized_proof_payloads(self):
        proof = self.tree.prove_inclusion(4, 7)
        valid = proof.serialize()

        bad_hex = json.loads(json.dumps(valid))
        bad_hex["path"][0] = "not-hex"
        with self.assertRaises(InvalidProof):
            MerkleProof.deserialize(bad_hex)

        too_long = json.loads(json.dumps(valid))
        too_long["path"] = ["00" * 32] * 129
        with self.assertRaises(InvalidProof):
            MerkleProof.deserialize(too_long)

        wrong_type = json.loads(json.dumps(valid))
        wrong_type["type"] = "unknown-proof-kind"
        with self.assertRaises(InvalidProof):
            MerkleProof.deserialize(wrong_type)

        wrong_subclass = self.tree.prove_consistency(3, 7).serialize()
        with self.assertRaises(InvalidProof):
            InclusionProof.deserialize(wrong_subclass)

    def test_08_deserialized_proof_metadata_tampering_is_rejected(self):
        proof = self.tree.prove_inclusion(4, 7)
        wire = json.loads(json.dumps(proof.serialize()))
        wire["metadata"]["index"] = 5
        tampered = MerkleProof.deserialize(wire)
        leaf = REF.hash_leaf(self.data[3])
        root = REF.merkle_tree_hash(self.data[:7])
        with self.assertRaises(InvalidProof):
            verify_inclusion(
                leaf, root, tampered, index=4, size=7, algorithm="sha256",
            )


    @settings(max_examples=250, deadline=None, derandomize=True)
    @given(
        st.one_of(
            st.none(),
            st.booleans(),
            st.integers(min_value=-(2**80), max_value=2**80),
            st.text(max_size=64),
            st.lists(st.integers(), max_size=12),
            st.dictionaries(
                st.text(max_size=16),
                st.recursive(
                    st.one_of(
                        st.none(), st.booleans(),
                        st.integers(min_value=-(2**64), max_value=2**64),
                        st.text(max_size=32),
                    ),
                    lambda children: st.one_of(
                        st.lists(children, max_size=5),
                        st.dictionaries(st.text(max_size=12), children, max_size=5),
                    ),
                    max_leaves=20,
                ),
                max_size=10,
            ),
        )
    )
    def test_09_property_fuzz_deserializer_accepts_only_valid_proof_objects_or_invalidproof(self, payload):
        # Malformed JSON-shaped input must fail closed with InvalidProof, or
        # deserialize to a known proof class that can survive JSON round-trip.
        try:
            decoded = MerkleProof.deserialize(payload)
        except InvalidProof:
            return
        self.assertIsInstance(decoded, (InclusionProof, ConsistencyProof))
        wire = json.loads(json.dumps(decoded.serialize()))
        rebuilt = MerkleProof.deserialize(wire)
        self.assertEqual(rebuilt.serialize(), wire)

    @settings(max_examples=250, deadline=None, derandomize=True)
    @given(
        st.binary(min_size=0, max_size=96),
        st.integers(min_value=1, max_value=2**64 - 1),
    )
    def test_10_property_fuzz_inclusion_digest_and_index_tampering(self, mutated_digest, mutated_index):
        proof = self.tree.prove_inclusion(4, 7)
        wire = json.loads(json.dumps(proof.serialize()))
        # Keep mutations deterministic and ensure each case changes a field.
        original_digest = wire["path"][0]
        replacement = mutated_digest.hex()
        if replacement == original_digest:
            replacement = "ff" * 31 + "fe"
        wire["path"][0] = replacement
        if mutated_index == 4:
            mutated_index = 5
        wire["metadata"]["index"] = mutated_index
        candidate = MerkleProof.deserialize(wire)
        leaf = REF.hash_leaf(self.data[3])
        root = REF.merkle_tree_hash(self.data[:7])
        with self.assertRaises(InvalidProof):
            verify_inclusion(
                leaf, root, candidate, index=4, size=7, algorithm="sha256",
            )


    @settings(max_examples=300, deadline=None, derandomize=True)
    @given(
        field=st.sampled_from(["rule", "subset", "path"]),
        replacement=st.binary(min_size=32, max_size=32),
    )
    def test_11_property_fuzz_consistency_rule_subset_and_path_mutations(self, field, replacement):
        prior_size, later_size = 3, 7
        prior_root = REF.merkle_tree_hash(self.data[:prior_size])
        later_root = REF.merkle_tree_hash(self.data[:later_size])
        wire = json.loads(json.dumps(
            self.tree.prove_consistency(prior_size, later_size).serialize()
        ))
        # The selected 3->7 proof has non-empty rule, subset and path arrays;
        # mutate a fixed in-range node so Hypothesis spends no examples on rejects.
        index = 0
        if field in ("rule", "subset"):
            # These layout arrays are bit vectors. Flip one bit to ensure a
            # structurally different proof claim without changing list length.
            wire[field][index] = 1 - int(wire[field][index])
        else:
            original = bytes.fromhex(wire["path"][index])
            if replacement == original:
                replacement = bytes([replacement[0] ^ 1]) + replacement[1:]
            wire["path"][index] = replacement.hex()

        candidate = ConsistencyProof.deserialize(wire)
        with self.assertRaises(InvalidProof):
            verify_consistency(
                prior_root, later_root, candidate,
                prior_size=prior_size, later_size=later_size,
                algorithm="sha256",
            )

    @settings(max_examples=200, deadline=None, derandomize=True)
    @given(mutated_prior_size=st.integers(min_value=1, max_value=2**64 - 1))
    def test_12_property_fuzz_consistency_prior_size_metadata(self, mutated_prior_size):
        prior_size, later_size = 3, 7
        assume(mutated_prior_size != prior_size)
        prior_root = REF.merkle_tree_hash(self.data[:prior_size])
        later_root = REF.merkle_tree_hash(self.data[:later_size])
        wire = json.loads(json.dumps(
            self.tree.prove_consistency(prior_size, later_size).serialize()
        ))
        wire["metadata"]["prior_size"] = mutated_prior_size
        candidate = ConsistencyProof.deserialize(wire)
        with self.assertRaises(InvalidProof):
            verify_consistency(
                prior_root, later_root, candidate,
                prior_size=prior_size, later_size=later_size,
                algorithm="sha256",
            )


    def test_13_multi_layout_inclusion_root_tampering_is_rejected(self):
        """Reject a wrong trusted root across every seeded size/index layout."""
        checked = 0
        for size in range(1, self.max_size + 1):
            root = REF.merkle_tree_hash(self.data[:size])
            wrong_root = bytes([root[0] ^ 1]) + root[1:]
            for index1 in range(1, size + 1):
                proof = self.tree.prove_inclusion(index1, size)
                leaf = REF.hash_leaf(self.data[index1 - 1])
                with self.assertRaises(InvalidProof):
                    verify_inclusion(
                        leaf, wrong_root, proof,
                        index=index1, size=size, algorithm="sha256",
                    )
                checked += 1
        self.assertEqual(checked, 820)

    def test_14_multi_layout_consistency_root_tampering_is_rejected(self):
        """Reject either altered checkpoint root across all 780 size pairs."""
        checked = 0
        for later_size in range(2, self.max_size + 1):
            later_root = REF.merkle_tree_hash(self.data[:later_size])
            wrong_later_root = bytes([later_root[0] ^ 1]) + later_root[1:]
            for prior_size in range(1, later_size):
                prior_root = REF.merkle_tree_hash(self.data[:prior_size])
                wrong_prior_root = bytes([prior_root[0] ^ 1]) + prior_root[1:]
                proof = self.tree.prove_consistency(prior_size, later_size)
                with self.assertRaises(InvalidProof):
                    verify_consistency(
                        wrong_prior_root, later_root, proof,
                        prior_size=prior_size, later_size=later_size,
                        algorithm="sha256",
                    )
                with self.assertRaises(InvalidProof):
                    verify_consistency(
                        prior_root, wrong_later_root, proof,
                        prior_size=prior_size, later_size=later_size,
                        algorithm="sha256",
                    )
                checked += 1
        self.assertEqual(checked, 780)

    def test_15_multi_layout_inclusion_metadata_tampering_is_rejected(self):
        """Bind proof index/size metadata to the caller's expected parameters."""
        checked = 0
        for size in range(1, self.max_size + 1):
            for index1 in range(1, size + 1):
                leaf = REF.hash_leaf(self.data[index1 - 1])
                root = REF.merkle_tree_hash(self.data[:size])
                wire = json.loads(json.dumps(
                    self.tree.prove_inclusion(index1, size).serialize()
                ))
                wire["metadata"]["index"] = index1 + 1
                candidate = MerkleProof.deserialize(wire)
                with self.assertRaises(InvalidProof):
                    verify_inclusion(
                        leaf, root, candidate,
                        index=index1, size=size, algorithm="sha256",
                    )
                checked += 1
        self.assertEqual(checked, 820)

    def test_16_multi_layout_consistency_metadata_tampering_is_rejected(self):
        """Bind prior/later tree sizes to caller-supplied checkpoint sizes."""
        checked = 0
        for later_size in range(2, self.max_size + 1):
            later_root = REF.merkle_tree_hash(self.data[:later_size])
            for prior_size in range(1, later_size):
                prior_root = REF.merkle_tree_hash(self.data[:prior_size])
                wire = json.loads(json.dumps(
                    self.tree.prove_consistency(prior_size, later_size).serialize()
                ))
                wire["metadata"]["prior_size"] = prior_size + 1
                candidate = MerkleProof.deserialize(wire)
                with self.assertRaises(InvalidProof):
                    verify_consistency(
                        prior_root, later_root, candidate,
                        prior_size=prior_size, later_size=later_size,
                        algorithm="sha256",
                    )
                checked += 1
        self.assertEqual(checked, 780)


    def test_17_inclusion_algorithm_metadata_tampering_is_rejected(self):
        proof = self.tree.prove_inclusion(4, 7)
        wire = json.loads(json.dumps(proof.serialize()))
        wire["metadata"]["algorithm"] = "sha512"
        candidate = MerkleProof.deserialize(wire)
        with self.assertRaises(InvalidProof):
            verify_inclusion(
                REF.hash_leaf(self.data[3]),
                REF.merkle_tree_hash(self.data[:7]),
                candidate, index=4, size=7, algorithm="sha256",
            )

    def test_18_consistency_algorithm_metadata_tampering_is_rejected(self):
        proof = self.tree.prove_consistency(3, 7)
        wire = json.loads(json.dumps(proof.serialize()))
        wire["metadata"]["algorithm"] = "sha512"
        candidate = MerkleProof.deserialize(wire)
        with self.assertRaises(InvalidProof):
            verify_consistency(
                REF.merkle_tree_hash(self.data[:3]),
                REF.merkle_tree_hash(self.data[:7]),
                candidate, prior_size=3, later_size=7, algorithm="sha256",
            )


    def test_19_multi_layout_inclusion_rule_and_path_tampering_is_rejected(self):
        checked = 0
        for size in range(1, self.max_size + 1):
            root = REF.merkle_tree_hash(self.data[:size])
            for index1 in range(1, size + 1):
                leaf = REF.hash_leaf(self.data[index1 - 1])
                for field in ("rule", "path"):
                    wire = json.loads(json.dumps(
                        self.tree.prove_inclusion(index1, size).serialize()
                    ))
                    self.assertTrue(wire[field], f"empty {field}: {size}/{index1}")
                    if field == "rule":
                        wire[field][0] = 1 - int(wire[field][0])
                    else:
                        original = bytes.fromhex(wire[field][-1])
                        wire[field][-1] = (
                            bytes([original[0] ^ 1]) + original[1:]
                        ).hex()
                    candidate = MerkleProof.deserialize(wire)
                    with self.assertRaises(InvalidProof):
                        verify_inclusion(
                            leaf, root, candidate,
                            index=index1, size=size, algorithm="sha256",
                        )
                    checked += 1
        self.assertEqual(checked, 1640)

    def test_20_multi_layout_consistency_rule_subset_and_path_tampering_is_rejected(self):
        checked = 0
        for later_size in range(2, self.max_size + 1):
            later_root = REF.merkle_tree_hash(self.data[:later_size])
            for prior_size in range(1, later_size):
                prior_root = REF.merkle_tree_hash(self.data[:prior_size])
                original = self.tree.prove_consistency(prior_size, later_size).serialize()
                for field in ("rule", "subset", "path"):
                    wire = json.loads(json.dumps(original))
                    self.assertTrue(wire[field], f"empty {field}: {prior_size}->{later_size}")
                    if field in ("rule", "subset"):
                        wire[field][0] = 1 - int(wire[field][0])
                    else:
                        digest = bytes.fromhex(wire[field][-1])
                        wire[field][-1] = (
                            bytes([digest[0] ^ 1]) + digest[1:]
                        ).hex()
                    candidate = MerkleProof.deserialize(wire)
                    with self.assertRaises(InvalidProof):
                        verify_consistency(
                            prior_root, later_root, candidate,
                            prior_size=prior_size, later_size=later_size,
                            algorithm="sha256",
                        )
                    checked += 1
        self.assertEqual(checked, 2340)


    def test_21_multi_layout_inclusion_tree_size_metadata_tampering_is_rejected(self):
        checked = 0
        for size in range(1, self.max_size + 1):
            root = REF.merkle_tree_hash(self.data[:size])
            for index1 in range(1, size + 1):
                leaf = REF.hash_leaf(self.data[index1 - 1])
                wire = json.loads(json.dumps(
                    self.tree.prove_inclusion(index1, size).serialize()
                ))
                wire["metadata"]["size"] = size + 1
                candidate = MerkleProof.deserialize(wire)
                with self.assertRaises(InvalidProof):
                    verify_inclusion(
                        leaf, root, candidate,
                        index=index1, size=size, algorithm="sha256",
                    )
                checked += 1
        self.assertEqual(checked, 820)

    def test_22_multi_layout_consistency_later_size_metadata_tampering_is_rejected(self):
        checked = 0
        for later_size in range(2, self.max_size + 1):
            later_root = REF.merkle_tree_hash(self.data[:later_size])
            for prior_size in range(1, later_size):
                prior_root = REF.merkle_tree_hash(self.data[:prior_size])
                wire = json.loads(json.dumps(
                    self.tree.prove_consistency(prior_size, later_size).serialize()
                ))
                wire["metadata"]["size"] = later_size + 1
                candidate = MerkleProof.deserialize(wire)
                with self.assertRaises(InvalidProof):
                    verify_consistency(
                        prior_root, later_root, candidate,
                        prior_size=prior_size, later_size=later_size,
                        algorithm="sha256",
                    )
                checked += 1
        self.assertEqual(checked, 780)


class PyMerkleSQLitePersistenceTests(unittest.TestCase):
    """Persistence boundary tests for the pinned PyMerkle SQLite backend."""

    def _build_database(self, dbfile, algorithm="sha256"):
        tree = SqliteTree(dbfile, algorithm=algorithm, disable_cache=False)
        tree.append_entries([
            b"ranace-sqlite-entry-0",
            b"ranace-sqlite-entry-1",
            b"ranace-sqlite-entry-2",
            b"ranace-sqlite-entry-3",
        ])
        return tree

    def test_23_sqlite_same_algorithm_reopen_preserves_root_and_size(self):
        with tempfile.TemporaryDirectory() as directory:
            dbfile = str(pathlib.Path(directory) / "tree.sqlite")
            first = self._build_database(dbfile, "sha256")
            expected_root = first.get_root()
            expected_size = first.get_size()
            first.close()

            reopened = SqliteTree(dbfile, algorithm="sha256")
            try:
                self.assertEqual(reopened.get_size(), expected_size)
                self.assertEqual(reopened.get_root(), expected_root)
                self.assertEqual(reopened.get_entry(1), b"ranace-sqlite-entry-0")
            finally:
                reopened.close()

    def test_24_sqlite_reopen_with_different_algorithm_silently_changes_root(self):
        """Research finding: algorithm identity is not persisted or checked."""
        with tempfile.TemporaryDirectory() as directory:
            dbfile = str(pathlib.Path(directory) / "tree.sqlite")
            first = self._build_database(dbfile, "sha256")
            sha256_root = first.get_root()
            first.close()

            reopened = SqliteTree(dbfile, algorithm="sha512")
            try:
                self.assertEqual(reopened.get_size(), 4)
                sha512_interpreted_root = reopened.get_root()
                self.assertNotEqual(
                    sha512_interpreted_root,
                    sha256_root,
                    "different algorithm unexpectedly preserved the original root",
                )
                # Existing stored leaf hashes retain their SHA-256 width,
                # while a newly appended leaf is hashed with SHA-512.
                self.assertEqual(len(reopened._get_leaf(1)), 32)
                reopened.append_entry(b"new-entry-under-sha512")
                self.assertEqual(len(reopened._get_leaf(5)), 64)
                self.assertEqual(reopened.get_size(), 5)
                # This demonstrates a mixed-algorithm persistent tree after
                # reopen+append, not a cryptographic collision or proof bypass.
                # Whether this violates the public API contract remains a
                # separate compatibility/documentation question.
            finally:
                reopened.close()


    def test_25_sqlite_bulk_append_failure_rolls_back_entire_batch(self):
        with tempfile.TemporaryDirectory() as directory:
            dbfile = str(pathlib.Path(directory) / "tree.sqlite")
            tree = SqliteTree(dbfile, algorithm="sha256")
            try:
                tree.append_entry(b"pre-existing")
                original_root = tree.get_root()
                original_size = tree.get_size()
                with self.assertRaises(ValueError):
                    tree.append_entries(
                        [b"valid-first-chunk", "not-binary"],
                        chunksize=1,
                    )
                self.assertEqual(tree.get_size(), original_size)
                self.assertEqual(tree.get_root(), original_root)
                self.assertEqual(tree.get_entry(1), b"pre-existing")
            finally:
                tree.close()

    def test_26_sqlite_append_only_triggers_reject_update_and_delete(self):
        with tempfile.TemporaryDirectory() as directory:
            dbfile = str(pathlib.Path(directory) / "tree.sqlite")
            tree = SqliteTree(dbfile, algorithm="sha256")
            try:
                tree.append_entries([b"immutable-0", b"immutable-1"])
                with self.assertRaises(sqlite3.IntegrityError):
                    tree.cur.execute(
                        "UPDATE leaf SET entry = ? WHERE id = 1",
                        (b"changed",),
                    )
                with self.assertRaises(sqlite3.IntegrityError):
                    tree.cur.execute("DELETE FROM leaf WHERE id = 1")
                self.assertEqual(tree.get_size(), 2)
                self.assertEqual(tree.get_entry(1), b"immutable-0")
            finally:
                tree.close()

    def test_27_sqlite_concurrent_appends_remain_contiguous_and_reproducible(self):
        with tempfile.TemporaryDirectory() as directory:
            dbfile = str(pathlib.Path(directory) / "tree.sqlite")
            tree = SqliteTree(dbfile, algorithm="sha256")
            data = [f"parallel-entry-{i}".encode("ascii") for i in range(64)]
            try:
                with ThreadPoolExecutor(max_workers=8) as executor:
                    list(executor.map(tree.append_entry, data))
                self.assertEqual(tree.get_size(), len(data))
                stored_order = [
                    tree.get_entry(i) for i in range(1, len(data) + 1)
                ]
                # Thread scheduling determines append order; assert that no
                # entry was lost/duplicated, then compute the oracle over the
                # actual persisted order rather than assuming submission order.
                self.assertEqual(len(stored_order), len(data))
                self.assertEqual(sorted(stored_order), sorted(data))
                self.assertEqual(
                    tree.get_root(),
                    REF.merkle_tree_hash(stored_order),
                )
            finally:
                tree.close()


    def test_28_sqlite_cached_subroot_remains_valid_after_append_and_clear(self):
        with tempfile.TemporaryDirectory() as directory:
            dbfile = str(pathlib.Path(directory) / "tree.sqlite")
            data = [f"cache-entry-{i}".encode("ascii") for i in range(257)]
            tree = SqliteTree(dbfile, algorithm="sha256", threshold=128)
            try:
                tree.append_entries(data[:256])
                first_root = tree.get_root()
                self.assertEqual(first_root, REF.merkle_tree_hash(data[:256]))
                info_after_first = tree.get_cache_info()
                self.assertGreaterEqual(info_after_first.misses, 1)

                # A repeated root computation should reuse the cached
                # 256-leaf perfect subtree.
                self.assertEqual(tree.get_root(), first_root)
                info_after_hit = tree.get_cache_info()
                self.assertGreater(info_after_hit.hits, info_after_first.hits)

                tree.append_entry(data[256])
                appended_root = tree.get_root()
                self.assertEqual(
                    appended_root,
                    REF.merkle_tree_hash(data),
                )

                tree.cache_clear()
                cleared_root = tree.get_root()
                self.assertEqual(cleared_root, appended_root)
                self.assertEqual(
                    cleared_root,
                    REF.merkle_tree_hash(data),
                )
            finally:
                tree.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
