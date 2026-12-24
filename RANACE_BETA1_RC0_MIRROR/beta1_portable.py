"""Portable SAVE bundle contract. Import is quarantine-only and carries no authority."""
from __future__ import annotations
from beta1_contracts import ContractError, digest, validate_checkpoint

FORMAT = "ranace.beta1.portable-save/0.1"

def export_portable_save(checkpoint, *, exported_at, source_manifest_digest=None):
    cp = validate_checkpoint(checkpoint)
    if not isinstance(exported_at, str) or not exported_at.strip():
        raise ContractError("PORTABLE_EXPORTED_AT_REQUIRED")
    if source_manifest_digest is not None and (not isinstance(source_manifest_digest, str) or not source_manifest_digest):
        raise ContractError("PORTABLE_SOURCE_MANIFEST_DIGEST")
    body = {
        "format": FORMAT,
        "checkpoint": cp,
        "exported_at": exported_at,
        "source_manifest_digest": source_manifest_digest,
        "authority": "NOT_CARRIED",
        "grant": None,
        "host_verified": False,
        "dispatch": False,
    }
    return {**body, "bundle_digest": digest(body)}

def inspect_portable_save(bundle, *, expected_owner=None, expected_namespace=None):
    required = {"format", "checkpoint", "exported_at", "source_manifest_digest",
                "authority", "grant", "host_verified", "dispatch", "bundle_digest"}
    if not isinstance(bundle, dict) or set(bundle) != required or bundle.get("format") != FORMAT:
        raise ContractError("PORTABLE_BUNDLE_SCHEMA")
    core = {k: v for k, v in bundle.items() if k != "bundle_digest"}
    if digest(core) != bundle["bundle_digest"]:
        raise ContractError("PORTABLE_BUNDLE_DIGEST_MISMATCH")
    if not isinstance(bundle["exported_at"], str) or not bundle["exported_at"].strip():
        raise ContractError("PORTABLE_EXPORTED_AT_INVALID")
    source_pin = bundle["source_manifest_digest"]
    if source_pin is not None and (not isinstance(source_pin, str) or not source_pin.strip()):
        raise ContractError("PORTABLE_SOURCE_MANIFEST_DIGEST")
    if bundle["authority"] != "NOT_CARRIED" or bundle["grant"] is not None or bundle["host_verified"] is not False or bundle["dispatch"] is not False:
        raise ContractError("PORTABLE_AUTHORITY_ESCALATION")
    cp = validate_checkpoint(bundle["checkpoint"], expected_owner=expected_owner, expected_namespace=expected_namespace)
    return {
        "standing": "QUARANTINED_REFERENCE",
        "checkpoint": cp,
        "bundle_digest": bundle["bundle_digest"],
        "authority": "NOT_CARRIED",
        "grant": None,
        "host_verified": False,
        "dispatch": False,
        "authority_recheck_required": True,
    }
