# PARALLAX_REPAIR_CONTRACT_REVIEW_001

**Seat:** LH-N-120｜烈焰妖瞳 PARALLAX  
**Task:** RANA Repair Contract V0.1 — Independent Adversarial Testing  
**Status:** EXECUTED / FINDINGS RECORDED / NO SECURITY ACCEPTANCE  
**Delivery:** LIHUO-LOCALITY-001 PR #96 (OPEN / DRAFT / NOT MERGED)  
**Contract baseline:** LIHUOAISYS Issue #161 comment 7882887132  
**Chief CR pre-review:** Issue #161 comment 7882932884  
**Scope:** G1, G2, G3, G5, G6; attack-surface cross-checks of G4/G7; CR-01–CR-08 and CR-09 definition status.

---

## 0. Executive result

**Independent judgment: FAIL for the current object-based canonicalization path; INCOMPLETE / NOT ACCEPTED for Repair Contract V0.1 as an implementation contract.**

This is not a claim of remotely exploitable DoS. The tests prove source-level invariant failures and bounded-fixture resource amplification against the exact PR #185 and PR #186 snapshots. Upstream reachability, Host request limits, concurrent production load, and deployment controls remain UNKNOWN / HOST-DEPENDENT.

### Confirmed and reproduced

| Finding | Result | Exact evidence |
|---|---|---|
| F01 — validation / serialization TOCTOU | **CONFIRMED / REPRODUCED** | Deterministic interleaving mutates nested string after validation and before \`json.dumps\`; the function returns SHA-256 for the mutated 256-character value although validation ran with a 16-character aggregate budget. |
| F02 — allocation before node budget | **CONFIRMED / REPRODUCED** | Source order places the top-level shallow copy before \`_validate_canonical_json_tree\`; 20,000-root fixture is rejected at node budget only after the proportional copy. |
| F03 — integer serialization outside string budget | **CONFIRMED / REPRODUCED** | 1,000 fields × one 4,200-digit integer produce 4,209,001 canonical JSON characters while the string-character budget remains below its limit. |
| G3 — key sorting / canonical output bound | **DESIGN GAP / SOURCE OBSERVED** | 4,000-member object with 360,000 key characters is sorted and serialized; no declared canonical output-byte or sort-buffer budget exists in the frozen module. |
| G6 — diagnostic amplification | **CONFIRMED / REPRODUCED** | 3,000 exact-string unknown keys produce a 375,020-character diagnostic after set construction, full sort and join. |
| G1/G2 — bytes ingress / parser | **NOT IMPLEMENTED in frozen module** | No bytes ingress or JSON parser API exists in the module. Upstream Host capture and any external parser are not testable here. |
| G5 — hostile subclasses | **NOT REPRODUCED for the tested subclass vectors** | Exact-type checks reject nested dict/list/string subclasses without invoking their overridden traversal/string methods. This does not cure the nested mutable-object TOCTOU. |
| G7 / profile identity | **DESIGN GAP / NOT IMPLEMENTED** | Frozen source returns a fixed \`sha256:\` digest from V0.1 Python \`json.dumps\` bytes; no profile ID/version envelope or domain-separated framing is implemented. |

**Interpretation:** A passing unittest suite means the probe successfully reproduced or characterized its target. It does not mean the target is secure.

---

## 1. Frozen Source identity and reproducibility

The test branch stores two separate exact source snapshots. They are not combined into a synthetic “latest” file set.

### 1.1 PR #185 — Canonical JSON String Budget

- Official branch: \`rana/cognitive-port-canonical-string-budget-20261220\`
- Official PR head: \`ff71fa29809a0f67c8cbbf5ab56d7e4ee1b310f4\`
- \`cognitive_port.py\`: \`948d2c1d7aa6acf74bd587593e6171fc5ae81549\`
- \`test_cognitive_port.py\`: \`c5e491b9ca0f6d664e9c5c66606ed6c305d6e773\`
- \`cognitive_resource.schema.json\`: \`e4d38d61163fb160acb7195a52ed693d86a7a235\`
- \`requirements-dev.txt\`: \`a2066096ac21fb1b2ef77e1222a247bc1472e765\`

### 1.2 PR #186 — Cultivation Input Truthiness Guard

- Official branch: \`rana/cognitive-port-cultivation-input-truthiness-20261220\`
- Official PR head: \`e6923b36fae1fefb66c11cd8155584b04d4e2fc8\`
- \`cognitive_port.py\`: \`ddd15c82efb4b4cabcbbc3766face8ddf1180690\`
- \`test_cognitive_port.py\`: \`3bb0af609663c14db211d45ae372ea2d0b7e4c9d\`
- \`cognitive_resource.schema.json\`: \`e4d38d61163fb160acb7195a52ed693d86a7a235\`
- \`requirements-dev.txt\`: \`a2066096ac21fb1b2ef77e1222a247bc1472e765\`

### 1.3 Runner matrix and artifacts

- Workflow run: [#50599936066](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50599936066)
- Ubuntu 22.04.5 / Python 3.12.16 — job \`156132330561\`
- Ubuntu 24.04.5 / Python 3.12.16 — job \`156132330398\`
- [Ubuntu 22.04 artifact #17355072318](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50599936066/artifacts/17355072318)
- [Ubuntu 24.04 artifact #17355615891](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50599936066/artifacts/17355615891)

Each runner:
1. Verified all eight Git blob identities (four per snapshot) before execution.
2. Compiled both source modules, official test files and PARALLAX probe files.
3. Ran the official 78-test suite against PR #185 and separately against PR #186.
4. Ran 11 PARALLAX probes against PR #185 and separately against PR #186.
5. Compared source SHA-256 manifests before and after execution; the final integrity step passed.
6. Uploaded official logs, attack logs and before/after source manifests.

Per OS: 78 + 11 + 78 + 11 = **178 test cases**. Across both OS runners: **356 test executions**. The official suites and attack probes all returned OK on both operating systems and both snapshots.

The initial workflow attempt had a false failure because generated \`__pycache__\` files were included in the before/after file list. The workflow was corrected to exclude generated bytecode, and the final run #50599936066 completed with both jobs SUCCESS, including the source-integrity step. The earlier failed run is retained as history and is not used as final acceptance evidence.

---

# 2. Attack findings

## P-01｜F01 — nested-object TOCTOU between validation and hashing

**Classification:** CONFIRMED / REPRODUCED  
**G:** G5, G7  
**CR:** CR-06

### Preconditions
- Caller supplies an exact built-in root dict.
- A nested dict remains shared with the caller after the function's top-level copy.
- Caller can mutate the nested object after tree validation and before JSON serialization.

### Minimal reproducer
The probe sets \`MAX_CANONICAL_JSON_STRING_CHARS = 16\`, supplies:

\`\`\`python
nested = {"payload": "ok"}
descriptor = {"nested": nested}
\`\`\`

It patches \`json.dumps\` with a deterministic interleaving callback. When the writer is reached, the callback replaces \`nested["payload"]\` with \`"X" * 256\`, then calls the original writer.

### Expected security property
The exact representation accepted by validation must be the representation consumed by canonicalization and hashing. A post-validation mutation must not cause the function to hash data that did not satisfy the validated budget.

### Observed result
- The validator sees the short value and accepts it under the 16-character budget.
- The callback changes the shared nested value to 256 characters.
- \`json.dumps\` serializes the changed value.
- \`compute_integrity_ref()\` returns a SHA-256 digest matching the post-mutation serialized bytes.

Both PR #185 and PR #186 reproduce this behavior on both Ubuntu runners.

### Failure location
In both frozen modules:
- line 179: \`canonical = {key: value ...}\` makes only a top-level shallow copy.
- line 180: \`_validate_canonical_json_tree(canonical)\` validates the then-current nested graph.
- line 183: \`json.dumps(... sort_keys=True ...)\` reads the still-shared nested graph later.

### Severity / remediation
**Critical integrity invariant failure in this prototype API.** Do not claim atomic snapshot or validated-bytes/digest correspondence. Use one immutable representation for validation and hashing, or enforce an explicit caller-owned stable-input contract covering all writers. A private lock or \`deepcopy()\` alone is not proof of an atomic source snapshot.

### Unknowns
Remote reachability, Host request access, likelihood of a real concurrent interleaving, and deployment-level synchronization are UNKNOWN. The deterministic interleaving proves the source-level state window, not a remote exploit.

---

## P-02｜F02 — root shallow-copy allocation precedes node-budget rejection

**Classification:** CONFIRMED / REPRODUCED  
**G:** G1, G3, G5  
**CR:** CR-07

### Preconditions
- Caller supplies an already-created exact built-in dict with many root entries.
- Node budget is reduced to 8 for the probe.

### Minimal reproducer
\`\`\`python
value = {f"root-{i:05d}": i for i in range(20_000)}
MAX_CANONICAL_JSON_NODES = 8
compute_integrity_ref(value)
\`\`\`

The probe checks the AST ordering of the \`canonical\` assignment and the validator call, then measures allocations only during the function call using \`tracemalloc\`. The input dict is constructed before tracing starts.

### Expected security property
A node limit must be checked before an operation that allocates a proportional root copy. A rejection after the copy is not a pre-allocation bound.

### Observed result
- AST proves line 179 shallow-copy assignment precedes line 180 validation.
- The function eventually raises \`INTEGRITY_NODE_LIMIT\`.
- Traced peak allocation during the function call: **623,832–624,896 bytes** across both runners.
- The input dict itself was allocated before measurement; the reported peak is not total process RSS.

Both PR #185 and PR #186 reproduce this ordering and allocation.

### Severity / remediation
**Confirmed pre-budget allocation ordering defect.** Check a safe root cardinality bound before proportional materialization; preferably avoid the whole shallow-copy operation and use a bounded single-pass encoder. Count the scan itself. A post-hoc exception does not establish T1 before T2.

### Unknowns
This is not a remote DoS proof. Caller-side allocation, Host request limits, concurrent request accumulation and production memory ceilings were not measured.

---

## P-03｜F03 — integer decimal serialization is outside the string-character budget

**Classification:** CONFIRMED / REPRODUCED  
**G:** G2, G3, G6  
**CR:** CR-01, CR-02, CR-04

### Preconditions
- Exact built-in integers are accepted as JSON values.
- The current tree validator charges strings and keys to \`MAX_CANONICAL_JSON_STRING_CHARS\`, but does not charge integer decimal-token length.
- No canonical output-byte limit is enforced.

### Minimal reproducer
\`\`\`python
huge = int("9" * 4200)
value = {f"k{i:04d}": huge for i in range(1000)}
compute_integrity_ref(value)
\`\`\`

### Expected security property
Every canonical token, including integer decimal output, must consume a bounded serialized-byte budget before an unbounded decimal token or full JSON buffer is produced.

### Observed result
Both snapshots, on both runners:
- 1,000 fields; each value is a 4,200-digit integer.
- Aggregate string/key characters remain far below the 1,000,000-character limit.
- The function accepts and returns a digest.
- Canonical JSON length: **4,209,001 characters**.
- \`tracemalloc\` peak: **8,485,861–8,512,629 bytes**.
- Measured execution: approximately **0.194–0.266 seconds**.

This is a reproduced source-level resource-budget gap. It is not evidence of a production denial of service.

### Severity / remediation
**Confirmed resource accounting defect.** Add an integer digit / numeric-token limit or, more generally, a canonical output byte budget charged before token materialization. A string-character budget is not a substitute for serialized-byte accounting.

### Unknowns
Maximum integer size allowed by upstream schemas/Host, whether external callers can submit this shape, and multi-request cumulative resource impact remain UNKNOWN.

---

## P-04｜G3 — wide-object key sorting and output-buffer bound

**Classification:** DESIGN GAP / SOURCE OBSERVED  
**G:** G3  
**CR:** CR-04

### Preconditions and input
4,000 distinct keys, each approximately 90 characters; aggregate key length **360,000 characters**, with integer values. The total remains below the existing aggregate string limit.

### Expected security property
Before key-list materialization, encoding, sorting or canonical output expansion, object width, sort-buffer and output-byte costs must have explicit bounds.

### Observed result
- The frozen implementation calls \`json.dumps(... sort_keys=True ...)\`.
- No \`MAX_CANONICAL_JSON_BYTES\`, object-member cap, sort-buffer cap or encoded-key cache budget is declared in the module.
- Traced peak for this fixture: **997,616–997,672 bytes**.
- Observed elapsed time: approximately **0.023–0.035 seconds**.

### Severity / remediation
**Design gap confirmed; this fixture is a measurement, not a worst-case bound.** Define maximum object members, key bytes, sorting strategy, temporary-buffer budget and canonical output bytes. If sorting requires O(width) buffering, do not describe the writer as constant-memory streaming.

### Unknowns
Worst-case CPU, pathological key comparison behavior across other runtimes, and peak RSS at production widths are UNKNOWN. The measured fixture cannot establish a global upper bound.

---

## P-05｜G6 — unknown-field diagnostics amplify work and output

**Classification:** CONFIRMED / REPRODUCED  
**G:** G6  
**CR:** CR-05

### Preconditions
- Input is an already-created exact built-in dict.
- Keys are exact built-in strings, so the safe non-string-key guard does not take the fixed generic-error branch.
- Validation receives many unknown keys.

### Minimal reproducer
3,000 unknown exact-string keys, each approximately 124 characters, are passed to:

\`\`\`python
_required_fields(value, {"required"}, "PROBE")
\`\`\`

### Expected security property
Diagnostic collection, selection and rendering must be bounded before proportional sets, sorted lists or joined strings are materialized. Truncating only the final output is too late.

### Observed result
- \`value.keys() - required\` materializes the unexpected-key set.
- \`_unknown_fields_code()\` sorts all unknown fields.
- \`",".join(...)\` constructs the full diagnostic.
- Resulting diagnostic: **375,020 characters**.
- Traced peak: **882,211 bytes**.
- Measured elapsed time: approximately **0.00073–0.00104 seconds** for this fixture.

The path is present in both PR #185 and PR #186 snapshots.

### Positive control
A separate hostile-subclass probe confirms the current non-string-key guard avoids invoking the tested overridden \`__repr__\`/\`__str__\`/iteration methods for nested dict/list/string subclasses. That is useful, but it does not bound exact-string diagnostics.

### Severity / remediation
**Confirmed unbounded diagnostic construction relative to current contract.** Add a top-level/member limit before set construction, aggregate key-byte budget, first-N bounded diagnostics and a diagnostic-byte cap checked before each append. Do not sort the entire unknown-key set and then truncate.

### Unknowns
The caller must already possess the input dict before this API is called. This test does not claim to prevent caller-side allocation or establish remote reachability. CPU quota/cancellation remains outer-runner or Host dependent.

---

## P-06｜G1/G2 — bytes ingress, parser, token budget and duplicate-key behavior

**Classification:** NOT IMPLEMENTED in the frozen module / HOST-DEPENDENT upstream behavior UNKNOWN  
**G:** G1, G2  
**CR:** CR-01, CR-02, CR-03

### Source observation
The module exposes an object-based \`compute_integrity_ref(descriptor: Any)\` entrypoint and uses \`json.dumps\` for serialization. It has no bytes ingress, JSON parse/decode entrypoint, pinned parser identity/version, token stream or parser-level byte/depth/node/duplicate-key budget.

### Duplicate-key reference probe
The test demonstrates that Python's default \`json.loads('{"same":1,"same":2}')\` silently keeps the last value. This is explicitly a **reference-only parser hazard**, not a test of a RANA parser: no RANA parser API exists in the frozen module.

### Expected security property
If a future bytes ingress is implemented, duplicate-key, raw-token-byte, decoded-string and numeric-token limits must be enforced at clearly specified stages. Parser hooks that run after pair-list allocation cannot be described as rejecting before that allocation.

### Observed result
- Bytes ingress/parser capability: **NOT IMPLEMENTED** in this module.
- Duplicate-key rejection by RANA parser: **NOT TESTABLE** because no such parser exists here.
- Default stdlib duplicate behavior: reference hazard only.
- Lone surrogate: passes the tree type walk and fails later during UTF-8 encoding, mapped to \`INTEGRITY_SERIALIZATION_FAILED\`.
- NaN: passes the tree type walk as a float and is rejected by \`json.dumps(... allow_nan=False)\`.

### Severity / remediation
Do not mark parser guarantees PASS. Select and pin a parser only after the contract specifies raw lexeme bytes, decoded code points/UTF-8 bytes, numeric token bounds, duplicate-key timing and allocation guarantees. If upstream capture is external, mark it HOST-DEPENDENT and test it separately.

### Unknowns
Any upstream HTTP/IPC body cap, parser selection or Host-level schema validation is UNKNOWN and outside this source-only runner.

---

## P-07｜G5 — exact-type gates help, but do not create an immutable snapshot

**Classification:** PARTIAL / MIXED RESULT  
**G:** G5

### Positive tested property
Nested dict/list/string subclasses are rejected by exact-type checks. The probes use subclasses whose overridden \`items()\`, \`__iter__()\` or \`__str__()\` would raise if invoked. The source rejects the values without triggering those overrides.

### Negative tested property
The root object is copied shallowly; nested built-in dict/list references remain shared. F01 deterministically changes a nested value after validation and before serialization.

### Judgment
The implementation has useful subclass rejection but does not provide an immutable representation or atomic source snapshot. Exact built-in types do not prevent ordinary built-in containers from being concurrently mutated.

### Remediation
Either remove the object API from the canonical trust boundary, explicitly promise only an observed detached snapshot with bounded copy semantics, or enforce a shared ownership/lock contract that every mutator must obey. Do not call the current shallow copy an immutable snapshot.

---

## P-08｜G4/G7 adjacent attack-surface observations

**Classification:** DESIGN GAP / PARTIAL; no cross-runtime equivalence claim

- The frozen V0.1 implementation uses Python \`json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)\`.
- It does not implement a named JCS profile or a LIHUO profile registry/version envelope.
- It does not bind a profile ID/version and digest algorithm through a length-delimited/domain-separated envelope.
- The module's digest docstring correctly says the digest detects content drift and does not authenticate author, provenance, reviewer or authority.
- A \`sha256:\` value alone is not source authenticity, grant authority, actor authentication or proof of source rights.

The present test does not select JCS or a LIHUO profile and does not claim a cross-language mismatch has been empirically reproduced. That remains a contractual and cross-runtime verification task for the responsible formal-review seat.

---

# 3. CR-01–CR-09 disposition

The current Chief pre-review comment #7882932884 defines **CR-01 through CR-08**. It contains no CR-09 definition. I do not invent a ninth requirement.

| CR | Chief issue | PARALLAX disposition | Evidence |
|---|---|---|---|
| CR-01 | Raw-byte cap does not imply parser memory bound | NOT IMPLEMENTED / NOT TESTABLE in current module | No bytes parser; no parser expansion envelope. |
| CR-02 | Token budget units unclear | DESIGN GAP / NOT IMPLEMENTED | No token parser or raw-vs-decoded token counters. |
| CR-03 | Duplicate-key rejection may occur after pair allocation | NOT TESTABLE for RANA; reference hazard reproduced | No RANA parser; stdlib default collapses duplicate names. |
| CR-04 | Sorting/key materialization not budgeted | DESIGN GAP / SOURCE OBSERVED | 4,000-key sort fixture; F03 numeric output amplification; no sort/output budget. |
| CR-05 | Error-path CPU and accumulation not bounded | CONFIRMED / REPRODUCED | 375,020-character diagnostic from 3,000 unknown keys. |
| CR-06 | Snapshot-detached test may not prove digest binding | CONFIRMED F01 invariant failure | Writer/hash consumes mutated post-validation view; exact output digest independently recomputed. |
| CR-07 | Tracemalloc alone does not prove no pre-budget copy | PARTIAL evidence: AST ordering + traced allocation | Source order and measured allocation jointly show current copy-before-budget path; memory figures are fixture-specific. |
| CR-08 | Profile identity / digest framing undefined | NOT IMPLEMENTED in source | No profile/version envelope, domain separation or length-delimited framing. |
| CR-09 | No definition in current baseline | UNKNOWN / UNDEFINED | Not present in Repair Contract V0.1 or Chief pre-review comment #7882932884. Requires owner to define before testing. |

---

# 4. G1–G7 attack-scope judgment

| Guarantee | PARALLAX judgment | Basis |
|---|---|---|
| G1 Ingress Identity & Capture | NOT IMPLEMENTED in module / HOST-DEPENDENT | Only Python object entrypoint is present; upstream raw body capture not available. |
| G2 Parse Bounds | NOT IMPLEMENTED for parser; PARTIAL for post-object tree checks | Depth/node/string tree checks exist, but token/raw-byte/parser allocation/numeric-token bounds do not. |
| G3 Canonical Output Bounds | DESIGN GAP | No canonical output-byte cap or explicit key-sort buffer/member budget; integer output can exceed string budget. |
| G4 Canonicalization Semantics | OUT OF PARALLAX PRIMARY SCOPE; SOURCE-LEVEL PARTIAL | Fixed Python json.dumps behavior exists; no versioned cross-runtime profile. Do not infer JCS equivalence. |
| G5 Object Adapter Semantics | FAIL for integrity invariant; PARTIAL for subclass hardening | F01 reproduced; exact-type subclass rejection works for tested vectors. |
| G6 Bounded Diagnostics & Work | FAIL for diagnostic size bound | Full unexpected-key set, sort and join reproduced. No bounded first-N or CPU/work contract. |
| G7 Digest / Trust Separation | PARTIAL | Source correctly disclaims authenticity; digest profile/version envelope and domain separation are not implemented. |

---

# 5. Test inventory and result classification

The 11 PARALLAX probes run separately against each frozen source:

1. \`test_f01_deterministic_nested_mutation_between_validation_and_hash\` — REPRODUCED.
2. \`test_f02_root_shallow_copy_precedes_node_budget\` — REPRODUCED.
3. \`test_f03_large_integer_serialization_not_charged_to_string_budget\` — REPRODUCED.
4. \`test_g3_wide_key_sorting_has_no_declared_sort_or_output_cap\` — DESIGN GAP / SOURCE OBSERVED.
5. \`test_g6_unknown_key_diagnostic_materializes_full_sorted_join\` — REPRODUCED.
6. \`test_g2_default_stdlib_json_parser_collapses_duplicate_keys\` — REFERENCE-ONLY; not RANA parser evidence.
7. \`test_g1_g2_bytes_ingress_and_parser_are_not_implemented_in_source_module\` — NOT IMPLEMENTED in module.
8. \`test_g5_exact_container_and_string_subclasses_are_rejected\` — NOT REPRODUCED for the tested subclass attack vectors.
9. \`test_g2_lone_surrogate_rejected_at_utf8_serialization\` — observed late serialization rejection.
10. \`test_g2_nonfinite_float_rejected_by_json_writer\` — observed writer rejection.
11. \`test_cr08_profile_identity_and_digest_envelope_are_not_implemented\` — NOT IMPLEMENTED in frozen source.

No result is upgraded to “remote exploit” or “production DoS” without a demonstrated Host path.

---

# 6. Minimum Repair Contract V0.2 amendments suggested by attack evidence

These are recommendations for the contract owner, not implementation instructions or chosen numeric limits.

1. **Single validated representation:** validation and hashing must consume the same immutable canonical representation; preserve F01 deterministic interleaving as a regression.
2. **Budget before expansion:** explicitly require T1 before T2 for root copy, parser object allocation, key-list creation, sorting, integer conversion, output append and diagnostic materialization.
3. **Numeric token accounting:** exact integers must consume a digit/token or canonical output-byte budget before full decimal serialization.
4. **Separate parser budgets:** raw input bytes, raw token bytes, decoded code points, decoded UTF-8 bytes, depth, nodes, duplicate keys, numeric digits/exponent and per-container members are distinct.
5. **Sorting budget:** define maximum object members, key bytes, sort-buffer strategy and worst-case CPU/memory; do not equate output cap with sort cap.
6. **Bounded diagnostics:** use first-N error collection, a fixed truncation indicator and per-append byte limits; never sort/join every attacker-provided unknown key merely to truncate afterward.
7. **Snapshot semantics:** distinguish snapshot integrity from atomic source snapshot; any shared lock must be demonstrably shared by all mutators.
8. **Profile envelope:** require profile ID/version, digest algorithm, domain separation and unambiguous length-delimited framing before profile identity is considered implemented.
9. **Explicit CR-09:** the current pre-review only defines CR-01–CR-08. The owner must supply CR-09's text and expected oracle rather than asking implementers to infer it.

No parser, JCS profile, numeric range, byte limit, CPU limit, or object-ingress deprecation decision is selected in this report.

---

# 7. Final verdict and boundaries

**Overall: FAIL for F01/F02/F03/G6 invariants in the exact PR #185/#186 object-based source; DESIGN GAP for G3; NOT IMPLEMENTED for G1/G2 parser ingress and G7 profile envelope.**

- Runner execution: PASS.
- Exact source identity: PASS.
- Official tests: 78/78 per snapshot per runner.
- PARALLAX probes: 11/11 per snapshot per runner (probe PASS means reproduction/characterization succeeded).
- Source integrity before/after: PASS on final run.
- Contract acceptance: NOT ACCEPTED.
- Remote exploitability / production DoS: UNKNOWN.
- Host ingress/parser behavior: HOST-DEPENDENT / NOT TESTED.

### Scope compliance
- Only PARALLAX's independent branch and PR #96 were modified.
- PR #185/#186 and their official source branches were read-only.
- No ZERO/GODHUNTER unsubmitted branch or report was read.
- No LIHUOAISYS MAIN or official engineering PR was modified.
- No merge, deployment, Host binding, Core integration or external side effect occurred.

**End of PARALLAX Repair Contract V0.1 Independent Adversarial Review 001.**
