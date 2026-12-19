"""REC-L1 deterministic event and recovery-bundle reference.

Integrity only: this module does not authenticate signers or authorize recovery.
"""
from __future__ import annotations
import hashlib
import json
import re
from typing import Any, Iterable

EVENT_VERSION = "REC-L1-EVENT/1"
BUNDLE_VERSION = "REC-L1-BUNDLE/1"
GENESIS_HASH = "0" * 64
MAX_EVENT_BYTES = 256 * 1024
MAX_BUNDLE_BYTES = 8 * 1024 * 1024
MAX_EVENTS = 10_000
MAX_DEPTH = 32
MAX_JSON_NODES = 250_000
MAX_I64 = (1 << 63) - 1
_HASH_RE = re.compile(r"^[0-9a-f]{64}$")
_EVENT_TYPE_RE = re.compile(r"^[A-Z][A-Z0-9_]{0,63}$")
_EVENT_FIELDS = {"schema_version", "stream_id", "sequence", "event_id", "event_type", "occurred_at_ms", "task_id", "segment_id", "payload", "previous_event_hash", "event_hash"}
_BUNDLE_FIELDS = {"bundle_version", "stream_id", "first_sequence", "last_sequence", "head_hash", "events"}


class REC_L1_Error(ValueError):
    """Input is not a valid REC-L1 canonical object."""


def _bounded_utf8_length(value: str, max_bytes: int, error_message: str) -> int:
    total = 0
    for char in value:
        codepoint = ord(char)
        if 0xD800 <= codepoint <= 0xDFFF:
            raise REC_L1_Error("string contains invalid Unicode scalar value")
        if codepoint <= 0x7F:
            total += 1
        elif codepoint <= 0x7FF:
            total += 2
        elif codepoint <= 0xFFFF:
            total += 3
        else:
            total += 4
        if total > max_bytes:
            raise REC_L1_Error(error_message)
    return total


def _check_string(value: Any, field: str, *, max_bytes: int = 128) -> str:
    if type(value) is not str or not value:
        raise REC_L1_Error(f"{field}: expected non-empty string")
    _bounded_utf8_length(value, max_bytes, f"{field}: exceeds {max_bytes} UTF-8 bytes")
    return value


def _validate_json_value(
    value: Any,
    depth: int = 0,
    *,
    string_budget: list[int] | None = None,
    node_budget: list[int] | None = None,
) -> None:
    # Depth counts nested JSON containers, not scalar leaves or object keys.
    # The root object/array is container level 1 (depth 0).
    if type(value) in (list, dict) and depth >= MAX_DEPTH:
        raise REC_L1_Error("JSON nesting exceeds maximum depth")
    if node_budget is not None:
        node_budget[0] -= 1
        if node_budget[0] < 0:
            raise REC_L1_Error("JSON value count exceeds bounded validation budget")
    if value is None or type(value) is bool:
        return
    if type(value) is int:
        if value < -(1 << 63) or value > MAX_I64:
            raise REC_L1_Error("integer outside signed 64-bit range")
        return
    if type(value) is float:
        raise REC_L1_Error("floating-point values are forbidden")
    if type(value) is str:
        if string_budget is not None:
            used = _bounded_utf8_length(value, string_budget[0], "aggregate UTF-8 string budget exceeded")
            string_budget[0] -= used
        else:
            try:
                value.encode("utf-8", "strict")
            except UnicodeEncodeError as exc:
                raise REC_L1_Error("string contains invalid Unicode scalar value") from exc
        return
    if type(value) is list:
        for item in value:
            _validate_json_value(item, depth + 1, string_budget=string_budget, node_budget=node_budget)
        return
    if type(value) is dict:
        for key, item in value.items():
            if type(key) is not str:
                raise REC_L1_Error("JSON object keys must be strings")
            _validate_json_value(key, depth + 1, string_budget=string_budget, node_budget=node_budget)
            _validate_json_value(item, depth + 1, string_budget=string_budget, node_budget=node_budget)
        return
    raise REC_L1_Error(f"unsupported JSON value type: {type(value).__name__}")


def canonical_json_bytes(value: Any, *, max_bytes: int | None = None) -> bytes:
    if max_bytes is not None and (type(max_bytes) is not int or max_bytes < 0):
        raise REC_L1_Error("max_bytes must be a non-negative integer")
    budget = [min(max_bytes, MAX_JSON_NODES)] if max_bytes is not None else None
    _validate_json_value(value, string_budget=([max_bytes] if max_bytes is not None else None), node_budget=budget)
    try:
        encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        output = bytearray()
        for chunk in encoder.iterencode(value):
            encoded = chunk.encode("utf-8", "strict")
            if max_bytes is not None and len(output) + len(encoded) > max_bytes:
                raise REC_L1_Error("canonical JSON exceeds maximum byte size")
            output.extend(encoded)
        return bytes(output)
    except REC_L1_Error:
        raise
    except (TypeError, ValueError, UnicodeEncodeError, RecursionError) as exc:
        raise REC_L1_Error("value cannot be canonically encoded") from exc


def _check_int(value: Any, field: str, *, minimum: int = 0) -> int:
    if type(value) is not int:
        raise REC_L1_Error(f"{field}: expected integer")
    if value < minimum or value > MAX_I64:
        raise REC_L1_Error(f"{field}: integer out of range")
    return value


def _check_hash(value: Any, field: str) -> str:
    if type(value) is not str or len(value) != 64 or not _HASH_RE.fullmatch(value):
        raise REC_L1_Error(f"{field}: expected lowercase SHA-256 hex")
    return value


def _event_hash_fields(event: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in event.items() if key != "event_hash"}


def verify_event(event: Any) -> str:
    if type(event) is not dict or len(event) != len(_EVENT_FIELDS) or set(event) != _EVENT_FIELDS:
        raise REC_L1_Error("event fields do not match REC-L1-EVENT/1")
    if type(event["schema_version"]) is not str or event["schema_version"] != EVENT_VERSION:
        raise REC_L1_Error("unsupported event schema_version")
    _check_string(event["stream_id"], "stream_id")
    _check_int(event["sequence"], "sequence", minimum=1)
    _check_string(event["event_id"], "event_id")
    if type(event["event_type"]) is not str or len(event["event_type"]) > 64 or not _EVENT_TYPE_RE.fullmatch(event["event_type"]):
        raise REC_L1_Error("event_type must match [A-Z][A-Z0-9_]{0,63}")
    _check_int(event["occurred_at_ms"], "occurred_at_ms")
    _check_string(event["task_id"], "task_id")
    if event["segment_id"] is not None:
        _check_string(event["segment_id"], "segment_id")
    if type(event["payload"]) is not dict:
        raise REC_L1_Error("payload must be an object")
    _check_hash(event["previous_event_hash"], "previous_event_hash")
    if event["sequence"] == 1 and event["previous_event_hash"] != GENESIS_HASH:
        raise REC_L1_Error("sequence 1 must use the genesis hash")
    if event["sequence"] > 1 and event["previous_event_hash"] == GENESIS_HASH:
        raise REC_L1_Error("sequence >1 must reference a prior event")
    claimed = _check_hash(event["event_hash"], "event_hash")
    event_bytes = canonical_json_bytes(event, max_bytes=MAX_EVENT_BYTES)
    calculated = hashlib.sha256(canonical_json_bytes(_event_hash_fields(event), max_bytes=MAX_EVENT_BYTES)).hexdigest()
    if claimed != calculated:
        raise REC_L1_Error("event_hash mismatch")
    if len(event_bytes) > MAX_EVENT_BYTES:
        raise REC_L1_Error("event exceeds maximum canonical size")
    return claimed


def create_event(*, stream_id: str, sequence: int, event_id: str, event_type: str, occurred_at_ms: int, task_id: str, segment_id: str | None = None, payload: dict[str, Any] | None = None, previous_event_hash: str = GENESIS_HASH) -> dict[str, Any]:
    # Validate every fixed-schema field before canonical serialization or hashing.
    _check_string(stream_id, "stream_id")
    _check_int(sequence, "sequence", minimum=1)
    _check_string(event_id, "event_id")
    if type(event_type) is not str or len(event_type) > 64 or not _EVENT_TYPE_RE.fullmatch(event_type):
        raise REC_L1_Error("event_type must match [A-Z][A-Z0-9_]{0,63}")
    _check_int(occurred_at_ms, "occurred_at_ms")
    _check_string(task_id, "task_id")
    if segment_id is not None:
        _check_string(segment_id, "segment_id")
    if payload is not None and type(payload) is not dict:
        raise REC_L1_Error("payload must be an object")
    _check_hash(previous_event_hash, "previous_event_hash")
    if sequence == 1 and previous_event_hash != GENESIS_HASH:
        raise REC_L1_Error("sequence 1 must use the genesis hash")
    if sequence > 1 and previous_event_hash == GENESIS_HASH:
        raise REC_L1_Error("sequence >1 must reference a prior event")
    event = {
        "schema_version": EVENT_VERSION, "stream_id": stream_id, "sequence": sequence,
        "event_id": event_id, "event_type": event_type, "occurred_at_ms": occurred_at_ms,
        "task_id": task_id, "segment_id": segment_id, "payload": {} if payload is None else payload,
        "previous_event_hash": previous_event_hash,
    }
    _validate_json_value(event, string_budget=[MAX_EVENT_BYTES], node_budget=[min(MAX_EVENT_BYTES, MAX_JSON_NODES)])
    event["event_hash"] = hashlib.sha256(canonical_json_bytes(event, max_bytes=MAX_EVENT_BYTES)).hexdigest()
    verify_event(event)
    return event


def verify_bundle(bundle: Any) -> dict[str, Any]:
    if type(bundle) is not dict or len(bundle) != len(_BUNDLE_FIELDS) or set(bundle) != _BUNDLE_FIELDS:
        raise REC_L1_Error("bundle fields do not match REC-L1-BUNDLE/1")
    if type(bundle["bundle_version"]) is not str or bundle["bundle_version"] != BUNDLE_VERSION:
        raise REC_L1_Error("unsupported bundle_version")
    events = bundle["events"]
    if type(events) is not list or not 1 <= len(events) <= MAX_EVENTS:
        raise REC_L1_Error("events must contain 1..10000 entries")
    # Enforce document-wide node/depth/aggregate-string budgets before per-event work.
    _validate_json_value(bundle, string_budget=[MAX_BUNDLE_BYTES], node_budget=[MAX_JSON_NODES])
    stream_id = _check_string(bundle["stream_id"], "stream_id")
    event_bytes_total = 0
    event_hashes: list[str] = []
    for event in events:
        # Validate the fixed Event schema and its own canonical byte limit
        # before performing the Bundle-level byte-accounting serialization.
        event_hashes.append(verify_event(event))
        event_bytes_total += len(canonical_json_bytes(event, max_bytes=MAX_EVENT_BYTES))
        if event_bytes_total > MAX_BUNDLE_BYTES:
            raise REC_L1_Error("bundle exceeds maximum byte size")
    first = _check_int(bundle["first_sequence"], "first_sequence", minimum=1)
    last = _check_int(bundle["last_sequence"], "last_sequence", minimum=1)
    if first != events[0]["sequence"] or last != events[-1]["sequence"]:
        raise REC_L1_Error("bundle sequence boundaries do not match events")
    if last - first + 1 != len(events):
        raise REC_L1_Error("bundle sequence range is not contiguous")
    seen_ids: set[str] = set()
    previous_hash: str | None = None
    for index, event in enumerate(events):
        event_hash = event_hashes[index]
        if event["stream_id"] != stream_id:
            raise REC_L1_Error("event stream_id differs from bundle")
        if event["sequence"] != first + index:
            raise REC_L1_Error("event sequence gap or reorder")
        if event["event_id"] in seen_ids:
            raise REC_L1_Error("duplicate event_id in bundle")
        seen_ids.add(event["event_id"])
        if index > 0 and event["previous_event_hash"] != previous_hash:
            raise REC_L1_Error("broken event hash chain")
        previous_hash = event_hash
    head = _check_hash(bundle["head_hash"], "head_hash")
    if head != previous_hash:
        raise REC_L1_Error("bundle head_hash mismatch")
    if len(canonical_json_bytes(bundle, max_bytes=MAX_BUNDLE_BYTES)) > MAX_BUNDLE_BYTES:
        raise REC_L1_Error("bundle exceeds maximum canonical size")
    return {
        "status": "STRUCTURALLY_VALID_HASH_CHAIN_VALID", "stream_id": stream_id,
        "first_sequence": first, "last_sequence": last, "event_count": len(events),
        "head_hash": head, "genesis_anchored": first == 1,
        "trusted": False, "authorized": False, "safe_to_resume": False,
    }


def create_bundle(events: Iterable[dict[str, Any]]) -> dict[str, Any]:
    # Collect a bounded number of references while applying lightweight
    # per-event/shared resource preflight. Defer schema/hash validation and
    # canonical serialization until the complete Bundle envelope is assembled.
    items: list[Any] = []
    # Reserve bounded capacity for the Bundle envelope, whose strings and
    # nodes are counted again by verify_bundle after the event list is known.
    bundle_string_budget = [MAX_BUNDLE_BYTES - 1024]
    bundle_node_budget = [MAX_JSON_NODES - 16]
    event_node_limit = min(MAX_EVENT_BYTES, MAX_JSON_NODES)
    try:
        iterator = iter(events)
    except TypeError as exc:
        raise REC_L1_Error("events must be iterable") from exc
    for event in iterator:
        if len(items) >= MAX_EVENTS:
            raise REC_L1_Error("events exceed maximum count")
        if type(event) is not dict:
            raise REC_L1_Error("event fields do not match REC-L1-EVENT/1")
        # Preflight each yielded item before retaining the next one. The
        # per-event and shared Bundle budgets are both consumed incrementally.
        event_string_budget = [MAX_EVENT_BYTES]
        event_node_budget = [event_node_limit]
        _validate_json_value(
            event,
            string_budget=event_string_budget,
            node_budget=event_node_budget,
        )
        event_string_bytes = MAX_EVENT_BYTES - event_string_budget[0]
        if event_string_bytes > bundle_string_budget[0]:
            raise REC_L1_Error("aggregate UTF-8 string budget exceeded")
        bundle_string_budget[0] -= event_string_bytes
        event_nodes = event_node_limit - event_node_budget[0]
        if event_nodes > bundle_node_budget[0]:
            raise REC_L1_Error("JSON value count exceeds bounded validation budget")
        bundle_node_budget[0] -= event_nodes
        items.append(event)
    if not items:
        raise REC_L1_Error("cannot create an empty bundle")
    first_event = items[0]
    last_event = items[-1]
    bundle = {
        "bundle_version": BUNDLE_VERSION,
        "stream_id": first_event.get("stream_id") if isinstance(first_event, dict) else None,
        "first_sequence": first_event.get("sequence") if isinstance(first_event, dict) else None,
        "last_sequence": last_event.get("sequence") if isinstance(last_event, dict) else None,
        "head_hash": last_event.get("event_hash") if isinstance(last_event, dict) else None,
        "events": items,
    }
    verify_bundle(bundle)
    return bundle


def encode_bundle(bundle: dict[str, Any]) -> bytes:
    verify_bundle(bundle)
    data = canonical_json_bytes(bundle, max_bytes=MAX_BUNDLE_BYTES)
    if len(data) > MAX_BUNDLE_BYTES:
        raise REC_L1_Error("bundle exceeds maximum canonical size")
    return data


def _check_json_node_count(raw: bytes) -> None:
    count = 0
    index = 0
    size = len(raw)
    whitespace = (0x20, 0x09, 0x0A, 0x0D)
    delimiters = (0x20, 0x09, 0x0A, 0x0D, 0x2C, 0x3A, 0x5D, 0x7D, 0x5B, 0x7B, 0x22)
    while index < size:
        byte = raw[index]
        if byte in whitespace or byte in (0x2C, 0x3A, 0x5D, 0x7D):
            index += 1
            continue
        count += 1
        if count > MAX_JSON_NODES:
            raise REC_L1_Error("JSON value count exceeds maximum node count")
        if byte == 0x22:  # quoted string: count once, ignore its contents
            index += 1
            escaped = False
            while index < size:
                current = raw[index]
                index += 1
                if escaped:
                    escaped = False
                elif current == 0x5C:
                    escaped = True
                elif current == 0x22:
                    break
            continue
        if byte in (0x5B, 0x7B):  # array/object container
            index += 1
            continue
        # Scalar token: skip to the next JSON structural delimiter.
        index += 1
        while index < size and raw[index] not in delimiters:
            index += 1


def _check_json_nesting(raw: bytes) -> None:
    depth = 0
    in_string = False
    escaped = False
    for byte in raw:
        if in_string:
            if escaped:
                escaped = False
            elif byte == 0x5C:  # backslash
                escaped = True
            elif byte == 0x22:  # quote
                in_string = False
            continue
        if byte == 0x22:  # quote
            in_string = True
        elif byte in (0x5B, 0x7B):  # [ or {
            depth += 1
            if depth > MAX_DEPTH:
                raise REC_L1_Error("JSON nesting exceeds maximum depth")
        elif byte in (0x5D, 0x7D):  # ] or }
            depth -= 1


def _reject_duplicate_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise REC_L1_Error(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_float(token: str) -> float:
    raise REC_L1_Error("floating-point values are forbidden")


def _parse_bounded_int(token: str) -> int:
    # Signed 64-bit integers require at most 20 characters including a minus.
    # Reject long numeric tokens before invoking Python's integer conversion.
    if len(token) > 20:
        raise REC_L1_Error("integer token exceeds signed 64-bit representation")
    value = int(token)
    if value < -(1 << 63) or value > MAX_I64:
        raise REC_L1_Error("integer outside signed 64-bit range")
    return value


def decode_bundle(data: bytes | bytearray | str) -> dict[str, Any]:
    if type(data) is str:
        # Count UTF-8 bytes without allocating an encoded copy. This also
        # rejects multi-byte input as soon as it crosses the bundle limit.
        _bounded_utf8_length(data, MAX_BUNDLE_BYTES, "bundle exceeds maximum byte size")
        raw = data.encode("utf-8", "strict")
    elif type(data) is bytearray:
        # Check the source buffer before copying it into immutable bytes.
        if len(data) > MAX_BUNDLE_BYTES:
            raise REC_L1_Error("bundle exceeds maximum byte size")
        raw = bytes(data)
    elif type(data) is bytes:
        # bytes is already immutable; avoid an unnecessary copy.
        if len(data) > MAX_BUNDLE_BYTES:
            raise REC_L1_Error("bundle exceeds maximum byte size")
        raw = data
    else:
        raise REC_L1_Error("bundle input must be bytes or string")
    if len(raw) > MAX_BUNDLE_BYTES:
        raise REC_L1_Error("bundle exceeds maximum byte size")
    _check_json_nesting(raw)
    _check_json_node_count(raw)
    try:
        text = raw.decode("utf-8", "strict")
        bundle = json.loads(
            text,
            object_pairs_hook=_reject_duplicate_pairs,
            parse_int=_parse_bounded_int,
            parse_float=_reject_float,
            parse_constant=lambda token: (_ for _ in ()).throw(REC_L1_Error(f"invalid JSON constant: {token}")),
        )
    except REC_L1_Error:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise REC_L1_Error("invalid UTF-8 JSON bundle") from exc
    if canonical_json_bytes(bundle, max_bytes=MAX_BUNDLE_BYTES) != raw:
        raise REC_L1_Error("bundle bytes are not canonical JSON")
    verify_bundle(bundle)
    return bundle
