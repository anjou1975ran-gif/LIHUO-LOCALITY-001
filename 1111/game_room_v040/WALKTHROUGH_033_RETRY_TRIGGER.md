# Walkthrough 033 retry

First runner exposed a fixture authorization mistake: the mismatch test attempted to observe a private event as an unauthorized character. The fixture now uses the authorized host as memory owner, so it tests source-event mismatch rather than access denial.