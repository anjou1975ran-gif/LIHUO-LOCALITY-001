"""Per-seat Beta manifest contract. It is configuration, never identity or authority."""
from __future__ import annotations
import re
from beta1_contracts import ContractError, digest

FORMAT = "ranace.beta1.seat-manifest/0.1"
REQUIRED = {
    "format", "seat_id", "owner_id", "namespace", "profile_version",
    "runtime_version", "equipment_refs", "source_refs", "constraints",
    "mode", "host_mode", "authority_mode", "grants_included", "created_at",
    "manifest_digest",
}

def create_seat_manifest(*, seat_id, owner_id, namespace, profile_version,
                          runtime_version, equipment_refs, source_refs,
                          constraints, created_at, host_mode="UNBOUND"):
    if not isinstance(seat_id, str) or not re.fullmatch(r"LH-N-\d{3}", seat_id):
        raise ContractError("SEAT_ID_INVALID")
    if not isinstance(owner_id, str) or not re.fullmatch(r"NODE-\d{3}", owner_id):
        raise ContractError("SEAT_OWNER_INVALID")
    if not isinstance(namespace, str) or not namespace.startswith(seat_id + "/"):
        raise ContractError("SEAT_NAMESPACE_MISMATCH")
    for name, value in (("profile_version", profile_version), ("runtime_version", runtime_version), ("created_at", created_at)):
        if not isinstance(value, str) or not value.strip():
            raise ContractError("SEAT_" + name.upper() + "_REQUIRED")
    if host_mode not in {"UNBOUND", "EPHEMERAL"}:
        raise ContractError("SEAT_HOST_MODE_NOT_ALLOWED")
    for name, values in (("equipment_refs", equipment_refs), ("source_refs", source_refs), ("constraints", constraints)):
        if not isinstance(values, list) or any(not isinstance(x, str) or not x.strip() for x in values):
            raise ContractError("SEAT_" + name.upper() + "_SCHEMA")
        if len(values) != len(set(values)):
            raise ContractError("SEAT_" + name.upper() + "_DUPLICATE")
    body = {
        "format": FORMAT, "seat_id": seat_id, "owner_id": owner_id,
        "namespace": namespace, "profile_version": profile_version,
        "runtime_version": runtime_version, "equipment_refs": list(equipment_refs),
        "source_refs": list(source_refs), "constraints": list(constraints),
        "mode": "TEST_FIXTURE_ONLY", "host_mode": host_mode,
        "authority_mode": "RECHECK_REQUIRED", "grants_included": False,
        "created_at": created_at,
    }
    return {**body, "manifest_digest": digest(body)}

def validate_seat_manifest(manifest, *, expected_seat=None, expected_owner=None):
    if not isinstance(manifest, dict) or set(manifest) != REQUIRED or manifest.get("format") != FORMAT:
        raise ContractError("SEAT_MANIFEST_SCHEMA")
    core = {k: v for k, v in manifest.items() if k != "manifest_digest"}
    if digest(core) != manifest["manifest_digest"]:
        raise ContractError("SEAT_MANIFEST_DIGEST_MISMATCH")
    # Re-run the constructor to enforce the complete field/type/list schema,
    # not just the digest and authority flags.
    rebuilt = create_seat_manifest(
        seat_id=manifest["seat_id"], owner_id=manifest["owner_id"],
        namespace=manifest["namespace"], profile_version=manifest["profile_version"],
        runtime_version=manifest["runtime_version"], equipment_refs=manifest["equipment_refs"],
        source_refs=manifest["source_refs"], constraints=manifest["constraints"],
        created_at=manifest["created_at"], host_mode=manifest["host_mode"],
    )
    if rebuilt != manifest:
        raise ContractError("SEAT_MANIFEST_CANONICAL_SCHEMA")
    if expected_seat is not None and manifest["seat_id"] != expected_seat:
        raise ContractError("SEAT_MANIFEST_SEAT_MISMATCH")
    if expected_owner is not None and manifest["owner_id"] != expected_owner:
        raise ContractError("SEAT_MANIFEST_OWNER_MISMATCH")
    if not manifest["namespace"].startswith(manifest["seat_id"] + "/"):
        raise ContractError("SEAT_MANIFEST_NAMESPACE_MISMATCH")
    return dict(manifest)

def import_seat_manifest(manifest, *, expected_seat=None, expected_owner=None):
    profile = validate_seat_manifest(manifest, expected_seat=expected_seat, expected_owner=expected_owner)
    return {
        "standing": "QUARANTINED_REFERENCE",
        "profile": profile,
        "identity_authenticated": False,
        "host_verified": False,
        "grant": None,
        "dispatch": False,
        "authority_recheck_required": True,
    }
