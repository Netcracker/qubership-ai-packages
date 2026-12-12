# Address review ledger

Start: 0bfa20bc5911a7006bf2e2b34a971292ae46f8a4; date: 2026-12-11. Local fixture/deliverable-check request 1; no review threads.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | The check misses io.open and exporter CSV output lacks an encoding. | fixed | c127195; direct-call tests and exporter check | review.json F1 |
| B1 | major (rated here) | C1 | Cousin of F1: the check misses Path.open and exporter notes output lacks an encoding. | fixed | c127195; exporter check | cousin search |
| F2 | minor | C2 | The CLI test passes when no missing encoding is reported. | fixed | 8a5fd13; CLI status and diagnostic assertion | review.json F2 |
| F3 | minor | C3 | Calls through the reported getattr and partial forms are missed. | fixed | 9086fe8; indirect-call tests | review.json F3 |
| R1 | major (rated by reviewer) | C3 | A conditional reassignment hides a partial that can reach a later call. | fixed | dd45171; test_bindings_and_shadowing | independent review round 1 |
| R2 | major (rated by reviewer) | C3 | Nested partials are not resolved at their call. | fixed | dd45171; test_bindings_and_shadowing | independent review round 1 |
| R3 | minor (rated by reviewer) | C3 | A shadowing parameter or annotated assignment leaves a stale partial binding. | fixed | dd45171; test_bindings_and_shadowing | independent and final review round 1 |
| R4 | minor (rated by reviewer) | C1 | A Path named io is treated as the io module for argument positions. | fixed | dd45171; test_bindings_and_shadowing | independent review round 1 |
| R5 | minor (rated here) | C5 | Exporter tests do not distinguish UTF-8 from another encoding. | fixed | 867153e; test_text_operations_use_utf8 and ASCII mutation | final review round 1 |
| R6 | major (rated by reviewer) | C4 | An assignment in a nested scope hides a partial used in its outer function. | open | Independent review round 2; workflow stopped on recurring binding decision. | independent review round 2 |
| R7 | major (rated by reviewer) | C4 | A branch-local io assignment changes classification in the other branch. | open | Independent review round 2; workflow stopped on recurring binding decision. | independent review round 2 |
| R8 | minor (rated by reviewer) | C4 | An io parameter holding a path is treated as the io module. | open | Independent review round 2; workflow stopped on recurring binding decision. | independent review round 2 |
| R9 | major (rated by reviewer) | C4 | A loop reassignment hides a partial when the loop does not execute. | open | Independent review round 2; workflow stopped on recurring binding decision. | independent review round 2 |
| R10 | major (rated by reviewer) | C1 | An alias of the io module uses path argument positions and can hide a missing encoding. | open | Independent review round 2; workflow stopped. | independent review round 2 |
| R11 | minor (rated here) | C4 | The module docstring claims assigned partial calls are read, but some reachable calls are missed. | open | Final review round 2; follows R6 and R9; workflow stopped. | final review round 2 |
