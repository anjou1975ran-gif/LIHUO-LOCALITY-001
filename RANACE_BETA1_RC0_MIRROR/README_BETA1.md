# RANACE BETA-1 RC0 Candidate

**Version:** 0.1.1-beta1-rc0-candidate  
**Mode:** TEST_FIXTURE_ONLY  
**Standing:** ENGINEERING PACKAGE CANDIDATE / NOT RATIFIED / NOT RELEASED

## Included
- Alpha-1.2 candidate bounded runtime, CLI, tests and package source.
- BETA-1 Checkpoint, Receipt, Work Index, COPY_EXACT/COPY_OPERATIONAL/SUCCESSION/DIVERGENCE and Recovery contracts.
- Per-seat manifest schema with seat namespace binding, explicit TEST_FIXTURE_ONLY mode, no grant/identity minting, and quarantine-only import.
- Portable SAVE export/inspect with digest verification, authority stripped, and quarantine-only import.
- EQ25-R1 patched fixture equipment custody: L9 receipt, O9 observation, Trace, Radar and equipment-cycle composition.
- Cross-layer tests connecting Alpha TaskCoordinator, Beta Receipt/Checkpoint/Work Index and EQ equipment custody.
- Deterministic package manifest with SHA-256 and byte-length pins.

## Explicit limitations
- TEST_FIXTURE_ONLY / REFERENCE_ONLY.
- L9 is a reference receipt interface; no native connector is invoked.
- O9 is fixture observation custody; no SAC runtime or live observation source is connected.
- Trace is a reference renderer; Radar is advisory fixture intake, not a semantic scanner.
- No live Host identity, production grant issuer, network adapter, background process, persistent cross-chat store, or live effect.
- The package does not certify physical durability, multi-host consensus, or ChatGPT native cross-conversation persistence.
- A clean ZIP install/replay supports only the included fixture contract and tests.

## Run
```bash
python -m compileall -q .
python -m unittest -v test_beta1_contracts.py
python -m unittest discover -s runtime -v
python runtime/ranace_cli.py --root ./fixture-root doctor
python runtime/ranace_cli.py --root ./fixture-root demo
```

No production credentials or real-world authority are included or may be inferred.
