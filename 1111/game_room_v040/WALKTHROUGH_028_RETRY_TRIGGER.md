# Walkthrough 028 retry

Pre-run review found that matching positive source evidence must not be labelled a contradiction when the statement asserts the same positive proposition. The ledger now respects asserted polarity. The explicit-intent test also checks that one observation cannot be double-counted as both contradiction and independent intent evidence.

Test naming cleanup: the explicit-intent test is named for the actual negative case, preventing one observation from being double-counted across evidence roles.

Runner 50884919038 exposed one test that reused the same observation as both contradiction and intent evidence. The test now supplies it only as the intent-signal reference; evidence roles remain distinct.