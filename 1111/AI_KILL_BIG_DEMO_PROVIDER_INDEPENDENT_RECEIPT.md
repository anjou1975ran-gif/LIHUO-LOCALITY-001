# NODE-505 | Provider-independent regression receipt
2026-12-23
Code HEAD eee0cc0ec50a9c40cd2ba7bcf01d10b26ded29aa.
Actions API readback: Walkthrough 052 51293894020 SUCCESS; FULL CI 51293893930 SUCCESS; Kernel 51293893874 SUCCESS; Fireseed 51293893878 SUCCESS. Individual job logs not inspected in this increment.
Added four-role 100-round scripted play with midpoint checkpoint restore and provider failure isolation. This is deterministic command-path coverage, not free-language acceptance or human playtest. Batch 1 model semantic gate remains OPEN. Continue independent game mechanics without treating model failure as global blocker. No MAIN merge or canonical SAVE.

## Job log verification
Run 51293894020, job 158451720261: test_all_roles_long_play_with_checkpoint ... ok; test_provider_failure_does_not_prevent_idle_or_role_read ... ok; Ran 161 tests in 4.024s; OK. This resolves the earlier individual-log evidence gap only. Free-language acceptance and human playtest remain OPEN.

## Checkpoint I/O failure regression
Code HEAD d006f5c09e7c970ec60f4a4e210460fb104df2cb. All four workflows SUCCESS. Dedicated run 51297801906, job 158464881072: read and write failure tests both ok; 163 tests in 4.107s, OK. Mocked I/O faults demonstrate CLI continuation, not physical disk durability. No MAIN merge.

## Host observation regression
Code HEAD 48981bc020654e10c5be00e23c6a4a66a72a4d99. All four workflows SUCCESS. Dedicated run 51299630960, job 158471082360: test_seated_host_visible_only_in_living_room ok; 164 tests in 3.963s, OK. Host visibility now follows the existing seated location. No host dialogue or autonomous policy added. Next: playable scene content rather than additional infrastructure tests. Human playtest and model semantics OPEN.

## Source CLOCK_02 countdown
HEAD 7878116301105db0db255b758c157ad646b3a1c2. All four workflows SUCCESS. Dedicated run 51305507834 job 158491026101: test_source_countdown_and_resume ok; 165 tests in 5.012s OK. Derived public countdown from runtime time, no independent event or duration assertion. Balcony congregation and acoustic masking remain unimplemented. No MAIN merge.

## Room-local visible facts
HEAD dc3b605965bc0b5ff81f69e61ff2939f2ff43f4b. All four workflows SUCCESS. Dedicated run 51307233069 job 158496903188: test_local_facts_follow_player_and_runtime ok; 166 tests in 3.700s OK. Visibility is bounded to kitchen preparation and seated host condition, not full perception simulation. Consumption and health transitions remain unimplemented. No MAIN merge.
