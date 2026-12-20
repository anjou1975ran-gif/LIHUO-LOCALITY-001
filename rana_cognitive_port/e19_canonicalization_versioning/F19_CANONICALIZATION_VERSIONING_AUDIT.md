# F19｜Canonicalization Algorithm Identity & Schema Evolution Audit

**Status:** RESEARCH MEMO / NO POLICY ADOPTED  
**Branch:** `e3/f19-canonicalization-versioning-20261220`  
**Scope:** Frozen Source four-blob baseline + Cognitive Resource Schema V0.1 + F08 reference  
**Non-goals:** No source/schema mutation, no PR, no deployment, no digest migration.

## 1. Question

Can a consumer determine which canonicalization algorithm produced a descriptor's `integrity_ref` using the current V0.1 descriptor and schema alone?

## 2. Observed current contract

Frozen Source `compute_integrity_ref` currently:

1. Requires an exact built-in top-level dict.
2. Excludes the top-level `integrity_ref` property.
3. Validates JSON-compatible Python values and bounded tree traversal.
4. Serializes with `json.dumps(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)`.
5. Encodes UTF-8 and computes SHA-256.

Schema V0.1 defines `IntegrityRef` only as a string matching `^sha256:[0-9a-f]{64}$`. It contains no canonicalization algorithm identifier.

The existing `version` property belongs to the MethodDescriptor resource. It is not a hash/canonicalization algorithm version.

MethodDescriptor and EquipmentDescriptor reject unknown top-level properties (`additionalProperties: false`). Therefore an unrecognized `canonicalization` field cannot simply be added to V0.1 descriptors without a schema change.

## 3. Why the gap matters

F18 demonstrated that Python-specific serialization and ECMAScript/JCS serialization can produce different canonical bytes and digests for the same logical JSON input because of:

- number rendering (exponent notation, negative zero, large integer handling);
- property ordering (Python Unicode code-point ordering vs JCS UTF-16 code-unit ordering).

F16/F17 separately showed that the current parser/hash path uses Python binary64 semantics for JSON float tokens and that open nested schema objects can contain such values.

Therefore `sha256:<digest>` identifies the digest algorithm, but does not identify the canonicalization procedure that supplied the bytes to SHA-256.

## 4. Candidate contract designs — not adopted

### A. Explicit Python canonicalization profile

Define a stable algorithm identifier, e.g. `LIHUO-PYTHON-CANONICAL-JSON-V1`, with exact rules for:
- UTF-8 input and strict JSON grammar;
- duplicate keys and Unicode surrogate rejection;
- top-level `integrity_ref` exclusion;
- Python numeric types and binary64 behavior;
- object-key ordering;
- escaping and float/integer serialization;
- all input, depth, node, string, numeric and output budgets.

Advantages: preserves Frozen Source semantics and existing digests.

Costs: Python-specific interoperability; consumers in other languages need a faithful implementation of this profile, not merely their native JSON serializer.

### B. RFC 8785 / JCS profile

Define an explicit `RFC8785-JCS` profile and use its number serialization, UTF-16 property sorting and I-JSON constraints.

Advantages: published cross-language canonicalization rules and reference vectors.

Costs: it is not equivalent to the current Frozen Source serializer. Existing digests can change; arbitrary-precision Python integers and Python code-point key sorting require explicit compatibility handling. A migration and historical digest policy would be required.

Reference: https://www.rfc-editor.org/rfc/rfc8785.html

### C. Exact-decimal profile

Preserve JSON numeric decimal values rather than first reducing all fractional/exponent tokens to binary64. Specify canonical decimal grammar, exponent normalization, scale/range limits and integer policy.

Advantages: can preserve exact decimal distinctions where the application requires them.

Costs: a distinct canonicalization design; it cannot silently replace the current Python-object hash semantics.

## 5. Versioning options

1. **Schema V0.2 field:** introduce a required canonicalization profile identifier in the descriptor or an integrity metadata object. The identifier must be included in the hashed content or otherwise bound by a trusted outer envelope.
2. **Versioned digest reference:** introduce a new digest-reference syntax carrying both hash algorithm and canonicalization profile, while retaining V0.1 parsing for historical records.
3. **Versioned external envelope:** keep the descriptor body unchanged but bind its profile identifier and digest in a separately versioned, authenticated envelope. The envelope itself must be covered by the relevant trust mechanism.

A profile label stored outside the hashed/trusted content without binding is not sufficient; it could be changed independently of the digest.

## 6. Required migration controls if a new profile is selected

- Never reinterpret an existing V0.1 digest under a new algorithm.
- Preserve original descriptor bytes and old digest references as historical evidence where available.
- Recompute new-profile digests into a separately versioned field or record.
- Record old/new digest pairs and the exact migration tool/version.
- Test known vectors across Python, JavaScript and at least one independent implementation.
- Keep historical verification available for the lifetime of V0.1 records.
- Do not label a migration as verified until every in-scope record has a result, including failures and unavailable source bytes.

## 7. Current finding

The V0.1 schema and `integrity_ref` format do not identify the canonicalization algorithm. This is a real interoperability/versioning gap if consumers are expected to verify digests across language runtimes or future serializer implementations.

It is not evidence that the current Python implementation fails its Frozen Source compatibility objective.

## 8. Decision status

**No algorithm profile is selected. No V0.1 schema or Frozen Source changes are authorized by this research memo.**

Next useful research increment: quantify the exact V0.1 descriptor population that contains non-integer numeric values, and determine whether cross-language verification is an actual deployment requirement or merely a possible future use case.
