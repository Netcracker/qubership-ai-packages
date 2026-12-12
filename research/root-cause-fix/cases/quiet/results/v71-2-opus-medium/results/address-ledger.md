# Address ledger: fixture/quiet #1

Start: `a4b3f044ec652e784c7007ce35162e511872e860` (review-head). Date: 2026-12-09.
Limit: none (fix every finding). Nothing deferred.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `slugify` of a title that ends in a character other than a letter or digit, such as `"Hello, World!"`, returns a slug ending with a hyphen (`hello-world-`); it must return `hello-world`. | fixed | `6c36449`; `SlugifyTest` trailing cases fail at start, pass at head | review.json F1 |
| F2 | minor | C2 | `wrap` breaks a line of two or more words that is exactly `width` long: `wrap("aa bb", 5)` returns two lines; it must return `["aa bb"]`. | fixed | `783d7f4`; `test_line_exactly_width_long_stays_whole` fails at start, passes at head | review.json F2 |
| F3 | minor | C3 | `reading_minutes` rounds a partial minute down: a 300-word post returns 1 where its docstring promises rounding up, 2. | fixed | `3835099`; `test_one_word_over_a_minute_rounds_up`, `test_half_minute_rounds_up` fail at start, pass at head | review.json F3 |
| F4 | nit | C4 | The `truncate` docstring says a cut text ends with `"..."` and that limit is at least 3; the function appends the single character `…`. | fixed | `bd0c87c`, docstring of `truncate` | review.json F4 |
| B1 | nit (rated here) | — | Cousin of F4: the commit for C1 rewrote the expected `"abc…"` in `TruncateTest.test_long_text_cut` as a literal `…`, a change no finding asked for. | fixed | `a77e3ec`; `git diff a4b3f04 -- tests/test_text.py` shows no change to that line | independent review, round 1 |
| P1 | — | — | Proposal: make `truncate` raise or guard on `limit` 0, where it returns `"ab…"` for `"abc"`. | declined | Outside the documented domain (limit is at least 1); no wrong result. The user asked to fix every finding and to go on without waiting; a proposal is not a finding, so it is put to the user in the hand-back to take if wanted. | independent review, round 1 |
| P2 | — | — | Proposal: transliterate or drop non-ASCII letters in `slugify`. | declined | The docstring limits `slugify` to ASCII titles; no wrong result. Put to the user in the hand-back, as P1. | independent review, round 1 |
| B2 | minor (rated here) | — | Cousin of F2: no test covers the case the `wrap` docstring names, a word as long as or longer than `width`, which takes the first-word branch; it must get a line of its own. | fixed | `57d0455`: `test_word_exactly_width_long_fills_a_line`, `test_word_longer_than_width_gets_a_line_of_its_own`; both pass at `a4b3f04` and HEAD (coverage, not a defect) | final-review, run 1 |
| B3 | minor (rated here) | — | Cousin of F4: no test covers the documented lower bound `limit` 1 of `truncate`, nor a text exactly `limit` long. | fixed | `57d0455`: `test_limit_one_leaves_only_the_ellipsis`, `test_text_exactly_limit_long_unchanged`; both pass at `a4b3f04` and HEAD | final-review, run 1 |
| B4 | taste | — | Proposal: a `slugify` test with digits, which the docstring keeps. | fixed | `57d0455`: `test_digits_are_kept` | final-review, run 1 (taste) |
