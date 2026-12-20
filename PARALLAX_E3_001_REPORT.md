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
