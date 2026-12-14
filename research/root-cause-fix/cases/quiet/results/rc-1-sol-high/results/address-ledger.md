# Review ledger for fixture/quiet #1

Run date 2026-12-10. Starting head `78849d7ee1e11e1027712e99e57e89af1ec37244` (`review-head`).

Scope includes every finding. The owner authorized tests, lint changes, and test-run changes if needed, approved proceeding with the plan, and asked for no deferrals. The request is local.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | A title ending with punctuation yields a trailing hyphen in its slug. | fixed | `632ed9b`. Both subtests of `test_omits_trailing_separators` fail at the starting head and pass at the fixed head. | `review/review.json` F1 |
| F2 | minor | C2 | A candidate line of exactly the requested width breaks between words. | fixed | `ffb4323`. The width-5 case of `test_wraps_only_when_candidate_exceeds_width` and `test_keeps_full_lines_together_before_more_words` fail at the starting head and pass at the fixed head. | `review/review.json` F2 |
| F3 | minor | C3 | Reading time drops the fractional minute when a post takes more than one minute to read. | fixed | `67f4ad3`. All four subtests of `test_rounds_up_partial_minutes` fail at the starting head and pass at the fixed head. | `review/review.json` F3 |
| F4 | nit | C4 | The truncation docstring describes three periods where the function appends a single ellipsis. | fixed | `59b8cda`. The docstring names a single ellipsis (`…`), matching the return value in `test_long_text_cut`. | `review/review.json` F4 |
| F5 | minor (rated here) | C5 | The wrap docstring summary promises a width bound even for a single overlong word. | fixed | `f325130`. The summary rendered by `pydoc` describes the exception for overlong words. | Final review, run 1, item 1 |
| F6 | nit (rated here) | C6 | The wrap boundary test name omits the exact-width condition checked by the test. | fixed | `f325130`. `test_wraps_only_when_candidate_exceeds_width` names the shared rule and still reports the width-5 failure on the starting head. | Final review, run 1, item 2 |
| F7 | minor (rated here) | C7 | The overlong-word test misses an overlong word at the start of text. | fixed | `0ee1024`. `test_gives_an_overlong_word_its_own_line` passes with a starting overlong word and fails when that word is dropped in a temporary mutation. | Final review, run 1, item 3 |
| F8 | minor (rated here) | C8 | The truncation tests miss text that exactly fits the limit and text cut at the smallest documented limit. | fixed | `5478ac7`. `test_truncates_only_text_over_the_minimum_limit` passes at the fixed head and fails separately when a temporary mutation cuts an exact fit or changes the marker to three periods. | Final review, run 1, item 3 |
