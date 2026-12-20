"""RFC 9162 Merkle Tree inclusion/consistency proof reference implementation.

Scope: SHA-256 Merkle Tree Hash, inclusion proof and consistency proof algorithms
from RFC 9162 Sections 2.1.1, 2.1.3, and 2.1.4.
This is a research reference model, not a production transparency log.
"""
from __future__ import annotations

import hashlib
import unittest
from typing import Sequence


def hash_leaf(entry: bytes) -> bytes:
    """RFC 9162 domain-separated leaf hash: HASH(0x00 || entry)."""
    return hashlib.sha256(b"\x00" + entry).digest()


def hash_node(left: bytes, right: bytes) -> bytes:
    """RFC 9162 domain-separated node hash: HASH(0x01 || left || right)."""
    return hashlib.sha256(b"\x01" + left + right).digest()


def largest_power_of_two_less_than(n: int) -> int:
    if n <= 1:
        raise ValueError("n must be greater than 1")
    return 1 << ((n - 1).bit_length() - 1)


def merkle_tree_hash(entries: Sequence[bytes]) -> bytes:
    """RFC 9162 MTH for an ordered list of entry byte strings."""
    n = len(entries)
    if n == 0:
        return hashlib.sha256(b"").digest()
    if n == 1:
        return hash_leaf(entries[0])
    k = largest_power_of_two_less_than(n)
    return hash_node(merkle_tree_hash(entries[:k]), merkle_tree_hash(entries[k:]))


def inclusion_proof(leaf_index: int, entries: Sequence[bytes]) -> list[bytes]:
    """Generate RFC 9162 PATH(leaf_index, entries)."""
    n = len(entries)
    if n == 0 or leaf_index < 0 or leaf_index >= n:
        raise ValueError("leaf_index must be within a non-empty tree")
    if n == 1:
        return []
    k = largest_power_of_two_less_than(n)
    if leaf_index < k:
        return inclusion_proof(leaf_index, entries[:k]) + [merkle_tree_hash(entries[k:])]
    return inclusion_proof(leaf_index - k, entries[k:]) + [merkle_tree_hash(entries[:k])]


def verify_inclusion_proof(
    leaf_hash: bytes, leaf_index: int, tree_size: int,
    inclusion_path: Sequence[bytes], expected_root: bytes
) -> bool:
    """RFC 9162 Section 2.1.3.2 inclusion verification."""
    if tree_size <= 0 or leaf_index < 0 or leaf_index >= tree_size:
        return False
    if len(leaf_hash) != 32 or len(expected_root) != 32:
        return False

    fn = leaf_index
    sn = tree_size - 1
    root = leaf_hash

    for proof_node in inclusion_path:
        if len(proof_node) != 32 or sn == 0:
            return False
        if (fn & 1) == 1 or fn == sn:
            root = hash_node(proof_node, root)
            if (fn & 1) == 0:
                while fn != 0 and (fn & 1) == 0:
                    fn >>= 1
                    sn >>= 1
        else:
            root = hash_node(root, proof_node)
        fn >>= 1
        sn >>= 1

    return sn == 0 and root == expected_root


def _subproof(first_size: int, entries: Sequence[bytes], complete_subtree: bool) -> list[bytes]:
    """RFC 9162 Section 2.1.4.1 SUBPROOF."""
    n = len(entries)
    if first_size == n:
        return [] if complete_subtree else [merkle_tree_hash(entries)]

    k = largest_power_of_two_less_than(n)
    if first_size <= k:
        return _subproof(first_size, entries[:k], complete_subtree) + [
            merkle_tree_hash(entries[k:])
        ]
    return _subproof(first_size - k, entries[k:], False) + [
        merkle_tree_hash(entries[:k])
    ]


def consistency_proof(first_size: int, entries: Sequence[bytes]) -> list[bytes]:
    """Generate RFC 9162 PROOF(first_size, entries), for 0 < first_size < len(entries)."""
    n = len(entries)
    if not (0 < first_size < n):
        raise ValueError("consistency proof requires 0 < first_size < tree_size")
    return _subproof(first_size, entries, True)


def verify_consistency_proof(
    first_size: int, second_size: int, first_root: bytes,
    second_root: bytes, proof: Sequence[bytes]
) -> bool:
    """RFC 9162 Section 2.1.4.2 consistency verification."""
    if first_size <= 0 or second_size <= first_size:
        return False
    if len(first_root) != 32 or len(second_root) != 32 or not proof:
        return False
    if any(len(node) != 32 for node in proof):
        return False

    path = list(proof)
    if first_size & (first_size - 1) == 0:
        path = [first_root] + path

    fn = first_size - 1
    sn = second_size - 1
    if fn & 1:
        while fn & 1:
            fn >>= 1
            sn >>= 1

    fr = path[0]
    sr = path[0]

    for node in path[1:]:
        if sn == 0:
            return False
        if (fn & 1) == 1 or fn == sn:
            fr = hash_node(node, fr)
            sr = hash_node(node, sr)
            if (fn & 1) == 0:
                while fn != 0 and (fn & 1) == 0:
                    fn >>= 1
                    sn >>= 1
        else:
            sr = hash_node(sr, node)
        fn >>= 1
        sn >>= 1

    return fr == first_root and sr == second_root and sn == 0


class RFC9162MerkleProofTests(unittest.TestCase):
    def entries(self, n: int) -> list[bytes]:
        return [f"lihuo-entry-{i}".encode("utf-8") for i in range(n)]

    def test_01_empty_tree_hash(self):
        self.assertEqual(merkle_tree_hash([]), hashlib.sha256(b"").digest())

    def test_02_single_leaf_hash_domain_separation(self):
        entry = b"one"
        self.assertEqual(merkle_tree_hash([entry]), hashlib.sha256(b"\x00" + entry).digest())

    def test_03_node_hash_domain_separation(self):
        a, b = b"\x11" * 32, b"\x22" * 32
        self.assertEqual(hash_node(a, b), hashlib.sha256(b"\x01" + a + b).digest())

    def test_04_rfc_example_tree_size_seven_has_four_node_consistency_proof(self):
        entries = self.entries(7)
        proof = consistency_proof(3, entries)
        self.assertEqual(len(proof), 4)
        self.assertTrue(verify_consistency_proof(
            3, 7, merkle_tree_hash(entries[:3]), merkle_tree_hash(entries), proof
        ))

    def test_05_rfc_example_tree_size_four_to_seven_has_one_node_proof(self):
        entries = self.entries(7)
        proof = consistency_proof(4, entries)
        self.assertEqual(len(proof), 1)
        self.assertTrue(verify_consistency_proof(
            4, 7, merkle_tree_hash(entries[:4]), merkle_tree_hash(entries), proof
        ))

    def test_06_rfc_example_tree_size_six_to_seven_has_three_node_proof(self):
        entries = self.entries(7)
        proof = consistency_proof(6, entries)
        self.assertEqual(len(proof), 3)
        self.assertTrue(verify_consistency_proof(
            6, 7, merkle_tree_hash(entries[:6]), merkle_tree_hash(entries), proof
        ))

    def test_07_all_inclusion_proofs_for_seven_leaf_tree(self):
        entries = self.entries(7)
        root = merkle_tree_hash(entries)
        for index, entry in enumerate(entries):
            self.assertTrue(verify_inclusion_proof(
                hash_leaf(entry), index, len(entries), inclusion_proof(index, entries), root
            ))

    def test_08_inclusion_rejects_wrong_leaf(self):
        entries = self.entries(7)
        proof = inclusion_proof(2, entries)
        self.assertFalse(verify_inclusion_proof(
            hash_leaf(b"forged"), 2, 7, proof, merkle_tree_hash(entries)
        ))

    def test_09_inclusion_rejects_wrong_index(self):
        entries = self.entries(7)
        proof = inclusion_proof(2, entries)
        self.assertFalse(verify_inclusion_proof(
            hash_leaf(entries[2]), 3, 7, proof, merkle_tree_hash(entries)
        ))

    def test_10_inclusion_rejects_truncated_proof(self):
        entries = self.entries(7)
        proof = inclusion_proof(0, entries)
        self.assertFalse(verify_inclusion_proof(
            hash_leaf(entries[0]), 0, 7, proof[:-1], merkle_tree_hash(entries)
        ))

    def test_11_inclusion_rejects_extra_proof_node(self):
        entries = self.entries(7)
        proof = inclusion_proof(0, entries) + [b"\x99" * 32]
        self.assertFalse(verify_inclusion_proof(
            hash_leaf(entries[0]), 0, 7, proof, merkle_tree_hash(entries)
        ))

    def test_12_consistency_rejects_modified_old_root(self):
        entries = self.entries(7)
        proof = consistency_proof(3, entries)
        bad_old = b"\xAA" * 32
        self.assertFalse(verify_consistency_proof(
            3, 7, bad_old, merkle_tree_hash(entries), proof
        ))

    def test_13_consistency_rejects_modified_new_root(self):
        entries = self.entries(7)
        proof = consistency_proof(3, entries)
        bad_new = b"\xBB" * 32
        self.assertFalse(verify_consistency_proof(
            3, 7, merkle_tree_hash(entries[:3]), bad_new, proof
        ))

    def test_14_consistency_rejects_tampered_proof_node(self):
        entries = self.entries(7)
        proof = consistency_proof(3, entries)
        proof[0] = b"\xCC" * 32
        self.assertFalse(verify_consistency_proof(
            3, 7, merkle_tree_hash(entries[:3]), merkle_tree_hash(entries), proof
        ))

    def test_15_consistency_rejects_truncated_proof(self):
        entries = self.entries(7)
        proof = consistency_proof(3, entries)
        self.assertFalse(verify_consistency_proof(
            3, 7, merkle_tree_hash(entries[:3]), merkle_tree_hash(entries), proof[:-1]
        ))

    def test_16_consistency_rejects_extra_proof_node(self):
        entries = self.entries(7)
        proof = consistency_proof(3, entries) + [b"\xDD" * 32]
        self.assertFalse(verify_consistency_proof(
            3, 7, merkle_tree_hash(entries[:3]), merkle_tree_hash(entries), proof
        ))

    def test_17_consistency_rejects_non_increasing_tree_size(self):
        root = merkle_tree_hash(self.entries(4))
        self.assertFalse(verify_consistency_proof(4, 4, root, root, []))
        self.assertFalse(verify_consistency_proof(5, 4, root, root, []))

    def test_18_consistency_rejects_zero_old_tree_size(self):
        entries = self.entries(4)
        self.assertFalse(verify_consistency_proof(
            0, 4, merkle_tree_hash([]), merkle_tree_hash(entries), []
        ))

    def test_19_exhaustive_inclusion_proofs_for_tree_sizes_one_through_40(self):
        for size in range(1, 41):
            entries = self.entries(size)
            root = merkle_tree_hash(entries)
            for index, entry in enumerate(entries):
                self.assertTrue(verify_inclusion_proof(
                    hash_leaf(entry), index, size, inclusion_proof(index, entries), root
                ), (size, index))

    def test_20_exhaustive_consistency_proofs_for_all_prefixes_through_40(self):
        for size in range(2, 41):
            entries = self.entries(size)
            new_root = merkle_tree_hash(entries)
            for old_size in range(1, size):
                proof = consistency_proof(old_size, entries)
                self.assertTrue(verify_consistency_proof(
                    old_size, size, merkle_tree_hash(entries[:old_size]), new_root, proof
                ), (old_size, size))

    def test_21_mutated_prefix_cannot_verify_as_append_only(self):
        old_entries = self.entries(5)
        new_entries = [b"rewritten-0"] + self.entries(5)[1:] + [b"new-5", b"new-6"]
        proof = consistency_proof(5, new_entries)
        self.assertFalse(verify_consistency_proof(
            5, 7, merkle_tree_hash(old_entries), merkle_tree_hash(new_entries), proof
        ))

    def test_22_consistency_proof_generation_rejects_invalid_sizes(self):
        entries = self.entries(4)
        with self.assertRaises(ValueError):
            consistency_proof(0, entries)
        with self.assertRaises(ValueError):
            consistency_proof(4, entries)
        with self.assertRaises(ValueError):
            consistency_proof(5, entries)

    def test_23_pinned_sha256_golden_vectors_for_rfc_9162_seven_leaf_example(self):
        # Deterministic byte fixture d0..d6 following RFC 9162 Section 2.1.5's
        # seven-leaf tree shape. Hex values are pinned, not generated at assert time.
        entries = [f"d{i}".encode("ascii") for i in range(7)]
        self.assertEqual(
            merkle_tree_hash(entries[:3]).hex(),
            "c64c5b9326951a2db82d5462565696286659d1c7a4a26a92703568f63462f7ba",
        )
        self.assertEqual(
            merkle_tree_hash(entries).hex(),
            "73a590fb266b81557040b146b9d479e2a1b5849b125167642f5b64866f1d5c7d",
        )
        self.assertEqual(
            hash_leaf(entries[3]).hex(),
            "5e0c4e1130dfa84d27437ba073eb817e1896643d42ea100a0940f8752d496783",
        )
        self.assertEqual(
            [node.hex() for node in inclusion_proof(3, entries)],
            [
                "f366df4718ef75064317794ff5300e0963e96dd93fe24203118055fa5a00be13",
                "46c78708413a23175f51faf1c22604bccb44482d553b45943b189130ea8221c8",
                "3cf05ff16d26c024828e93b3a14c5656e5abcbc5e6f0bce2cf8a169720599674",
            ],
        )
        self.assertEqual(
            [node.hex() for node in consistency_proof(3, entries)],
            [
                "f366df4718ef75064317794ff5300e0963e96dd93fe24203118055fa5a00be13",
                "5e0c4e1130dfa84d27437ba073eb817e1896643d42ea100a0940f8752d496783",
                "46c78708413a23175f51faf1c22604bccb44482d553b45943b189130ea8221c8",
                "3cf05ff16d26c024828e93b3a14c5656e5abcbc5e6f0bce2cf8a169720599674",
            ],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
