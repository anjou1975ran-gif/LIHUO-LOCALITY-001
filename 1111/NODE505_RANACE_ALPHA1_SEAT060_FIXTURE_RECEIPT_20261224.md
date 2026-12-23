# NODE-505｜LH-N-060｜RANACE Alpha-1 independent fixture smoke receipt
Date 2026-12-24 (Asia/Taipei). Order: HQ-RANACE-ALPHA1-EQUIP-TEST-001, issue #212.

## Scope and status
- **Status:** FIXTURE_SMOKE_PASS **only in this ChatGPT tool session's temporary isolated Linux container**.
- **Seat installation:** NOT VERIFIED. **Seat-specific durable Host:** UNKNOWN / not supplied by this session. **Live Host identity:** FALSE. **Production grants:** FALSE.
- **Source:** GitHub Actions run 51379135207, artifact ID 17680024775, RANACE 0.1.1-alpha1.
- **Outer SHA256 independently recalculated:** `02a342201471b64282b6003e82bb59ed9f1e3c4aa16d18de8b43868f1f7186ea`.
- **Inner SHA256 independently recalculated:** `a62072c935ffac08289fb11310f016514facf95c5dc480bbfff43bf894c7e6f8`.
- **Inner ZIP CRC:** OK; **manifest six files:** size and SHA256 6/6 VERIFIED; no unsafe extraction paths.
- **Environment:** temporary x86_64 Linux container, Python 3.13.5, SQLite 3.46.1. Separate synthetic doctor and demo roots.
- `python -m unittest -v`: EXIT 0; **29 tests / 29 PASS**, 6.197 seconds. Raw stdout+stderr 3823 bytes SHA256 `ceafc1ec25715d31f2bd0df2ef39e7def3dfa65a7de1194562703f37d80f4970`.
- `python ranace_cli.py --root <doctor_root> doctor`: EXIT 0; supported Python/SQLite; writable root; 7 fixture capabilities; `ready_for_fixture_tests=true`; `live_host_binding=false`; `production_grant_provider=false`. Raw output 455 bytes SHA256 `6773dca3b2f0e1ae25a858dcbcc753f839f445a83ce9992fd4876e9f2cf85c7b`.
- `python ranace_cli.py --root <new_demo_root> demo`: EXIT 0; **CONFIRMED / CONFIRMED / COMPLETE**, verified ledger chain. Raw output 3252 bytes SHA256 `008fc198f2a50768b5b58f68cd40ce793a9fdcef307a9c8b89408f6748ed7955`.
- **Fixture identity caveat:** stock demo reports `actor_id=LH-N-140` and `fixture-profile-LH-N-140`; this is the packaged example actor, NOT evidence that LH-N-060 or LH-N-140 has an installed host.
- **Raw evidence preserved in this conversation as** `NODE505_RANACE_ALPHA1_FIXTURE_RECEIPT_20261224.zip`, with the original three log files, environment JSON and receipt manifest. This GitHub summary alone is not a second independent Host.
- **No external effects**, real user files, real identities, networking or production grants exercised; shared 001 Runner is prior engineering reference, not individual seat installation.

## Disposition
Eligible classification: `FIXTURE_SMOKE_PASS / HOST_UNKNOWN / NOT_INSTALLED / PENDING_SEAT_REVIEW`.
This is one seat's **temporary tool-environment fixture reproduction**, not a persistent installed node. The user's 0/13 installation count is not incremented by this receipt. Retain D2-02/D3/E3 HOLD.

## Product insight (document-informed + verified fixture CLI use)
The CLI `demo` should show clearly that the default actor is `LH-N-140` even when invoked by another node, and optionally permit a **synthetic actor profile selector** with explicit `fixture_` provenance. This would prevent mistaken seat-installation claims. For 1111 game/world experiments, RANACE is suitable as a candidate **bounded execution orchestrator**, while World Runtime alone decides game state and SAVE; **that integration has not been tested with this distribution**. No new permission or purchase requested.
