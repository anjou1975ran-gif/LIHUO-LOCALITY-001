"""Atheris verifier-boundary fuzzer for PyMerkle 7.0.0.

The corpus contains valid InclusionProof and ConsistencyProof envelopes across
multiple tree sizes. Each accepted third-party proof is checked against the
independent RFC 9162 reference verifier. This is a bounded research harness,
not a production verifier or security certification.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import atheris

ROOT = Path(__file__).resolve().parents[1]
REFERENCE_PATH = ROOT / "tests" / "third_party" / "rfc9162_merkle_reference.py"
SPEC = importlib.util.spec_from_file_location("lihuo_rfc9162_reference", REFERENCE_PATH)
REF = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(REF)

with atheris.instrument_imports():
    from pymerkle import (
        InmemoryTree,
        MerkleProof,
        InclusionProof,
        ConsistencyProof,
        InvalidProof,
        verify_inclusion,
        verify_consistency,
    )
    from pymerkle.core import _consistency_path_layout

MAX_INPUT = 128 * 1024
CORPUS_DIR = Path("atheris-verifier-corpus")
MAX_TREE_SIZE = 40


def entries(size: int) -> list[bytes]:
    return [f"ranace-v07-entry-{i}".encode("ascii") for i in range(size)]


def rfc_subproof_ranges(
    first_size: int, tree_size: int, offset: int = 0, complete: bool = True
) -> list[tuple[int, int]]:
    if first_size == tree_size:
        return [] if complete else [(offset, offset + tree_size)]
    k = REF.largest_power_of_two_less_than(tree_size)
    if first_size <= k:
        return rfc_subproof_ranges(first_size, k, offset, complete) + [
            (offset + k, offset + tree_size)
        ]
    return rfc_subproof_ranges(first_size - k, tree_size - k, offset + k, False) + [
        (offset, offset + k)
    ]


def aggregate_hash(
    target: tuple[int, int], source: dict[tuple[int, int], bytes]
) -> bytes:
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


def _decode_hex(value) -> bytes:
    if not isinstance(value, str):
        raise ValueError("digest must be a hex string")
    result = bytes.fromhex(value)
    if len(result) != 32:
        raise ValueError("digest must be 32 bytes")
    return result


def _verify_inclusion(proof: InclusionProof, envelope: dict) -> tuple[bool, bool]:
    metadata = proof.get_metadata()
    index = metadata["index"]
    size = metadata["size"]
    if not isinstance(index, int) or not isinstance(size, int):
        return False, False
    if not proof.path:
        return False, False
    leaf_hash = proof.path[0]
    root = _decode_hex(envelope["root"])

    third_party_ok = True
    try:
        verify_inclusion(
            leaf_hash, root, proof, index=index, size=size,
            algorithm="sha256", security=True,
        )
    except InvalidProof:
        third_party_ok = False

    reference_ok = REF.verify_inclusion_proof(
        leaf_hash, index - 1, size, proof.path[1:], root
    )
    return third_party_ok, reference_ok


def _verify_consistency(proof: ConsistencyProof, envelope: dict) -> tuple[bool, bool]:
    metadata = proof.get_metadata()
    prior_size = metadata["prior_size"]
    later_size = metadata["size"]
    if not isinstance(prior_size, int) or not isinstance(later_size, int):
        return False, False
    prior_root = _decode_hex(envelope["prior_root"])
    later_root = _decode_hex(envelope["later_root"])

    third_party_ok = True
    pymerkle_error = None
    try:
        verify_consistency(
            prior_root, later_root, proof,
            prior_size=prior_size, later_size=later_size,
            algorithm="sha256", security=True,
        )
    except InvalidProof as exc:
        third_party_ok = False
        pymerkle_error = str(exc)

    # Translate PyMerkle's path-node layout into the RFC SUBPROOF layout.
    # The layout helper is used only as an adapter; the RFC hash/proof
    # verification itself is performed by the separate reference module.
    reference_ok = False
    try:
        _rule, _subset, py_ranges = _consistency_path_layout(prior_size, later_size)
        py_source = dict(zip(py_ranges, proof.path))
        rfc_ranges = rfc_subproof_ranges(prior_size, later_size)
        rfc_path = [aggregate_hash(r, py_source) for r in rfc_ranges]
        reference_ok = REF.verify_consistency_proof(
            prior_size, later_size, prior_root, later_root, rfc_path
        )
    except (KeyError, ValueError, IndexError, TypeError):
        reference_ok = False

    return third_party_ok, reference_ok, pymerkle_error


def TestOneInput(data: bytes) -> None:
    if len(data) > MAX_INPUT:
        return
    try:
        envelope = json.loads(data)
    except (UnicodeDecodeError, json.JSONDecodeError):
        return
    if not isinstance(envelope, dict) or not isinstance(envelope.get("proof"), dict):
        return

    try:
        proof = MerkleProof.deserialize(envelope["proof"])
    except (InvalidProof, ValueError, TypeError, KeyError, IndexError):
        return

    pymerkle_error = None
    try:
        if isinstance(proof, InclusionProof):
            third_party_ok, reference_ok = _verify_inclusion(proof, envelope)
        elif isinstance(proof, ConsistencyProof):
            third_party_ok, reference_ok, pymerkle_error = _verify_consistency(proof, envelope)
        else:
            raise AssertionError(f"unexpected proof type: {type(proof)!r}")
    except (InvalidProof, ValueError, TypeError, KeyError, IndexError):
        return

    if third_party_ok != reference_ok:
        raise AssertionError(
            "verifier disagreement: "
            f"type={proof.kind!r}, third_party={third_party_ok}, "
            f"rfc_reference={reference_ok}, metadata={proof.get_metadata()!r}, "
            f"pymerkle_error={pymerkle_error!r}, rule={proof.rule!r}, "
            f"subset={proof.subset!r}, path_len={len(proof.path)}"
        )


def _write_seed(name: str, envelope: dict) -> None:
    (CORPUS_DIR / name).write_text(
        json.dumps(envelope, separators=(",", ":"), sort_keys=True),
        encoding="utf-8",
    )


def write_seed_corpus() -> int:
    CORPUS_DIR.mkdir(parents=True, exist_ok=True)
    tree = InmemoryTree(algorithm="sha256", disable_cache=True)
    data = entries(MAX_TREE_SIZE)
    tree.append_entries(data)
    count = 0

    # Every inclusion index across each tree size 1..MAX_TREE_SIZE.
    for size in range(1, MAX_TREE_SIZE + 1):
        root = REF.merkle_tree_hash(data[:size]).hex()
        for index1 in range(1, size + 1):
            proof = tree.prove_inclusion(index1, size).serialize()
            _write_seed(
                f"inc-{size:03d}-{index1:03d}.json",
                {"kind": "inclusion", "root": root, "proof": proof},
            )
            count += 1

    # Every consistency pair across each later tree size 2..MAX_TREE_SIZE.
    for later_size in range(2, MAX_TREE_SIZE + 1):
        later_root = REF.merkle_tree_hash(data[:later_size]).hex()
        for prior_size in range(1, later_size):
            proof = tree.prove_consistency(prior_size, later_size).serialize()
            prior_root = REF.merkle_tree_hash(data[:prior_size]).hex()
            _write_seed(
                f"con-{prior_size:03d}-{later_size:03d}.json",
                {
                    "kind": "consistency",
                    "prior_root": prior_root,
                    "later_root": later_root,
                    "proof": proof,
                },
            )
            count += 1
    return count


def main() -> None:
    seed_count = write_seed_corpus()
    Path("atheris-verifier-crashes").mkdir(parents=True, exist_ok=True)
    print(
        f"seed_corpus={seed_count}; tree_sizes=1..{MAX_TREE_SIZE}; "
        "targets=inclusion+consistency; oracle=RFC9162-reference"
    )
    sys.argv.extend(
        [
            str(CORPUS_DIR),
            "-max_total_time=60",
            f"-max_len={MAX_INPUT}",
            "-print_final_stats=1",
            "-artifact_prefix=atheris-verifier-crashes/crash-",
        ]
    )
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
