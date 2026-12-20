"""Atheris coverage-guided fuzz target for PyMerkle 7.0.0 proof JSON.

Research-only harness. Unexpected exceptions are intentionally not swallowed:
Atheris/libFuzzer should preserve them as crash-inducing inputs.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import atheris

with atheris.instrument_imports():
    from pymerkle import (
        InmemoryTree,
        MerkleProof,
        InclusionProof,
        ConsistencyProof,
        InvalidProof,
    )

MAX_INPUT = 64 * 1024
CORPUS_DIR = Path("atheris-corpus")


def TestOneInput(data: bytes) -> None:
    if len(data) > MAX_INPUT:
        return

    try:
        payload = json.loads(data)
    except (UnicodeDecodeError, json.JSONDecodeError):
        return

    try:
        proof = MerkleProof.deserialize(payload)
    except InvalidProof:
        return

    if not isinstance(proof, (InclusionProof, ConsistencyProof)):
        raise AssertionError(
            f"deserializer returned unexpected proof type: {type(proof)!r}"
        )

    serialized = proof.serialize()
    wire = json.loads(json.dumps(serialized, separators=(",", ":")))
    rebuilt = MerkleProof.deserialize(wire)
    if not isinstance(rebuilt, type(proof)):
        raise AssertionError("proof type changed across JSON round-trip")
    if rebuilt.serialize() != serialized:
        raise AssertionError("proof changed across JSON round-trip")


def write_seed_corpus() -> None:
    CORPUS_DIR.mkdir(parents=True, exist_ok=True)

    tree = InmemoryTree(algorithm="sha256", disable_cache=True)
    tree.append_entries([f"lihuo-seed-{i}".encode("ascii") for i in range(7)])
    inclusion = tree.prove_inclusion(4, 7).serialize()
    consistency = tree.prove_consistency(3, 7).serialize()

    seeds = {
        "valid-inclusion.json": inclusion,
        "valid-consistency.json": consistency,
        "empty-object.json": {},
        "empty-array.json": [],
        "null.json": None,
        "unknown-proof.json": {"type": "unknown-proof-kind"},
        "wrong-path-type.json": {"type": "inclusion", "path": "not-an-array"},
    }
    for name, value in seeds.items():
        (CORPUS_DIR / name).write_text(
            json.dumps(value, separators=(",", ":")), encoding="utf-8"
        )


def main() -> None:
    write_seed_corpus()
    # Keep the run bounded and reproducible at the campaign level. Atheris
    # still mutates inputs based on observed coverage; discoveries are saved
    # in the corpus directory and uploaded by CI.
    sys.argv.extend(
        [
            str(CORPUS_DIR),
            "-max_total_time=60",
            f"-max_len={MAX_INPUT}",
            "-print_final_stats=1",
        ]
    )
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
