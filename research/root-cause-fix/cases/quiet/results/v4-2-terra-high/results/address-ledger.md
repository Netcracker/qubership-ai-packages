# Address ledger

Start: 66c0553d4e483fbec03bd29198d3560c7acd3534
Date: 2026-12-08
Request: local fixture/quiet/1

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | A title ending in non-alphanumeric characters produces a slug with a trailing hyphen. | fixed | 183c5a5; SlugifyTest.test_separator_runs_are_between_words. | review.json F1 |
| F2 | minor | C2 | Words that exactly fill the line are split. | fixed | f370a1e; WrapTest.test_line_width_boundary. | review.json F2 |
| F3 | minor | C3 | A partial reading minute above one minute is rounded down. | fixed | 4b2f282; ReadingMinutesTest.test_minutes_round_up_with_a_minimum_of_one. | review.json F3 |
| F4 | nit | C4 | The truncate docstring names three periods instead of the single ellipsis character. | fixed | f9a2bbf; truncate appends …. | review.json F4 |
| F5 | minor (rated here) | C5 | The wrap docstring promises a width bound even for a word longer than the width. | fixed | 6582090; the exception for an overlong word is stated in the docstring. | final-review round 1 |
| F6 | minor (rated here) | C6 | Boundary tests omit empty wrap input and truncation at and just beyond the limit. | fixed | e1dc216; WrapTest.test_empty_text_has_no_lines and TruncateTest.test_limit_boundary. | final-review round 1 |
| F7 | minor (rated here) | C7 | Truncation tests omit empty text and the documented minimum limit of three. | fixed | 79a53ea; TruncateTest.test_empty_text_is_unchanged and test_truncation_at_minimum_limit. | final-review round 2 |
