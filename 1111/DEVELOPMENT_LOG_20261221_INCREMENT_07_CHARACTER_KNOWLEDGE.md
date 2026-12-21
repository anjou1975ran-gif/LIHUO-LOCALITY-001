# 1111 Development Increment 07 — Character Knowledge Boundary

**Date:** 2026-12-21  
**Status:** Isolated candidate PASS; not canonical integration or deployment.  
**Branch:** `node505/walkthrough-006-character-knowledge-boundary`

## Delivered

Added `game_room_v040/character_knowledge.py`, an actor-scoped knowledge projection over existing World Runtime events.

- Knowledge observations require an existing source event and an explicit source visibility policy.
- PUBLIC facts can be observed by any character in the world.
- PARTICIPANTS and PRIVATE facts require explicit observer allowlisting in this prototype.
- Claims must match the source policy's canonical claim exactly.
- Observations are stored in per-character views; one character's private knowledge is not automatically visible to others.
- Beliefs are stored separately from facts and require basis fact IDs already known by that actor.
- The knowledge layer does not mutate the World Runtime event ledger.

## Scenario

- Public event: host introduces the player to the room.
- Private event: senior guest discloses a business dispute to the host.
- Authorized observers for the private event: senior guest and host.
- Player and companion cannot observe the private fact.
- Player may form a subjective belief from the public introduction, but cannot cite the unknown private dispute as its basis.

## Verification

- Workflow: [Run 50802566605](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50802566605)
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compileall: PASS
- Unit tests: **8 PASS, 0 FAIL, 0 ERROR**
- Clean-process walkthrough: PASS
- Player known facts: `player-was-introduced`
- Host known facts: `player-was-introduced`, `senior-guest-private-dispute`
- Companion known facts: `player-was-introduced`
- Private information leak: BLOCKED
- Belief without known basis: BLOCKED
- World Runtime version remained 2; event ledger unchanged.

Two earlier runner attempts failed: first due to an import path mismatch in the test working directory; second due to an erroneous test assertion that expected an exception while merely constructing a policy value. Both were corrected based on runner logs. The successful third run is the acceptance evidence; earlier failures remain part of the development history.

## Boundaries

- In-memory reference prototype only; no SAVE persistence.
- Source visibility policy is supplied by the scenario author; correctness depends on upstream event classification.
- PARTICIPANTS and PRIVATE currently share explicit allowlist behavior.
- Rumor, hearsay, partial observation, mistaken perception, source trust, and controlled information forwarding are not yet modeled.
- MAIN untouched; no canonical merge or deployment.

## Next increment

Walkthrough 007 — controlled information forwarding and rumor provenance. A character may relay only information it actually knows; the relay must preserve original source, relay actor, recipient, confidentiality restrictions, and any transformation or uncertainty introduced by retelling.
