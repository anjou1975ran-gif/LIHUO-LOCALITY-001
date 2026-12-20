# PARALLAX｜REPAIR CONTRACT V0.12｜TWELFTH REVIEW 001

**Seat:** LH-N-120｜PARALLAX  
**Baseline:** LIHUOAISYS Issue #161 Comment 7884763759 (V0.12) and Comment 7884766415 (twelfth-round order).  
**Authority:** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION.  
**Placement:** Existing PARALLAX PR #96 branch only.  
**Method:** Targeted formal/contract review of RC-21, RC-16, RC-17, evidence provenance/measurement coverage, immutable canonical claim manifest, predicate-specific evidence independence and atomic join. No engineering source inspection/tests, Runner, Host or E3 execution.

## 0. Executive verdict

**V0.12: AGREE DIRECTION / MATERIAL CLOSURE IMPROVEMENT / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.**

V0.12 materially improves the contract by distinguishing evidence integrity from producer authority and measurement truth, requiring expected-universe/frontier accounting, binding attempt proof to successful publication, introducing transaction-bound DURABLE ACK, and requiring an immutable canonical claim manifest with predicate-specific evidence. These are appropriate closure requirements.

However, the new requirements still describe what must be bound or covered more clearly than how the binding and completeness claims are independently established. The counterexamples below show that locally valid evidence can still be assembled into a globally false acceptance unless identity derivation, uniqueness, coverage authority, atomicity and conflict behavior are normative and independently observable.

| V0.12 area | Disposition | Reason |
|---|---|---|
| RC-21 transaction-bound DURABLE ACK | AGREE / PARTIAL | Exact identity tuple is required, but uniqueness/atomic commit proof, failure-set completeness authority and producer/consumer closure compatibility remain underspecified |
| RC-16 global transfer commit | AGREE / PARTIAL | A global witness is required, but witness uniqueness, equivocation/fork handling, recovery generation and owner interval derivation need a decisive oracle |
| RC-17 actual-consumption coverage | AGREE / PARTIAL | Hidden paths are named, but coverage measurement can share the same blind spot as the writer; coverage completeness and publication causality need independent proof |
| Evidence provenance closure | AGREE / PARTIAL | Provenance fields are comprehensive, but producer authority, measurement truth, source-universe completeness and custody independence can remain circular |
| Immutable canonical claim manifest | AGREE / PARTIAL | Digest binding is required, but canonical construction, version selection, required-field closure and anti-substitution at join need a single authoritative rule |
| Predicate-specific evidence independence / atomic join | AGREE / PARTIAL | Shared dependencies must be disclosed, but disclosure alone does not establish independence or sufficient distinct evidence for each predicate |

## 1. V12-P01 — RC-21: the ACK tuple matches, but no unique atomic commit binds all members of the tuple

**Counterexample:** A producer closes sequence range S under epoch E and consumer C acknowledges marker M. Storage emits commit receipt R for transaction T and replica generation G. Recovery/read-back record Q reports M at G. The ACK references (T,G,M,E), and every field is internally valid. But an asynchronous retry or split-brain replica has produced a second transaction T' for the same logical marker, while receipt/ACK/read-back components were assembled from different commit branches or a stale metadata index. A verifier checks equality of displayed identifiers without proving that one authoritative atomic commit event created and durably ordered the exact tuple. Alternatively, the declared failure-set matrix is complete relative to a caller-provided list but omits a failure domain included in the actual durability claim.

- **Fixture:** Fork two writers after a shared producer marker; race T/T' commits; delay receipt publication; crash after data flush but before metadata/replication quorum; restore stale metadata with newer data or vice versa; replay ACK from prior attempt; read through lagging replica; mutate failure-set inventory after ACK; present a complete matrix against an incomplete declared universe.
- **Oracle:** canonical transaction and attempt identity; marker/producer epoch; consumer membership cut; replica-set identity and generation; unique commit/linearization witness; receipt and ACK identities; storage data and metadata generations; recovery event; read-back source and exact bytes; failure-set universe authority/version; per-failure evidence; producer sequence/late-arrival closure; consumer obligation closure; terminal transition proof.
- **False-positive risk:** The contract need not mandate a particular quorum, replication topology or universal failure model. A narrower durability claim may be valid if its domain and exclusions are authorized and explicit. Compare the claim with its authorized failure universe; do not invent stronger requirements.
- **FORMAL:** Require one unique transaction/attempt/replica-generation tuple and a causal proof that receipt, ACK, recovery and read-back descend from the same commit. Equality of copied identifiers is insufficient if two branches can issue or replay them. Failure-set completeness must be relative to an independently authorized domain inventory.
- **SOURCE:** Inspect transaction identity generation, commit serialization, retry handling, ACK publication gate, producer closure dependency, replica-generation selection and recovery/read-back binding.
- **RUNNER:** Inject concurrent duplicate commits, retry after each persistence boundary, stale metadata/data restore, ACK replay, stale-replica read-back and failure-domain omission. Assert no terminal ACK unless one unique commit witness and all authorized failure-set evidence bind to the same claim.
- **HOST:** Requires actual storage/replication topology, failure-domain inventory, recovery path and independent read-back of data plus metadata.
- **NOT TESTABLE:** If transaction identity uniqueness, authoritative failure-set universe or causal commit-to-recovery linkage is unspecified, durable terminal ACK is NOT TESTABLE. Producer closure and consumer obligations from different epochs/cuts cannot be joined by label.

## 2. V12-P02 — RC-16: a global transfer witness can itself equivocate or be replayed across recovery generations

**Counterexample:** Transfer operation X moves charge K from owner A to B. A global witness W references both ledger records. During a partition, two witness issuers or replicas produce W1 and W2, each locally valid and each claiming the same operation ID and predecessor head but different successors (B and C). After recovery, one projection selects W1 and another W2; a retry replays one witness against a later ledger generation. If the contract accepts "a global witness exists" without proving a unique, authoritative, non-equivocating commit lineage and recovery fencing, both branches can appear committed. The witness certifies neither unique ownership nor a single interval.

- **Fixture:** Partition witness issuer/replicas; issue conflicting successors from the same predecessor; duplicate witness issuance; replay W1 after recovery; restore one ledger and not the other; rotate issuer authority during transfer; delay one ledger's commit record; apply late correction during unresolved transfer; settle against divergent projections.
- **Oracle:** canonical transfer operation and retry lineage; charge lineage; from/to owner; authoritative witness issuer and authority-at-time; witness uniqueness/anti-equivocation evidence; predecessor/successor heads; ledger identities/epochs/generations; prepare/release/accept records; global commit linearization; recovery/fencing generation; owner interval cardinality; correction/reversal authority; settlement eligibility.
- **False-positive risk:** Multiple replicas may carry identical copies of one witness, and retries may legitimately reference the same operation. Reject conflicting successor histories or unproven replay, not identical witness copies or idempotent retry.
- **FORMAL:** A witness is sufficient only if its authority, uniqueness and relation to both ledger histories are established. "Global" is a semantic property, not a field name. No local COMMITTED record or witness-existence bit may settle a forked or stale history.
- **SOURCE:** Inspect witness issuance/consensus authority, conflict detection, idempotency key, recovery fencing, owner interval projection and settlement gate.
- **RUNNER:** Partition/restore/replay matrix across issuer and both ledgers; conflicting witness successors; duplicate operation IDs; stale generation; concurrent correction/settlement. Assert one committed owner interval or explicit IN_DOUBT; never two settled owners.
- **HOST:** Requires real issuer authority, replica agreement, ledger persistence/recovery and downstream settlement read-back.
- **NOT TESTABLE:** If the contract does not define how conflicting global witnesses are detected and which authority resolves/fences them, transfer finality and current owner are NOT TESTABLE. IN_DOUBT must remain non-settled.

## 3. V12-P03 — RC-17: measurement coverage is certified by the same incomplete observer that misses the hidden consumption path

**Counterexample:** Attempt I has a measurement manifest M declaring coverage of file reads, cache, prefetch, buffers, native/plugin calls and asynchronous tasks. The measurement agent and writer share one instrumentation boundary. A plugin/native extension reads from a shared-memory mapping or device channel outside that boundary; a prefetch worker supplies bytes to the writer; the writer publishes output O. The manifest is signed, its listed channels are complete, and O is bound to I, but the measurement system cannot observe the hidden path. Measurement integrity and attempt-to-publication binding pass while actual-consumption completeness is false. A second variant: a coverage attester is authorized but its coverage claim derives only from the same API inventory whose omissions are under review.

- **Fixture:** Native/plugin direct memory access; shared-memory/IPC or device read; DMA/mmap path; late async task; reused alias/buffer; cache hit from prior generation; transform loads dynamic configuration; prefetch crosses attempt boundary; instrumentation disabled or bypassed for one channel; publish before all dependencies join.
- **Oracle:** independently defined expected input-channel universe; runtime/OS/device boundary coverage; attempt and task identities; exact consumed ranges and source generations; alias/buffer provenance; cache/prefetch origin; plugin/native/transform versions and configuration; async completion/join; measurement-agent authority and independence; excluded/unobservable channels; writer invocation; successful publication event; output digest and causal dependency closure.
- **False-positive risk:** Not every machine event must be measured if an authorized semantic boundary proves some channels cannot influence output. Immutable content may be reused across attempts if byte identity, generation, provenance and transform/configuration equivalence are independently established. The test targets unsupported coverage claims, not valid abstraction.
- **FORMAL:** Separate (a) integrity of recorded measurements, (b) authority of the measurement producer, (c) truth/coverage of the measurement boundary, and (d) semantic relevance to output. A signed coverage manifest cannot prove its own universe complete. Every output-influencing channel must be observed or excluded by a justified, independently checkable rule.
- **SOURCE:** Inspect instrumentation boundary, all input APIs, native/plugin escape hatches, IPC/mmap/device access, aliasing, cache/prefetch lineage, async joins and publication gate.
- **RUNNER:** Adversarial hidden-path fixtures for each channel; disable/bypass instrumentation; inject late reads and stale cache generations; compare measurement output against independent host-level trace where available. Uncovered or unobservable paths remain non-accepting.
- **HOST:** Requires OS/runtime/device-level evidence appropriate to the claimed boundary; application-level logs alone cannot prove absence of unobserved consumption.
- **NOT TESTABLE:** If expected channel universe or independent coverage basis is unresolved, actual-consumption completeness is NOT TESTABLE even when attempt ID, read log, signature and output digest all match.

## 4. V12-P04 — Immutable canonical manifest: a digest can be immutable while its canonical meaning or required-field universe is not

**Counterexample:** A claim has manifest digest D and five predicate proofs all reference D. However, two verifiers resolve D using different schema registries, canonicalization versions, defaulting rules or required-field sets. One treats omitted replica_generation or measurement_coverage as a legacy default; another treats it as unknown/critical. A migration or alias map changes interpretation without changing stored manifest bytes. Alternatively, a manifest is hashed before a late dependency is added to the expected universe, but a verifier accepts it as complete because the schema did not require a universe-version field. The digest is stable; claim semantics and completeness are not.

- **Fixture:** Same bytes under two schema/canonicalization versions; omitted required field; duplicate/aliased field; unknown critical field; default-value migration; Unicode/number normalization difference; dependency-universe update after manifest creation; manifest supersession/revocation; stale verifier schema; two manifests sharing claim ID.
- **Oracle:** canonical manifest bytes; schema and canonicalization version; field-presence bitmap; required-field matrix and authority/version; unknown-field disposition; exact digest algorithm/version; dependency-universe authority and cut; manifest issuer authority-at-time; supersession/revocation lineage; verifier build/configuration; predicate proof references; join-time registry snapshot.
- **False-positive risk:** Backward-compatible schema evolution can be valid when migration is explicit and semantics-preserving. Permit a declared, verified migration relation; do not require every verifier to use identical software version.
- **FORMAL:** Digest equality proves byte equality only under a specified canonical encoding; it does not prove identical semantic interpretation or that all required fields/universe members were included. The claim must bind schema/canonicalization and required-field authority, and joins must reject unknown or unresolved critical semantics.
- **SOURCE:** Inspect manifest construction, canonical serialization, schema registry resolution, defaulting/alias handling, migration, revocation/supersession and join-time version pinning.
- **RUNNER:** Cross-version manifest replay; omit or mutate each critical field; substitute schema/canonicalizer; alter required-universe version; replay superseded manifest; mix proofs referencing same claim ID but different manifest versions. No silent default or downgrade may yield ACCEPT.
- **HOST:** Requires authoritative schema/registry publication, freshness/rollback checks and read-back of exact manifest bytes plus registry version used by each verifier.
- **NOT TESTABLE:** If canonicalization semantics, required-field authority or expected-universe version are unspecified, immutable-manifest acceptance is NOT TESTABLE; digest equality alone cannot close the claim.

## 5. V12-P05 — Predicate-specific evidence is separately named but shares one failure source, so the claimed independence is nominal

**Counterexample:** Five predicates have separate schemas, producer labels and evidence IDs. Each proof is generated by a different adapter, but all adapters consume the same local-continuity checkpoint or same measurement agent's assertion. A stale checkpoint, compromised producer or omitted source universe propagates into all five proofs. The manifest discloses the common dependency, but the contract does not yet say what independent evidence is required to establish each predicate's distinct proposition. The joiner treats five signed artifacts as five independent confirmations.

- **Fixture:** Reuse one checkpoint under five wrappers; share a measurement service/key; common upstream cache; common registry snapshot; revoke one shared producer; alter one upstream source and regenerate all five; disclose dependency graph but omit predicate-specific corroboration; compare independent producer failure and correlated failure.
- **Oracle:** predicate proposition and input universe; evidence producer/authority; measurement/source provenance; common dependency graph; failure-domain correlation; predicate-specific required evidence; independent corroboration or justified shared-source limitation; verifier independence; manifest digest; join proof and failure mapping.
- **False-positive risk:** Independence need not mean five unrelated organizations or zero shared infrastructure. Shared sources may be appropriate if common-mode risk is explicit and evidence still supports each distinct predicate. Avoid arbitrary organizational separation.
- **FORMAL:** Distinguish separate evidence identity/schema from epistemic independence. Disclosure of a shared dependency is necessary but not sufficient. Each predicate needs evidence adequate for its own proposition, and common-mode failure cannot be counted as multiple independent confirmations.
- **SOURCE:** Inspect evidence producer graph, adapter inputs, source reuse, key custody, verifier inputs and join logic; determine whether a predicate can pass solely from another predicate's evidence.
- **RUNNER:** Inject one shared-source corruption/staleness/revocation and verify all dependent predicates fail or become explicitly correlated/unknown; replace one predicate's evidence with another's; test missing predicate-specific evidence and duplicate provenance.
- **HOST:** Requires provenance and custody evidence for shared producers, plus independent source/measurement read-back where the claim asserts independence.
- **NOT TESTABLE:** If the contract does not define proposition-specific minimum evidence or treatment of common-mode dependencies, predicate independence is NOT TESTABLE. Five IDs/signatures do not establish five independent proofs.

## 6. V12-P06 — RC-21 producer closure and consumer obligation closure can be complete separately but refer to incompatible cuts

**Counterexample:** Producer closure proves all expected sequence numbers through watermark W under producer epoch E1. Consumer obligation closure proves all consumers acknowledged under membership cut C2 and epoch E2. The ACK manifest includes both proofs and one claim label. A producer is enrolled or a consumer restored between E1 and E2, or a late event is assigned to a new writer branch but retains the old trace identifier. Each closure proof is complete in its own universe; their combination does not establish one closed trace.

- **Fixture:** Change producer membership between watermark and consumer ACK; restore consumer after its obligation snapshot; late append across epoch transition; partition/merge writer branch; rotate sequence authority; remove consumer with pending obligation; replay old closure proof against new manifest.
- **Oracle:** exact trace/loss epoch; producer expected universe and membership cut; sequence/partition closure; late-arrival horizon; consumer obligation universe and membership cut; authority snapshots; causal compatibility relation; ACK level; manifest digest; transition/reinstatement lineage.
- **False-positive risk:** Producer and consumer proofs may be generated at different times if a declared causal/compatibility relation proves both close the same immutable trace universe. Identical timestamps are not required.
- **FORMAL:** Closure is a relation over the same expected trace universe and authorized cut, not merely two successful local predicates. Incompatible epochs/cuts or unresolved transitions remain non-accepting.
- **SOURCE:** Inspect producer/consumer universe construction, epoch transitions, terminal ACK predicate, late-arrival handling and manifest join.
- **RUNNER:** Interleave membership changes, delayed producer events, consumer restore/removal and epoch rotation; replay stale closure proofs. Terminal ACK only when both closure proofs map to one compatible trace universe.
- **HOST:** Requires authoritative producer and consumer membership snapshots plus recovery/late-event read-back.
- **NOT TESTABLE:** If no rule defines cross-cut compatibility and expected trace universe, terminal ACK is NOT TESTABLE even when both local closure checks pass.

## 7. Cross-cutting assessment

V0.12 should preserve five separate questions rather than collapse them into a single "valid evidence" label:

1. **Evidence integrity:** Are these exact bytes authentic and unchanged?
2. **Producer authority/custody:** Was the producer authorized for this subject, scope and effective time, and is custody lineage valid?
3. **Measurement truth/coverage:** Does measurement correspond to the actual execution and cover all output-influencing paths?
4. **Expected-universe completeness:** Is the set being checked complete relative to an independently authorized universe and cut?
5. **Semantic relevance/claim binding:** Does this evidence prove this predicate for this exact immutable claim and successful output?

A pass at one layer cannot imply another. Provenance fields are useful only if their own source, authority and completeness are independently anchored. Recursive frontier accounting is useful only if the expected universe is not self-defined by the observed subset. Atomic join is useful only if canonical manifest meaning and required-field authority are stable at the join snapshot.

## 8. Minimum acceptance conditions

- **RC-21:** unique commit/linearization witness; exact transaction/attempt/replica generation binding; independently authorized failure-set universe and coverage; recovery/read-back from claimed durability domain; producer and consumer closure proofs compatible with the same trace epoch/cut.
- **RC-16:** authoritative, non-equivocating global transfer witness; conflict/fork and recovery fencing oracle; exact ledger generations and operation/retry lineage; owner interval cardinality; IN_DOUBT non-settlement; late correction authority.
- **RC-17:** independently defined expected consumption-channel universe; coverage measurement not self-validating; all output-influencing paths observed or justified as irrelevant; exact attempt-to-publication causal binding; explicit immutable reuse equivalence.
- **Manifest:** immutable bytes plus pinned schema/canonicalization semantics, required-field authority, expected-universe version, supersession/revocation lineage and verifier snapshot.
- **Five predicates:** predicate-specific propositions and evidence sufficiency; common-source dependencies disclosed and risk-treated; distinct evidence not inferred from separate labels; atomic join over exact manifest digest and compatible authority/cut snapshots.
- **All:** missing/unknown/empty, timeout/resource limit, partial page, stale/revoked, unobservable channel, conflict/equivocation and incompatible cuts remain distinct non-accepting states. No silent default, downgrade or "currently observed set" substitution.

## 9. Evidence boundary and scope compliance

- FORMAL/CONTRACT review only. The six counterexamples are modeled failure paths, not observed implementation defects.
- No engineering source inspection or source modification.
- No Runner, Host or E3 execution.
- No PR #97/#99, LIHUOAISYS MAIN, PR #185/#186, or other seat branch changed.
- Only this report is added to this seat's existing PR #96 branch.
- No merge/deploy/Core/Host integration; no Issue/PR closed.
- No root, owner, policy, primitive, numeric value, precedence, time mechanism, failure model, digest grammar or normative vector selected.
- No other seat's twelfth-round report read or cited.

## 10. Final assessment

**V0.12: AGREE DIRECTION / MATERIAL CLOSURE IMPROVEMENT / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.**

V0.12 is directionally stronger because it asks for provenance, expected-universe completeness, transaction identity, actual-consumption coverage and immutable claim binding. The remaining risk is that the proof of completeness and independence may still be produced by the same incomplete or correlated source it is intended to validate. A global transfer witness must be non-equivocating; a durable ACK must be one unique commit chain under an authorized failure universe; a consumption manifest must be measured against an independently defined channel universe; a digest must pin canonical meaning and required fields; and five predicates must prove five propositions rather than wrap one shared checkpoint five times.

**End of PARALLAX Repair Contract V0.12 Twelfth Review 001.**