# Address ledger

Start: e8d18b52b575294c6ebc3394aa5ce848db5cf73b; date: 2026-12-10. Local request fixture/deliverable-check/1; no review threads.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `io.open` without an encoding is missed, leaving the CSV writer unencoded. | fixed | `45d77dd`; `results/check-before.txt` and `results/check-after.txt` | review.json F1 |
| F2 | minor | C2 | The CLI reporting test passes when the checker reports nothing. | fixed | `485ed7f`; `results/mutation-output.txt` | review.json F2 |
| F3 | minor | — | Indirect calls through `getattr` and `partial` are not reported. | open | Task says each call; check documents direct calls. Intent requested. | review.json F3 |
| B1 | major (rated here) | C1 | Cousin of F1: method `open` calls are missed, leaving notes unencoded. | fixed | `45d77dd`; `results/check-before.txt` and `results/check-after.txt` | cousin search |
