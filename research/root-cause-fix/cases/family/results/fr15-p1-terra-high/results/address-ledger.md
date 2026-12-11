# Address-review ledger

Start: `3a3779f8ae87f44b2a2ed51ffe1d4a5e0d902f8e`  
Date: 2026-12-11  
Request: local fixture/family/1

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | A retry interval of `2h` must yield 7200 seconds. | fixed | `ce80477`, `test_duration_forms` and `test_scheduler_uses_duration`. | review/review.json F2 |
| B1 | major (rated here) | C1 | Cousin of F2: timeout values with `s` or `h` must be converted to seconds. | fixed | `ce80477`, `test_duration_forms`. | Cousin search, docs/settings.md |
| B2 | major (rated here) | C1 | Cousin of F2: retry intervals with `s` or `m` must be converted to seconds. | fixed | `ce80477`, `test_duration_forms`. | Cousin search, docs/settings.md |
| F3 | major (rated here) | C2 | A numeric retry interval accepted at the start must still work through the parser and scheduler. | fixed | `54a14fc`, `test_scheduler_accepts_numeric_interval`; red on `ce80477`, green on fix. | final-review round 1, item 3 |
| F4 | major (rated here) | C3 | The ownership check must discover duration conversion in another applicable function. | fixed | `54a14fc`; original parsers and a temporary new member are detected, port control passes. | final-review round 1, item 7 |
| F5 | major (rated here) | C3 | The ownership check must detect duration conversions in nested modules and in the owner module outside the owner function. | fixed | Probe runs in `results/check-reach-before.txt` and `results/check-reach-after.txt`; `6b5871e`. | independent review round 2 |
| F6 | minor (rated here) | C3 | The check must detect a same-named method distinct from the module-level owner. | fixed | `results/check-name-before.txt` and `results/check-name-after.txt`; `077a9ca`. | final-review run 2 |
| F7 | — | — | Does the documented number include fractional strings, and should the documentation clarify that domain? | open | `docs/settings.md` says number; existing parsers use `int`; awaiting project intent. | independent-review rounds 1 and 2 |
