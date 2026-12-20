"""Local, deterministic RANA Cognitive Port contract validator.

This module is a reference prototype only. It does not authenticate Actors,
issue grants, access private memories, invoke methods/equipment, or perform
network/Host side effects. Grant records are explicit test/input snapshots.
"""
from __future__ import annotations

import copy
import hashlib
import json
from typing import Any

# Logical data domains from Issue #162 Design Increment 002.
SCOPES = {
    "ACTOR_PRIVATE",
    "PROJECT_SCOPED",
    "ORGANIZATION_CONTROLLED",
    "RELATION_SHARED",
    "PUBLIC_EXTERNAL",
}
VALIDATION_STATES = {
    "EXPERIENCE_RECORDED",
    "PATTERN_OBSERVED",
    "METHOD_HYPOTHESIS",
    "CANDIDATE_DRAFT",
    "VALIDATION_PENDING",
    "VALIDATED_WITHIN_SCOPE",
    "SHAREABLE_WITH_AUTHORIZATION",
    "DEPRECATED",
    "REVOKED",
}
TRANSITIONS = {
    "EXPERIENCE_RECORDED": {"PATTERN_OBSERVED", "DEPRECATED"},
    "PATTERN_OBSERVED": {"METHOD_HYPOTHESIS", "DEPRECATED"},
    "METHOD_HYPOTHESIS": {"CANDIDATE_DRAFT", "DEPRECATED"},
    "CANDIDATE_DRAFT": {"VALIDATION_PENDING", "DEPRECATED"},
    "VALIDATION_PENDING": {"VALIDATED_WITHIN_SCOPE", "CANDIDATE_DRAFT", "DEPRECATED"},
    "VALIDATED_WITHIN_SCOPE": {"SHAREABLE_WITH_AUTHORIZATION", "DEPRECATED", "REVOKED"},
    "SHAREABLE_WITH_AUTHORIZATION": {"DEPRECATED", "REVOKED"},
    "DEPRECATED": {"REVOKED"},
    "REVOKED": set(),
}
METHOD_REQUIRED = {
    "method_id", "version", "title", "summary", "method_kind",
    "problem_classes", "intended_outcomes", "required_inputs",
    "procedure_contract", "output_contract", "preconditions",
    "applicability", "known_limits", "failure_modes", "counterexamples",
    "equipment_dependencies", "model_compatibility", "provenance",
    "validation_state", "validation_evidence", "access_policy_ref", "sharing_scope",
    "integrity_ref", "supersedes", "derived_from",
}
EQUIPMENT_REQUIRED = {
    "equipment_id", "version", "kind", "purpose", "capability_contract",
    "runtime_requirements", "capacity", "data_handling", "access_policy_ref",
    "availability", "known_failure_modes", "sharing_scope", "integrity_ref",
}
PROVENANCE_REQUIRED = {
    "source_actor_refs", "contributor_refs", "source_experience_refs",
    "creation_method",
}


class PortError(ValueError):
    """Stable, machine-readable validation error."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def _text(value: Any, field: str) -> str:
    if type(value) is not str or not value.strip() or len(value) > 512:
        raise PortError("INVALID_" + field.upper())
    return value


def _string_list(value: Any, field: str) -> list[str]:
    if type(value) is not list:
        raise PortError("INVALID_" + field.upper())
    result = [_text(item, field) for item in value]
    if len(result) != len(set(result)):
        raise PortError("DUPLICATE_" + field.upper())
    return result


def _unknown_fields_code(code: str, fields: Any) -> str:
    # Do not sort, stringify, or repr attacker-controlled non-string mapping keys.
    # JSON object keys are strings, but the in-memory Python API can receive any
    # hashable key. Preserve detailed diagnostics only for exact built-in strings.
    if any(type(field) is not str for field in fields):
        return code + "_UNKNOWN_FIELDS"
    return code + "_UNKNOWN_FIELDS:" + ",".join(sorted(fields))


def _required_fields(value: Any, required: set[str], code: str) -> dict:
    if type(value) is not dict:
        raise PortError(code + "_NOT_OBJECT")
    # Reject str subclasses before set algebra can invoke attacker-defined
    # equality/hash behavior on mapping keys.
    if any(type(field) is not str for field in value):
        raise PortError(_unknown_fields_code(code, value.keys()))
    missing = required - value.keys()
    if missing:
        raise PortError(code + "_MISSING_FIELDS:" + ",".join(sorted(missing)))
    unexpected = value.keys() - required
    if unexpected:
        raise PortError(_unknown_fields_code(code, unexpected))
    return value


MAX_CANONICAL_JSON_DEPTH = 64
MAX_CANONICAL_JSON_NODES = 100_000
# Bound aggregate Unicode code points across keys and string values. UTF-8
# encoding uses at most four bytes per code point, so this caps string payload
# before json.dumps()/encode() allocates the canonical byte buffer.
MAX_CANONICAL_JSON_STRING_CHARS = 1_000_000


def _validate_canonical_json_tree(value: Any) -> None:
    """Reject non-JSON values and container subclasses before canonical encoding.

    Exact built-in containers prevent overridden items()/iteration from making
    validation and hashing observe different nested data views. Explicit
    depth/node/string budgets bound traversal and canonical encoding work.
    """
    stack = [(value, 0)]
    nodes = 0
    string_chars = 0
    while stack:
        current, depth = stack.pop()
        nodes += 1
        if nodes > MAX_CANONICAL_JSON_NODES:
            raise PortError("INTEGRITY_NODE_LIMIT")
        if depth > MAX_CANONICAL_JSON_DEPTH:
            raise PortError("INTEGRITY_DEPTH_LIMIT")
        if type(current) is dict:
            for key, item in current.items():
                nodes += 1
                if nodes > MAX_CANONICAL_JSON_NODES:
                    raise PortError("INTEGRITY_NODE_LIMIT")
                if type(key) is not str:
                    raise PortError("INTEGRITY_NON_JSON_OBJECT_KEY")
                string_chars += len(key)
                if string_chars > MAX_CANONICAL_JSON_STRING_CHARS:
                    raise PortError("INTEGRITY_STRING_LIMIT")
                # Count both visited nodes and pending values before pushing.
                # This bounds traversal-stack growth as well as total work.
                if nodes + len(stack) >= MAX_CANONICAL_JSON_NODES:
                    raise PortError("INTEGRITY_NODE_LIMIT")
                stack.append((item, depth + 1))
        elif type(current) is list:
            for item in current:
                # Do not materialize a whole wide list into the work stack.
                if nodes + len(stack) >= MAX_CANONICAL_JSON_NODES:
                    raise PortError("INTEGRITY_NODE_LIMIT")
                stack.append((item, depth + 1))
        elif type(current) is str:
            string_chars += len(current)
            if string_chars > MAX_CANONICAL_JSON_STRING_CHARS:
                raise PortError("INTEGRITY_STRING_LIMIT")
        elif current is None or type(current) in (bool, int, float):
            continue
        else:
            raise PortError("INTEGRITY_NON_JSON_VALUE")


def compute_integrity_ref(descriptor: Any) -> str:
    """Return the canonical SHA-256 content reference, excluding integrity_ref itself.

    This detects content drift relative to a separately trusted digest. It does
    not authenticate the author, provenance, reviewer, or authority of the digest.
    """
    if type(descriptor) is not dict:
        raise PortError("INTEGRITY_DESCRIPTOR_NOT_OBJECT")
    # Validate top-level key types before comparing keys or constructing a copy.
    if any(type(key) is not str for key in descriptor):
        raise PortError("INTEGRITY_NON_JSON_OBJECT_KEY")
    canonical = {key: value for key, value in descriptor.items() if key != "integrity_ref"}
    _validate_canonical_json_tree(canonical)
    try:
        payload = json.dumps(
            canonical, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError, UnicodeEncodeError, RecursionError):
        raise PortError("INTEGRITY_SERIALIZATION_FAILED")
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def _verify_integrity_ref(descriptor: dict, code: str) -> None:
    supplied = descriptor.get("integrity_ref")
    if (type(supplied) is not str or len(supplied) != 71
            or not supplied.startswith("sha256:")
            or any(char not in "0123456789abcdef" for char in supplied[7:])):
        raise PortError(code + "_INTEGRITY_REF_FORMAT_INVALID")
    if supplied != compute_integrity_ref(descriptor):
        raise PortError(code + "_INTEGRITY_MISMATCH")


def validate_method_descriptor(descriptor: Any) -> dict:
    d = _required_fields(descriptor, METHOD_REQUIRED, "METHOD")
    for field in ("method_id", "version", "title", "summary", "method_kind",
                  "access_policy_ref", "integrity_ref"):
        _text(d[field], field)
    for field in ("problem_classes", "intended_outcomes", "known_limits",
                  "failure_modes", "counterexamples", "model_compatibility",
                  "supersedes", "derived_from"):
        _string_list(d[field], field)
    for field in ("required_inputs", "procedure_contract", "output_contract", "applicability"):
        if type(d[field]) is not dict:
            raise PortError("INVALID_" + field.upper())
    if type(d["preconditions"]) not in (dict, list):
        raise PortError("INVALID_PRECONDITIONS")
    if type(d["equipment_dependencies"]) is not list:
        raise PortError("INVALID_EQUIPMENT_DEPENDENCIES")
    for dep in d["equipment_dependencies"]:
        _required_fields(dep, {"equipment_id", "version", "required"}, "EQUIPMENT_DEPENDENCY")
        _text(dep["equipment_id"], "equipment_id")
        _text(dep["version"], "equipment_version")
        if type(dep["required"]) is not bool:
            raise PortError("INVALID_EQUIPMENT_REQUIRED_FLAG")
    provenance = _required_fields(d["provenance"], PROVENANCE_REQUIRED, "PROVENANCE")
    for field in ("source_actor_refs", "contributor_refs", "source_experience_refs"):
        _string_list(provenance[field], field)
    if not provenance["source_actor_refs"] and not provenance["contributor_refs"]:
        raise PortError("PROVENANCE_SOURCE_ACTOR_REQUIRED")
    _text(provenance["creation_method"], "creation_method")
    _text(d["validation_state"], "validation_state")
    validation_evidence = _required_fields(
        d["validation_evidence"],
        {"evidence_refs", "reviewer_ref", "scope_ref", "decision_ref"},
        "VALIDATION_EVIDENCE",
    )
    evidence_refs = _string_list(validation_evidence["evidence_refs"], "validation_evidence_refs")
    for field in ("reviewer_ref", "scope_ref", "decision_ref"):
        value = validation_evidence[field]
        if value is not None:
            _text(value, "validation_" + field)
    if d["validation_state"] not in VALIDATION_STATES:
        raise PortError("INVALID_VALIDATION_STATE")
    if d["validation_state"] in {"VALIDATED_WITHIN_SCOPE", "SHAREABLE_WITH_AUTHORIZATION"}:
        if not evidence_refs:
            raise PortError("VALIDATION_EVIDENCE_REQUIRED")
        reviewer_ref = _text(validation_evidence["reviewer_ref"], "validation_reviewer_ref")
        _text(validation_evidence["scope_ref"], "validation_scope_ref")
        _text(validation_evidence["decision_ref"], "validation_decision_ref")
        if reviewer_ref in set(provenance["source_actor_refs"] + provenance["contributor_refs"]):
            raise PortError("VALIDATION_REVIEWER_NOT_INDEPENDENT")
    _text(d["sharing_scope"], "sharing_scope")
    if d["sharing_scope"] not in SCOPES:
        raise PortError("INVALID_SHARING_SCOPE")
    _verify_integrity_ref(d, "METHOD")
    return d


def validate_equipment_descriptor(descriptor: Any) -> dict:
    d = _required_fields(descriptor, EQUIPMENT_REQUIRED, "EQUIPMENT")
    for field in ("equipment_id", "version", "kind", "purpose", "access_policy_ref"):
        _text(d[field], field)
    for field in ("capability_contract", "runtime_requirements",
                  "capacity", "data_handling", "availability"):
        if type(d[field]) is not dict:
            raise PortError("INVALID_" + field.upper())
    _string_list(d["known_failure_modes"], "known_failure_modes")
    _text(d["sharing_scope"], "sharing_scope")
    if d["sharing_scope"] not in SCOPES:
        raise PortError("INVALID_EQUIPMENT_SHARING_SCOPE")
    # Validate nested availability keys before .get() can compare against
    # attacker-defined str-subclass keys.
    if any(type(key) is not str for key in d["availability"]):
        raise PortError("INVALID_AVAILABILITY")
    availability_state = _text(d["availability"].get("state"), "availability_state")
    if availability_state not in {"AVAILABLE", "UNAVAILABLE", "UNKNOWN"}:
        raise PortError("INVALID_EQUIPMENT_AVAILABILITY_STATE")
    _verify_integrity_ref(d, "EQUIPMENT")
    return d


def validate_catalog(methods: list[dict], equipment: list[dict]) -> tuple[list[dict], list[dict]]:
    if type(methods) is not list or type(equipment) is not list:
        raise PortError("CATALOG_NOT_LIST")
    valid_methods = [validate_method_descriptor(x) for x in methods]
    valid_equipment = [validate_equipment_descriptor(x) for x in equipment]
    method_keys = [(x["method_id"], x["version"]) for x in valid_methods]
    equipment_keys = [(x["equipment_id"], x["version"]) for x in valid_equipment]
    if len(method_keys) != len(set(method_keys)):
        raise PortError("DUPLICATE_METHOD_VERSION")
    if len(equipment_keys) != len(set(equipment_keys)):
        raise PortError("DUPLICATE_EQUIPMENT_VERSION")
    return valid_methods, valid_equipment


def grant_allows(grant_snapshot: Any, *, actor_id: str, resource_ref: str,
                 action: str, data_domain: str, data_scope: str,
                 destination: str, now_ms: int) -> bool:
    """Evaluate an explicit exact-context grant snapshot; NOT a grant authority."""
    expected_context = {
        "actor_id": actor_id, "resource_ref": resource_ref, "action": action,
        "data_domain": data_domain, "data_scope": data_scope,
        "destination": destination,
    }
    for value in expected_context.values():
        if type(value) is not str or not value.strip() or len(value) > 512:
            return False
    if action not in {"DISCOVER", "READ", "INVOKE"} or data_domain not in SCOPES:
        return False
    if type(now_ms) is not int or now_ms < 0:
        return False
    if type(grant_snapshot) is not dict:
        return False
    # Reject str subclasses before dict_keys/set equality can invoke custom
    # hash/equality behavior on untrusted snapshot keys.
    if any(type(key) is not str for key in grant_snapshot):
        return False
    required = {"actor_id", "resource_ref", "action", "data_domain", "data_scope",
                "destination", "expires_at_ms", "revoked"}
    if grant_snapshot.keys() != required:
        return False
    for field in ("actor_id", "resource_ref", "action", "data_domain",
                  "data_scope", "destination"):
        if (type(grant_snapshot[field]) is not str
                or not grant_snapshot[field].strip()
                or len(grant_snapshot[field]) > 512):
            return False
    if grant_snapshot["action"] not in {"DISCOVER", "READ", "INVOKE"}:
        return False
    if grant_snapshot["data_domain"] not in SCOPES:
        return False
    if type(grant_snapshot["revoked"]) is not bool:
        return False
    if type(grant_snapshot["expires_at_ms"]) is not int or grant_snapshot["expires_at_ms"] < 0:
        return False
    return (
        grant_snapshot["actor_id"] == actor_id
        and grant_snapshot["resource_ref"] == resource_ref
        and grant_snapshot["action"] == action
        and grant_snapshot["data_domain"] == data_domain
        and grant_snapshot["data_scope"] == data_scope
        and grant_snapshot["destination"] == destination
        and not grant_snapshot["revoked"]
        and now_ms < grant_snapshot["expires_at_ms"]
    )


def _validate_access_context(*, actor_id: Any, data_domain: Any,
                            data_scope: Any, destination: Any,
                            now_ms: Any) -> None:
    for field, value in (("actor_id", actor_id), ("data_domain", data_domain),
                         ("data_scope", data_scope), ("destination", destination)):
        _text(value, field)
    if data_domain not in SCOPES:
        raise PortError("INVALID_DATA_DOMAIN")
    if type(now_ms) is not int or now_ms < 0:
        raise PortError("INVALID_ACCESS_TIME")


def discover_methods(methods: list[dict], grants: list[dict], *,
                     actor_id: str, data_domain: str, data_scope: str,
                     destination: str, now_ms: int) -> list[dict]:
    """Return limited metadata with exact DISCOVER authority, never full content."""
    if type(grants) is not list:
        raise PortError("GRANTS_NOT_LIST")
    _validate_access_context(actor_id=actor_id, data_domain=data_domain,
                              data_scope=data_scope, destination=destination,
                              now_ms=now_ms)
    valid_methods, _ = validate_catalog(methods, [])
    result = []
    for method in valid_methods:
        ref = method["method_id"] + "@" + method["version"]
        if method["sharing_scope"] == data_domain and any(
            grant_allows(g, actor_id=actor_id, resource_ref=ref,
                         action="DISCOVER", data_domain=data_domain,
                         data_scope=data_scope, destination=destination, now_ms=now_ms)
            for g in grants
        ):
            result.append({
                "method_id": method["method_id"],
                "version": method["version"],
                "title": method["title"],
                "summary": method["summary"],
                "method_kind": method["method_kind"],
                "problem_classes": list(method["problem_classes"]),
                "validation_state": method["validation_state"],
            })
    return result



def describe_method(methods: list[dict], grants: list[dict], *,
                   method_id: str, version: str, actor_id: str,
                   data_domain: str, data_scope: str, destination: str,
                   now_ms: int) -> dict:
    """Return a full method descriptor only with exact READ authority."""
    if type(grants) is not list:
        raise PortError("GRANTS_NOT_LIST")
    _text(method_id, "method_id")
    _text(version, "version")
    _validate_access_context(actor_id=actor_id, data_domain=data_domain,
                              data_scope=data_scope, destination=destination,
                              now_ms=now_ms)
    valid_methods, _ = validate_catalog(methods, [])
    for method in valid_methods:
        if method["method_id"] != method_id or method["version"] != version:
            continue
        ref = method_id + "@" + version
        if method["sharing_scope"] != data_domain:
            raise PortError("DATA_DOMAIN_MISMATCH")
        if not any(grant_allows(g, actor_id=actor_id, resource_ref=ref,
                                action="READ", data_domain=data_domain,
                                data_scope=data_scope, destination=destination,
                                now_ms=now_ms) for g in grants):
            raise PortError("READ_AUTHORIZATION_DENIED")
        return copy.deepcopy(method)
    raise PortError("METHOD_VERSION_NOT_FOUND")


def discover_equipment(equipment: list[dict], grants: list[dict], *,
                       actor_id: str, data_domain: str, data_scope: str,
                       destination: str, now_ms: int) -> list[dict]:
    """Return limited equipment metadata with exact DISCOVER authority."""
    if type(grants) is not list:
        raise PortError("GRANTS_NOT_LIST")
    _validate_access_context(actor_id=actor_id, data_domain=data_domain,
                              data_scope=data_scope, destination=destination,
                              now_ms=now_ms)
    _, valid_equipment = validate_catalog([], equipment)
    result = []
    for item in valid_equipment:
        ref = item["equipment_id"] + "@" + item["version"]
        if item["sharing_scope"] == data_domain and any(
            grant_allows(g, actor_id=actor_id, resource_ref=ref,
                         action="DISCOVER", data_domain=data_domain,
                         data_scope=data_scope, destination=destination,
                         now_ms=now_ms) for g in grants
        ):
            result.append({
                "equipment_id": item["equipment_id"],
                "version": item["version"],
                "kind": item["kind"],
                "purpose": item["purpose"],
                "sharing_scope": item["sharing_scope"],
            })
    return result


def describe_equipment(equipment: list[dict], grants: list[dict], *,
                       equipment_id: str, version: str, actor_id: str,
                       data_domain: str, data_scope: str, destination: str,
                       now_ms: int) -> dict:
    """Return a full equipment descriptor only with exact READ authority."""
    if type(grants) is not list:
        raise PortError("GRANTS_NOT_LIST")
    _text(equipment_id, "equipment_id")
    _text(version, "version")
    _validate_access_context(actor_id=actor_id, data_domain=data_domain,
                              data_scope=data_scope, destination=destination,
                              now_ms=now_ms)
    _, valid_equipment = validate_catalog([], equipment)
    for item in valid_equipment:
        if item["equipment_id"] != equipment_id or item["version"] != version:
            continue
        ref = equipment_id + "@" + version
        if item["sharing_scope"] != data_domain:
            raise PortError("DATA_DOMAIN_MISMATCH")
        if not any(grant_allows(g, actor_id=actor_id, resource_ref=ref,
                                action="READ", data_domain=data_domain,
                                data_scope=data_scope, destination=destination,
                                now_ms=now_ms) for g in grants):
            raise PortError("READ_AUTHORIZATION_DENIED")
        return copy.deepcopy(item)
    raise PortError("EQUIPMENT_VERSION_NOT_FOUND")

def propose_selection(task_brief: Any, methods: list[dict],
                      equipment: list[dict]) -> dict:
    """Produce transparent candidates; no hidden score and no invocation.

    The prototype only evaluates explicit tags, declared inputs, equipment
    dependencies and model compatibility. Semantic judgment remains external.
    """
    if type(task_brief) is not dict:
        raise PortError("TASK_BRIEF_NOT_OBJECT")
    # Reject str subclasses before required-field membership and key-set
    # operations can invoke attacker-defined equality/hash behavior.
    if any(type(field) is not str for field in task_brief):
        raise PortError(_unknown_fields_code("TASK_BRIEF", task_brief.keys()))
    for field in ("task_ref", "actor_id", "data_domain", "data_scope", "destination",
                  "problem_classes", "available_inputs", "available_equipment",
                  "task_tags", "model_id", "hard_excluded_method_ids",
                  "hard_excluded_method_kinds"):
        if field not in task_brief:
            raise PortError("TASK_BRIEF_MISSING:" + field)
    allowed_fields = {
        "task_ref", "actor_id", "data_domain", "data_scope", "destination",
        "problem_classes", "available_inputs", "available_equipment",
        "task_tags", "model_id", "hard_excluded_method_ids",
        "hard_excluded_method_kinds",
    }
    unexpected_fields = task_brief.keys() - allowed_fields
    if unexpected_fields:
        raise PortError(_unknown_fields_code("TASK_BRIEF", unexpected_fields))
    for field in ("task_ref", "actor_id", "data_domain", "data_scope", "destination", "model_id"):
        _text(task_brief[field], field)
    if task_brief["data_domain"] not in SCOPES:
        raise PortError("INVALID_DATA_DOMAIN")
    required_classes = set(_string_list(task_brief["problem_classes"], "problem_classes"))
    available_inputs = set(_string_list(task_brief["available_inputs"], "available_inputs"))
    available_equipment = set(_string_list(task_brief["available_equipment"], "available_equipment"))
    task_tags = set(_string_list(task_brief["task_tags"], "task_tags"))
    excluded_ids = set(_string_list(task_brief["hard_excluded_method_ids"], "hard_excluded_method_ids"))
    excluded_kinds = set(_string_list(task_brief["hard_excluded_method_kinds"], "hard_excluded_method_kinds"))
    valid_methods, valid_equipment = validate_catalog(methods, equipment)
    equipment_by_ref = {x["equipment_id"] + "@" + x["version"]: x for x in valid_equipment}
    candidates = []
    for method in valid_methods:
        ref = method["method_id"] + "@" + method["version"]
        reasons = []
        blockers = []
        unknowns = []
        if method["sharing_scope"] != task_brief["data_domain"]:
            blockers.append("DATA_DOMAIN_MISMATCH")
        if method["method_id"] in excluded_ids or method["method_kind"] in excluded_kinds:
            blockers.append("HARD_CONSTRAINT_EXCLUDED")
        if required_classes and not required_classes.intersection(method["problem_classes"]):
            blockers.append("PROBLEM_CLASS_MISMATCH")
        missing_inputs = sorted(set(method["required_inputs"].keys()) - available_inputs)
        if missing_inputs:
            blockers.append("MISSING_INPUTS:" + ",".join(missing_inputs))
        for dep in method["equipment_dependencies"]:
            dep_ref = dep["equipment_id"] + "@" + dep["version"]
            dep_item = equipment_by_ref.get(dep_ref)
            if dep_item is None or dep_ref not in available_equipment:
                if dep["required"]:
                    blockers.append("REQUIRED_EQUIPMENT_UNAVAILABLE:" + dep_ref)
                else:
                    unknowns.append("OPTIONAL_EQUIPMENT_UNAVAILABLE:" + dep_ref)
            elif dep_item["sharing_scope"] != task_brief["data_domain"]:
                blockers.append("EQUIPMENT_DATA_DOMAIN_MISMATCH:" + dep_ref)
            elif dep_item["availability"].get("state") == "UNKNOWN":
                unknowns.append("EQUIPMENT_AVAILABILITY_UNKNOWN:" + dep_ref)
            elif dep_item["availability"].get("state") != "AVAILABLE":
                if dep["required"]:
                    blockers.append("REQUIRED_EQUIPMENT_NOT_AVAILABLE:" + dep_ref)
                else:
                    unknowns.append("OPTIONAL_EQUIPMENT_NOT_AVAILABLE:" + dep_ref)
        required_tags = set(_string_list(method["applicability"].get("required_tags", []), "required_tags"))
        if required_tags and not task_tags:
            unknowns.append("TASK_TAGS_UNSPECIFIED")
        elif required_tags and not required_tags.issubset(task_tags):
            blockers.append("APPLICABILITY_TAG_MISMATCH")
        if not required_classes:
            unknowns.append("TASK_PROBLEM_CLASS_UNSPECIFIED")
        compatibility = method["model_compatibility"]
        if "UNKNOWN" in compatibility or not compatibility:
            unknowns.append("MODEL_COMPATIBILITY_UNKNOWN")
        elif task_brief["model_id"] not in compatibility:
            blockers.append("MODEL_INCOMPATIBLE")
        if method["validation_state"] == "REVOKED":
            blockers.append("METHOD_REVOKED")
        elif method["validation_state"] == "DEPRECATED":
            blockers.append("METHOD_DEPRECATED")
        elif method["validation_state"] not in ("VALIDATED_WITHIN_SCOPE", "SHAREABLE_WITH_AUTHORIZATION"):
            unknowns.append("METHOD_NOT_VALIDATED_WITHIN_SCOPE")
        if required_classes and required_classes.intersection(method["problem_classes"]):
            reasons.append("EXPLICIT_PROBLEM_CLASS_MATCH")
        if not blockers and not unknowns:
            status = "ELIGIBLE_FOR_AUTHORIZATION_CHECK"
        elif blockers:
            status = "INCOMPATIBLE"
        else:
            status = "POTENTIAL_REQUIRES_REVIEW"
        candidates.append({
            "method_ref": ref,
            "status": status,
            "reasons": reasons,
            "blockers": blockers,
            "unknowns": unknowns,
            "required_equipment_refs": [
                dep["equipment_id"] + "@" + dep["version"]
                for dep in method["equipment_dependencies"] if dep["required"]
            ],
        })
    return {
        "task_ref": task_brief["task_ref"],
        "actor_id": task_brief["actor_id"],
        "data_domain": task_brief["data_domain"],
        "data_scope": task_brief["data_scope"],
        "destination": task_brief["destination"],
        "selection_state": "PROPOSAL_ONLY",
        "candidates": candidates,
        "invoked": False,
        "winner_selected": False,
    }


def authorize_selection(proposal: dict, grants: list[dict], *,
                        task_brief: dict, methods: list[dict],
                        equipment: list[dict], actor_id: str,
                        data_domain: str, data_scope: str,
                        destination: str, now_ms: int) -> list[str]:
    """Check exact INVOKE grants against a freshly recomputed proposal.

    The caller must supply the authoritative task brief and catalog snapshots,
    not values copied from the mutable proposal. A changed candidate, status,
    method reference or equipment dependency fails closed. This remains a
    deterministic prototype: the Host must authenticate and bind those inputs.
    """
    if type(proposal) is not dict:
        raise PortError("INVALID_SELECTION_PROPOSAL")
    try:
        _validate_canonical_json_tree(proposal)
    except PortError:
        raise PortError("INVALID_SELECTION_PROPOSAL_CONTENT")
    if proposal.get("selection_state") != "PROPOSAL_ONLY":
        raise PortError("INVALID_SELECTION_PROPOSAL")
    if type(task_brief) is not dict or type(methods) is not list or type(equipment) is not list:
        raise PortError("INVALID_SELECTION_SOURCE_INPUTS")
    for field, value in (("actor_id", actor_id), ("data_domain", data_domain),
                         ("data_scope", data_scope), ("destination", destination)):
        _text(value, field)
    if data_domain not in SCOPES:
        raise PortError("INVALID_DATA_DOMAIN")
    if type(now_ms) is not int or now_ms < 0:
        raise PortError("INVALID_SELECTION_TIME")
    canonical_proposal = propose_selection(task_brief, methods, equipment)
    if proposal != canonical_proposal:
        raise PortError("SELECTION_PROPOSAL_MISMATCH")
    if (canonical_proposal.get("actor_id") != actor_id
            or canonical_proposal.get("data_domain") != data_domain
            or canonical_proposal.get("data_scope") != data_scope
            or canonical_proposal.get("destination") != destination):
        raise PortError("SELECTION_PRINCIPAL_OR_SCOPE_MISMATCH")
    if data_domain not in SCOPES:
        raise PortError("INVALID_DATA_DOMAIN")
    if type(grants) is not list:
        raise PortError("GRANTS_NOT_LIST")
    authorized = []
    candidates = canonical_proposal.get("candidates")
    if type(candidates) is not list:
        raise PortError("INVALID_SELECTION_CANDIDATES")
    for candidate in candidates:
        if type(candidate) is not dict:
            raise PortError("INVALID_SELECTION_CANDIDATE")
        if candidate.get("status") != "ELIGIBLE_FOR_AUTHORIZATION_CHECK":
            continue
        ref = _text(candidate.get("method_ref"), "method_ref")
        if not any(grant_allows(g, actor_id=actor_id, resource_ref=ref,
                                action="INVOKE", data_domain=data_domain,
                                data_scope=data_scope, destination=destination, now_ms=now_ms)
                   for g in grants):
            continue
        required_equipment = candidate.get("required_equipment_refs", [])
        if type(required_equipment) is not list:
            raise PortError("INVALID_REQUIRED_EQUIPMENT_REFS")
        if not all(
            any(grant_allows(g, actor_id=actor_id, resource_ref=_text(eq_ref, "equipment_ref"),
                             action="INVOKE", data_domain=data_domain,
                             data_scope=data_scope, destination=destination, now_ms=now_ms)
                for g in grants)
            for eq_ref in required_equipment
        ):
            continue
        authorized.append(ref)
    return authorized


def transition_cultivation(current: str, target: str, *,
                           evidence_refs: list[str] | None = None,
                           reviewer_ref: str | None = None,
                           sharing_authorized: bool = False) -> str:
    """Validate one explicit cultivation transition; never auto-promotes.

    Evidence/reviewer references are presence checks only, not verification.
    sharing_authorized is a caller-supplied prototype flag, not a trusted grant.
    Production promotion/sharing must be checked by the authoritative grant
    boundary and an independently evidenced review record.
    """
    _text(current, "current_cultivation_state")
    _text(target, "target_cultivation_state")
    if current not in VALIDATION_STATES or target not in VALIDATION_STATES:
        raise PortError("INVALID_CULTIVATION_STATE")
    if target not in TRANSITIONS[current]:
        raise PortError("CULTIVATION_TRANSITION_NOT_ALLOWED")
    if type(sharing_authorized) is not bool:
        raise PortError("INVALID_SHARING_AUTHORIZATION_FLAG")
    evidence = [] if evidence_refs is None else _string_list(evidence_refs, "evidence_refs")
    if target == "VALIDATION_PENDING" and not evidence:
        raise PortError("VALIDATION_EVIDENCE_REQUIRED")
    if target == "VALIDATED_WITHIN_SCOPE":
        if not evidence or reviewer_ref is None:
            raise PortError("INDEPENDENT_VALIDATION_EVIDENCE_REQUIRED")
        _text(reviewer_ref, "reviewer_ref")
    if target == "SHAREABLE_WITH_AUTHORIZATION":
        if not sharing_authorized or not evidence or reviewer_ref is None:
            raise PortError("SHARING_AUTHORITY_AND_VALIDATION_REQUIRED")
        _text(reviewer_ref, "reviewer_ref")
    return target
