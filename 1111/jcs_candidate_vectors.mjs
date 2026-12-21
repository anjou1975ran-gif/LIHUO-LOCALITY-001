import assert from "node:assert/strict";

function jcsCandidate(value) {
  if (value === null || typeof value !== "object") {
    if (typeof value === "number" && !Number.isFinite(value)) {
      throw new TypeError("NON_FINITE_NUMBER");
    }
    return JSON.stringify(value);
  }
  if (Array.isArray(value)) {
    return "[" + value.map(jcsCandidate).join(",") + "]";
  }
  const keys = Object.keys(value).sort(); // ECMAScript UTF-16 code-unit order
  return "{" + keys.map((key) =>
    JSON.stringify(key) + ":" + jcsCandidate(value[key])
  ).join(",") + "}";
}

// RFC 8785 Section 3.2.2 / 3.2.3 sample.
const sample = JSON.parse(String.raw`{
  "numbers": [333333333.33333329, 1E30, 4.50, 2e-3, 0.000000000000000000000000001],
  "string": "\u20ac$\u000F\u000aA'\u0042\u0022\u005c\\\"\/",
  "literals": [null, true, false]
}`);
const sampleExpected = String.raw`{"literals":[null,true,false],"numbers":[333333333.3333333,1e+30,4.5,0.002,1e-27],"string":"€$\u000f\nA'B\"\\\\\"/" }`.replace(/" }$/, '"}');
assert.equal(jcsCandidate(sample), sampleExpected);

// RFC 8785 property-name ordering sample: UTF-16 code units, not locale order.
const orderSample = JSON.parse(String.raw`{
  "\u20ac": "Euro Sign",
  "\r": "Carriage Return",
  "\ufb33": "Hebrew Letter Dalet With Dagesh",
  "1": "One",
  "\ud83d\ude00": "Emoji: Grinning Face",
  "\u0080": "Control",
  "\u00f6": "Latin Small Letter O With Diaeresis"
}`);
const orderCanonical = jcsCandidate(orderSample);
const orderMarkers = [
  JSON.stringify(String.fromCharCode(0x000d)) + ":",
  JSON.stringify("1") + ":",
  JSON.stringify(String.fromCharCode(0x0080)) + ":",
  JSON.stringify(String.fromCodePoint(0x00f6)) + ":",
  JSON.stringify(String.fromCodePoint(0x20ac)) + ":",
  JSON.stringify(String.fromCodePoint(0x1f600)) + ":",
  JSON.stringify(String.fromCodePoint(0xfb33)) + ":",
];
const orderPositions = orderMarkers.map((marker) => orderCanonical.indexOf(marker));
assert.ok(orderPositions.every((position) => position >= 0));
assert.deepEqual([...orderPositions].sort((a, b) => a - b), orderPositions);

assert.equal(jcsCandidate(JSON.parse('{"n":-0}')), '{"n":0}');
assert.equal(jcsCandidate(JSON.parse('{"n":1.0}')), '{"n":1}');
assert.equal(jcsCandidate({"big":"9223372036854775807"}), '{"big":"9223372036854775807"}');

const composed = {"s": String.fromCodePoint(0x00e9)};
const decomposed = {"s": "e" + String.fromCodePoint(0x0301)};
assert.notEqual(jcsCandidate(composed), jcsCandidate(decomposed));
assert.throws(() => jcsCandidate({"n": Number.NaN}), /NON_FINITE_NUMBER/);

process.stdout.write("JCS_CANDIDATE_VECTORS_PASS=6\n");
