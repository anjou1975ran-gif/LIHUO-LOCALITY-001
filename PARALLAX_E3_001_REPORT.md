# PARALLAX E3 Independent Test 001

Status: TEST-ONLY / NO SOURCE MODIFICATION / NO ACCEPTANCE

Official source: LIHUOAISYS PR #186, branch `rana/cognitive-port-cultivation-input-truthiness-20261220`, head `e6923b36fae1fefb66c11cd8155584b04d4e2fc8`.

Four official source blobs are mirrored unchanged:
- cognitive_port.py: `ddd15c82efb4b4cabcbbc3766face8ddf1180690`
- test_cognitive_port.py: `3bb0af609663c14db211d45ae372ea2d0b7e4c9d`
- cognitive_resource.schema.json: `e4d38d61163fb160acb7195a52ed693d86a7a235`
- requirements-dev.txt: `a2066096ac21fb1b2ef77e1222a247bc1472e765`

Test scope:
- F01: deterministic interleaving at validation/serialization boundary, mutating a nested shared object after validation and before serialization.
- F02: measure whether top-level shallow-copy allocation occurs before node-budget rejection.
- Increment 019: hostile evidence list and reviewer truthiness, plus adjacent invalid evidence types.

Workflow: Ubuntu 22.04 and 24.04; Python 3.12.16; exact Git blob checks; SHA-256 before/after; raw logs and artifacts.

Interpretation: passing a characterization test means the behavior was reproduced; it does NOT mean the security property passed. Any F01/F02 reproduction is a FAIL for that security property. No official source, official PR, MAIN, Host, Core, or live side effect is modified.

## Executed results — Run 50594807853

Both GitHub-hosted runners completed successfully:
- Ubuntu 22.04 / Python 3.12.16: official suite 78/78 PASS; PARALLAX characterization 5/5 executed; SHA-256 before/after equality verified; artifact 17352964238.
- Ubuntu 24.04 / Python 3.12.16: official suite 78/78 PASS; PARALLAX characterization 5/5 executed; SHA-256 before/after equality verified; artifact 17352922861.
- Both runners verified all four Git blob IDs against the official PR #186 source manifest.
- Workflow/run: https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594807853

## Findings and interpretation

### PARALLAX-E3-F01 — CONFIRMED REPRODUCTION / SECURITY PROPERTY FAIL

The controlled interleaving test mutated a nested shared dictionary after _validate_canonical_json_tree() completed and immediately before json.dumps() serialized the shallow-copied outer dictionary. The modified 256-character payload was included in the resulting digest although the configured aggregate string limit was 16 characters. This establishes a deterministic validation/serialization TOCTOU window for nested mutable objects. The test uses a deterministic serialization-boundary interposition, not a claim that a real-world concurrent race was independently observed on the hosted runner. Exploitability in a concurrent caller depends on shared-reference access and scheduling.

### PARALLAX-E3-F02 — CONFIRMED REPRODUCTION / SECURITY PROPERTY FAIL

With MAX_CANONICAL_JSON_NODES=8, a 30,000-entry top-level dictionary was rejected by the node walker, but only after compute_integrity_ref() created its top-level shallow copy. tracemalloc measured 1,377,176 bytes peak traced allocation before rejection. The configured node budget therefore does not bound the initial top-level copy. The measurement is for this fixture and runtime, not a universal per-entry cost or a claim of unlimited allocation.

### Increment 019 hostile-input correction — PASS FOR TESTED CASES

- Exact-list validation rejected a list subclass with hostile __bool__ without executing that method.
- Reviewer validation rejected an arbitrary object with hostile __bool__ without executing that method.
- Adjacent tuple/string/set/int/bool evidence inputs failed closed.
- Official 78-test suite passed on both operating systems.

## Final PARALLAX verdict

OVERALL: FAIL for the tested security properties because F01 and F02 reproduced on both operating systems. Increment 019 truthiness hardening passed the tested cases. This is an E3 finding against the exact PR #186 snapshot, not an acceptance decision about the whole product. No source remediation was performed by this test seat. PR remains DRAFT / NOT MERGED; no acceptance, Core integration, Host binding, or deployment is claimed.