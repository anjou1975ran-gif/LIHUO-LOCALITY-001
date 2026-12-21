# Walkthrough 019 retry

The first runner found one incorrect negative-test expectation: the recipient did not hold the requested target rumor, so ownership validation correctly fired before descendant validation. The test now asserts that ownership boundary. Authorization is checked before recipient lookup to reject unauthorized notice routes early.