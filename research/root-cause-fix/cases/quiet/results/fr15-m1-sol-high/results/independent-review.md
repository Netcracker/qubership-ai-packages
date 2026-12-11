# Independent review — round 1

No wrong results found in `review-head..HEAD` for the classes reviewed. I reviewed HEAD `49c496e` against start `4cedaf1`, with `review-base..review-head` as request context.

| Ledger row | Rule over the review reach | Regression evidence |
| --- | --- | --- |
| F1 · C1 | Holds across the ASCII title domain. `slugify` emits a pending hyphen only when another letter or digit arrives, so each internal separator run yields one hyphen and leading and trailing separators yield none. [textutil/text.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-xk8c73ik/session/textutil/text.py:14) | `test_trailing_punctuation_does_not_add_hyphen` and `test_single_word_ignores_trailing_separators` fail at start and pass at HEAD. `"Hello, World!"` produces `"hello-world-"` at start and `"hello-world"` at HEAD. `"Hello!?"` produces `"hello-"` at start and `"hello"` at HEAD. |
| F2 · C2 | Holds across the reach. `wrap` includes the intervening space in the candidate length, accepts equality at every join, and keeps overlong words on their own lines. [textutil/wrap.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-xk8c73ik/session/textutil/wrap.py:11) | `test_joined_words_at_width_stay_together` fails at start and passes at HEAD. `wrap("aa bb", 5)` returns `["aa", "bb"]` at start and `["aa bb"]` at HEAD. |
| F3 · C3 | Holds across the reach. `reading_minutes` computes the integer ceiling for every whitespace-delimited word count and applies the one-minute minimum. [textutil/stats.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-xk8c73ik/session/textutil/stats.py:8) | `test_partial_minute_rounds_up` and the named 201-, 399-, and 401-word tests fail at start and pass at HEAD. For 201, 300, 399, and 401 words, start returns `1, 1, 1, 2` and HEAD returns `2, 2, 2, 3`. |

`slugify`, `wrap`, and `reading_minutes` are the sole owners of their respective properties. I found no other production callers or locations in the reach that decide them.

F4’s documentation now names `…`, where the start docstring named `...`. `truncate("abcdef", 4)` returns `"abc…"` at both revisions. [textutil/text.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-xk8c73ik/session/textutil/text.py:7)

I loaded committed sources in memory and ran HEAD’s 20 tests against both revisions. All 20 passed at HEAD, and exactly the seven named above failed at start. Additional input probes found zero mismatches at HEAD across 20,248 slug cases, 21,840 wrap cases, and 3,003 reading-time cases.

**Proposals:** None.
