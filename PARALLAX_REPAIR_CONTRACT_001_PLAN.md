# PARALLAX｜RANA Repair Contract V0.1 Adversarial Test 001

**Seat:** LH-N-120｜PARALLAX  
**Status:** TEST PLAN / RUNNER EVIDENCE PENDING  
**PR:** #96  
**Contract source:** LIHUOAISYS Issue #161 comment 7882887132

## Frozen Source manifests

### PR #185 — canonical string budget increment
- Branch: `rana/cognitive-port-canonical-string-budget-20261220`
- Module: `948d2c1d7aa6acf74bd587593e6171fc5ae81549`
- Official tests: `c5e491b9ca0f6d664e9c5c66606ed6c305d6e773`
- Schema: `e4d38d61163fb160acb7195a52ed693d86a7a235`
- Requirements: `a2066096ac21fb1b2ef77e1222a247bc1472e765`

### PR #186 — cultivation input truthiness guard increment
- Branch: `rana/cognitive-port-cultivation-input-truthiness-20261220`
- Module: `ddd15c82efb4b4cabcbbc3766face8ddf1180690`
- Official tests: `3bb0af609663c14db211d45ae372ea2d0b7e4c9d`
- Schema: `e4d38d61163fb160acb7195a52ed693d86a7a235`
- Requirements: `a2066096ac21fb1b2ef77e1222a247bc1472e765`

These are two distinct source snapshots, not one merged pseudo-baseline. Both are copied byte-for-byte into this independent test PR and checked with Git blob hashes before execution.

## Independent attack angles

- F01: deterministic nested-object mutation after tree validation and before JSON serialization/hash.
- F02: AST ordering plus traced allocation for root shallow-copy before node-budget rejection.
- F03: large exact integers that do not consume the string-character budget but expand during JSON serialization.
- G3: wide-key sorting and absence of an explicit canonical output byte cap.
- G6: full unexpected-key set/sort/join diagnostic amplification.
- G1/G2: source-level absence of bytes ingress/parser API; default stdlib duplicate-key behavior shown only as a reference hazard, not attributed to the product.
- G5: exact built-in type gates against dict/list/string subclasses.
- Adjacent inputs: lone surrogate and non-finite float rejection stage.

## Evidence method

Ubuntu 22.04 and 24.04, Python 3.12.16. Each runner verifies all eight source blobs, compiles both source snapshots, executes each snapshot's official unittest suite and the PARALLAX probes, then verifies source SHA-256 identities are unchanged and uploads logs/artifacts.

No official source is modified. No Host, network, Core integration, deployment, merge or third-party side effect is invoked.
