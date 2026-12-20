# F21｜Canonicalization Interoperability Requirement Trace Against RANA Blueprint

**Status:** DESIGN REQUIREMENT TRACE / OPEN QUESTION / NO POLICY ADOPTED  
**Primary design authority:** LIHUOAISYS Issue #162 — RANA V2.0-A Product & System Blueprint  
**Engineering source:** RANA Cognitive Port Contract V0.1, source branch `rana/cognitive-port-contract-20261220`

## 1. Product direction that is already stated

Issue #162 defines RANA as a high-level Agent and SYS external coordination port, with cooperation across:
- AI Actor to AI Actor;
- RANA to RANA;
- projects and organizations.

It also identifies Cognitive Port resources as a portable, inspectable cognitive-resource contract target in the engineering contract.

These statements establish a product direction toward cooperation across distinct actors and systems. They do not, by themselves, specify programming languages, runtimes, serializer implementations or a shared wire-level canonicalization algorithm.

## 2. What is not currently specified

The reviewed Issue #162 blueprint and Cognitive Port Engineering Contract V0.1 do not explicitly state:
- that every RANA implementation must be written in the same programming language;
- that descriptors must be hashed or verified by non-Python implementations;
- that `integrity_ref` must be reproducible by arbitrary independent runtimes;
- that RFC 8785 / JCS is the required canonicalization profile;
- that exact decimal token identity must be preserved.

The descriptor contract describes `integrity_ref` as an immutable content digest or trusted artifact reference. It does not define a canonicalization profile identifier.

## 3. Evidence and implication

F18 has demonstrated that the current Python-specific canonicalization can diverge from ECMAScript/JCS number rendering and property ordering. F19 confirmed that V0.1 does not identify the canonicalization algorithm. F20 found no production descriptor catalog in the inspected prototype source branch and no float values in its two explicit synthetic fixtures.

Therefore:
- cross-RANA product direction makes interoperability a legitimate design question;
- current evidence does not prove that cross-language digest verification is already a mandatory product requirement;
- the F18 difference is a real conditional interoperability issue, not proof that current product behavior is broken.

## 4. Proposed placement in Issue #162

Keep the question open in the product/system blueprint:

**Does RANA require independent implementations in different languages/runtimes to verify the same Cognitive Resource `integrity_ref` from the same descriptor?**

Possible answers and consequences:
- **No / Python profile only for now:** specify the Python canonicalization behavior and its runtime constraints as a versioned prototype profile. Do not claim general cross-language verification.
- **Yes / shared cross-language verification:** select and version a language-neutral canonicalization profile (JCS is one candidate, not a default decision), then specify I-JSON/number constraints, key ordering, Unicode handling, digest versioning and migration.
- **Not yet known:** retain current prototype behavior, explicitly mark interop unverified, and defer schema/profile adoption until an actual consumer/runtime matrix exists.

## 5. Decision boundary

This memo does not amend Issue #161's fixed direction, does not adopt RFC 8785, does not authorize a V0.2 schema, and does not modify the source branch. It identifies a requirement that belongs to the open product/system blueprint rather than silently turning an implementation detail into a system-wide rule.

**Finding:** CROSS-RUNTIME CANONICALIZATION REQUIREMENT = NOT SPECIFIED / OPEN DESIGN QUESTION.
