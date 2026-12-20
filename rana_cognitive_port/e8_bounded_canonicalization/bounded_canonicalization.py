"""Independent bounded canonicalization reference implementation for RANA E3 F08.

This module is intentionally separate from cognitive_port.py. It accepts exact
immutable UTF-8 JSON bytes, preflights the complete JSON grammar and resource
budgets before object materialization, then parses with guarded numeric hooks
and streams canonical JSON bytes into SHA-256.

It is a research reference, not a production integration or Host security
boundary. The caller remains responsible for authenticating and authorizing the
source of the bytes.
"""
from __future__ import annotations

import hashlib
import json
import math


MAX_INPUT_BYTES = 2_000_000
MAX_CANONICAL_BYTES = 8_000_000
MAX_JSON_DEPTH = 64
MAX_JSON_NODES = 100_000
MAX_STRING_CHARS = 1_000_000
MAX_INTEGER_DIGITS = 4_096
MAX_NUMERIC_CHARS = 1_000_000
MAX_FLOAT_TOKEN_CHARS = 128
_STRING_CHUNK_CHARS = 2_048
_INT_CHUNK_DIGITS = 9


class CanonicalizationError(ValueError):
    """Stable, bounded canonicalization rejection."""


def _fail(code: str) -> None:
    raise CanonicalizationError(code)


class _Preflight:
    """Recursive-descent JSON grammar scanner; never builds the JSON object graph."""

    def __init__(self, text: str):
        self.text = text
        self.length = len(text)
        self.pos = 0
        self.nodes = 0
        self.string_chars = 0
        self.numeric_chars = 0

    def _ws(self) -> None:
        text = self.text
        n = self.length
        p = self.pos
        while p < n and text[p] in " \t\r\n":
            p += 1
        self.pos = p

    def _expect(self, char: str, code: str = "JSON_SYNTAX") -> None:
        if self.pos >= self.length or self.text[self.pos] != char:
            _fail(code)
        self.pos += 1

    def _count_string_char(self) -> None:
        self.string_chars += 1
        if self.string_chars > MAX_STRING_CHARS:
            _fail("STRING_BUDGET_EXCEEDED")

    def _string(self) -> None:
        self._expect('"')
        text = self.text
        n = self.length
        while self.pos < n:
            ch = text[self.pos]
            self.pos += 1
            code = ord(ch)
            if ch == '"':
                return
            if code < 0x20:
                _fail("JSON_UNESCAPED_CONTROL")
            if ch != "\\":
                self._count_string_char()
                continue

            if self.pos >= n:
                _fail("JSON_BAD_ESCAPE")
            esc = text[self.pos]
            self.pos += 1
            if esc in '"\\/bfnrt':
                self._count_string_char()
                continue
            if esc != "u" or self.pos + 4 > n:
                _fail("JSON_BAD_ESCAPE")
            digits = text[self.pos:self.pos + 4]
            if any(c not in "0123456789abcdefABCDEF" for c in digits):
                _fail("JSON_BAD_UNICODE_ESCAPE")
            self.pos += 4
            unit = int(digits, 16)
            if 0xD800 <= unit <= 0xDBFF:
                if self.pos + 6 > n or text[self.pos:self.pos + 2] != "\\u":
                    _fail("JSON_UNPAIRED_SURROGATE")
                low_digits = text[self.pos + 2:self.pos + 6]
                if any(c not in "0123456789abcdefABCDEF" for c in low_digits):
                    _fail("JSON_BAD_UNICODE_ESCAPE")
                low = int(low_digits, 16)
                if not 0xDC00 <= low <= 0xDFFF:
                    _fail("JSON_UNPAIRED_SURROGATE")
                self.pos += 6
            elif 0xDC00 <= unit <= 0xDFFF:
                _fail("JSON_UNPAIRED_SURROGATE")
            self._count_string_char()
        _fail("JSON_UNTERMINATED_STRING")

    def _number(self) -> None:
        text = self.text
        n = self.length
        start = self.pos
        if self.pos < n and text[self.pos] == "-":
            self.pos += 1
        if self.pos >= n:
            _fail("JSON_BAD_NUMBER")
        if text[self.pos] == "0":
            self.pos += 1
            if self.pos < n and text[self.pos].isdigit():
                _fail("JSON_LEADING_ZERO")
        elif "1" <= text[self.pos] <= "9":
            while self.pos < n and "0" <= text[self.pos] <= "9":
                self.pos += 1
        else:
            _fail("JSON_BAD_NUMBER")

        is_float = False
        if self.pos < n and text[self.pos] == ".":
            is_float = True
            self.pos += 1
            frac_start = self.pos
            while self.pos < n and "0" <= text[self.pos] <= "9":
                self.pos += 1
            if self.pos == frac_start:
                _fail("JSON_BAD_NUMBER")
        if self.pos < n and text[self.pos] in "eE":
            is_float = True
            self.pos += 1
            if self.pos < n and text[self.pos] in "+-":
                self.pos += 1
            exp_start = self.pos
            while self.pos < n and "0" <= text[self.pos] <= "9":
                self.pos += 1
            if self.pos == exp_start:
                _fail("JSON_BAD_NUMBER")

        token_length = self.pos - start
        if is_float and token_length > MAX_FLOAT_TOKEN_CHARS:
            _fail("FLOAT_TOKEN_LIMIT")
        if not is_float:
            digits = token_length - (1 if text[start] == "-" else 0)
            if digits > MAX_INTEGER_DIGITS:
                _fail("INTEGER_DIGIT_LIMIT")
        self.numeric_chars += token_length
        if self.numeric_chars > MAX_NUMERIC_CHARS:
            _fail("NUMERIC_BUDGET_EXCEEDED")

    def _value(self, depth: int) -> None:
        self._ws()
        if depth > MAX_JSON_DEPTH:
            _fail("DEPTH_BUDGET_EXCEEDED")
        self.nodes += 1
        if self.nodes > MAX_JSON_NODES:
            _fail("NODE_BUDGET_EXCEEDED")
        if self.pos >= self.length:
            _fail("JSON_EXPECTED_VALUE")

        ch = self.text[self.pos]
        if ch == '"':
            self._string()
            return
        if ch == "{":
            self.pos += 1
            self._ws()
            if self.pos < self.length and self.text[self.pos] == "}":
                self.pos += 1
                return
            while True:
                self._ws()
                if self.pos >= self.length or self.text[self.pos] != '"':
                    _fail("JSON_OBJECT_KEY_EXPECTED")
                self._string()
                self._ws()
                self._expect(":")
                self._value(depth + 1)
                self._ws()
                if self.pos < self.length and self.text[self.pos] == "}":
                    self.pos += 1
                    return
                self._expect(",")
        if ch == "[":
            self.pos += 1
            self._ws()
            if self.pos < self.length and self.text[self.pos] == "]":
                self.pos += 1
                return
            while True:
                self._value(depth + 1)
                self._ws()
                if self.pos < self.length and self.text[self.pos] == "]":
                    self.pos += 1
                    return
                self._expect(",")
        if ch == "-" or "0" <= ch <= "9":
            self._number()
            return
        for literal in ("true", "false", "null"):
            if self.text.startswith(literal, self.pos):
                self.pos += len(literal)
                return
        _fail("JSON_EXPECTED_VALUE")

    def scan(self) -> None:
        self._ws()
        self._value(0)
        self._ws()
        if self.pos != self.length:
            _fail("JSON_TRAILING_DATA")


def _parse_int_limited(token: str) -> int:
    negative = token.startswith("-")
    digits = token[1:] if negative else token
    if len(digits) > MAX_INTEGER_DIGITS:
        _fail("INTEGER_DIGIT_LIMIT")
    # Convert in small chunks so behavior does not depend on the process-wide
    # sys.set_int_max_str_digits() setting.
    first = len(digits) % _INT_CHUNK_DIGITS or _INT_CHUNK_DIGITS
    value = int(digits[:first])
    for offset in range(first, len(digits), _INT_CHUNK_DIGITS):
        value = value * (10 ** _INT_CHUNK_DIGITS) + int(
            digits[offset:offset + _INT_CHUNK_DIGITS]
        )
    return -value if negative else value


def _parse_float_limited(token: str) -> float:
    if len(token) > MAX_FLOAT_TOKEN_CHARS:
        _fail("FLOAT_TOKEN_LIMIT")
    value = float(token)
    if not math.isfinite(value):
        _fail("NONFINITE_FLOAT")
    return value


def _object_no_duplicates(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            _fail("DUPLICATE_OBJECT_KEY")
        result[key] = value
    return result


class _HashWriter:
    def __init__(self, max_bytes: int):
        self.digest = hashlib.sha256()
        self.max_bytes = max_bytes
        self.bytes_written = 0

    def write(self, chunk: bytes) -> None:
        new_size = self.bytes_written + len(chunk)
        if new_size > self.max_bytes:
            _fail("CANONICAL_BYTE_BUDGET_EXCEEDED")
        self.digest.update(chunk)
        self.bytes_written = new_size


def _int_decimal(value: int) -> str:
    if value == 0:
        return "0"
    negative = value < 0
    remaining = -value if negative else value
    base = 10 ** _INT_CHUNK_DIGITS
    chunks = []
    while remaining:
        remaining, part = divmod(remaining, base)
        chunks.append(part)
    head = str(chunks.pop())
    tail = "".join(f"{part:0{_INT_CHUNK_DIGITS}d}" for part in reversed(chunks))
    return ("-" if negative else "") + head + tail


def _stream_string(value: str, writer: _HashWriter) -> None:
    writer.write(b'"')
    for offset in range(0, len(value), _STRING_CHUNK_CHARS):
        piece = value[offset:offset + _STRING_CHUNK_CHARS]
        escaped = json.dumps(piece, ensure_ascii=False)[1:-1]
        writer.write(escaped.encode("utf-8"))
    writer.write(b'"')


def _stream_value(value: object, writer: _HashWriter, depth: int = 0) -> None:
    if depth > MAX_JSON_DEPTH:
        _fail("DEPTH_BUDGET_EXCEEDED")
    if value is None:
        writer.write(b"null")
    elif value is True:
        writer.write(b"true")
    elif value is False:
        writer.write(b"false")
    elif type(value) is str:
        _stream_string(value, writer)
    elif type(value) is int:
        writer.write(_int_decimal(value).encode("ascii"))
    elif type(value) is float:
        if not math.isfinite(value):
            _fail("NONFINITE_FLOAT")
        writer.write(json.dumps(value, allow_nan=False, separators=(",", ":")).encode("ascii"))
    elif type(value) is list:
        writer.write(b"[")
        for index, item in enumerate(value):
            if index:
                writer.write(b",")
            _stream_value(item, writer, depth + 1)
        writer.write(b"]")
    elif type(value) is dict:
        writer.write(b"{")
        for index, key in enumerate(sorted(value)):
            if index:
                writer.write(b",")
            _stream_string(key, writer)
            writer.write(b":")
            _stream_value(value[key], writer, depth + 1)
        writer.write(b"}")
    else:
        _fail("NON_JSON_VALUE")


def canonical_sha256(raw: bytes, *, omit_integrity_ref: bool = True) -> str:
    """Preflight immutable JSON bytes and return a bounded canonical SHA-256 ref."""
    if type(raw) is not bytes:
        _fail("INPUT_MUST_BE_IMMUTABLE_BYTES")
    if len(raw) > MAX_INPUT_BYTES:
        _fail("INPUT_BYTE_BUDGET_EXCEEDED")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        _fail("INPUT_NOT_UTF8")

    _Preflight(text).scan()
    try:
        value = json.loads(
            text,
            parse_int=_parse_int_limited,
            parse_float=_parse_float_limited,
            parse_constant=lambda _token: _fail("NONFINITE_FLOAT"),
            object_pairs_hook=_object_no_duplicates,
        )
    except CanonicalizationError:
        raise
    except (json.JSONDecodeError, ValueError, RecursionError, OverflowError):
        _fail("JSON_PARSE_FAILED")

    if omit_integrity_ref and type(value) is dict:
        value = {key: item for key, item in value.items() if key != "integrity_ref"}

    writer = _HashWriter(MAX_CANONICAL_BYTES)
    _stream_value(value, writer)
    return "sha256:" + writer.digest.hexdigest()
