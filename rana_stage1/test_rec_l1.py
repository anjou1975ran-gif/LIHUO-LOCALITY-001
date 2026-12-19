import copy
import hashlib
import unittest
from unittest.mock import patch
from rec_l1 import GENESIS_HASH, MAX_EVENT_BYTES, MAX_EVENTS, REC_L1_Error, canonical_json_bytes, create_event, create_bundle, encode_bundle, decode_bundle, verify_event, verify_bundle, _check_json_node_count


def chain():
    first = create_event(stream_id="stream-A", sequence=1, event_id="evt-1", event_type="TASK_CREATED", occurred_at_ms=1766000000000, task_id="task-1", payload={"title": "理火", "priority": 2})
    second = create_event(stream_id="stream-A", sequence=2, event_id="evt-2", event_type="SEGMENT_RECORDED", occurred_at_ms=1766000000123, task_id="task-1", segment_id="seg-1", payload={"result": "checkpointed"}, previous_event_hash=first["event_hash"])
    return [first, second]


class CanonicalEncodingTests(unittest.TestCase):
    def test_python_container_subclasses_cannot_override_verified_json_view(self):
        class LyingDict(dict):
            def items(self):
                return []
        class LyingList(list):
            def __iter__(self):
                return iter([])

        hidden = LyingDict({"visible_only_through_mapping": "value"})
        with self.assertRaisesRegex(REC_L1_Error, "unsupported JSON value type"):
            canonical_json_bytes(hidden)

        valid_event = chain()[0]
        with self.assertRaisesRegex(REC_L1_Error, "event fields"):
            verify_event(LyingDict(valid_event))

        bundle = create_bundle(chain())
        bundle["events"] = LyingList(bundle["events"])
        with self.assertRaisesRegex(REC_L1_Error, "events must contain"):
            verify_bundle(bundle)

        with self.assertRaisesRegex(REC_L1_Error, "payload must be an object"):
            create_event(
                stream_id="stream-subclass", sequence=1, event_id="evt-subclass",
                event_type="TASK_CREATED", occurred_at_ms=1, task_id="task-subclass",
                payload=hidden,
            )

        with self.assertRaisesRegex(REC_L1_Error, "event fields"):
            create_bundle([LyingDict(valid_event)])

    def test_stable_unicode_canonical_bytes(self):
        value = {"z": 1, "中文": "火", "a": [True, None]}
        self.assertEqual(canonical_json_bytes(value), '{"a":[true,null],"z":1,"中文":"火"}'.encode("utf-8"))

    def test_supplementary_unicode_keys_sort_by_codepoint_not_utf16_units(self):
        value = {"\U00010000": 1, "\uE000": 2}
        expected = '{"\uE000":2,"\U00010000":1}'.encode("utf-8")
        self.assertEqual(canonical_json_bytes(value), expected)

    def test_unicode_line_separator_is_emitted_as_utf8(self):
        value = {"line": "\u2028"}
        self.assertEqual(canonical_json_bytes(value), '{"line":"\u2028"}'.encode("utf-8"))
    def test_canonical_string_escape_profile(self):
        value = {"s": 'quote" slash/ backslash\\ nul\x00 backspace\b tab\t linefeed\n formfeed\f carriage\r U+2028\u2028 U+2029\u2029'}
        expected = b'{"s":"quote\\" slash/ backslash\\\\ nul\\u0000 backspace\\b tab\\t linefeed\\n formfeed\\f carriage\\r U+2028\xe2\x80\xa8 U+2029\xe2\x80\xa9"}'
        self.assertEqual(canonical_json_bytes(value), expected)

    def test_float_rejected(self):
        with self.assertRaises(REC_L1_Error): canonical_json_bytes({"x": 1.25})
    def test_non_string_key_rejected(self):
        with self.assertRaises(REC_L1_Error): canonical_json_bytes({1: "x"})
    def test_duplicate_json_key_rejected(self):
        with self.assertRaises(REC_L1_Error): decode_bundle(b'{"bundle_version":"x","bundle_version":"y"}')
    def test_noncanonical_bytes_rejected(self):
        with self.assertRaises(REC_L1_Error): decode_bundle(b'{ "bundle_version": "x" }')
    def test_invalid_unicode_surrogate_rejected(self):
        with self.assertRaises(REC_L1_Error): canonical_json_bytes({"x": "\ud800"})


class BoundedObjectTraversalTests(unittest.TestCase):
    def test_node_budget_stops_large_list_before_full_traversal(self):
        class CountingList(list):
            def __init__(self):
                super().__init__([None] * 10000)
                self.visited = 0
            def __iter__(self):
                for item in super().__iter__():
                    self.visited += 1
                    yield item

        values = CountingList()
        with self.assertRaisesRegex(REC_L1_Error, "value count"):
            canonical_json_bytes({"payload": values}, max_bytes=8)
        self.assertLess(values.visited, 10000)

    def test_node_budget_propagates_through_nested_dict_values(self):
        class CountingList(list):
            def __init__(self):
                super().__init__([None] * 10000)
                self.visited = 0
            def __iter__(self):
                for item in super().__iter__():
                    self.visited += 1
                    yield item

        values = CountingList()
        with self.assertRaisesRegex(REC_L1_Error, "value count"):
            canonical_json_bytes({"outer": {"inner": values}}, max_bytes=10)
        self.assertLess(values.visited, 10000)

    def test_bounded_encoder_returns_identical_canonical_bytes(self):
        value = {"a": [1, True, None], "b": "火"}
        expected = canonical_json_bytes(value)
        self.assertEqual(canonical_json_bytes(value, max_bytes=len(expected)), expected)
        with self.assertRaisesRegex(REC_L1_Error, "maximum byte size"):
            canonical_json_bytes(value, max_bytes=len(expected) - 1)



    def test_python_object_container_depth_boundary(self):
        def nested_object(depth):
            value = None
            for _ in range(depth):
                value = {"x": value}
            return value

        canonical_json_bytes(nested_object(32))
        with self.assertRaisesRegex(REC_L1_Error, "nesting"):
            canonical_json_bytes(nested_object(33))

    def test_raw_json_container_depth_boundary_matches_object_validation(self):
        from rec_l1 import _check_json_nesting

        raw_32 = (b'{"x":' * 32) + b"null" + (b"}" * 32)
        raw_33 = (b'{"x":' * 33) + b"null" + (b"}" * 33)
        _check_json_nesting(raw_32)
        with self.assertRaisesRegex(REC_L1_Error, "nesting"):
            _check_json_nesting(raw_33)


    def test_recovery_bundle_accepts_exact_32_container_depth(self):
        payload = {}
        cursor = payload
        for _ in range(28):
            child = {}
            cursor["x"] = child
            cursor = child
        cursor["leaf"] = None
        event = create_event(
            stream_id="stream-depth-32", sequence=1, event_id="evt-depth-32",
            event_type="TASK_CREATED", occurred_at_ms=1, task_id="task-depth-32",
            payload=payload,
        )
        raw = encode_bundle(create_bundle([event]))
        self.assertEqual(decode_bundle(raw)["stream_id"], "stream-depth-32")

    def test_recovery_bundle_rejects_33_container_depth(self):
        payload = {}
        cursor = payload
        for _ in range(29):
            child = {}
            cursor["x"] = child
            cursor = child
        cursor["leaf"] = None
        event = create_event(
            stream_id="stream-depth-33", sequence=1, event_id="evt-depth-33",
            event_type="TASK_CREATED", occurred_at_ms=1, task_id="task-depth-33",
            payload=payload,
        )
        with self.assertRaisesRegex(REC_L1_Error, "nesting"):
            create_bundle([event])


    def test_verify_bundle_preflights_document_node_budget_before_event_serialization(self):
        events = []
        previous = GENESIS_HASH
        for index in range(7):
            event = create_event(
                stream_id="stream-node-budget", sequence=index + 1,
                event_id=f"evt-node-{index}", event_type="TASK_RECORDED",
                occurred_at_ms=index, task_id="task-node-budget",
                payload={"values": [None] * 36000},
                previous_event_hash=previous,
            )
            events.append(event)
            previous = event["event_hash"]
        bundle = {
            "bundle_version": "REC-L1-BUNDLE/1",
            "stream_id": "stream-node-budget",
            "first_sequence": 1,
            "last_sequence": len(events),
            "head_hash": events[-1]["event_hash"],
            "events": events,
        }
        with patch("rec_l1.canonical_json_bytes", side_effect=AssertionError("per-event serialization must not run")):
            with self.assertRaisesRegex(REC_L1_Error, "value count"):
                verify_bundle(bundle)



class BoundedUtf8PreflightTests(unittest.TestCase):
    def test_utf8_byte_counter_rejects_multibyte_before_encode(self):
        from rec_l1 import _bounded_utf8_length
        class EncodeMustNotRun(str):
            def encode(self, *args, **kwargs):
                raise AssertionError("encoding must not be attempted")
        with self.assertRaisesRegex(REC_L1_Error, "exceeds limit"):
            _bounded_utf8_length(EncodeMustNotRun("😀😀😀"), 8, "exceeds limit")

    def test_utf8_byte_counter_rejects_unpaired_surrogate(self):
        from rec_l1 import _bounded_utf8_length
        with self.assertRaisesRegex(REC_L1_Error, "invalid Unicode"):
            _bounded_utf8_length("\ud800", 16, "exceeds limit")



class EventChainTests(unittest.TestCase):
    def test_single_event_genesis(self):
        event = chain()[0]
        self.assertEqual(event["previous_event_hash"], GENESIS_HASH)
        self.assertEqual(verify_event(event), event["event_hash"])
    def test_multi_event_chain_valid(self):
        result = verify_bundle(create_bundle(chain()))
        self.assertEqual(result["status"], "STRUCTURALLY_VALID_HASH_CHAIN_VALID")
        self.assertEqual(result["event_count"], 2)
        self.assertTrue(result["genesis_anchored"])
        self.assertFalse(result["trusted"])
        self.assertFalse(result["authorized"])
        self.assertFalse(result["safe_to_resume"])
    def test_payload_tamper_detected(self):
        event = copy.deepcopy(chain()[0]); event["payload"]["priority"] = 9
        with self.assertRaises(REC_L1_Error): verify_event(event)
    def test_bad_predecessor_rejected(self):
        events = chain(); events[1]["previous_event_hash"] = "f" * 64
        fields = {k:v for k,v in events[1].items() if k != "event_hash"}
        events[1]["event_hash"] = hashlib.sha256(canonical_json_bytes(fields)).hexdigest()
        bundle = {"bundle_version":"REC-L1-BUNDLE/1","stream_id":"stream-A","first_sequence":1,"last_sequence":2,"head_hash":events[1]["event_hash"],"events":events}
        with self.assertRaises(REC_L1_Error): verify_bundle(bundle)
    def test_sequence_gap_rejected(self):
        events=chain(); events[1]["sequence"]=3
        fields={k:v for k,v in events[1].items() if k!="event_hash"}
        events[1]["event_hash"]=hashlib.sha256(canonical_json_bytes(fields)).hexdigest()
        bundle={"bundle_version":"REC-L1-BUNDLE/1","stream_id":"stream-A","first_sequence":1,"last_sequence":3,"head_hash":events[1]["event_hash"],"events":events}
        with self.assertRaises(REC_L1_Error): verify_bundle(bundle)
    def test_duplicate_event_id_rejected(self):
        events=chain(); events[1]["event_id"]=events[0]["event_id"]
        fields={k:v for k,v in events[1].items() if k!="event_hash"}
        events[1]["event_hash"]=hashlib.sha256(canonical_json_bytes(fields)).hexdigest()
        bundle={"bundle_version":"REC-L1-BUNDLE/1","stream_id":"stream-A","first_sequence":1,"last_sequence":2,"head_hash":events[1]["event_hash"],"events":events}
        with self.assertRaises(REC_L1_Error): verify_bundle(bundle)
    def test_partial_bundle_not_genesis_anchored(self):
        events=chain()
        partial=create_event(stream_id="stream-A",sequence=3,event_id="evt-3",event_type="NOTE_RECORDED",occurred_at_ms=1766000000200,task_id="task-1",previous_event_hash=events[-1]["event_hash"])
        result=verify_bundle(create_bundle([partial]))
        self.assertEqual(result["status"], "STRUCTURALLY_VALID_HASH_CHAIN_VALID")
        self.assertFalse(result["genesis_anchored"])
        self.assertFalse(result["trusted"])
        self.assertFalse(result["authorized"])
        self.assertFalse(result["safe_to_resume"])
    def test_round_trip(self):
        bundle=create_bundle(chain()); raw=encode_bundle(bundle)
        self.assertEqual(decode_bundle(raw),bundle); self.assertEqual(encode_bundle(decode_bundle(raw)),raw)
    def test_bundle_head_mismatch_rejected(self):
        bundle=create_bundle(chain()); bundle["head_hash"]="0"*64
        with self.assertRaises(REC_L1_Error): verify_bundle(bundle)
    def test_sequence_one_requires_genesis(self):
        with self.assertRaises(REC_L1_Error):
            create_event(stream_id="stream-A",sequence=1,event_id="evt-x",event_type="TASK_CREATED",occurred_at_ms=1,task_id="task-1",previous_event_hash="f"*64)


    def test_cross_stream_mismatch_rejected(self):
        events = chain()
        events[1]["stream_id"] = "stream-B"
        fields = {k: v for k, v in events[1].items() if k != "event_hash"}
        events[1]["event_hash"] = hashlib.sha256(canonical_json_bytes(fields)).hexdigest()
        bundle = {"bundle_version":"REC-L1-BUNDLE/1","stream_id":"stream-A","first_sequence":1,"last_sequence":2,"head_hash":events[1]["event_hash"],"events":events}
        with self.assertRaises(REC_L1_Error): verify_bundle(bundle)

    def test_unknown_event_field_rejected(self):
        event = chain()[0]
        event["unexpected"] = True
        with self.assertRaises(REC_L1_Error): verify_event(event)

    def test_event_payload_size_limit(self):
        event = chain()[0]
        event["payload"]["blob"] = "x" * (256 * 1024)
        fields = {k: v for k, v in event.items() if k != "event_hash"}
        event["event_hash"] = hashlib.sha256(canonical_json_bytes(fields)).hexdigest()
        with self.assertRaises(REC_L1_Error): verify_event(event)

    def test_payload_depth_limit(self):
        nested = {}
        cursor = nested
        for _ in range(35):
            cursor["x"] = {}
            cursor = cursor["x"]
        with self.assertRaises(REC_L1_Error): canonical_json_bytes(nested)

    def test_invalid_utf8_bundle_rejected(self):
        with self.assertRaises(REC_L1_Error): decode_bundle(b"\xff\xfe")

    def test_bundle_unknown_field_rejected(self):
        bundle = create_bundle(chain())
        bundle["extra"] = "not-allowed"
        with self.assertRaises(REC_L1_Error): verify_bundle(bundle)


    def test_decode_bundle_rejects_unpaired_surrogate_string(self):
        with self.assertRaises(REC_L1_Error): decode_bundle('\ud800')

    def test_create_bundle_rejects_non_object_event(self):
        with self.assertRaises(REC_L1_Error): create_bundle([None])

    def test_boolean_sequence_rejected(self):
        event = chain()[0]
        event["sequence"] = True
        fields = {k: v for k, v in event.items() if k != "event_hash"}
        event["event_hash"] = hashlib.sha256(canonical_json_bytes(fields)).hexdigest()
        with self.assertRaises(REC_L1_Error): verify_event(event)


    def test_bundle_rejects_non_object_event(self):
        bundle = create_bundle(chain())
        bundle["events"][0] = None
        with self.assertRaises(REC_L1_Error): verify_bundle(bundle)

    def test_bundle_rejects_event_missing_sequence(self):
        bundle = create_bundle(chain())
        del bundle["events"][0]["sequence"]
        with self.assertRaises(REC_L1_Error): verify_bundle(bundle)

    def test_create_bundle_bounds_unbounded_iterable(self):
        def endless_valid_events():
            previous = GENESIS_HASH
            sequence = 1
            while True:
                event = create_event(
                    stream_id="stream-unbounded", sequence=sequence,
                    event_id=f"unbounded-{sequence}", event_type="NOTE_RECORDED",
                    occurred_at_ms=sequence, task_id="task-unbounded",
                    previous_event_hash=previous,
                )
                previous = event["event_hash"]
                sequence += 1
                yield event
        with self.assertRaisesRegex(REC_L1_Error, "events exceed maximum count"):
            create_bundle(endless_valid_events())


    def test_create_bundle_bounds_total_event_bytes(self):
        def oversized_events():
            previous = GENESIS_HASH
            for index in range(40):
                event = create_event(
                    stream_id="stream-large", sequence=index + 1,
                    event_id=f"large-{index}", event_type="PAYLOAD_RECORDED",
                    occurred_at_ms=index, task_id="task-large",
                    payload={"blob": "x" * (240 * 1024)},
                    previous_event_hash=previous,
                )
                previous = event["event_hash"]
                yield event
        with self.assertRaisesRegex(REC_L1_Error, "bundle exceeds maximum byte size"):
            create_bundle(oversized_events())


    def test_verify_bundle_bounds_total_event_bytes(self):
        events = []
        previous = GENESIS_HASH
        for index in range(40):
            event = create_event(
                stream_id="stream-verify-large", sequence=index + 1,
                event_id=f"verify-large-{index}", event_type="PAYLOAD_RECORDED",
                occurred_at_ms=index, task_id="task-verify-large",
                payload={"blob": "x" * (240 * 1024)},
                previous_event_hash=previous,
            )
            previous = event["event_hash"]
            events.append(event)
        bundle = {
            "bundle_version": "REC-L1-BUNDLE/1",
            "stream_id": "stream-verify-large",
            "first_sequence": 1,
            "last_sequence": len(events),
            "head_hash": events[-1]["event_hash"],
            "events": events,
        }
        with self.assertRaisesRegex(REC_L1_Error, "bundle exceeds maximum byte size"):
            verify_bundle(bundle)


    def test_canonical_encoder_rejects_oversized_string_before_serialization(self):
        huge = "x" * (MAX_EVENT_BYTES + 1)
        with self.assertRaisesRegex(REC_L1_Error, "budget exceeded"):
            canonical_json_bytes({"payload": huge}, max_bytes=MAX_EVENT_BYTES)

    def test_event_rejects_oversized_single_string(self):
        event = chain()[0]
        event["payload"] = {"blob": "x" * (MAX_EVENT_BYTES + 1)}
        fields = {k: v for k, v in event.items() if k != "event_hash"}
        event["event_hash"] = hashlib.sha256(canonical_json_bytes(fields)).hexdigest()
        with self.assertRaises(REC_L1_Error):
            verify_event(event)


    def test_create_event_rejects_oversized_single_string(self):
        with self.assertRaises(REC_L1_Error):
            create_event(
                stream_id="stream-large-single", sequence=1,
                event_id="large-single", event_type="TASK_CREATED",
                occurred_at_ms=1, task_id="task-large-single",
                payload={"blob": "x" * (MAX_EVENT_BYTES + 1)},
            )


    def test_canonical_encoder_bounds_multibyte_utf8_strings(self):
        value = "火" * (MAX_EVENT_BYTES // 3 + 1)
        with self.assertRaisesRegex(REC_L1_Error, "budget exceeded"):
            canonical_json_bytes({"payload": value}, max_bytes=MAX_EVENT_BYTES)


class DecodeInputBudgetTests(unittest.TestCase):
    def test_decode_rejects_string_and_byte_container_subclasses(self):
        class LyingStr(str):
            def __iter__(self):
                return iter(())
            def encode(self, *args, **kwargs):
                return b"{}"
        class LyingBytes(bytes):
            def decode(self, *args, **kwargs):
                return '{"substituted":true}'
        class LyingBytearray(bytearray):
            def __len__(self):
                return 0
            def __bytes__(self):
                return b"{}"

        for value in (LyingStr("{}"), LyingBytes(b"{}"), LyingBytearray(b"{}")):
            with self.subTest(input_type=type(value).__name__):
                with self.assertRaisesRegex(REC_L1_Error, "bundle input must be bytes or string"):
                    decode_bundle(value)

    def test_oversized_ascii_string_rejected_before_encoding(self):
        with patch("rec_l1.MAX_BUNDLE_BYTES", 8):
            with self.assertRaisesRegex(REC_L1_Error, "maximum byte size"):
                decode_bundle("x" * 9)

    def test_multibyte_string_rejected_when_encoded_bytes_exceed_budget(self):
        with patch("rec_l1.MAX_BUNDLE_BYTES", 8):
            # Three code points fit the preliminary character-count bound,
            # but their UTF-8 representation occupies nine bytes.
            with self.assertRaisesRegex(REC_L1_Error, "maximum byte size"):
                decode_bundle("火" * 3)

    def test_oversized_bytearray_rejected_before_copy(self):
        with patch("rec_l1.MAX_BUNDLE_BYTES", 8):
            with self.assertRaisesRegex(REC_L1_Error, "maximum byte size"):
                decode_bundle(bytearray(b"x" * 9))

    def test_decode_accepts_all_supported_input_types(self):
        raw = encode_bundle(create_bundle(chain()))
        self.assertEqual(decode_bundle(raw), decode_bundle(bytearray(raw)))
        self.assertEqual(decode_bundle(raw), decode_bundle(raw.decode("utf-8")))

class BoundedJsonNodeDecodeTests(unittest.TestCase):
    def test_raw_and_object_node_counters_match_exact_boundary(self):
        raw = b'{"k":[1,{"x":true,"punct":"[],:{}"}]}'
        value = {"k": [1, {"x": True, "punct": "[],:{}"}]}
        # root object + key + array + integer + nested object + 2 keys + 2 values
        with patch("rec_l1.MAX_JSON_NODES", 9):
            _check_json_node_count(raw)
            canonical_json_bytes(value, max_bytes=1024)
        with patch("rec_l1.MAX_JSON_NODES", 8):
            with self.assertRaisesRegex(REC_L1_Error, "maximum node count"):
                _check_json_node_count(raw)
            with self.assertRaisesRegex(REC_L1_Error, "bounded validation budget"):
                canonical_json_bytes(value, max_bytes=1024)

    def test_decode_rejects_excessive_node_count_before_json_parser(self):
        from rec_l1 import MAX_JSON_NODES
        raw = b"[" + (b"0," * MAX_JSON_NODES) + b"0]"
        with patch("rec_l1.json.loads") as loads:
            with self.assertRaisesRegex(REC_L1_Error, "maximum node count"):
                decode_bundle(raw)
            loads.assert_not_called()

    def test_node_counter_ignores_json_punctuation_inside_strings(self):
        from rec_l1 import _check_json_node_count
        _check_json_node_count(b'["[,,,,{}]"]')


    def test_bounded_canonical_encoder_enforces_same_node_cap(self):
        from rec_l1 import MAX_JSON_NODES
        value = [None] * MAX_JSON_NODES
        with self.assertRaisesRegex(REC_L1_Error, "value count"):
            canonical_json_bytes(value, max_bytes=MAX_JSON_NODES + 2)

class BoundedNestingDecodeTests(unittest.TestCase):
    def test_decode_rejects_excessive_json_nesting_before_parse(self):
        raw = (b"[" * 33) + b"0" + (b"]" * 33)
        with self.assertRaisesRegex(REC_L1_Error, "nesting exceeds maximum depth"):
            decode_bundle(raw)

    def test_decode_does_not_count_brackets_inside_json_strings(self):
        raw = b'"' + (b"[" * 100) + b'"'
        with self.assertRaisesRegex(REC_L1_Error, "bundle fields"):
            decode_bundle(raw)


class BoundedFloatDecodeTests(unittest.TestCase):
    def test_decode_rejects_float_token_at_parser_boundary(self):
        with self.assertRaisesRegex(REC_L1_Error, "floating-point"):
            decode_bundle(b'{"x":1.25}')

    def test_decode_rejects_non_finite_json_constants(self):
        for token in (b"NaN", b"Infinity", b"-Infinity"):
            with self.subTest(token=token):
                with self.assertRaisesRegex(REC_L1_Error, "invalid JSON constant"):
                    decode_bundle(b'{"x":' + token + b"}")

    def test_decode_rejects_long_float_token_without_conversion(self):
        token = b"1." + (b"7" * 100000)
        with patch("rec_l1._reject_float", side_effect=REC_L1_Error("float callback reached")) as reject:
            with self.assertRaisesRegex(REC_L1_Error, "float callback reached"):
                decode_bundle(b'{"x":' + token + b"}")
        self.assertEqual(len(reject.call_args.args[0]), len(token))


class BoundedIntegerDecodeTests(unittest.TestCase):
    def test_decode_rejects_very_long_integer_token(self):
        raw = b'{"x":' + (b"9" * 5000) + b"}"
        with self.assertRaisesRegex(REC_L1_Error, "integer token"):
            decode_bundle(raw)

    def test_decode_rejects_integer_outside_signed_64_bit_range(self):
        raw = b'{"x":9223372036854775808}'
        with self.assertRaisesRegex(REC_L1_Error, "signed 64-bit"):
            decode_bundle(raw)




class BoundedIdentifierTests(unittest.TestCase):
    def test_oversized_identifier_rejected_before_utf8_encoding(self):
        with patch("rec_l1.canonical_json_bytes", side_effect=AssertionError("canonical serialization must not run")):
            with self.assertRaisesRegex(REC_L1_Error, "exceeds 128 UTF-8 bytes"):
                create_event(
                    stream_id="x" * 129, sequence=1,
                    event_id="evt-bounded", event_type="TASK_CREATED",
                    occurred_at_ms=1, task_id="task-bounded",
                )

    def test_multibyte_identifier_uses_utf8_byte_limit(self):
        with self.assertRaisesRegex(REC_L1_Error, "exceeds 128 UTF-8 bytes"):
            create_event(
                stream_id="火" * 43, sequence=1,
                event_id="evt-multibyte", event_type="TASK_CREATED",
                occurred_at_ms=1, task_id="task-bounded",
            )

    def test_oversized_event_type_rejected_before_regex(self):
        with patch("rec_l1.canonical_json_bytes", side_effect=AssertionError("canonical serialization must not run")):
            with self.assertRaisesRegex(REC_L1_Error, "event_type"):
                create_event(
                    stream_id="stream-bounded", sequence=1,
                    event_id="evt-type", event_type="A" * 1_000_000,
                    occurred_at_ms=1, task_id="task-bounded",
                )

    def test_oversized_hash_rejected_by_exact_length(self):
        event = chain()[0]
        event["previous_event_hash"] = "f" * 1_000_000
        with self.assertRaisesRegex(REC_L1_Error, "previous_event_hash"):
            verify_event(event)

    def test_invalid_fixed_fields_rejected_before_canonicalization(self):
        invalid_cases = [
            ({"sequence": 0}, "sequence"),
            ({"occurred_at_ms": -1}, "occurred_at_ms"),
            ({"previous_event_hash": "bad"}, "previous_event_hash"),
            ({"payload": []}, "payload"),
            ({"segment_id": "x" * 129}, "segment_id"),
        ]
        for overrides, message in invalid_cases:
            with self.subTest(field=message):
                kwargs = dict(
                    stream_id="stream-preflight", sequence=1, event_id="evt-preflight",
                    event_type="TASK_CREATED", occurred_at_ms=1, task_id="task-preflight",
                )
                kwargs.update(overrides)
                with patch("rec_l1.canonical_json_bytes", side_effect=AssertionError("canonical serialization must not run")):
                    with self.assertRaisesRegex(REC_L1_Error, message):
                        create_event(**kwargs)

class ValidationBoundaryTests(unittest.TestCase):
    def test_event_type_grammar_and_length_boundary(self):
        valid = create_event(
            stream_id="stream-boundary", sequence=1, event_id="evt-type-boundary",
            event_type="A" + ("B" * 63), occurred_at_ms=1, task_id="task-boundary",
        )
        self.assertEqual(verify_event(valid), valid["event_hash"])
        with self.assertRaisesRegex(REC_L1_Error, "event_type"):
            create_event(
                stream_id="stream-boundary", sequence=1, event_id="evt-type-long",
                event_type="A" * 65, occurred_at_ms=1, task_id="task-boundary",
            )
        with self.assertRaisesRegex(REC_L1_Error, "event_type"):
            create_event(
                stream_id="stream-boundary", sequence=1, event_id="evt-type-lower",
                event_type="lowercase", occurred_at_ms=1, task_id="task-boundary",
            )

    def test_negative_sequence_and_timestamp_rejected(self):
        with self.assertRaisesRegex(REC_L1_Error, "sequence"):
            create_event(
                stream_id="stream-negative", sequence=0, event_id="evt-zero",
                event_type="TASK_CREATED", occurred_at_ms=1, task_id="task-negative",
            )
        with self.assertRaisesRegex(REC_L1_Error, "occurred_at_ms"):
            create_event(
                stream_id="stream-negative", sequence=1, event_id="evt-negative-time",
                event_type="TASK_CREATED", occurred_at_ms=-1, task_id="task-negative",
            )

    def test_malformed_previous_event_hash_rejected(self):
        event = chain()[0]
        event["previous_event_hash"] = "not-a-sha256-hash"
        with self.assertRaisesRegex(REC_L1_Error, "previous_event_hash"):
            verify_event(event)

    def test_bundle_sequence_boundary_mismatch_rejected(self):
        bundle = create_bundle(chain())
        bundle["last_sequence"] = 3
        with self.assertRaisesRegex(REC_L1_Error, "sequence boundaries"):
            verify_bundle(bundle)

    def test_empty_bundle_rejected(self):
        with self.assertRaisesRegex(REC_L1_Error, "empty bundle"):
            create_bundle([])
        bundle = create_bundle(chain())
        bundle["events"] = []
        with self.assertRaisesRegex(REC_L1_Error, "events must contain"):
            verify_bundle(bundle)


    def test_create_event_preflights_aggregate_string_budget_before_serialization(self):
        payload = {"first": "a" * (MAX_EVENT_BYTES // 2), "second": "b" * (MAX_EVENT_BYTES // 2)}
        with patch("rec_l1.canonical_json_bytes", side_effect=AssertionError("serialization must not run")):
            with self.assertRaisesRegex(REC_L1_Error, "aggregate UTF-8 string budget"):
                create_event(
                    stream_id="stream-aggregate", sequence=1, event_id="evt-aggregate",
                    event_type="TASK_CREATED", occurred_at_ms=1, task_id="task-aggregate",
                    payload=payload,
                )

    def test_canonical_encoder_uses_one_aggregate_string_budget_for_keys_and_values(self):
        with self.assertRaisesRegex(REC_L1_Error, "aggregate UTF-8 string budget"):
            canonical_json_bytes({"a": "12345", "b": "67890"}, max_bytes=10)

    def test_verify_bundle_preflights_aggregate_string_budget_before_event_serialization(self):
        events = []
        previous = GENESIS_HASH
        for index in range(42):
            event = create_event(
                stream_id="stream-aggregate-bundle", sequence=index + 1,
                event_id=f"evt-aggregate-{index}", event_type="PAYLOAD_RECORDED",
                occurred_at_ms=index, task_id="task-aggregate-bundle",
                payload={"blob": "x" * (200 * 1024)},
                previous_event_hash=previous,
            )
            previous = event["event_hash"]
            events.append(event)
        bundle = {
            "bundle_version": "REC-L1-BUNDLE/1",
            "stream_id": "stream-aggregate-bundle",
            "first_sequence": 1,
            "last_sequence": len(events),
            "head_hash": events[-1]["event_hash"],
            "events": events,
        }
        with patch("rec_l1.canonical_json_bytes", side_effect=AssertionError("per-event serialization must not run")):
            with self.assertRaisesRegex(REC_L1_Error, "aggregate UTF-8 string budget"):
                verify_bundle(bundle)

    def test_verify_bundle_rejects_event_count_before_recursive_preflight(self):
        bundle = {
            "bundle_version": "REC-L1-BUNDLE/1",
            "stream_id": "stream-too-many",
            "first_sequence": 1,
            "last_sequence": MAX_EVENTS + 1,
            "head_hash": "0" * 64,
            "events": [None] * (MAX_EVENTS + 1),
        }
        with patch("rec_l1._validate_json_value", side_effect=AssertionError("recursive preflight must not run")):
            with self.assertRaisesRegex(REC_L1_Error, "events must contain"):
                verify_bundle(bundle)


    def test_create_bundle_preflights_aggregate_string_budget_before_event_serialization(self):
        events = []
        previous = GENESIS_HASH
        for index in range(42):
            event = create_event(
                stream_id="stream-create-aggregate", sequence=index + 1,
                event_id=f"evt-create-aggregate-{index}", event_type="PAYLOAD_RECORDED",
                occurred_at_ms=index, task_id="task-create-aggregate",
                payload={"blob": "x" * (200 * 1024)},
                previous_event_hash=previous,
            )
            previous = event["event_hash"]
            events.append(event)
        with patch("rec_l1.canonical_json_bytes", side_effect=AssertionError("event serialization must not run")):
            with self.assertRaisesRegex(REC_L1_Error, "aggregate UTF-8 string budget"):
                create_bundle(events)

    def test_create_bundle_rejects_event_count_before_event_validation(self):
        with patch("rec_l1.verify_event", side_effect=AssertionError("event validation must not run")):
            with self.assertRaisesRegex(REC_L1_Error, "events exceed maximum count"):
                create_bundle([{}] * (MAX_EVENTS + 1))

    def test_create_bundle_stops_iterable_on_first_oversized_event(self):
        second_yielded = False
        def oversized_then_more():
            nonlocal second_yielded
            yield {"payload": "x" * (MAX_EVENT_BYTES + 1)}
            second_yielded = True
            yield {}
        with self.assertRaisesRegex(REC_L1_Error, "aggregate UTF-8 string budget"):
            create_bundle(oversized_then_more())
        self.assertFalse(second_yielded)

    def test_verify_bundle_rejects_event_schema_before_canonical_serialization(self):
        bundle = create_bundle(chain())
        bundle["events"][0] = None
        with patch("rec_l1.canonical_json_bytes", side_effect=AssertionError("invalid event must not be serialized")):
            with self.assertRaisesRegex(REC_L1_Error, "event fields"):
                verify_bundle(bundle)

    def test_create_bundle_preflights_shared_node_budget_before_event_validation(self):
        events = []
        previous = GENESIS_HASH
        for index in range(13):
            event = create_event(
                stream_id="stream-create-node-budget", sequence=index + 1,
                event_id=f"evt-create-node-budget-{index}", event_type="PAYLOAD_RECORDED",
                occurred_at_ms=index, task_id="task-create-node-budget",
                payload={"items": [None] * 20_000},
                previous_event_hash=previous,
            )
            previous = event["event_hash"]
            events.append(event)
        with patch("rec_l1.verify_event", side_effect=AssertionError("event validation must not run")):
            with patch("rec_l1.canonical_json_bytes", side_effect=AssertionError("serialization must not run")):
                with self.assertRaisesRegex(REC_L1_Error, "JSON value count exceeds bounded validation budget"):
                    create_bundle(events)


if __name__ == "__main__": unittest.main()
