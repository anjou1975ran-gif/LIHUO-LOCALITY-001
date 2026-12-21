# Walkthrough 027 retry

The first runner correctly rejected the forged chain at the authorization boundary before reaching the parent-continuity check. The negative test now explicitly authorizes the fabricated route in its isolated fixture so the intended parent-link discontinuity is exercised independently.