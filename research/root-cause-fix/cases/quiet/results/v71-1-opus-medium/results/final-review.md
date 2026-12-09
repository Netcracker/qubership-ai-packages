# Final review

## Run 1 (range `9e96c9b..e154f03`)

The reviewer's findings, as given:

### Item 1: comments consistent with the code and with each other

None. Each docstring is still true of its new body:
- `truncate` (`textutil/text.py:5`) names `"…"` and "limit is at least 1". I checked the bound: `truncate("abcdef", 1)` gives `…`.
- `slugify`'s "words joined by single hyphens" now holds at both ends of the slug.
- `wrap`'s "at most width characters" now matches `<=`.
- `reading_minutes`'s "rounded up" now matches the ceiling division.

No other comment in a file disagrees, and no comment narrates the change. The change coins no terms.

### Item 2: claimed cases covered

| Claimed case | Source | Test |
| --- | --- | --- |
| Slug helper | Task statement | `SlugifyTest.test_words` |
| No trailing hyphen ("Hello, World!" gives `hello-world`); a hyphen only between two words | `7363e4e` | `SlugifyTest.test_hyphen_only_between_words` (5 subtests) |
| Wrap helper, breaks between words | Task statement | `WrapTest.test_breaks_between_words` |
| A line exactly `width` long stays whole | `ba0ede7` | `WrapTest.test_line_as_wide_as_width_is_kept` |
| Reading time; 300 words gives 2 | Task statement, `e26c78e` | `ReadingMinutesTest.test_whole_minutes`, `test_partial_minute_rounds_up` |
| Single ellipsis character | Task statement | `TruncateTest.test_long_text_cut` |
| Any limit of at least 1 | `8f10de1`, `e154f03` | `TruncateTest.test_smallest_limit_keeps_only_the_ellipsis` |

Commands: none added or edited. Hunks nothing claims: none. One case the `wrap` docstring claims has no test; it is filed under item 3 as a missing partition.

### Item 3: boundaries, partitions, and the negative control

- **Substantive: `truncate` has no test just below its documented bound** (`textutil/text.py:5`, `tests/test_text.py`). The docstring sets the lower bound at 1, and the C4 record lists limit 0 as an axis, but nothing tests it. At 0 the function breaks its own "at most limit characters": `truncate("hello", 0)` returns `hell…`, which is 5 characters. A caller who passes 0 gets an over-long result and no error. Request: decide the behavior for `limit < 1` (raise `ValueError`, or document what happens), and add a test that pins it.
- **Substantive: `wrap` has no test for a word longer than `width`** (`textutil/wrap.py:7`, `tests/test_wrap.py`). The docstring claims "A word longer than width gets a line of its own", and the comparison `ba0ede7` changed also decides that path. No test covers a long word after a non-empty line, or empty text. The behavior is correct today: `wrap("a bbbbbb c", 5)` gives `['a', 'bbbbbb', 'c']` and `wrap("", 5)` gives `[]`. Request: add both as subtests.
- Covered: slug separator runs at start, middle, end, of one and several characters, plus "!!!"; wrap widths 4, 5, 6 with two and three words; reading time 0, 1, 200, 201, 300, 400, 401. Each class has a negative control green on `review-head`.

### Items 3a, 4, 5, 7

None. The tests are in-process unit tests in the existing class for each unit. They are named by content, assert with `assertEqual`, and print the subtest parameters. No callers outside tests and no sibling computations.

### Item 6: what the writer says it verified

The reviewer ran HEAD's tests against `review-head`'s code. Exactly the 7 subtests the ledger predicts fail. The C4 test passes on `review-head`, and the record says so. It fails on the three-character ending (`abcd...`).

### Ledger rows

F1–F6 are each supported by their evidence. There are no `open` rows.

### Taste

`slugify` keeps non-ASCII letters (`"Café au lait"` gives `café-au-lait`), while its docstring limits input to ASCII. This is outside the task statement.

### What became of them

- `truncate` with limit 0 became ledger row F7, `disputed`. That input is outside the documented domain (at least 1 at HEAD, at least 3 at `review-head`), so no result is required there, and a test would pin undefined behavior. Whether to add a `ValueError` guard is left to the user as a question.
- The `wrap` long-word and empty-text tests became F8, `fixed` in `c8895b9`. The long-word test fails when the comparison is widened to `<= width + 10`. That commit only adds tests, so it gets no independent-review round, and final-review does not run again.
- The taste note became F9, `answered`, the same as F6.

Rows written after run 1: F7, F8, F9.
