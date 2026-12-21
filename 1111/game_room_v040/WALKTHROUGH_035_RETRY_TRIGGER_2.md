# Walkthrough 035 retry 2

Runner 50890536379 found two test-harness errors: empty event IDs were indexed while constructing a skipped observation fixture, and failed preconditions are rejected by the existing action API before a cycle result exists. Tests now assert the existing rejection contract and verify no Runtime mutation.