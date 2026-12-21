# 1111 Development Increment 28 — Rumor Provenance Integrity

**Date:** 2026-12-22  
**Status:** Isolated candidate PASS; no deployment.  
**Branch:** `node505/walkthrough-027-provenance-integrity`

## Delivered

Added `game_room_v040/rumor_provenance_audit.py` and exposed explicit relay-edge authorization lookup.

- Validates root observation uniqueness, source actor, source event, and fact ID.
- Validates relay chain, recipient, immediate relay actor, hop count, and transformation history.
- Checks every relay edge against original source authorization.
- Checks parent rumor existence and chain continuity recursively.
- Missing root or chain: UNKNOWN.
- Contradictory, cyclic, or unauthorized lineage: HOLD.
- Valid complete lineage: VERIFIED.
- No automatic repair or promotion.

## Verification

- Workflow: [Run 50882706200](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50882706200)
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compileall: PASS
- Unit tests: **8 PASS, 0 FAIL, 0 ERROR**
- Clean-process walkthrough: PASS
- Valid two-hop chain: VERIFIED.
- Missing root: UNKNOWN.
- Missing chain: UNKNOWN.
- Cyclic/duplicate actor, wrong hop count, missing parent, broken parent chain, and unauthorized edge: HOLD.
- Audit read-only; Runtime and Knowledge unchanged.

## Test correction record

The first runner correctly rejected a fabricated chain at the unauthorized-edge check before reaching the parent-continuity assertion. The test fixture was adjusted to authorize the fabricated route solely within the isolated test, so the parent-link discontinuity could be exercised independently. The subsequent run passed.

## Repository operation incident

One create_file call omitted the branch argument and briefly wrote `rumor_provenance_audit.py` to the default branch. The file was immediately deleted and recreated on the isolated branch. A default-branch read confirmed the file is absent. The create/delete commits remain in default-branch history; therefore history was not untouched.

## Boundaries

- This is an audit prototype over the current in-memory rumor ledger.
- No SAVE persistence, canonical integration, or deployment.

## Next increment

Walkthrough 028 — adversarial claims and strategic deception. Separate factual error, misunderstanding, concealment, deliberate deception, and insufficient evidence. An actor's incentive or conflict of interest must never by itself establish intent to lie; intent remains UNKNOWN until supported by verifiable contradictory evidence.
