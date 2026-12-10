# Address ledger

Start: 8f76e5f1de01ced95322f4677255ecb6df0f6cfe; date: 2026-12-10. Source: local review/review.json; no review threads.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | A title ending in punctuation produces a trailing hyphen. | fixed | e89462b; `test_separators_only_join_words`. | review.json F1 |
| F2 | minor | C2 | Words that exactly fill the width are split. | fixed | e386d48; `test_words_fit_up_to_width`. | review.json F2 |
| F3 | minor | C3 | A partial reading minute is rounded down. | fixed | 6b51990; `test_minutes_round_up_with_a_minimum_of_one`. | review.json F3 |
| F4 | nit | C4 | The truncate docstring names three periods instead of the ellipsis character. | fixed | 8e7e299; docstring matches the U+2026 return value. | review.json F4 |

| F5 | minor (rated here) | C5 | Empty slug and wrap inputs lack test coverage. | fixed | 7c3049a; empty input cases pass on both heads. | final-review round 1 |
| F6 | minor (rated here) | C5 | The 399-word boundary neighbor lacks test coverage. | fixed | 7c3049a; 399 words fails on review-head and passes on HEAD. | final-review round 1 |
| F7 | minor (rated here) | C5 | Truncation lacks minimum-limit, exact-length and empty-input tests. | fixed | 7c3049a; named tests pass on both heads. | final-review round 1 |
