# Independent review

## Round 1 (range 02eabaa..973e201)

1. `app/config.py:20-22`: `parse_duration` hands the digits to `int()`, so it does not enforce "a whole number" from the
   rule. Accepted: `"-5"` gives -5 and `"-5m"` gives -300 (a negative timeout or interval; `next_retry` would schedule
   a retry in the past). Also accepted: `"+5s"`, `"1_0s"`, `"5 m"`, `" 5"`, `"5 "`, `"\n5s"`, and `"٥m"` (300). The old
   `int(value)` accepted most of them for plain seconds, so not a regression, but the rule does not hold on all inputs.
   `INVALID` in `tests/test_durations.py:9` has no case for sign, underscore, whitespace or Unicode digits.
2. `app/config.py:20`: a non-string such as `None` raises `TypeError`, not `ValueError`; the old code raised `TypeError`
   there too. Minor.
3. `tests/test_config.py:15`: `test_minutes` is redundant with the `5m` row of the table. Harmless churn.

Rows: F1, F2, B1 hold on every path and the tests fail without the fix. Places outside the owner still deciding the
property: none. Suggested fix: `re.fullmatch` on `[0-9]+[smh]?` and add sign, whitespace, underscore cases.

Disposition: 1 fixed in 93657cf (R1); 2 answered (R2); 3 declined (R3).

## Round 2 (range 973e201..93657cf, new reviewer)

Findings: none. R1 holds for both parsers; the new INVALID cases give 18 failures against 973e201 (9 values by 2
parsers). Places outside the owner still deciding the property: none. Minor test notes, not requests: old per-parser
tests overlap the table; no huge-number or leading-zero case.
