# EQ-11-R1 equipment fixture source vendoring

- Origin: user-supplied EQ25 / EQ25-R1 / EQ26 evidence packages.
- Original EQ-11 archive SHA-256: `22943683d7808f188c1c9040fbb500daf558678a42a07de8bcacf8aff5b3d42c`.
- Original EQ-11 manifest: 47/47 match.
- Applied EQ25-R1 patch to an isolated copy; five patched files match the patch archive byte-for-byte.
- This directory contains the exact EQ25-R1 patched modules needed for L9/O9/Trace/Radar/equipment-cycle custody and the pilot checkpoint helper.
- Mode: TEST_FIXTURE_ONLY / REFERENCE_ONLY. No L9 connector, SAC, Radar scanner, physical sensor, grant issuer, live dispatch or external effect is implemented.
- Source copy is kept separate from original EQ-11. Original package and EQ25-R1 patch/evidence remain preserved in the evidence archive.
