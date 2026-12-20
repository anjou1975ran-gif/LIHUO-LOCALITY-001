# Third-party PyMerkle differential test fixture

**Purpose:** isolated execution of the RFC 9162 / PyMerkle 7.0.0 differential harness.
**Status:** test-only mirror; not a product dependency or production endorsement.

## Provenance

These files are temporary public mirrors from the private LIHUOAISYS research workspace, copied with repository owner's explicit permission on 2026-12-20.

| Mirrored file | Original repository path | Original Git blob |
|---|---|---|
| `rfc9162_merkle_reference.py` | `LIHUOAISYS/1111/似伊的小酒吧/內部工作區/PCT_RFC9162_MERKLE_PROOFS_V0.1.py` | `873d03674123e09aec04ffe5014d52b5703bb096` |
| `test_pymerkle_differential.py` | `LIHUOAISYS/1111/似伊的小酒吧/內部工作區/PCT_PYMERKLE_THIRD_PARTY_DIFFERENTIAL_V0.1.py` | `d54187995729b3e5296044b73354d041e3756df1` |

The harness pins `pymerkle==7.0.0`. It uses PyMerkle private proof-layout helpers as a test adapter; this is version-coupled and must not be treated as a stable production API.

## Execution scope

- 40 tree roots
- 820 inclusion proof cases, cross-verified in both directions
- 780 consistency proof cases, cross-verified in both directions
- Tampered inclusion and consistency proof rejection

This fixture is intentionally isolated on branch `test/pymerkle-third-party-v0.1`. No product code, main branch, or production deployment is changed.

## Return plan

After test evidence is captured and reviewed, copy the final report and (if needed) corrected harness back to LIHUOAISYS, then remove this temporary public mirror in a separately reviewed cleanup step.



## Verified run

- Run: [50647328054](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50647328054) — SUCCESS.
- Run commit: `34b4a27a7b4f086248b0e7583f020f4879dc74d2`.
- Python 3.12.16; PyMerkle 7.0.0; cachetools 7.2.1.
- RFC reference suite: 22/22 PASS.
- Root comparison: 40/40 PASS.
- Inclusion cross-verification: 820/820 PASS.
- PyMerkle consistency proof to RFC verifier: 780/780 PASS.
- RFC proof to PyMerkle verifier: 419 layouts had enough proof material and passed; 361 layouts were incompatible at proof-node granularity and were not mislabeled as implementation failures.
- Tampered inclusion and consistency rejection: PASS.

This is a differential interoperability result, not a security audit or production approval. The mirrored files remain isolated on this test branch pending evidence return and a separate cleanup decision.
