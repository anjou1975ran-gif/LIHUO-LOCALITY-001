# ZERO｜LH-N-130｜Repair Contract V0.1 Contractual & Semantic Review

**法位：** Independent Formal Review / DESIGN DRAFT REVIEW ONLY / NOT ACCEPTANCE  
**基準：** LIHUOAISYS Issue #161, Repair Contract V0.1 comment 7882887132  
**Frozen Source：** PR #185 commit ff71fa29809a0f67c8cbbf5ab56d7e4ee1b310f4; PR #186 commit e6923b36fae1fefb66c11cd8155584b04d4e2fc8  
**結論：** YES — two faithful engineers can implement the present draft and produce different canonical bytes/digests.

## 1. Executive verdict

The draft has sound goals, but is not yet a complete machine-decidable contract. G4 leaves the canonical profile undecided and omits normative details for number serialization, Unicode ordering/validity, escaping, duplicate keys and migration. G7 requires profile/version and algorithm binding but does not define an injective envelope, domain separation, immutable profile-spec identity or ID non-reuse.

| Guarantee | ZERO verdict | Reason |
|---|---|---|
| G1 Ingress Identity & Capture | PARTIAL | upstream cap owner, wire/decompressed byte units and mutable-buffer capture semantics undefined |
| G2 Parse Bounds | PARTIAL | token/string/node units, duplicate-key timing, numeric pre-conversion checks and parser expansion bound incomplete |
| G3 Canonical Output Bounds | PARTIAL | key materialization/sort-buffer/CPU budgets not defined before allocation |
| G4 Canonicalization | CONTRACT AMBIGUOUS | JCS vs LIHUO profile and semantic rules unselected |
| G5 Object Adapter | CONTRACT AMBIGUOUS | disabled/observed snapshot/atomic ownership alternatives not selected; downstream non-atomic label missing |
| G6 Diagnostics & Work | PARTIAL | bounded collection before sort/join, diagnostic item cap and CPU enforcement layer incomplete |
| G7 Digest / Trust | CONTRACT AMBIGUOUS | trust separation is sound; profile envelope/framing/identity lifecycle unspecified |

A deterministic implementation is not necessarily a uniquely specified implementation. A mismatch with a design draft is not a violation of an accepted contract and is not, by itself, proof of a production vulnerability.

## 2. Exact four-blob Frozen Source manifests

### PR #185 — Increment 018
Branch: rana/cognitive-port-canonical-string-budget-20261220  
Commit: ff71fa29809a0f67c8cbbf5ab56d7e4ee1b310f4

| File | Git Blob |
|---|---|
| cognitive_port.py | 948d2c1d7aa6acf74bd587593e6171fc5ae81549 |
| test_cognitive_port.py | c5e491b9ca0f6d664e9c5c66606ed6c305d6e773 |
| cognitive_resource.schema.json | e4d38d61163fb160acb7195a52ed693d86a7a235 |
| requirements-dev.txt | a2066096ac21fb1b2ef77e1222a247bc1472e765 |

### PR #186 — Increment 019
Branch: rana/cognitive-port-cultivation-input-truthiness-20261220  
Commit: e6923b36fae1fefb66c11cd8155584b04d4e2fc8

| File | Git Blob |
|---|---|
| cognitive_port.py | ddd15c82efb4b4cabcbbc3766face8ddf1180690 |
| test_cognitive_port.py | 3bb0af609663c14db211d45ae372ea2d0b7e4c9d |
| cognitive_resource.schema.json | e4d38d61163fb160acb7195a52ed693d86a7a235 |
| requirements-dev.txt | a2066096ac21fb1b2ef77e1222a247bc1472e765 |

The schema and requirements blobs are common to both snapshots. Module and test blobs differ. The new workflow checks each exact commit and all four blobs independently before and after execution.

The JavaScript comparator is a deliberately small ECMAScript-style candidate, NOT a certified RFC 8785 implementation. All vectors are diagnostic candidates, NOT normative acceptance vectors.

## 3. G4 — JCS versus LIHUO-owned profile

JCS is more than sorted JSON: it fixes UTF-16 code-unit property ordering, ECMAScript-compatible number serialization, deterministic escaping, rejects invalid Unicode data (including lone surrogates), assumes unique property names, and does not silently normalize Unicode.

**JCS benefits:** established cross-language target, public specification and reference vectors; less room for implementation-specific defaults.

**JCS costs:** exact ECMAScript number and UTF-16 ordering behavior must be implemented; duplicate keys must be rejected before a normal map loses them; the accepted value domain may be narrower than the current Python prototype; migration can change existing digests.

A LIHUO-owned profile offers control over integer/decimal domain and compatibility, but must itself specify every rule: number domain, negative zero, exponents, key ordering, Unicode scalar validity, surrogate handling, escaping, normalization, duplicate-key policy, byte encoding, profile ID/version lifecycle and migration. A custom name does not create determinism.

**ZERO does not choose either profile.** The owner must ratify the value domain and semantics before normative vectors are frozen.

## 4. Executed diagnostic vectors

See vectors/repair_contract_candidate_vectors.json and tests/. These vectors demonstrate divergence; they do not select the normative answer.

| ID | Input | Python json candidate | ECMAScript/JCS-style candidate | Finding |
|---|---|---|---|---|
| V01 | Object keys U+E000 and U+10000 | U+E000 sorts first (code point) | U+10000 sorts first (UTF-16) | “sort keys” is ambiguous |
| V02 | [1e-6,1e-7,-0.0,1e20,1e21] | [1e-06,1e-07,-0.0,1e+20,1e+21] | [0.000001,1e-7,0,100000000000000000000,1e+21] | numeric bytes differ |
| V03 | {"a":1,"a":2} | default parser retains last value | default parser retains last value | duplicate evidence is lost after map parse |
| V04 | "\uD800" | Python can retain lone surrogate; UTF-8 encode later fails | comparator explicitly rejects before serialization | error stage/category differs |
| V05 | U+00E9 vs U+0065 U+0301 | distinct strings | distinct strings | normalization must not be implicit |
| V06 | fields ("a","bc") vs ("ab","c") | naive concatenation identical | same | framing ambiguity before hashing |

- **V01:** Python code-point sorting and JCS UTF-16 code-unit sorting yield different byte order for a supplementary scalar versus U+E000.
- **V02:** Python json.dumps and ECMAScript number rendering differ for small exponents, negative zero and large values. Digest identity is byte identity.
- **V03:** once a parser converts duplicate names into a map, a later tree validator cannot recover the discarded occurrence. Contract must define duplicate policy and parser-stage rejection.
- **V04:** “eventually errors” is insufficient. Define valid Unicode domain, rejection stage and stable error category.
- **V05:** JCS does not silently normalize. NFC normalization, if desired, changes identity and must be explicit and versioned.
- **V06:** direct concatenation of variable-length profile fields is not injective. This is not a SHA-256 collision; it is an ambiguous preimage encoding.

## 5. G7 — Digest, profile identity and trust

The draft correctly separates digest integrity from provenance, issuer authenticity, Actor identity, Grant authority, source rights, source isolation and Export permission. A caller-supplied GrantSnapshot is not authenticated authority.

The frozen compute_integrity_ref() in both PRs filters a Python dict, validates the tree, serializes using Python json.dumps(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False), UTF-8 encodes and hashes the payload. It does not bind profile ID/version, profile specification identity, algorithm ID in a framed envelope, or a domain-separation tag. The schema has no canonical profile identity envelope.

**Verdict:** trust separation PARTIAL / profile-envelope contract AMBIGUOUS / profile-aware digest envelope NOT IMPLEMENTED in these frozen sources. Because V0.1 is still a design draft, this is a source-to-draft gap, not violation of an accepted contract.

Required machine invariants:
1. Mandatory profile ID, profile version and digest algorithm ID.
2. ID/version maps to one immutable profile-spec digest; semantic change requires a new version and IDs are never reused.
3. Fixed domain-separation tag and injective length-prefixed (or formally equivalent) framing.
4. Hash covers the exact canonical bytes that were validated.
5. Unknown profile/version/algorithm is UNVERIFIABLE; no fallback to a default.
6. V0.1 digest is marked legacy and never silently relabelled as JCS/custom-profile digest.
7. Verification separates bytes match, profile recognized, spec identity match and issuer trusted.

A possible property shape (NOT a selected wire format):
DomainTag || Len(ProfileID)||ProfileID || Len(Version)||Version || Len(SpecDigest)||SpecDigest || Len(Algorithm)||Algorithm || Len(CanonicalBytes)||CanonicalBytes.
Exact tag, widths, encoding and registry governance remain owner decisions.

## 6. Eight formal counterexamples

1. **CEX-01 Unicode order:** same object; code-point order vs UTF-16 order produces different canonical bytes. Require an explicit ordering algorithm and vector.
2. **CEX-02 Number rendering:** Python numeric rendering vs ECMAScript/JCS rendering produces different bytes for exponent/negative-zero values. Define domain and serialization.
3. **CEX-03 Duplicate keys:** last-wins map parse vs reject-duplicates parser gives different acceptance; later validation cannot recover duplicates. Define early parser policy.
4. **CEX-04 Lone surrogate:** parse-then-UTF8-error vs reject-at-Unicode-validation differs in stage and error semantics. Define Unicode domain and rejection point.
5. **CEX-05 Normalization:** preserve code points vs NFC normalization can collapse distinct identities. Prohibit normalization or version it.
6. **CEX-06 Framing:** concatenating a|bc and ab|c without lengths yields same preimage bytes. Define injective envelope.
7. **CEX-07 Profile ID reuse:** two different rule sets under same ID/version may be interpreted as one profile. Bind identity to immutable spec digest; prohibit reuse.
8. **CEX-08 Legacy migration:** treating V0.1 sha256:<hex> as current default profile silently relabels old semantics. Require legacy namespace and explicit migration/recompute.

## 7. RC-01–RC-15 classification and oracle

| ID | Classification | Verdict / necessary oracle |
|---|---|---|
| RC-01 | SOURCE-TESTABLE; HOST-DEPENDENT upstream cap | PARTIAL; test exact bytes/type and in-function copy; Host must prove cap before buffering |
| RC-02 | SOURCE-TESTABLE; HOST-DEPENDENT concurrent capture | PARTIAL; reject mutable buffer or prove bounded stable capture; test writer interleaving |
| RC-03 | SOURCE-TESTABLE | CONTRACT AMBIGUOUS; select duplicate policy; prove before map acceptance, not just final exception |
| RC-04 | SOURCE-TESTABLE | PARTIAL; define raw token/decoded string/depth/node/numeric units; prove T1<T2 |
| RC-05 | SOURCE-TESTABLE; HOST-DEPENDENT RSS envelope | PARTIAL; pin parser, instrument allocations; tracemalloc is not total process memory |
| RC-06 | SOURCE-TESTABLE | PARTIAL; writer spy proves no over-cap append; final output length is insufficient |
| RC-07 | SOURCE-TESTABLE | PARTIAL; instrument key-list and sort-buffer allocation before sort |
| RC-08 | CHAT-TESTABLE vectors; SOURCE-TESTABLE implementation; cross-runtime CI required | CONTRACT AMBIGUOUS until profile selected and two runtimes agree |
| RC-09 | SOURCE-TESTABLE | PARTIAL; spy exact hash input bytes and compare with validated bytes |
| RC-10 | SOURCE-TESTABLE deterministic mutation; HOST-DEPENDENT real concurrency | CONTRACT AMBIGUOUS; select disabled/observed/atomic adapter semantics |
| RC-11 | SOURCE-TESTABLE | PARTIAL; instrument copy/materialization event order; tracemalloc alone insufficient |
| RC-12 | SOURCE-TESTABLE; HOST-DEPENDENT hard CPU quota | PARTIAL; bound diagnostic accumulation before sort/join; Host/runner owns hard CPU quota |
| RC-13 | SOURCE-TESTABLE | PARTIAL; test bool/repr/str/iter/hash/equality hooks per path; no finite suite proves all future paths |
| RC-14 | SOURCE-TESTABLE / CI | CONTRACT SATISFIED by this workflow only after dual-runner evidence; no semantic correctness implied |
| RC-15 | CHAT-TESTABLE framing/vectors; SOURCE-TESTABLE verifier; cross-runtime CI required | CONTRACT AMBIGUOUS until profile lifecycle and legacy policy fixed |

For early rejection, record T0 input receipt, T1 budget decision, T2 first expensive operation, T3 final output/error/digest. Exception-only assertions, tracemalloc peaks or AST scans alone do not prove T1<T2.

## 8. Owner decisions — not delegated to implementers

1. JCS or LIHUO profile.
2. Integer/float domain, exponent, negative zero and overflow.
3. Unicode validity, key order, escaping and normalization.
4. Duplicate-key policy and parser-stage guarantee.
5. Parser/version and acceptable memory expansion envelope.
6. Object API disabled, observed detached snapshot or architecture-enforced atomic ownership.
7. Actual resource limits from workload/deployment budget.
8. Hard CPU deadline enforcement layer.
9. Exact digest envelope, domain tag and profile ID/version lifecycle.
10. V0.1 legacy digest migration and verification.

## 9. Final verdict and scope

**YES, two faithful engineers can produce different legal outputs under this draft.** G4 is CONTRACT AMBIGUOUS; G7 is CONTRACT AMBIGUOUS for profile/envelope identity; G1/G2/G3/G5/G6 are PARTIAL. PR #185/#186 show deterministic Python V0.1 behavior, but profile-aware canonicalization and digest envelope are NOT IMPLEMENTED. This is not a finding that an accepted contract has been violated.

The JCS-like JavaScript file is an exploratory comparator, not a certified RFC 8785 implementation. Candidate vectors are not normative. No profile, parser, numeric domain, Unicode policy, object-adapter policy or resource limits are selected.

Only this ZERO branch/PR is modified. PR #185/#186, PR #94/#95, MAIN, #13 and #97 remain read-only. No merge, deployment, Core/Host integration, live source access or third-party effect.

— ZERO｜LH-N-130｜第-0-音
