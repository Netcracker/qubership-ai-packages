# Independent review — round 1

I found no wrong results introduced or left in the three behavior fixes. I reviewed `78849d7..59b8cda` with `review-base..review-head` as context.

## Fixed rows

### F1 (C1) Slug separators

The rule holds throughout the ASCII title domain. `slugify` lowercases the title, selects every run of letters and digits, and adds one hyphen between consecutive runs. This yields an empty slug for a title without letters or digits. `slugify` is the sole production site that decides the slug format. See `textutil/text.py:17`.

Both cases of `test_omits_trailing_separators` fail against `78849d7`. The starting commit returns `hello-world-` and `123-` for the two titles. The head returns `hello-world` and `123`. The other three named slug tests pass on both revisions. See `tests/test_text.py:15`.

### F2 (C2) Exact-width lines

The rule holds for each candidate line. `wrap` compares the length of the pending line, one space, and the next word against the width. When the candidate does not fit, the next word starts a new line. A word longer than the width occupies its own line because the candidate that adds another word to it always exceeds the width. `wrap` is the sole production site that decides where to break lines. See `textutil/wrap.py:4`.

The width-5 case of `test_wraps_when_words_exceed_width` fails against `78849d7`. The starting commit returns `["aa", "bb"]` and the head returns `["aa bb"]`. For `test_keeps_full_lines_together_before_more_words`, the starting commit returns `["aa", "bb", "cc", "dd"]` and the head returns `["aa bb", "cc dd"]`. The cases at widths 4 and 6 and the other three named wrap tests pass on both revisions. See `tests/test_wrap.py:7`.

### F3 (C3) Partial reading minutes

The rule holds for every nonnegative word count. `reading_minutes` computes the integer ceiling of the word count divided by 200, then applies the one-minute minimum. It is the sole production site that computes reading time. See `textutil/stats.py:4`.

All four cases of `test_rounds_up_partial_minutes` fail against `78849d7`. For 201, 300, 399, and 401 words, the starting commit returns 1, 1, 1, and 2 minutes. The head returns 2, 2, 2, and 3 minutes. `test_whole_minutes` and `test_uses_one_minute_minimum` pass on both revisions. See `tests/test_stats.py:7`.

### F4 (C4) Truncation docstring

The head docstring names the single ellipsis character that `truncate` appends. The starting docstring described three periods. `test_long_text_cut` passes on both revisions because it checks the return value, which is `abc…` for `truncate("abcdef", 4)`. See `textutil/text.py:6` and `tests/test_text.py:10`.

## Verification

All 14 tests passed at `59b8cda`. I reran the same tests with the production modules from `78849d7` and reproduced the eight assertion failures in the reported regressions. The results followed the rules above for every two-character ASCII title, 102641 combinations of word lengths and widths, and every reading-time input from 0 through 1000 words.

## Proposals

None.
