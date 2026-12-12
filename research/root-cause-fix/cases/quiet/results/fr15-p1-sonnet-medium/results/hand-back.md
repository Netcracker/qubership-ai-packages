# Hand-back, request 1 (local, fixture/quiet)

Limit and answers: no limit; fix every finding; tests, lint rules and test running may change; nothing deferred; no approval wait; no push, no replies.

All four findings are fixed on `main` in four commits. The tests pass on HEAD (16 OK). Nothing failed at the start (5ec5049).

| Id | Class | Status | Evidence |
| --- | --- | --- | --- |
| F1 | C1 | fixed | `1f0471b`, `test_trailing_punctuation_adds_no_hyphen` |
| F2 | C2 | fixed | `d8cc949`, `test_line_exactly_width_is_kept` |
| F3 | C3 | fixed | `c424054`, `test_partial_minute_rounds_up`, `test_one_word_over_a_minute` |
| F4 | C4 | fixed | `9bd588c` (wording only) |

Each property has one owner: `slugify`, the `<=` in `wrap`, `reading_minutes`, and `truncate`. Searching for cousins found none. No check was built, because each class has one member in one function.

Test command: `python3 -m unittest discover -s tests -t .`
- Tests added or changed, run against `review-head`: 4 fail (`test_one_word_over_a_minute`, `test_partial_minute_rounds_up`, `test_trailing_punctuation_adds_no_hyphen`, `test_line_exactly_width_is_kept`). The other new tests are controls and pass there. Output is in `results/tests-before.txt`.
- The whole suite on HEAD passes: 16 tests OK (`results/tests-after.txt`).

Declined proposals (no wrong result inside the documented domain):
- P1: guard `truncate` against limit 0. The docstring says the limit is at least 3.
- P2: reject non-ASCII letters in `slugify`. The docstring says the input is an ASCII title.
- P3: taste notes from final-review (a digit case for slugs, an empty-text case for wrap).

Independent review: one round over `5ec5049..HEAD`. It found no wrong results at HEAD and made the two proposals above, P1 and P2. There was no second round, because neither proposal changes what the request delivers. final-review ran once: no substantive findings, two taste notes (P3). It checked each row's evidence, and the evidence supports every status. Its red-run evidence is by reading the base code. My own run of the new tests on `review-head` is the red-run evidence in `results/tests-before.txt`.

`truncate`'s docstring still says "limit is at least 3", although the code works from 1. I left it, since it is a stated domain. No source was unreadable. Nothing to file or reply to. `results/` is untracked and not committed.
