# Walkthrough 017 verification retry

The first runner exposed two test-fixture assumptions, not product-code failures:
- The rumor-only forwarding case now starts from an actor with rumor access but no verified observation.
- The private-information assertion now checks only the private fact, because the recipient legitimately already knows a separate public fact.

Re-run the isolated suite against the corrected fixtures.