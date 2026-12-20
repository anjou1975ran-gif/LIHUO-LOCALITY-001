# F23｜Official Cognitive Port Integrity Reference Audit

**法位：PINNED OFFICIAL SOURCE SNAPSHOT / TWO-OS PASS / PROTOTYPE-ONLY**

## 1. Source identity

Official repository: `anjou1975ran-gif/LIHUOAISYS`  
Official branch: `rana/cognitive-port-contract-20261220`  
Official branch HEAD at direct source readback: `a1c076a952acb8569392b15ebcb009a6ba28d23d`

The four source files were fetched directly from that branch and mirrored byte-for-byte. The resulting mirror blob SHAs exactly match the official source snapshot:

| Source file | Blob SHA |
|---|---|
| cognitive_port.py | `9d2bb20d978d7375fd58a012930264e0bd6b45e2` |
| test_cognitive_port.py | `affa907420af41439618a694f530b8e78df533c6` |
| cognitive_resource.schema.json | `2d47c5f19cc39cf15bccd7ce8f12a1a8666fd648` |
| requirements-dev.txt | `a2066096ac21fb1b2ef77e1222a247bc1472e765` |

The hosted runner could not fetch the source repository unauthenticated (GitHub returned repository-not-found). Therefore CI verifies the mirror against the directly verified, pinned source-snapshot blob manifest; it does not claim live polling of the upstream branch. A future source branch movement requires direct source readback and deliberate manifest refresh.

## 2. Executed source evidence

- Mirror branch: `e3/f23-official-source-exact-mirror-20261220`
- Tested commit: `22fe9213fa0640a05fff1a1c3f9885444bbd89c1`
- Workflow: `E23 Official Cognitive Port Exact-Source Audit`
- Run: `50569488891` — SUCCESS
- Runners: Ubuntu 22.04 and Ubuntu 24.04
- Python: 3.12
- Four pinned source blobs: exact match on both runners
- Compile: PASS
- Official source regression: 30/30 PASS on both runners
- F23 integrity-reference audit: 4/4 PASS on both runners

Artifacts:
- Ubuntu 22.04: https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50569488891/artifacts/17342274324
- Ubuntu 24.04: https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50569488891/artifacts/17342438250
- Workflow: https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50569488891

## 3. Official source behavior verified

The official source test fixture `method()` supplies `integrity_ref = "sha256:abc"`. The official `validate_method_descriptor()` accepts this because it validates the field as non-empty text. The official Draft 2020-12 schema likewise references `NonEmptyString` for the method descriptor's `integrity_ref`.

The official `cognitive_port.py` does not contain:
- `compute_integrity_ref`;
- `canonical_sha256`;
- JSON canonical serialization;
- a content digest verifier or trusted artifact resolver.

The official EquipmentDescriptor schema and fixture do not currently define an `integrity_ref` field.

## 4. Interpretation

The Cognitive Port Engineering Contract V0.1 describes `integrity_ref` as an immutable content digest **or trusted artifact reference**. The current prototype only validates that the method field is non-empty text. It does not prove that a digest matches content or that an artifact reference resolves through a trusted registry.

This is a prototype boundary / unimplemented verification capability, not evidence of a SHA-256 collision or canonicalization bug in the official source. No canonicalization algorithm has been implemented in this source snapshot.

## 5. Correction linkage

This exact-source audit supersedes the earlier incorrect mirror-identity claims:
- F08–F20 tests were executed on a divergent local mirror variant and are not official-source validation.
- The official source has now been mirrored and executed separately.
- The historical F08–F20 run records remain preserved, but their source-level claims are withdrawn/reclassified.

## 6. Limits

This is a pinned source-snapshot test, not live upstream branch polling, independent E3 review, product acceptance, RanaCore integration or deployment. It does not authenticate grants, resolve artifact references, or perform live side effects.

**Conclusion:** Official Cognitive Port source snapshot identity was verified 4/4, and its current 30-test suite plus 4 focused integrity-reference tests passed on Ubuntu 22.04 and 24.04. The source remains unmodified; no PR, merge, acceptance or deployment is claimed.
