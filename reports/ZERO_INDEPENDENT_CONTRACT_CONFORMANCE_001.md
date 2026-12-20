# ZERO｜LH-N-130 Independent Contract Conformance 001

**Final status:** FAIL TO CONFORM TO V0.2 DESIGN CANDIDATE / V0.1 BASELINE REGRESSION PASS  
**Role:** V0.1 ↔ V0.2 contract conformance  
**Target:** LIHUOAISYS PR #186 exact source  
**Environment:** LIHUO-LOCALITY-001  
**Branch:** zero/independent-contract-conformance-001-20261220  
**Test PR:** https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/pull/93

## 1. Exact source identity

Official repository: `anjou1975ran-gif/LIHUOAISYS`  
Official branch: `rana/cognitive-port-cultivation-input-truthiness-20261220`  
Official commit: `e6923b36fae1fefb66c11cd8155584b04d4e2fc8`

| File | Verified Git blob |
|---|---|
| `理火工程部/RANA/A-NH-CLEAN/cognitive_port.py` | `ddd15c82efb4b4cabcbbc3766face8ddf1180690` |
| `理火工程部/RANA/A-NH-CLEAN/test_cognitive_port.py` | `3bb0af609663c14db211d45ae372ea2d0b7e4c9d` |
| `理火工程部/RANA/A-NH-CLEAN/cognitive_resource.schema.json` | `e4d38d61163fb160acb7195a52ed693d86a7a235` |
| `理火工程部/RANA/A-NH-CLEAN/requirements-dev.txt` | `a2066096ac21fb1b2ef77e1222a247bc1472e765` |

The four source files were retrieved independently from the named official branch through the repository read interface. Each source read returned the expected Git blob ID before the file was staged in this test-only repository. Both runners independently recomputed Git blob SHA-1 from the staged files and matched all four IDs before executing tests.

## 2. Runner evidence

Workflow: https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594780619

| Runner | Python | Official V0.1 suite | ZERO contract audit | Compile | Overall |
|---|---|---:|---:|---|---|
| Ubuntu 22.04 | 3.12.16 | 78/78 PASS | 16/16 PASS | PASS | SUCCESS |
| Ubuntu 24.04 | 3.12.16 | 78/78 PASS | 16/16 PASS | PASS | SUCCESS |

- Ubuntu 22.04 official suite: 0.147s; ZERO audit: 0.009s.
- Ubuntu 24.04 official suite: 0.103s; ZERO audit: 0.007s.
- Both jobs completed successfully.
- Ubuntu 22.04 artifact: https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594780619/artifacts/17353625079
- Ubuntu 24.04 artifact: https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594780619/artifacts/17352869545

### Runner setup failure retained

The initial run #50594700027 failed on both OSes before test execution because GitHub-hosted runners could not anonymously clone the official repository. No test ran in that attempt. This is recorded as RUNNER SETUP FAILURE / NO TEST EXECUTION, not as a source failure. The workflow was corrected to use the four independently retrieved exact-blob source files staged in the disposable mirror; the successful run above verifies all four staged Git blob identities before executing the tests.

## 3. Contract comparison basis

- DI022: A-001–A-015 candidate acceptance traceability.
- DI028: CHAT ONLY and synthetic-only scope; no real Actor/source read, persistent product storage, Host or external anchor.
- DI029: corrected A-010-S / A-010-R split, A-011 partial status, prototype-only boundaries.
- DI030: fixture-only lookup semantics; real, unknown and external refs must be rejected before dereference; no general resolver.

These are design candidates and scope clarifications, not adopted V0.2 implementation. Absence of a V0.2 implementation is not reported as a security vulnerability.

## 4. Verified structural findings

1. Root schema uses `oneOf` for MethodDescriptor, EquipmentDescriptor and GrantSnapshot: `/$defs` and `/oneOf`.
2. MethodDescriptor requires `validation_state`, `validation_evidence`, `access_policy_ref` and `sharing_scope`: `/$defs/MethodDescriptor/required`.
3. EquipmentDescriptor requires `access_policy_ref` and `availability`: `/$defs/EquipmentDescriptor/required`.
4. Method nested objects `required_inputs`, `procedure_contract`, `output_contract`, `preconditions` and `applicability` do not declare `additionalProperties: false`; absent that keyword, JSON Schema permits additional properties.
5. Equipment `availability` explicitly permits additional properties: `/$defs/EquipmentDescriptor/properties/availability`.
6. Provenance is embedded under MethodDescriptor. It is not a separate ProvenanceClaim with explicit `UNVERIFIED_CLAIM` status: `/$defs/Provenance`.
7. No LocalValidationResult, DescriptorVersionEnvelope, PrivateEvidenceManifest or V0.1→V0.2 migration schema is defined in the four-file source set.
8. The module docstring states it does not authenticate Actors, issue grants, access private memories, invoke methods/equipment, or perform network/Host side effects. Grant evaluation is explicitly described as a local snapshot evaluator, not a grant authority.
9. No source resolver entrypoint was found in the module's top-level function definitions. This is a static source observation only; it does not prove a future resolver is isolated.

## 5. A-001–A-015 final classification

| ID | Final status | Evidence / interpretation |
|---|---|---|
| A-001 | NOT IMPLEMENTED | No MethodDescriptorV02 schema in pinned source. |
| A-002 | NOT IMPLEMENTED | No EquipmentDescriptorV02 schema in pinned source. |
| A-003 | PARTIAL | V0.1 digest primitive exists; V0.2 VersionEnvelope/profile binding is absent. |
| A-004 | PARTIAL | Provenance fields exist but remain embedded; no separate UNVERIFIED_CLAIM object. |
| A-005 | NOT IMPLEMENTED | No LocalValidationResult type/schema distinct from attestation. |
| A-006 | NOT IMPLEMENTED | No V0.1 migration archive/report/adapter schema in pinned source. |
| A-007 | NOT IMPLEMENTED | No disposable package single-writer implementation in pinned source. |
| A-008 | NOT IMPLEMENTED | No package process-crash recovery implementation in pinned source. |
| A-009 | NOT IMPLEMENTED | No PrivateEvidenceManifest schema/implementation in pinned source. |
| A-010-S | NOT IMPLEMENTED | No fixture-only source resolver/allowlist implementation in pinned source. |
| A-010-R | NOT TESTABLE | Explicitly blocked/out of scope under CHAT ONLY. |
| A-011 | PARTIAL | PR #186 contains a local digest primitive; V0.2 profile and envelope are absent. |
| A-012 | PARTIAL | Existing V0.1 guards and the 78-test suite passed on both runners. This is not full A-012 acceptance and does not replace the separate E3 hostile-input/security reviews. |
| A-013 | NOT IMPLEMENTED | No disposable package withdrawal/event-history implementation in pinned source. |
| A-014 | MATCH (STATIC SCOPE ONLY) | Source documents local-only behavior and absence of Host/source integration; no deployment proof is implied. |
| A-015 | PARTIAL | Four exact source blobs, dual-runner execution, report and artifacts are established for this review. Overall acceptance of the full V0.2 packet remains pending. |

## 6. Final judgment

**Overall: FAIL TO CONFORM TO THE DI022–DI030 V0.2 DESIGN CANDIDATE AS AN IMPLEMENTED CONTRACT.**

Reason: the pinned source is V0.1. The V0.2 schema/package/migration/evidence-manifest/source-isolation components identified above are not implemented in the tested four-file source set. A-010-R remains out of scope. These are version and implementation gaps, not automatically security vulnerabilities.

**Separate positive result:** the exact pinned V0.1 source compiled and its existing 78-test suite passed on both required Ubuntu runners. ZERO's 16 structural contract-audit tests also passed on both runners. Those green test results confirm that the probes observed the documented V0.1 structure; they do not transform absent V0.2 features into PASS.

## 7. Evidence policy and boundaries

- No source changes to LIHUOAISYS.
- No edits to PR #186 or official branches.
- No merge, Core integration, Host binding, external source access or live side effects.
- Exact-source identity failure would mean NO TEST EXECUTION; it did not occur in the successful run.
- Test PASS means the test assertion executed successfully; it does not mean V0.2 acceptance.
- No other seat's report was used to determine this report's independent result.

**Review complete for this test increment.** Preserve the test PR and artifacts as independent evidence; no merge is requested.
