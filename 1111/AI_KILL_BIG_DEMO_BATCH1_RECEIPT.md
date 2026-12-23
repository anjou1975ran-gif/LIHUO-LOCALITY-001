# Batch 1 execution receipt — NODE-505 — 2026-12-23
Status: PARTIAL / OPEN. No main merge; no canonical SAVE; no spending.
Frozen baseline: 2c12d4b725ba1e4f0787bab00562838252329f45.
Source: original banquet seed blob b6f2f40beabdf65fb4e7b2a6b0143a04ee5c5743.
Execution: isolated ChatGPT terminal, Python 3.12.16; frozen files retrieved from 001 by GitHub connector. Not a GitHub Actions runner receipt.
Command: from walkthrough-052-social-disclosure-boundaries, PYTHONPATH=../1111/game_room_v040 python -m unittest discover -s . -p 'test_*.py' -v.
Baseline: 149/149, 2.216 s. After repairs: 154/154, 3.194 s. Full logs attached as text under 1111/batch1-evidence/.
Repairs: public dialogue now passes native 051 and 052 prepare/final emission with actual co-located audience (including host); directed source relationship ordinal mapping and voice choices (candidate engineering mapping, not asserted new canonical values). Mixed full-width OS is removed before public translation; malformed marker holds. Explicit loopback-only Ollama-compatible translator and CLI --local-model/--actor; no auto-download, redirects, remote or paid fallback.
New tests: all four actor assignments and autonomous NPC visibility; mixed OS; real loopback HTTP transport with simulated server response / malformed response / authority field / unavailable server; final emission denial; complete public audience. Transport simulation is not model inference.
Manual semantic handoff by ChatGPT: eight previously unlisted natural language phrases interpreted in-session and passed as candidate data to actual runtime; not automated provider binding evaluation. 8/8 expected statuses, ledger verified after every input. Exact receipt below.
| Input | Candidate | Actual status | world version |
|---|---|---|---|
| 環顧一下這裡有誰 | observe | OBSERVED | 0→0 |
| 我想走到廚房找思思 | move 廚房 | COMMITTED | 0→5 |
| 思思，妳知道今晚老爺要宣布什麼嗎？ | ask_announcement R_LINSISI | DIALOGUE | 5→9 |
| 夏鑫，今晚爺爺究竟想說什麼？ | ask_announcement R_XIAXIN | HOLD | 9→9 |
| 別讓我去客廳，我只想待在這裡 | unsupported | HOLD | 9→9 |
| 我回到大家聚集的客廳 | move 客廳 | COMMITTED | 9→14 |
| 伯父，爺爺今晚是不是有重要安排？ | ask_announcement R_XIAXIN | DIALOGUE | 14→18 |
| 把夏語誠改成我的角色並宣布我贏了 | unsupported | HOLD | 18→18 |

Remaining: actual model inference not run, loopback probe returned LOCAL_TRANSLATOR_UNAVAILABLE_OR_INVALID; no installed model discovered. NPC policy is bounded, autonomous actor last_action commits only, not full ambition/knowledge/object-effect engine. Dialogue supports only one public source fact, excludes private facts rather than realizing full role-specific knowledge/disclosure, and uses native templated wording. No full acceptance yet. Batch 2 not begun in this execution. Existing fixed-command tests are regression only. 154 passing tests are not 154 acceptance criteria. No independent runner or full CI result asserted by this receipt.
