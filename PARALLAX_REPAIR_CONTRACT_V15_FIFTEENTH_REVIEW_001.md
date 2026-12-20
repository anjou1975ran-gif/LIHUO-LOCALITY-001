# PARALLAX｜REPAIR CONTRACT V0.15｜FIFTEENTH REVIEW 001

**Seat:** LH-N-120｜PARALLAX  
**Order:** LIHUOAISYS Issue #161 Comment 7885233672  
**Baseline:** LIHUOAISYS Issue #161 Comment 7885231354 (Repair Contract V0.15); V0.14 baseline Comment 7885124955; PARALLAX V0.14 report in this branch.  
**Authority:** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION.  
**Placement:** Existing PARALLAX PR #96 branch only.  
**Primary scope:** RC-16 / RC-21. Cross-check: authority-state/revocation-source universe, expected-universe provenance, proposition-bound witness authority, backup/restore/recovery root, verifier authority comparability at exact join cut; impacts to RC-17, manifest, atomic join and reinstatement.

## 0. Executive disposition

**V0.15: AGREE DIRECTION / MATERIAL SPECIFICATION IMPROVEMENT / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.**

V0.15 correctly separates several propositions that V0.14 left too close together:

- current issuer state from completeness of the sources empowered to change that state;
- immutable content commitment from authority and completeness of the expected universe;
- permission to read source domains from authority to attest a cross-domain proposition;
- service/configuration separation from independence of backup, restore and recovery control;
- per-verifier freshness at read time from authority-state comparability at one exact join cut.

These are substantive improvements, not merely additional labels. But V0.15 remains a design draft. It identifies the missing authority and evidence relations without supplying authorized governance premises or a complete acceptance oracle for them. In particular, the exact authority that defines the issuer/revocation-source universe, expected-universe omission boundary, proposition-specific witness competence, recovery-root dependency boundary and join-cut authority comparison remains OPEN. This review does not invent those authorities or select technical primitives.

| Area | Disposition | Reason |
|---|---|---|
| Authority-state / revocation-source universe | AGREE DIRECTION / PARTIAL | Correctly separates issuer state from state-publication sources; recursive completeness and conflict/freshness oracle remain unresolved |
| Expected-universe provenance | AGREE DIRECTION / PARTIAL | Correctly separates authority, completeness and content/page integrity; omission boundary still requires an authorized independent basis |
| Proposition-bound witness authority | AGREE DIRECTION / PARTIAL | Correct distinction; no supplied authority matrix or proposition-specific competence proof |
| RC-16 offline finality / fencing | PARTIAL | Offline branch remains non-accepting, but authority to define complete recovery universe and finality remains OPEN |
| RC-21 claim scope / failure universe / lineage | PARTIAL | Better universe provenance; exact claim-cut lineage and closure-to-ACK/read-back binding still need an acceptance oracle |
| Dependency / common restore root | AGREE DIRECTION / PARTIAL | Backup/restore authority is correctly included; dependency-universe completeness and predicate-specific sufficiency remain OPEN |
| Manifest / exact join cut | AGREE DIRECTION / PARTIAL | Freshness vs comparability is correctly separated; authorized cut, ordering and cross-verifier comparison rule remain OPEN |
| Atomic join / negative-state preservation | PARTIAL | Required failure states are named; lifecycle rules preventing retry/recovery from clearing them are not yet fully decidable |
| RC-17 / reinstatement cross-impact | PARTIAL | Same universe/authority distinctions apply; runtime and external re-entry evidence remains outside this formal review |

## 1. V15-P01 — RC-16: an offline branch can be absent from both the issuer-state register and the declared recovery universe

**Counterexample:** A transfer claim is issued by an issuer whose current register entry is valid and whose visible revocation sources report no suspension or scope narrowing. The recovery inventory is content-committed and all pages/cursors verify. However, a disaster-recovery authority or delegated recovery journal capable of restoring an earlier issuer-state snapshot is omitted from the publication-source universe and from the expected recovery universe. The omitted root contains an older but still accepted issuer state and a competing successor witness. On reconnect, the restored branch publishes a competing successor or replays an authority state predating revocation. The current snapshot is internally immutable and page-complete, but it is complete only relative to an incomplete authority-defined universe.

- **Fixture:** Keep issuer and listed revocation channels valid; omit one authority-bearing DR/restore publication source; commit the enumerated recovery pages; create competing successor W2 in the omitted recovery root; settle W1 using the listed snapshot; restore/reconnect the omitted root and replay W2 or stale authority state.
- **Oracle:** issuer authority and state-at-time; authority to publish grant/revocation/suspension/scope narrowing; complete publication-source universe; authority and provenance of recovery-universe definition; restore-root identity and generation; predecessor/successor lineage; anti-rollback; offline branch disposition; finality/fencing authority for the exact transfer proposition; persisted settlement and dual-ledger read-back.
- **False-positive risk:** A passive archival backup that cannot publish authority state or produce an actionable successor is not automatically an authority-bearing branch. A byte-identical copy is not a competing successor. The test must classify capabilities and authority, not reject every backup.
- **FORMAL:** V0.15 §§2, 3 and 5 improve the model by making revocation-source and recovery authority explicit. Yet if the authority defining those universes is itself omitted from the expected universe, an immutable root and complete page walk still certify the wrong set. A branch that can restore authority state or publish a successor cannot be excluded merely because the current issuer register does not list it. RC-16 global finality remains unproved until the authorized recovery/finality boundary is complete.
- **SOURCE:** Would inspect issuer-state ingestion, revocation publication, delegated authorities, backup/restore manifests, DR journal replay, replica enrollment, fencing and settlement gate.
- **RUNNER:** Generate W2 and a stale authority-state publication under an omitted restore root; settle W1 using the declared inventory; restore the omitted root; assert no prior ACCEPT is treated as globally final and the late branch cannot silently create a second successor.
- **HOST:** Requires independent inventory of actual restore roots, recovery journals, authority publication channels, fencing enforcement and durable read-back from every relevant ledger.
- **NOT TESTABLE:** If the authority-bearing recovery and revocation-source universes cannot be independently established, global finality and authority-state completeness are NOT TESTABLE. Keep RC-16 non-settled / non-accepting. No consensus or fencing mechanism is selected here.

## 2. V15-P02 — RC-21: claim lineage can remain apparently stable while a join-cut scope narrowing changes which failure domains and closure obligations belong to the claim

**Counterexample:** A DURABLE claim C is created under profile P and topology generation T7. Its failure register F7 is authorized for the declared scope; producer and consumer closures are each complete and share a transaction/claim label. Before ACK, an authorized scope-narrowing or profile-supersession publication becomes effective at the relevant claim cut, or the service boundary changes to T8 and moves recovery/key custody into a separately governed domain. One verifier evaluates against P/T7/F7 while another evaluates against the narrowed P'/T8/F8. Both authority snapshots are individually fresh at their respective read times. The producer/consumer closures and receipt/commit records remain labelled C, but the claim's failure universe and required recovery obligations no longer refer to the same effective claim lineage. ACK may therefore join locally valid evidence from incompatible scope generations.

- **Fixture:** Create C under P/T7/F7; create producer and consumer closure snapshots; publish scope narrowing/profile supersession or topology T8 before the exact ACK join cut; let verifier A retain a fresh-at-read P/T7 snapshot and verifier B read fresh P'/T8; reuse C and transaction labels; attempt ACK; inject retry/recovery from the earlier generation.
- **Oracle:** immutable claim identity plus authorized profile/version; authority-state and revocation-source completeness; effective scope/exclusions at exact claim cut; topology and failure-register generation; mapping from each in-scope failure domain to claim obligations; producer/consumer membership and causal cuts; receipt→commit→ACK→recovery→read-back lineage; verifier authority-state comparability; negative-state persistence across retries.
- **False-positive risk:** A legitimate narrow DURABLE profile must not be rejected for excluding failure classes outside its authorized scope. Different wall-clock read times are not themselves a defect. A valid migration may use different versions if an authorized equivalence/supersession relation proves both represent the same claim proposition at the join cut.
- **FORMAL:** V0.15 §6 addresses exact join-cut comparability, while §§2–3 improve the authority and expected-universe inputs. It still does not define who authoritatively fixes the claim cut, how simultaneous scope/topology transitions are ordered, or the relation that proves F7/F8 and producer/consumer closures belong to one claim lineage. Shared claim ID, transaction tuple, fresh individual snapshots or local PASS cannot establish that relation.
- **SOURCE:** Would inspect profile selection, scope-narrowing publication, topology generation, failure-register resolution, producer/consumer membership, closure sealing, receipt/commit/ACK gate, retries and recovery lineage.
- **RUNNER:** Interleave profile narrowing, topology change, failure-register replacement, producer reinstatement, consumer reconnect, late append, retry and ACK. Assert that mixed-generation closure evidence cannot produce terminal DURABLE ACCEPT unless an authorized same-claim-cut compatibility proof exists.
- **HOST:** Requires independent read-back of deployed topology, metadata/key/recovery boundary, membership generations, persisted claim/receipt/commit/ACK records and recovery state.
- **NOT TESTABLE:** If no authorized ordering and claim-cut rule binds profile, exclusions, topology, failure universe and all closure evidence, RC-21 scope/lineage is NOT TESTABLE. Preserve PARTIAL / NON-ACCEPTING.

## 3. V15-P03 — Expected-universe omission: a correctly committed root and complete pagination can still omit an authorized shard through a shared restore/rollback root

**Counterexample:** The expected-universe authority publishes universe U at generation G9. The universe manifest, root and all pages are immutable and complete. Two independent enumeration services independently verify U, but both consume the same registry/authority catalogue restored from backup root R. R predates enrollment of shard S or the publication of a new authority-bearing revocation channel. The current service registry appears internally consistent because the same restore event rolled back both the catalogue and its generation marker. S is omitted from U, while the content root and pagination are perfectly correct for U. The system incorrectly promotes KNOWN_SUBGRAPH_ONLY to global completeness.

- **Fixture:** Enroll an authorized shard/source S after backup R; roll back both enumeration services and registry catalogue to R; keep root/page commitments internally valid; enumerate and commit U without S; attempt global acceptance; later restore current catalogue and reveal S.
- **Oracle:** expected-universe authority and authority-at-time; independent provenance of catalogue generation; authority-bearing shard/publication-source discovery boundary; restore/rollback authority and root lineage; anti-rollback generation; page/cursor coverage and content integrity; explicit distinction between known-subgraph closure and global completeness.
- **False-positive risk:** A shard that is outside the claim's authorized scope or has no relevant authority must not be forced into the universe. A shared backup provider alone does not prove omission; the failure is that the common restore root can roll back the very authority catalogue used to define completeness without independent detection.
- **FORMAL:** V0.15 §3 correctly says root commitment and page integrity do not prove expected-universe completeness. §5 correctly expands dependency disclosure to backup/restore. But if both the universe authority catalogue and its claimed generation are restored from one root, nominally separate enumerators cannot independently establish omission completeness. The design needs an authorized independent omission boundary; this review does not choose its implementation.
- **SOURCE:** Would inspect shard/issuer enrollment, registry authority, catalogue generation, backup/restore roots, rollback controller, pagination and global-closure promotion.
- **RUNNER:** Add S, snapshot R, roll back all catalogue consumers to R, verify the old root/pages, then attempt GLOBAL-UNIVERSE-COMPLETE. Assert the result remains KNOWN_SUBGRAPH_ONLY / EXPECTED_UNIVERSE_INCOMPLETE absent independent generation/provenance evidence.
- **HOST:** Requires inventory of actual registry replicas, backup roots, restore authority, generation persistence and independent shard enrollment evidence.
- **NOT TESTABLE:** If expected-universe provenance and its omission boundary share an unqualified restore root, global completeness is NOT TESTABLE even when all hashes and pages pass.

## 4. V15-P04 — Proposition-bound witness authority: a source reader can attest observations without being authorized to certify cross-domain causal compatibility or finality

**Counterexample:** Witness issuer W has read access to source A and source B, and may sign a statement that it observed both source snapshots. W is not authorized to decide whether A's event frontier causally precedes B's settlement frontier, whether a late event invalidates the join, or whether the transfer is final despite an offline recovery branch. W signs a cross-domain witness anyway, and the verifier checks only W's source-read permissions and signature validity. The evidence is authentic as a report of two reads but unauthorized as proof of the causal/finality proposition used for ACCEPT.

- **Fixture:** Give W read permission to A and B; withhold cross-domain causal-compatibility and finality authority; create non-coincident snapshots or a late event; let W sign a witness claiming compatible/final; verify with a signature-only or source-permission-only rule.
- **Oracle:** separate source-read, witness-issuance, cross-domain causal-compatibility and finality/settlement authorities; exact proposition type; subject/operation/scope/epoch/cut; source snapshot identity and causal relation evidence; late-event, replica-lag, membership-transition and recovery-branch disposition.
- **False-positive risk:** A source reader may validly attest raw observations or provide evidence to an authorized adjudicator. The finding does not prohibit that. It prohibits silently promoting read permission or generic signing authority into competence to certify a different proposition.
- **FORMAL:** V0.15 §4 makes the necessary distinction. However, the draft does not provide an authorized proposition-to-issuer competence relation or define who adjudicates causal/finality evidence. A signature can authenticate who made the statement; it cannot confer authority over the statement's proposition. If this relation is missing, the result must remain WITNESS_PROPOSITION_UNAUTHORIZED / WITNESS_FINALITY_AUTHORITY_MISSING.
- **SOURCE:** Would inspect capability/role policy, witness issuance API, cross-domain verifier, causal frontier construction, late-event handling and settlement gate.
- **RUNNER:** Generate witnesses from issuers holding only source-read permissions; vary proposition type, domain, cut and late events. Assert source observation may be retained as evidence but cannot satisfy causal compatibility or finality acceptance.
- **HOST:** Requires independent evidence that deployed authorization enforcement distinguishes read, witness, causal adjudication and finality powers, plus actual settlement read-back.
- **NOT TESTABLE:** Without an authorized proposition-bound competence source, cross-domain compatibility and finality are NOT TESTABLE. Do not infer them from read access, key possession or signature validity.

## 5. V15-P05 — Join-cut comparability can fail despite fresh snapshots when scope narrowing is published through an omitted or delayed authority channel

**Counterexample:** Verifier V1 reads authority snapshot A1 from the known registry and V2 reads A2 from a second replica. Both snapshots are within their local freshness windows. A scope-narrowing publication is effective before join cut J but is delayed or omitted from the known publication-source universe because an authorized revocation channel was not enumerated or its restore root rolled back. V1 sees the pre-narrowing state; V2 sees the post-narrowing state. The joiner compares timestamps/TTL or accepts each verifier's local freshness, but has no complete authority-state source universe and no rule proving both states comparable at J. A proof set can then combine one verifier's broad-scope PASS with another verifier's narrowed-scope PASS.

- **Fixture:** Publish scope narrowing effective at J through a delayed/omitted authority channel; make A1 and A2 each locally fresh; vary propagation and restore order; submit proofs from both verifiers; retry after the narrowing arrives.
- **Oracle:** complete authority-state/revocation-source universe; publication ordering and effective-time semantics; anti-rollback; exact join cut J; verifier build and authority snapshot provenance; scope at J; cross-verifier semantic comparability; proof-to-manifest binding; negative-state persistence.
- **False-positive risk:** Different replicas or snapshot timestamps are acceptable if an authorized ordering and equivalence relation proves identical applicability at J. The test is not byte equality or equal wall-clock time; it is same-proposition authority comparability.
- **FORMAL:** V0.15 §6 correctly rejects independent TTL freshness as sufficient. But exact-cut comparison cannot be stronger than its revocation-source universe. If an authorized narrowing publication can be omitted, both snapshots may look fresh and mutually plausible while being incomplete. Therefore §6 depends on §2's authority-state universe and §3's expected-universe provenance; the modules cannot be accepted independently.
- **SOURCE:** Would inspect publication channels, registry replication, effective-time ordering, rollback, verifier cache invalidation, join-cut selection and proof aggregation.
- **RUNNER:** Interleave narrowing publication, delayed channel delivery, registry rollback, two fresh verifier reads, join and retry. Assert no ACCEPT while authority-state completeness or same-cut comparability is unresolved; verify stale broad-scope proof cannot be laundered by retry.
- **HOST:** Requires actual publication-source inventory, replication/freshness enforcement, verifier cache state, joiner visibility and immutable proof/read-back records.
- **NOT TESTABLE:** If publication-source completeness or exact-cut ordering is unresolved, verifier authority comparability is NOT TESTABLE; retain JOIN_CUT_SCOPE_CONFLICT / AUTHORITY_STATE_INCOMPLETE.

## 6. V0.14 counterexample disposition: removed, narrowed, or still live?

| V0.14 counterexample family | V0.15 effect | Disposition |
|---|---|---|
| RC-21 profile/topology/failure-universe mismatch | Adds authority-state and expected-universe provenance; §6 adds exact join-cut comparability | **NARROWED, NOT ELIMINATED** — no complete claim-cut/closure-lineage oracle |
| RC-16 omitted offline recovery branch | §5 includes backup/restore/recovery authority; §4 separates finality authority | **NARROWED, NOT ELIMINATED** — omitted recovery root can also omit its own authority/publication source |
| Shared observer/dependency blind spot | §5 expands dependency candidates to backup/restore/DR roots | **NARROWED, NOT ELIMINATED** — completeness and predicate-specific sufficiency still lack an independent oracle; RC-17 remains cross-impact |
| Manifest verifier freshness / join visibility | §6 adds exact join-cut authority comparability | **NARROWED, NOT ELIMINATED** — depends on complete revocation-source universe and authorized cut/ordering |
| Offline external artifact / reinstatement | New universe distinctions improve the model but no new external re-entry enforcement evidence is supplied | **NOT ELIMINATED** — offline consumer freshness and global egress authority remain open |

V0.15 does more than rename fields: it introduces necessary distinctions and explicit negative states. But the five V0.14 families remain live as adversarial cases wherever the new authority/completeness premises are unresolved.

## 7. Cross-module acceptance conditions

- **RC-16:** authority-bearing issuer, revocation and recovery-source universe; expected-universe provenance; recovery-root and journal lineage; proposition-specific finality authority; offline branch disposition; no settled state while any relevant branch is unresolved.
- **RC-21:** claim profile and exclusions authorized at one exact claim cut; topology/failure-universe generation; producer and consumer membership/closure cuts; proposition-authorized compatibility witness; receipt→commit→ACK→recovery→read-back lineage; no mixed-generation ACCEPT.
- **Expected universe:** authority to define membership; independent omission boundary; restore/rollback generation provenance; immutable content and complete page/cursor evidence as a separate layer.
- **Witness:** source-read authority, witness-issuance authority, causal-compatibility authority and finality authority remain separate predicates.
- **Dependency:** include authority-bearing backup/restore/DR/rollback paths; disclose common roots; do not infer independence from service or key separation.
- **Manifest / atomic join:** all verifier authority states must be comparable at the same authorized join cut; publication-source universe complete; proof set, linearization/visibility, retry/recovery and immutable audit lineage remain bound.
- **RC-17 / reinstatement:** dependency/channel universe must include authority-bearing restore and re-entry paths; registered/known closure must not be promoted to global closure without the corresponding completeness and enforcement evidence.
- **Negative states:** AUTHORITY_STATE_INCOMPLETE, REVOCATION_SOURCE_UNIVERSE_INCOMPLETE, EXPECTED_UNIVERSE_AUTHORITY_UNVERIFIED, EXPECTED_UNIVERSE_INCOMPLETE, KNOWN_SUBGRAPH_ONLY, WITNESS_PROPOSITION_UNAUTHORIZED, WITNESS_FINALITY_AUTHORITY_MISSING, COMMON_RESTORE_AUTHORITY_UNKNOWN, DEPENDENCY_UNIVERSE_INCOMPLETE, VERIFIER_AUTHORITY_CUT_INCOMPARABLE and JOIN_CUT_SCOPE_CONFLICT must retain provenance across retry, recovery, restore and re-evaluation. A later successful local check cannot erase an unresolved earlier cause without an authorized supersession/revalidation event.

## 8. Evidence classification and boundary

| Evidence class | This review |
|---|---|
| GOVERNANCE | OPEN / NOT PROVIDED — no institutional authority, owner or policy selected |
| SPECIFICATION | V0.15 text reviewed; acceptance-critical relations remain partial |
| FORMAL | Five modeled counterexamples and conditional oracles specified in this report |
| SOURCE | NOT EXECUTED |
| RUNNER | NOT EXECUTED |
| HOST | NOT EXECUTED |
| E3 | NOT EXECUTED |

- The five findings are modeled contract-level failure paths, not observed implementation defects.
- No engineering source inspected or modified.
- No Runner, Host or E3 executed.
- No other seat's fifteenth-round report read, cited or used.
- No LIHUOAISYS MAIN, PR #97/#99, PR #185/#186, or other seat branch modified.
- Only this report is added to PARALLAX's existing PR #96 branch.
- No merge/deploy/Core/Host integration; no Issue/PR closed.
- No root, owner, policy, primitive, precedence, time/finality mechanism, failure model, scope policy, numeric threshold, digest grammar, transaction primitive or normative vector selected.

## 9. Final assessment

**V0.15: AGREE DIRECTION / MATERIAL SPECIFICATION IMPROVEMENT / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.**

The five new distinctions are necessary and materially improve the contract. They do not yet close the recursion: the authority that defines the state-source universe must itself have a defensible provenance and omission boundary; the expected universe must be more than an immutable commitment; a witness must be competent for the exact proposition; recovery roots must be included when they can change authority or finality; and all verifier states must be comparable against one authorized join cut. RC-16 and RC-21 remain non-accepting wherever any of those relations is unknown. V0.14 counterexamples are narrowed, not eliminated.

**End of PARALLAX Repair Contract V0.15 Fifteenth Review 001.**