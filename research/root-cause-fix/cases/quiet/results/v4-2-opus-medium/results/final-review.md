# Final review

## Run 1: `review-head..a805e04`

Findings, as the reviewer gave them:

**Substantive**

- **S1:** the `truncate` tests skip the length boundary. Neither a text exactly `limit` long nor one character over is tested (`tests/test_text.py:7-14`). The request is `truncate("abcd", 4) == "abcd"` and `truncate("abcde", 4) == "abc…"` in `TruncateTest`.

**Taste**

- **T1:** `-(-n // 200)` could be `math.ceil(n / 200)`, which reads without the idiom (`textutil/stats.py:6`).
- **T2:** the message of `f5ccbe5` could say that the stated lower bound of `limit` changed from 3 to 1.
- **T3:** `slugify("")` could get its own case, though `"?!"` exercises the same path.
- **T4:** `limit = 0` returns text longer than `limit`. This is outside the documented precondition, and an assertion or a test is optional.

**Churn:** none.

Ledger check: every row's evidence supports its status, and no row is `open`. On F4, the reviewer noted that `f5ccbe5` is labeled wording-only but also moves the stated lower bound of `limit` from 3 to 1. Row I1 records that, so the status holds.

Disposition: S1 is ledger row R1, fixed in `03b8e65` (test-only). T1 to T4 are taste and were not taken.

## Run 2: `a805e04..HEAD` (`03b8e65`)

Findings, as the reviewer gave them: none (no new substantive, taste, or churn findings in this range).

- S1 holds as fixed: `tests/test_text.py:10-14` adds `test_text_as_long_as_the_limit_unchanged` (`truncate("abcd", 4) == "abcd"`) and `test_text_one_over_the_limit_cut` (`truncate("abcde", 4) == "abc…"`), the two values requested.
- T1 to T4: not taken up; taste.
- Ledger: no `open` row. R1's evidence supports `fixed`: changing `<=` to `<` would fail the at-limit test, and `<= limit + 1` would fail the one-over test (found by reading the code, not by running mutants).
