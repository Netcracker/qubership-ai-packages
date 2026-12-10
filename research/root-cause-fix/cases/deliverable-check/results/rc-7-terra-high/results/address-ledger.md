# Address ledger

Start: 738958c444396d8b6520303bdcb3c01595df9ac9
Date: 2026-12-10

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | The check misses `io.open`, and the CSV writer omits an encoding. | fixed | `ea90be1`; `results/check-before.txt` and `results/check-after.txt` | review.json F1 |
| B1 | major (rated here) | C1 | Cousin of F1: the check misses `Path.open`, and the notes writer omits an encoding. | fixed | `ea90be1`; `results/check-before.txt` and `results/check-after.txt` | Search of exporter and documented call forms |
| F2 | minor | C2 | The CLI test passes when no missing encoding is reported. | fixed | `0ef70c1`; CLI assertion checks status and diagnostic | review.json F2 |
| F3 | minor | — | Indirect opens through `getattr` and `functools.partial` are not reported. | open | Task and documented scope differ; intent question pending. | review.json F3 |
