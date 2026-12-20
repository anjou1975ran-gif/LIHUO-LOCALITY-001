# F22｜Exact-Source Identity Drift & Evidence Reclassification

**Status:** CRITICAL EVIDENCE CORRECTION / SOURCE IDENTITY MISMATCH VERIFIED  
**Official source branch:** `LIHUOAISYS:rana/cognitive-port-contract-20261220`  
**Official source branch HEAD:** `a1c076a952acb8569392b15ebcb009a6ba28d23d`  
**Mirror branch examined:** `LIHUO-LOCALITY-001:e3/f21-blueprint-requirement-trace-20261220`

## 1. Finding

The F08–F20 workflows were described as verifying the Frozen Source four-blob identity. A fresh direct read of the official source branch shows that claim is incorrect.

The workflow manifest compared the checked-out mirror branch's own `HEAD:<path>` blobs against hard-coded hashes. It did not fetch or compare the official LIHUOAISYS source branch during the run.

## 2. Four-blob comparison

| File | Official LIHUOAISYS source | Local mirror | Exact match |
|---|---|---|---|
| `cognitive_port.py` | `9d2bb20d978d7375fd58a012930264e0bd6b45e2` | `948d2c1d7aa6acf74bd587593e6171fc5ae81549` | NO |
| `test_cognitive_port.py` | `affa907420af41439618a694f530b8e78df533c6` | `c5e491b9ca0f6d664e9c5c66606ed6c305d6e773` | NO |
| `cognitive_resource.schema.json` | `2d47c5f19cc39cf15bccd7ce8f12a1a8666fd648` | `e4d38d61163fb160acb7195a52ed693d86a7a235` | NO |
| `requirements-dev.txt` | `a2066096ac21fb1b2ef77e1222a247bc1472e765` | `a2066096ac21fb1b2ef77e1222a247bc1472e765` | YES |

Only 1/4 blobs matches.

Additional structural evidence:
- Official source test file contains 30 test methods; mirror test file contains 78.
- Official source `cognitive_port.py` does not contain `compute_integrity_ref` or `json.dumps` canonicalization logic.
- Mirror `cognitive_port.py` does contain `compute_integrity_ref` and canonicalization code.
- Official source schema defines `MethodDescriptor.integrity_ref` as `NonEmptyString`; mirror schema uses a different SHA-256-specific IntegrityRef definition.
- Official source code validates `integrity_ref` as non-empty text; it does not compute or verify the referenced content digest.

## 3. Corrected evidence classification

| Research increment | Previous claim | Correct status |
|---|---|---|
| F08–F15 | Frozen Source-compatible canonicalizer | Tests executed against a divergent mirror implementation; source compatibility NOT ESTABLISHED |
| F16–F18 | RANA source numeric / cross-language digest behavior | Findings apply to the mirror implementation only; not attributable to official source |
| F17 | Official V0.1 SHA-256 IntegrityRef schema | Incorrect; official source schema uses NonEmptyString |
| F19 | Official V0.1 lacks canonicalization profile for its SHA-256 digest | Overstated; official prototype does not implement a digest algorithm, and contract permits digest or trusted artifact reference |
| F20 | Automated exact-source fixture population audit | CI used mirror fixtures; manual readback of official source test fixture shows method fixture has no numeric leaves and equipment fixture has only integer concurrency=1 |
| F21 | Python-specific canonicalization is a current RANA blueprint concern | Reclassify as a future design question only if/when canonical content digest verification is introduced |

The F08–F20 GitHub Actions runs did execute the code checked out in LIHUO-LOCALITY-001. Their runtime/test results remain real for that mirror code. What is withdrawn is the claim that those files were exact copies of the current official source.

## 4. Actual official source state

The official Cognitive Port source branch currently contains:
- descriptor validation;
- catalog validation;
- grant-snapshot evaluation;
- discovery/read/selection boundaries;
- a textual `integrity_ref` field check.

It does not currently contain a canonical JSON serialization or content digest verification function.

The engineering contract describes `integrity_ref` as an immutable content digest **or trusted artifact reference**. The current prototype's non-empty string validation does not establish either that the referenced artifact is trusted or that a digest matches its content. That remains a separate contract/implementation boundary, not something F08 proved.

## 5. Required correction

1. Preserve the old F08–F21 comments as historical records; do not delete them.
2. Append an explicit correction to Issue #161 and Issue #162.
3. Reclassify the LIHUO-LOCALITY-001 F08–F21 branches as research on a divergent mirror variant, not exact-source validation.
4. Before any future source claim, retrieve the four official blobs at the exact source branch head and compare them directly; the test workflow must fail if the source repository/branch/blob identity differs.
5. Do not modify the official LIHUOAISYS source, schema, PR or deployment state without a separate authorized engineering action.

## 6. Final status

**EXACT-SOURCE IDENTITY: FAIL (1/4 MATCH).**  
**F08–F20 source-level conclusions: WITHDRAWN / RECLASSIFIED.**  
**Mirror implementation experiments: RETAINED AS NON-AUTHORITATIVE RESEARCH.**  
**Official source: UNMODIFIED. No PR, merge, acceptance or deployment claim.**
