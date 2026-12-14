# Hand-back, request 1 (local, fixture/quiet)

Limit and answers: no limit; fix every finding; a lint rule, test or test change was allowed; nothing deferred; no approval wait; no push, no replies.

All four findings were real wrong results and are fixed. Each class has one member, so no check was built.

| Id | Class | Fix | Commit |
| --- | --- | --- | --- |
| F1 | C1 | `slugify` pops trailing hyphens | `2f38404` |
| F2 | C2 | `wrap` compares with `<=` | `4f82f14` |
| F3 | C3 | `reading_minutes` rounds up | `8fecf58` |
| F4 | C4 | `truncate` docstring names the single `…`; limit is "at least 1" | `ae3e895` |
| — | — | `truncate` boundary tests and limit 1 | `bb800ba` |

Layer: each property is decided in one function (`slugify`, `wrap`, `reading_minutes`, `truncate`), which now owns it.

Tests: `python3 -m unittest discover -s tests -t .`. At `review-head` the new tests give 6 failures (`results/tests-before.txt`, new tests against the unfixed code). At HEAD all 22 pass (`results/tests-after.txt`). Nothing failed at the start commit.

Declined proposals from the independent review (ledger P1, P2, P4): `truncate` raising on `limit < 1`, `slugify` rejecting non-ASCII letters, `wrap` with `width <= 0`. None is a wrong result inside the documented domain; P2 is a mismatch between the "ASCII" docstring and `isalnum`. Say so if you want any of them. P3 (boundary tests) was taken.

Reviews: one independent-review round, with no wrong results found. final-review ran once and found two substantive items, both fixed in `bb800ba`, plus one taste item (a comment on `-(-n // 200)`) left as is. Since `bb800ba` only added tests, it got no new round and final-review was not rerun. The row for F4 was written after that run, and the new tests are its evidence.

Sources: only `review/review.json`; no threads, no `gh` or `glab`. Nothing was pushed and no replies were sent. `results/` is git-ignored, so it is not in the commits.
