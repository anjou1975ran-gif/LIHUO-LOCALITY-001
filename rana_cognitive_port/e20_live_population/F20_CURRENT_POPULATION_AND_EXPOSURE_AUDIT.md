# F20｜Current Descriptor Population & Practical Exposure Audit

**Status:** SCOPE AUDIT / FIXTURE-ONLY NUMERIC OBSERVATION / NO PRODUCT CHANGE  
**Source branch:** `LIHUOAISYS:rana/cognitive-port-contract-20261220`  
**Mirror branch:** `e3/f20-live-population-scope-20261220`

## 1. Question

Do F16–F18 demonstrate an already occurring production-data digest collision, or do they demonstrate a latent property of the current prototype contract?

## 2. Source authority and maturity

The Cognitive Port source branch README and Increment 001 report identify the work as an isolated prototype / exact-source test mirror. The implementation report states:
- Increment 002 exact-source E2 execution passed for the pinned four blobs.
- E3 independent review remained pending.
- The prototype was not accepted or integrated.
- Grant snapshots are fixtures, not live grant authority.
- It does not establish production readiness or deployment.

The engineering contract describes the first target as a portable, inspectable cognitive-resource contract, not a production runtime.

## 3. Descriptor population observed

The source branch's `理火工程部/RANA/A-NH-CLEAN/` tree contains the cognitive-resource schema and source/test files, but the path inventory did not identify a separate production MethodDescriptor or EquipmentDescriptor catalog.

The current explicit method/equipment examples inspected are the synthetic fixture constructors in `test_cognitive_port.py`:
- Method fixture: `math.formal@1.0.0`; applicability contains a string tag list and no numeric leaf values.
- Equipment fixture: `lean@4.0`; capacity contains only `concurrency: 1` (a Python integer).
- These are test fixtures, not a production resource catalog.

This is a bounded path/fixture audit, not proof that no descriptor-like object exists anywhere in every historical or external repository.

## 4. F20 automated fixture check

The F20 test imports the current fixture factories and recursively inventories numeric leaves:
- Method fixture: 0 numeric leaf values.
- Equipment fixture: 1 numeric leaf value, `capacity.concurrency = 1`, type `int`.
- No float-valued fixture leaf was found.

The schema-level risk remains: several nested MethodDescriptor and EquipmentDescriptor properties are open objects and can accept future floating-point values. F17 demonstrated that `applicability.threshold` can contain a float and that distinct decimal tokens may collapse after binary64 parsing.

## 5. Revised risk classification

| Question | Evidence-based status |
|---|---|
| Can Python binary64 parsing collapse distinct decimal tokens? | VERIFIED |
| Can current schema accept such a value in an open nested object? | VERIFIED |
| Does current inspected synthetic fixture data contain a float? | NO |
| Is a production resource catalog already using these descriptors? | NOT ESTABLISHED |
| Is cross-language verification a current deployment requirement? | NOT ESTABLISHED |
| Is current prototype accepted / integrated / deployed? | NO, according to its source maturity record |

Therefore F16–F18 establish a real semantic and interoperability property of the prototype, but do **not** establish an observed production incident or an immediate need to migrate the current source.

## 6. Practical conclusion

The correct status is **LATENT CONTRACT / FUTURE INTEROPERABILITY RISK**, not a production defect.

No schema constraint should be tightened and no canonicalization algorithm should be replaced solely on the basis of the synthetic fixture. First establish whether:
1. Cognitive Port will be consumed by non-Python runtimes;
2. resource descriptors will carry fractional/exponent numeric values;
3. integrity verification must be stable across independent language implementations;
4. V0.1 compatibility and historical digest verification must be preserved.

If those requirements are absent, documenting the Python-specific algorithm may be sufficient for the prototype. If any are present, the versioned algorithm decision in F19 becomes a real prerequisite before wider adoption.

## 7. Decision status

No policy chosen. No source, schema, fixture, or production system changed. No migration performed.
