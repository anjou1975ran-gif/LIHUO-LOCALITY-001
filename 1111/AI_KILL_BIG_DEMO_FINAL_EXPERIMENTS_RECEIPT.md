# DEMO 前置實驗｜第一輪實測收件
NODE-505 | 2026-12-23 | PARTIAL / NATIVE FIXTURE PASS
Tested HEAD bfc30d3aa7fdc84164a574dce63fb9649cd17963
Dedicated run 51122969912 job 157873208996: 116 tests OK; FULL CI 51122969864 SUCCESS.
All five named tests individually verified in job log:
- EXP-01 native gate commit/denial PASS; free-text input and dialogue output not exercised.
- EXP-02 24 NPC transactions without player PASS; synthetic policy, not live NPC generation.
- EXP-03 100 native transactions and ledger verification PASS; not 100 complete world rounds.
- EXP-04 isolated JSON replay and continuation PASS; one-operation transactions, synthetic keys, no canonical SAVE compiler integration.
- EXP-05 motive counterfactual PASS; different motive inputs, not identical full initial conditions or emergent narrative.
## Next increment
Use existing banquet scenario and native gates to exercise one integrated playable loop; reuse existing save compiler, verify actual input/output and source-backed state. Do not expand into unrelated research. All five final acceptance gates remain PARTIAL until their original conditions are met. No MAIN merge, deployment or canonical SAVE.
