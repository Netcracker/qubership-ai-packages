# Independent review, round 1

Reviewed `f088925..e237f0f` against the blog-export helper request and the four fixed findings. All 15 tests pass at `e237f0f`. Running the same 15 tests against the `f088925` implementation reproduced seven failing cases.

## Wrong results at `e237f0f`

None found in the four classes under review. There are no remaining findings to assign a severity.

## Proposals

None.

## Fixed rows

| Row | Reach of the fix at `e237f0f` | Result of the named test without the fix |
| --- | --- | --- |
| F1, C1 | Holds for ASCII titles. `slugify` skips leading separators, coalesces internal separator runs, and removes the trailing separator after assembly. Empty and separator-only titles return an empty slug. A separate check matched 16,617 inputs against a reference that joins ASCII alphanumeric runs, including every ASCII character at the start, middle, and end. | `SlugifyTest.test_discards_trailing_punctuation` at `tests/test_text.py:18` fails on `f088925` with `hello-world-` and passes with `hello-world` at `e237f0f`. `test_discards_trailing_separator_runs` also fails on `f088925` with `release-42-` and passes with `release-42` at `e237f0f`. |
| F2, C2 | Holds on every word addition to a nonempty line. A candidate exactly at the width now fits, regardless of the number of words already on the line. A word wider than the width starts a line and leaves no room for the next word on that line. A separate check across 15,015 inputs verified word order, line width, and the greedy break condition. | `WrapTest.test_respects_line_width` at `tests/test_wrap.py:10` fails on `f088925` at width 5 with `['aa', 'bb']` and passes at `e237f0f` with `['aa bb']`. Widths 4 and 6 pass at both revisions. |
| F3, C3 | Holds for every nonnegative word count. Adding 199 before integer division by 200 increments the quotient precisely when there is a nonzero remainder, and `max` supplies the minimum of one. A separate check matched the result to the mathematical ceiling for counts 0 through 3,000. | `ReadingMinutesTest.test_rounds_partial_minutes_up` at `tests/test_stats.py:10` fails on `f088925` at 201, 300, 399, and 401 words. Those counts produce `1, 1, 1, 2` on `f088925` and `2, 2, 2, 3` at `e237f0f`. The exact-minute and minimum cases pass at both revisions. |
| F4, C4 | The docstring at `textutil/text.py:7` now describes the U+2026 suffix appended on every truncation path. The early return preserves the original string when it already fits. A direct check of the docstring and `truncate('abcdef', 4)` gives three periods in the old docstring alongside `'abc…'` at `f088925`, and the ellipsis in the docstring alongside `'abc…'` at `e237f0f`. | `TruncateTest.test_long_text_cut` at `tests/test_text.py:10` passes at both revisions. It checks the returned string. It fails with `'a...'` on `33e132a`, before the original request introduced the suffix change. |

## Owners and decisions in reach

- **C1, `slugify`.** The loop decides when a non-alphanumeric run first emits a hyphen at `textutil/text.py:17–21`. The return at `textutil/text.py:22` decides the trailing boundary rule. Both decisions are in `slugify`. Repository search found no other slug formatter or preprocessing in the caller path.
- **C2, `wrap`.** `textutil/wrap.py:11` is the sole width comparison. The line seed at `textutil/wrap.py:17` permits an overlong word to start its own line, and the flushes at `textutil/wrap.py:16` and `textutil/wrap.py:19` serialize the accumulated words. Repository search found no other line-fitting decision.
- **C3, `reading_minutes`.** The only executable estimate is in `textutil/stats.py:6–9`, where the rate, ceiling, and floor of one are set. The description at `textutil/stats.py:5` records the policy, and the expected values in the tests check it. Repository search found no other estimate or word-count policy for this helper.
- **C4, `truncate`.** The sole runtime suffix choice is `textutil/text.py:11`, reached only after the length check at `textutil/text.py:9`. The docstring and `TruncateTest.test_long_text_cut` each record the expected character. Repository search found no other runtime truncation suffix choice.
