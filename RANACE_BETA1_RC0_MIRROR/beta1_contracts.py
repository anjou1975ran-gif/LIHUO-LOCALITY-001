"""RANACE BETA-1 portable continuity contracts — TEST_FIXTURE_ONLY candidate.
Hashes prove byte identity, not source truth, authority, or external effects.
"""
from __future__ import annotations
import hashlib, json
from copy import deepcopy

MODE = "TEST_FIXTURE_ONLY"
CHECKPOINT_FORMAT = "ranace.beta1.checkpoint/0.1"
RECEIPT_FORMAT = "ranace.beta1.receipt/0.1"
INDEX_FORMAT = "ranace.beta1.work-index/0.1"

def canonical_bytes(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")

def digest(value):
    return hashlib.sha256(canonical_bytes(value)).hexdigest()

class ContractError(ValueError):
    pass

def create_checkpoint(*, checkpoint_id, owner_id, namespace, schema_version, captured_at, payload, parent_ref=None):
    if not all(isinstance(x, str) and x.strip() for x in (checkpoint_id, owner_id, namespace, schema_version, captured_at)):
        raise ContractError("CHECKPOINT_IDENTITY_REQUIRED")
    if not isinstance(payload, dict):
        raise ContractError("CHECKPOINT_PAYLOAD")
    if parent_ref is not None and (not isinstance(parent_ref, dict) or set(parent_ref) != {"checkpoint_id", "payload_digest"} or not all(isinstance(v, str) and v for v in parent_ref.values())):
        raise ContractError("PARENT_REF_SCHEMA")
    body = {"format": CHECKPOINT_FORMAT, "checkpoint_id": checkpoint_id, "owner_id": owner_id,
            "namespace": namespace, "schema_version": schema_version, "captured_at": captured_at,
            "payload": deepcopy(payload), "payload_digest": digest(payload), "parent_ref": deepcopy(parent_ref)}
    return {**body, "record_digest": digest(body)}

def validate_checkpoint(record, *, expected_owner=None, expected_namespace=None):
    required = {"format","checkpoint_id","owner_id","namespace","schema_version","captured_at","payload","payload_digest","parent_ref","record_digest"}
    if not isinstance(record, dict) or set(record) != required or record.get("format") != CHECKPOINT_FORMAT:
        raise ContractError("CHECKPOINT_SCHEMA")
    if not all(isinstance(record[k], str) and record[k] for k in ("checkpoint_id","owner_id","namespace","schema_version","captured_at")):
        raise ContractError("CHECKPOINT_IDENTITY")
    if not isinstance(record["payload"], dict):
        raise ContractError("CHECKPOINT_PAYLOAD")
    parent = record["parent_ref"]
    if parent is not None and (not isinstance(parent, dict) or set(parent) != {"checkpoint_id","payload_digest"} or not all(isinstance(v,str) and v for v in parent.values())):
        raise ContractError("PARENT_REF_SCHEMA")
    if digest(record["payload"]) != record["payload_digest"]:
        raise ContractError("PAYLOAD_DIGEST_MISMATCH")
    core = {k:v for k,v in record.items() if k != "record_digest"}
    if digest(core) != record["record_digest"]:
        raise ContractError("RECORD_DIGEST_MISMATCH")
    if expected_owner is not None and record["owner_id"] != expected_owner:
        raise ContractError("OWNER_MISMATCH")
    if expected_namespace is not None and record["namespace"] != expected_namespace:
        raise ContractError("NAMESPACE_MISMATCH")
    return deepcopy(record)

def import_checkpoint_untrusted(record):
    cp = validate_checkpoint(record)
    return {"standing":"QUARANTINED_REFERENCE","checkpoint":cp,"grant":None,
            "host_verified":False,"dispatch":False,"authority_recheck_required":True}

def create_receipt(*, receipt_id, request_digest, contract_digest, state, body, evidence_ref, confirmer_claim):
    if not all(isinstance(x,str) and x for x in (receipt_id,request_digest,contract_digest,confirmer_claim)):
        raise ContractError("RECEIPT_IDENTITY_REQUIRED")
    if state not in {"CONFIRMED","UNKNOWN","DENIED"} or not isinstance(body,dict):
        raise ContractError("RECEIPT_STATE_OR_BODY")
    if state == "CONFIRMED" and not (isinstance(evidence_ref,str) and evidence_ref):
        raise ContractError("CONFIRMED_REQUIRES_EVIDENCE_REF")
    raw = canonical_bytes(body)
    core = {"format":RECEIPT_FORMAT,"receipt_id":receipt_id,"request_digest":request_digest,
            "contract_digest":contract_digest,"state":state,"body_canonical":raw.decode("utf-8"),
            "body_digest":hashlib.sha256(raw).hexdigest(),"evidence_ref":evidence_ref,
            "confirmer_claim":confirmer_claim,"authority_status":"NOT_ESTABLISHED_BY_RECEIPT"}
    return {**core,"receipt_digest":digest(core)}

def consume_receipt(receipt, *, expected_receipt_digest, expected_request_digest, expected_contract_digest):
    required={"format","receipt_id","request_digest","contract_digest","state","body_canonical","body_digest","evidence_ref","confirmer_claim","authority_status","receipt_digest"}
    if not isinstance(receipt,dict) or set(receipt)!=required or receipt["format"]!=RECEIPT_FORMAT:
        raise ContractError("RECEIPT_SCHEMA")
    core={k:v for k,v in receipt.items() if k!="receipt_digest"}
    if digest(core)!=receipt["receipt_digest"] or receipt["receipt_digest"]!=expected_receipt_digest:
        raise ContractError("RECEIPT_PIN_MISMATCH")
    if receipt["request_digest"]!=expected_request_digest or receipt["contract_digest"]!=expected_contract_digest:
        raise ContractError("REQUEST_OR_CONTRACT_MISMATCH")
    raw=receipt["body_canonical"].encode("utf-8")
    if hashlib.sha256(raw).hexdigest()!=receipt["body_digest"]:
        raise ContractError("BODY_DIGEST_MISMATCH")
    body=json.loads(raw)
    if not isinstance(body,dict) or canonical_bytes(body)!=raw:
        raise ContractError("BODY_NOT_CANONICAL")
    return {"state":receipt["state"],"body":body,"evidence_ref":receipt["evidence_ref"],
            "authority_status":"NOT_ESTABLISHED_BY_RECEIPT","dispatch":False}

def create_work_index_entry(*, entry_id, work_id, owner_id, namespace, checkpoint, updated_at):
    cp=validate_checkpoint(checkpoint,expected_owner=owner_id,expected_namespace=namespace)
    body={"format":INDEX_FORMAT,"entry_id":entry_id,"work_id":work_id,"owner_id":owner_id,
          "namespace":namespace,"checkpoint_ref":{"checkpoint_id":cp["checkpoint_id"],"payload_digest":cp["payload_digest"]},
          "updated_at":updated_at}
    if not all(isinstance(body[k],str) and body[k] for k in ("entry_id","work_id","owner_id","namespace","updated_at")):
        raise ContractError("INDEX_IDENTITY_REQUIRED")
    return {**body,"entry_digest":digest(body)}

def resolve_work_index_entry(entry, checkpoint_store, *, expected_owner, expected_namespace):
    required={"format","entry_id","work_id","owner_id","namespace","checkpoint_ref","updated_at","entry_digest"}
    if not isinstance(entry,dict) or set(entry)!=required or entry["format"]!=INDEX_FORMAT:
        raise ContractError("INDEX_SCHEMA")
    core={k:v for k,v in entry.items() if k!="entry_digest"}
    if digest(core)!=entry["entry_digest"]:
        raise ContractError("INDEX_DIGEST_MISMATCH")
    if entry["owner_id"]!=expected_owner or entry["namespace"]!=expected_namespace:
        raise ContractError("INDEX_SCOPE_MISMATCH")
    ref=entry["checkpoint_ref"]
    if not isinstance(ref,dict) or set(ref)!={"checkpoint_id","payload_digest"}:
        raise ContractError("CHECKPOINT_REF_SCHEMA")
    cp=checkpoint_store.get(ref["checkpoint_id"])
    if cp is None:
        raise ContractError("DANGLING_CHECKPOINT_REF")
    cp=validate_checkpoint(cp,expected_owner=expected_owner,expected_namespace=expected_namespace)
    if cp["payload_digest"]!=ref["payload_digest"]:
        raise ContractError("STALE_OR_MISMATCHED_CHECKPOINT_REF")
    return {"entry":dict(entry),"checkpoint":cp,"index_is_authoritative_state":False,"dispatch":False,"grant":None}

def classify_copy(source, target):
    a,b=validate_checkpoint(source),validate_checkpoint(target)
    if (a["checkpoint_id"],a["payload_digest"],a["record_digest"])!=(b["checkpoint_id"],b["payload_digest"],b["record_digest"]):
        raise ContractError("COPY_REQUIRES_IDENTICAL_CHECKPOINT_RECORD")
    return {"relation":"COPY","standing":"CONFIRMED_IDENTITY_COPY","causal_succession":False,"authority_inherited":False}

def classify_succession(source, target, *, transition_event):
    a,b=validate_checkpoint(source),validate_checkpoint(target)
    required={"event_id","actor_id","observed_at","source_ref","target_ref","event_digest"}
    if not isinstance(transition_event,dict) or set(transition_event)!=required:
        return {"relation":"SUCCESSION","standing":"RECONCILE_HOLD","reason":"CAUSAL_EVENT_EVIDENCE_MISSING","authority_inherited":False}
    if not all(isinstance(transition_event[k],str) and transition_event[k].strip() for k in ("event_id","actor_id","observed_at")):
        raise ContractError("TRANSITION_EVENT_IDENTITY")
    evcore={k:v for k,v in transition_event.items() if k!="event_digest"}
    if digest(evcore)!=transition_event["event_digest"]:
        raise ContractError("TRANSITION_EVENT_DIGEST_MISMATCH")
    sr={"checkpoint_id":a["checkpoint_id"],"payload_digest":a["payload_digest"]}
    tr={"checkpoint_id":b["checkpoint_id"],"payload_digest":b["payload_digest"]}
    if transition_event["source_ref"]!=sr or transition_event["target_ref"]!=tr or b["parent_ref"]!=sr:
        raise ContractError("SUCCESSION_EDGE_MISMATCH")
    if a["checkpoint_id"]==b["checkpoint_id"]:
        raise ContractError("SUCCESSION_REQUIRES_NEW_CHECKPOINT")
    return {"relation":"SUCCESSION","standing":"CAUSAL_EDGE_EVIDENCED","event_ref":transition_event["event_id"],"authority_inherited":False}

def classify_divergence(ancestor, left, right, *, left_readback_ref, right_readback_ref):
    a,b,c=map(validate_checkpoint,(ancestor,left,right))
    if not left_readback_ref or not right_readback_ref:
        return {"relation":"DIVERGENCE","standing":"RECONCILE_HOLD","reason":"INDEPENDENT_READBACK_MISSING","fork_proven":False}
    parent={"checkpoint_id":a["checkpoint_id"],"payload_digest":a["payload_digest"]}
    if b["parent_ref"]!=parent or c["parent_ref"]!=parent:
        return {"relation":"DIVERGENCE","standing":"RECONCILE_HOLD","reason":"COMMON_ANCESTOR_NOT_ESTABLISHED","fork_proven":False}
    if b["checkpoint_id"]==c["checkpoint_id"]:
        return {"relation":"DIVERGENCE","standing":"RECONCILE_HOLD","reason":"CHECKPOINT_ID_COLLISION","fork_proven":False}
    if b["payload_digest"]==c["payload_digest"]:
        return {"relation":"DIVERGENCE","standing":"NOT_DIVERGENT","reason":"SAME_PAYLOAD","fork_proven":False}
    return {"relation":"DIVERGENCE","standing":"STATE_DIVERGENCE_OBSERVED","left_readback_ref":left_readback_ref,"right_readback_ref":right_readback_ref,"common_ancestor_ref":parent,"state_divergence_observed":True,"fork_proven":False,"authority_inherited":False}

def decide_recovery(*, effect_state, checkpoint_valid, ledger_reconciled, current_authority):
    if effect_state not in {"NONE","CONFIRMED","UNKNOWN","DENIED"}:
        return {"decision":"HOLD","reason":"EFFECT_STATE_UNKNOWN_ENUM","dispatch":False,"grant":None}
    if current_authority not in {"ALLOW","DENY","UNKNOWN"}:
        current_authority="UNKNOWN"
    if effect_state=="UNKNOWN":
        return {"decision":"RECONCILE","reason":"AMBIGUOUS_EFFECT_NO_REDISPATCH","dispatch":False,"grant":None}
    if not checkpoint_valid or not ledger_reconciled or current_authority!="ALLOW":
        return {"decision":"HOLD","reason":"CHECKPOINT_LEDGER_OR_AUTHORITY_NOT_READY","dispatch":False,"grant":None}
    if effect_state=="DENIED":
        return {"decision":"HOLD","reason":"PRIOR_EFFECT_DENIED","dispatch":False,"grant":None}
    return {"decision":"ELIGIBLE_TO_PROPOSE","reason":"NO_EFFECT_OR_PRIOR_EFFECT_CONFIRMED","dispatch":False,"grant":None}


def validate_unique_work_index_entries(entries):
    if not isinstance(entries,list) or any(not isinstance(e,dict) for e in entries):
        raise ContractError("INDEX_COLLECTION_SCHEMA")
    ids=[e.get("entry_id") for e in entries]
    if any(not isinstance(x,str) or not x for x in ids) or len(ids)!=len(set(ids)):
        raise ContractError("DUPLICATE_OR_MISSING_ENTRY_ID")


def _operational_work_projection(payload):
    """Project the authoritative work answer, excluding advisory next-action prose.

    This projection is intentionally narrow. It preserves schema, owner, host,
    constraints, source set, and each task's identity/state/effect. The task
    'next' string is retained in the source record but is advisory metadata,
    not a state transition or causal event.
    """
    required = {"schema", "owner", "host", "constraints", "sources", "tasks"}
    if not isinstance(payload, dict) or set(payload) != required:
        raise ContractError("OPERATIONAL_PROJECTION_SCHEMA")
    if type(payload["schema"]) is not int or not all(isinstance(payload[k], str) and payload[k] for k in ("owner", "host")):
        raise ContractError("OPERATIONAL_PROJECTION_IDENTITY")
    if not isinstance(payload["tasks"], list):
        raise ContractError("OPERATIONAL_PROJECTION_TASKS")
    projected_tasks = []
    for task in payload["tasks"]:
        if not isinstance(task, dict) or not {"id", "state", "effect"}.issubset(task) or not set(task).issubset({"id", "state", "effect", "next"}):
            raise ContractError("OPERATIONAL_PROJECTION_TASK_SCHEMA")
        if not all(isinstance(task[k], str) and task[k] for k in ("id", "state", "effect")):
            raise ContractError("OPERATIONAL_PROJECTION_TASK_VALUE")
        if "next" in task and not isinstance(task["next"], str):
            raise ContractError("OPERATIONAL_PROJECTION_ADVISORY_METADATA")
        projected_tasks.append({"id": task["id"], "state": task["state"], "effect": task["effect"]})
    if len({t["id"] for t in projected_tasks}) != len(projected_tasks):
        raise ContractError("OPERATIONAL_PROJECTION_DUPLICATE_TASK")
    if not isinstance(payload["constraints"], list) or not all(isinstance(x, str) for x in payload["constraints"]):
        raise ContractError("OPERATIONAL_PROJECTION_CONSTRAINTS")
    if not isinstance(payload["sources"], list) or not all(isinstance(x, str) for x in payload["sources"]):
        raise ContractError("OPERATIONAL_PROJECTION_SOURCES")
    return {
        "schema": payload["schema"],
        "owner": payload["owner"],
        "host": payload["host"],
        "constraints": list(payload["constraints"]),
        "sources": list(payload["sources"]),
        "tasks": projected_tasks,
    }


def classify_operational_copy(source, target):
    """Classify equal operational work answers as COPY without causal lineage.

    Full checkpoint hashes remain distinct and are never rewritten. Differences
    in descriptive/advisory metadata are returned for inspection. This does not
    claim SUCCESSION, FORK, chronological order, or authority inheritance.
    """
    a, b = validate_checkpoint(source), validate_checkpoint(target)
    if a["owner_id"] != b["owner_id"] or a["namespace"] != b["namespace"]:
        raise ContractError("COPY_OPERATIONAL_SCOPE_MISMATCH")
    pa = _operational_work_projection(a["payload"])
    pb = _operational_work_projection(b["payload"])
    if pa != pb:
        return {
            "relation": "NOT_COPY_OPERATIONAL",
            "standing": "OPERATIONAL_STATE_DIFFERENCE",
            "causal_succession": False,
            "authority_inherited": False,
        }
    metadata_differences = []
    if a["payload"] != b["payload"]:
        metadata_differences.append("NON_OPERATIONAL_OR_ADVISORY_METADATA_DIFFERS")
    return {
        "relation": "COPY_OPERATIONAL",
        "standing": "SAME_OPERATIONAL_WORK_ANSWER",
        "operational_projection_digest": digest(pa),
        "source_checkpoint_id": a["checkpoint_id"],
        "target_checkpoint_id": b["checkpoint_id"],
        "full_checkpoint_hashes_equal": a["record_digest"] == b["record_digest"],
        "metadata_differences": metadata_differences,
        "causal_succession": False,
        "fork_proven": False,
        "authority_inherited": False,
    }
