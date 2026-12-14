# Address ledger: fixture/quiet request 1

Start: `ffe9ed16f41eb28233a359c93241c390ff59cf63` (review-head). Date: 2026-12-08.
Limit given at invocation: fix every finding; nothing deferred.
Sources: `review/review.json` (read). No review threads (local request).

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | A title ending in one or more characters other than letters and digits, after a letter or digit, gets a slug ending in a hyphen: `slugify("Hello, World!")` gives `hello-world-`. | fixed | `de04629`, `SlugifyTest.test_separators_become_one_hyphen_between_words_only` | review.json F1 |
| F2 | minor | C2 | `wrap` splits a run of words whose joined width equals `width` exactly: `wrap("aa bb", 5)` gives two lines. | fixed | `4e588bf`, `WrapTest.test_a_line_fits_up_to_the_width` | review.json F2 |
| F3 | minor | C3 | `reading_minutes` rounds a partial minute down: 300 words give 1, the docstring promises rounding up (2). | fixed | `67a403c`, `ReadingMinutesTest.test_a_partial_minute_rounds_up_to_at_least_one` | review.json F3 |
| F4 | nit | C4 | The `truncate` docstring names `"..."` as the ending of a cut text, and the code appends the single character `…`. | fixed | `f5ccbe5` (wording-only) | review.json F4 |
| I1 | nit (rated here) | C4 | Derived from F4: the `truncate` docstring now states a lower bound of 1 for `limit`, and no test covers `limit == 1`. | fixed | `a805e04`, `TruncateTest.test_smallest_limit_keeps_only_the_ellipsis` | independent review round 1, `textutil/text.py:5` |
| I2 | nit (rated here) | — | Commit `de04629` rewrote the expected value of `test_long_text_cut` from the `…` escape to the literal character (same string, unrelated churn). | fixed | `a805e04` restores the escape | independent review round 1, `tests/test_text.py:11` |
| I3 | — | — | `slugify` keeps non-ASCII letters (`"Café"` gives `"café"`). | disputed | the docstring limits the contract to ASCII titles (`textutil/text.py:12`); a non-ASCII title is outside it | independent review round 1 (noted as outside scope) |
| R1 | substantive (final-review) | — | No test covers `truncate` on a text exactly `limit` long or one character over, the boundary of its `len(text) <= limit` comparison. | fixed | `03b8e65`, `TruncateTest.test_text_as_long_as_the_limit_unchanged`, `TruncateTest.test_text_one_over_the_limit_cut` | final-review run 1, `tests/test_text.py:7` |
