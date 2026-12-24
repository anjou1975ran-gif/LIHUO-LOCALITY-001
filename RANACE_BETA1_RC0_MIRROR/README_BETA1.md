# RANACE BETA-1 RC0 Candidate

**Version:** 0.1.3-beta1-rc0-candidate  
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

## Added portable seat and SAVE contracts

- `beta1_seat.py`: seat-scoped manifest with a unique namespace, equipment/source refs, explicit fixture mode and host mode; importing a manifest is quarantine-only and does not authenticate identity or grant authority.
- `beta1_portable.py`: portable checkpoint export/inspection; authority is explicitly NOT_CARRIED, and import remains QUARANTINED_REFERENCE with grant null and dispatch false.
- Contract tests include tamper, wrong-seat/owner, duplicate/unclassified manifest data and portable SAVE scope checks.

## BETA-1 CLI

The package includes `beta1_cli.py`:
- `version`
- `manifest-create --input profile.json --output seat-manifest.json`
- `manifest-inspect --input seat-manifest.json --expected-seat LH-N-140 --expected-owner NODE-512`
- `save-export --input checkpoint.json --output portable-save.json --exported-at <timestamp>`
- `save-inspect --input portable-save.json --expected-owner NODE-512 --expected-namespace LH-N-140/BETA1`

All imports remain quarantine-only; the CLI never authenticates a seat, creates a grant, verifies a live Host or dispatches work.

## NODE-512 pilot bootstrap

The package contains `profiles/NODE-512/seat_manifest.json` and `profiles/NODE-512/bootstrap_save.json`.
The bootstrap SAVE is a new BETA checkpoint envelope derived from the exact EQ15 state payload; the original EQ15 payload and task states are preserved. Its original timestamp is explicitly UNKNOWN. It carries no grant and is quarantine-only. It is a preparation artifact for the ordinary second-conversation Gate A exercise, not proof that Gate A has passed.
