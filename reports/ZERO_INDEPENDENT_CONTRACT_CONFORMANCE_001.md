# ZERO｜LH-N-130 Independent Contract Conformance 001

**Status:** TEST PACKAGE AUTHORED / RUNNERS PENDING  
**Role:** V0.1 ↔ V0.2 contract conformance  
**Target:** LIHUOAISYS PR #186 exact source  
**Environment:** LIHUO-LOCALITY-001  
**Branch:** zero/independent-contract-conformance-001-20261220

## 1. Exact source identity

Official source branch: `rana/cognitive-port-cultivation-input-truthiness-20261220`  
Official source commit: `e6923b36fae1fefb66c11cd8155584b04d4e2fc8`

| File | Required Git blob |
|---|---|
| `cognitive_port.py` | `ddd15c82efb4b4cabcbbc3766face8ddf1180690` |
| `test_cognitive_port.py` | `3bb0af609663c14db211d45ae372ea2d0b7e4c9d` |
| `cognitive_resource.schema.json` | `e4d38d61163fb160acb7195a52ed693d86a7a235` |
| `requirements-dev.txt` | `a2066096ac21fb1b2ef77e1222a247bc1472e765` |

The four source files were retrieved independently from the named official branch through the repository read interface. The source API returned the four expected Git blob IDs before each file was staged in this test-only repository. The workflow recomputes Git blob SHA-1 for each staged file before running tests; any identity mismatch stops execution. The workflow does not clone or write to the official repository.

## 2. Contract comparison basis

- DI022: A-001–A-015 candidate acceptance traceability.
- DI028: CHAT ONLY and synthetic-only scope; no real Actor/source read, persistent product storage, Host or external anchor.
- DI029: corrected A-010-S / A-010-R split, A-011 partial status, and prototype-only boundaries.
- DI030: fixture-only lookup semantics; real, unknown and external refs must be rejected before dereference; no general resolver.

These are design candidates and scope clarifications, not adopted V0.2 implementation. This report tests what the pinned V0.1 source actually contains; absence of a V0.2 implementation is not recorded as a security vulnerability.

## 3. Initial source-level observations (pre-run; not runner results)

1. Root schema uses `oneOf` for MethodDescriptor, EquipmentDescriptor and GrantSnapshot.
2. MethodDescriptor requires `validation_state`, `validation_evidence`, `access_policy_ref` and `sharing_scope`.
3. EquipmentDescriptor requires `access_policy_ref` and `availability`.
4. Nested objects such as Method `required_inputs`, `procedure_contract`, `output_contract`, `preconditions` and `applicability` do not declare `additionalProperties: false`; absent that keyword, JSON Schema permits additional properties.
5. Equipment `availability` explicitly permits additional properties.
6. Provenance is embedded under MethodDescriptor. It is not a separate ProvenanceClaim with explicit `UNVERIFIED_CLAIM` status.
7. No LocalValidationResult, DescriptorVersionEnvelope, PrivateEvidenceManifest or V0.1→V0.2 migration schema is defined in the four-file source set.
8. The module docstring and grant evaluator describe local explicit grant snapshots, not a grant authority. No source resolver entrypoint is present in the module's top-level function set.

## 4. A-001–A-015 initial classification

| ID | Initial status | Reason |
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
| A-012 | PARTIAL | V0.1 validation and resource guards exist; this test does not promote existing E2 to E3 or full A-012 acceptance. |
| A-013 | NOT IMPLEMENTED | No disposable package withdrawal/event-history implementation in pinned source. |
| A-014 | MATCH (STATIC SCOPE ONLY) | Pinned module documents local-only behavior and no Host/source integration; not a deployment proof. |
| A-015 | PENDING | This branch creates independent evidence; final status depends on successful exact-source dual-runner execution and artifact review. |

Statuses above are preliminary source inspection. The final report will update them only from observed Runner output and exact-source verification.

## 5. Independent tests

- Official V0.1 unittest suite, executed against the verified source mirror.
- Independent schema structure and field-separation checks.
- Descriptor/GrantSnapshot variant separation check.
- Nested additionalProperties checks.
- Provenance, ValidationResult, VersionEnvelope, EvidenceManifest and migration-type presence checks.
- Static resolver-entrypoint check.
- Ubuntu 22.04 and Ubuntu 24.04, Python 3.12.16.

## 6. Evidence policy

- No source changes to LIHOUAISYS.
- No edits to PR #186 or official branches.
- No merge, Core integration, Host binding, external source access or live side effects.
- Workflow identity failure means NO TEST EXECUTION.
- Test failure is reported as observed; it is not silently converted to NOT IMPLEMENTED or vice versa.
- A green probe confirms only the probe's assertion, not V0.2 acceptance.

## 7. Current result

**Initial Runner attempt: RUNNER SETUP FAILURE / NO TEST EXECUTION.** Ubuntu 22.04 could not anonymously clone the official repository (authentication prompt unavailable). This was an environment/source-fetch failure, not a program failure. The workflow was corrected to use the independently retrieved, exact-blob staged source mirror and local Git blob verification. The corrected dual-run execution remains pending. This document is not a completed test report.
