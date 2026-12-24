# NODE-512 BETA-1 Pilot Profile

This is a derived TEST_FIXTURE_ONLY profile and bootstrap SAVE for LH-N-140 / NODE-512.

- Seat manifest digest: `e7c2b39f2a7042c64500ae8abf7382493541035818539601fdb292f0152deb67`.
- Bootstrap SAVE payload is byte-equivalent at the JSON state level to the supplied EQ15 checkpoint state; original EQ15 file SHA-256 is `40c0b6b9db7bb0420f2f7d6304960c609a2c7e9e86cfc22f96ed598873dd7318`.
- New BETA checkpoint envelope ID is `NODE-512-EQ15-BOOTSTRAP-DERIVED`; it is a derived envelope, not a claim that the EQ15 and BETA checkpoint record hashes are identical.
- Original EQ15 timestamp is unavailable and explicitly marked `UNKNOWN_EQ15_ORIGINAL_TIMESTAMP`.
- Task states are preserved exactly: PAR-A1-001 OPEN; ALPHA11-GATE-A ACTIVE; BASE-ROLLOUT HOLD.
- Authority is NOT_CARRIED; grant is null; host is unverified/EPHEMERAL; dispatch is false.
- Import is quarantine-only. A new ordinary conversation must verify the manifest/checkpoint hashes and re-check current authority; no task is automatically dispatched.
- This profile does not count as the required second ordinary ChatGPT conversation Gate A test.
