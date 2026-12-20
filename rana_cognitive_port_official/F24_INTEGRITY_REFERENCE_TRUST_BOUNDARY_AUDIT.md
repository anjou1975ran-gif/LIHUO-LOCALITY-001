# F24｜Official Cognitive Port Integrity Reference Trust-Boundary Audit

**Status:** PINNED OFFICIAL SOURCE SNAPSHOT / TESTABLE PROTOTYPE BOUNDARY / NO CONTRACT CHANGE  
**Official source branch:** `LIHUOAISYS:rana/cognitive-port-contract-20261220`  
**Official source snapshot HEAD:** `a1c076a952acb8569392b15ebcb009a6ba28d23d`  
**Mirror branch:** `e3/f24-integrity-reference-trust-boundary-20261220`

## 1. Research question

What does the official Cognitive Port prototype actually establish when it accepts an `integrity_ref`, and where must content integrity, artifact trust, provenance, and authorization be established?

## 2. Direct source observations

The pinned official source snapshot contains four previously verified source blobs (4/4 exact match):
- `cognitive_port.py`: `9d2bb20d978d7375fd58a012930264e0bd6b45e2`
- `test_cognitive_port.py`: `affa907420af41439618a694f530b8e78df533c6`
- `cognitive_resource.schema.json`: `2d47c5f19cc39cf15bccd7ce8f12a1a8666fd648`
- `requirements-dev.txt`: `a2066096ac21fb1b2ef77e1222a247bc1472e765`

### 2.1 integrity_ref is a presence/text field in the prototype

- Method descriptor validation sends `integrity_ref` through `_text(...)`.
- The JSON Schema points to `NonEmptyString`.
- A digest-looking string and an opaque artifact-reference string are both accepted as long as non-empty.
- The prototype has no content-digest calculator, digest verifier, artifact resolver, registry client or artifact trust verifier.
- EquipmentDescriptor currently has no `integrity_ref` field.

Therefore the field's contract-level alternatives ("immutable content digest or trusted artifact reference") are not discriminated or verified by this prototype. The current validator establishes only non-empty textual presence.

### 2.2 Evidence and reviewer refs are also not resolved

The docstring for `transition_cultivation` explicitly states that evidence/reviewer references are presence checks only, not verification. The implementation checks that strings are present, but does not resolve them to evidence objects or authenticate a reviewer.

### 2.3 Sharing authorization is explicitly a prototype input flag

The same function documents `sharing_authorized` as a caller-supplied prototype flag, not a trusted grant. Production promotion/sharing must be checked by the authoritative grant boundary and an independently evidenced review record.

This is consistent with the engineering contract:
- RanaCore remains the existing authoritative A/B/C identity, grant, event, job, delivery and audit boundary.
- Local grant snapshots are test/input shapes, not production authority.
- `sharing_scope` is classification, not a grant.
- DISCOVER, READ, INVOKE, export, modification, derivation, publication and sharing are distinct permissions.
- Relationship-shared resources require a separate relationship contract.

## 3. F24 focused tests

The F24 test suite is added outside the four pinned official source blobs. It does not modify them.

It checks:
1. An opaque, unresolved artifact reference is accepted as non-empty text.
2. A SHA-256-looking value is not checked against resource content.
3. An unresolvable artifact URI is accepted; no resolver/trust-verifier function exists in the pinned module.
4. Evidence/reviewer refs are accepted by presence only.
5. The caller-supplied sharing flag can satisfy the prototype transition check, matching its explicit non-production docstring.
6. Empty `integrity_ref` is rejected.

The tests are boundary characterization, not claims that the prototype is intended to be a production trust service.

## 4. Four distinct assertions that must not be collapsed

| Assertion | What it establishes | What it does not establish |
|---|---|---|
| Content integrity | Bytes match a declared digest | Who published them, ownership, rights or permission to use |
| Artifact authenticity / provenance | Artifact came through an authenticated source or attested build chain | Recipient is authorized to read, invoke, derive or redistribute |
| Resource identity / lineage | Which resource/version and source lineage are being referenced | That the reference is trusted or the content is unchanged |
| Authorization | This Actor may perform this action on this exact resource/version, scope and destination | That the artifact bytes are authentic or digest-valid |

A correct design must preserve these separate claims. A hash is not a grant; a registry URI is not a trust decision; provenance is not permission; a permission does not prove bytes match a digest.

## 5. Candidate boundary architecture — not adopted

The least duplicative design is to keep RANA as a consumer of existing authority rather than creating a second trust/identity Core:

1. **Descriptor layer:** carries resource identity/version, provenance references, access-policy reference, sharing classification, and a typed integrity/artifact reference.
2. **Artifact resolution layer:** resolves an artifact reference through a configured trusted registry/store, returning immutable content identity, media/type, version and retrieval evidence. Resolution alone does not grant use.
3. **Integrity verification layer:** if the reference is a digest, verifies retrieved bytes against the declared digest using an explicitly identified digest algorithm. If it is an artifact ID, the trusted registry must return a content identity/digest or authenticated immutable object version.
4. **Publisher/provenance trust layer:** verifies the source/publisher or attestation under the applicable trust policy. A cryptographic signature/attestation supports authenticity claims but does not create resource rights.
5. **RanaCore authorization layer:** checks the authenticated Actor, actual RANA instance, exact resource/version, action, data domain, concrete scope, destination, expiry and revocation. This remains the sole authoritative grant boundary.
6. **Audit/event layer:** records which artifact/version was resolved, which integrity/authenticity checks ran, which authority decision was used, and the outcome. Do not store private source payloads in the descriptor or logs by default.

These are logical responsibilities, not a demand for six services or a second Core. Existing Host/RanaCore components may own several of them, provided their authority and evidence are explicit.

## 6. Contract questions before implementation

- Is `integrity_ref` required for both Method and Equipment, or only for packaged method content?
- Must the field distinguish `CONTENT_DIGEST` from `TRUSTED_ARTIFACT_REF` explicitly?
- Which digest algorithms and immutable artifact identity forms are allowed?
- Which registry/store is trusted, who controls its trust roots, and how are key/registry revocation and rotation handled?
- What provenance/attestation is required for private, project, organization, relationship and public scopes?
- Does the consumer verify on every retrieval, cache by immutable digest, or rely on a signed registry assertion?
- Which exact RanaCore/Host operation is authoritative for READ, INVOKE, EXPORT, DERIVE and SHARE?
- How are revoked grants and revoked signing keys handled for already cached artifacts?
- How is historical verification retained after an algorithm or trust root is retired?

## 7. Security and failure cases that must fail closed

- Empty, malformed or ambiguous reference.
- Digest mismatch or unsupported digest algorithm.
- Artifact URI unresolved, mutable tag only, or registry unavailable.
- Publisher signature/attestation invalid, unknown, expired or revoked.
- Provenance chain incomplete or source consent/rights missing.
- Resource version mismatch between descriptor, registry object and grant.
- Correct digest but wrong Actor, scope, destination or action.
- READ grant incorrectly treated as INVOKE/EXPORT/DERIVE/SHARE authority.
- Cached artifact remains usable after required revocation or policy invalidation.
- Caller-supplied boolean or descriptor field is mistaken for a trusted authorization result.

## 8. Current conclusion

**The official prototype validates the presence of an integrity reference; it does not verify content integrity, artifact resolution, publisher authenticity, provenance evidence, or production sharing authority.**

This is consistent with the explicitly local, deterministic, unaccepted prototype boundary. It is not a production security incident and does not justify adding a second trust/grant Core.

The most important design invariant is:

`CONTENT_INTEGRITY != ARTIFACT_AUTHENTICITY != RESOURCE_RIGHTS != ACTION_AUTHORIZATION`

## 9. Decision status

No new schema or code behavior is adopted. No official source blob is changed. No registry, trust root, signer, artifact store, RanaCore adapter or Host integration is created. No grant, review or sharing authority is simulated as production.

The next engineering prerequisite is to define the typed reference semantics and identify the existing authoritative Host/RanaCore interfaces, then conduct an independent threat/data-flow review before any implementation.
