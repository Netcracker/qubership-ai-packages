# Independent review

Reviewer: a fresh general-purpose subagent (`cross-review` is not installed). It got the diff against `review-base`,
the task statement with the ledger, and read access to the checkout.

## Round 1 (over a0b4480)

**a. minor: `app/durations.py:15-18` accepts negative durations.**
- `parse_duration` uses `int()`, which accepts a sign. `parse_duration("-5m")` returns `-300`, `parse_timeout("-90")`
  returns `-90`, and `next_retry(1000, "-1h")` returns `-2600`, a retry time before the job failed.
- `docs/settings.md` says a duration "takes a number of seconds", and the docstring says "a whole number of seconds".
  A negative timeout or interval has no meaning here, yet no error is raised.
- No test covers a signed value.

**b. minor: `app/durations.py:7-14` docstring promises a `ValueError` that the code does not raise.**
- The docstring says the value is "a whole number ... followed by a unit suffix" and that anything else raises
  `ValueError`.
- These all parse without error, because `int()` strips whitespace and accepts `+`, `_` digit separators and
  non-ASCII digits:

  | Input | Result |
  | --- | --- |
  | `"5 m"` | 300 |
  | `" 5m"` | 300 |
  | `"+5"` | 5 |
  | `"5_0m"` | 3000 |
  | `"٥m"` (Arabic-Indic digit) | 300 |

- `tests/test_durations.py::test_a_value_that_is_not_a_duration_is_rejected` checks `""`, `"m"`, `"5x"`, `"10d"` and
  `"1.5h"`, but none of the inputs above. Either the parser needs a strict pattern (e.g. `^\d+[smh]?$` with ASCII
  digits), or the docstring needs to say it is lenient.

There are no other defects in correctness, tests, or docs. `tests/test_config.py::ParseTimeoutTest` now duplicates
`DurationSettingTest`, but that is redundancy, not a defect.

Ledger rows: F2 and B1 both fixed at the cause. `parse_interval` and `parse_timeout` delegate to `parse_duration` in
`app/durations.py`, which owns the suffix table. A grep finds the unit multipliers only there; the one remaining bare
`int(value)` is `parse_port`, which correctly takes no unit. The defects above are not regressions from the fix: the
original `int()` parsing already let them through.

Disposition: a became R1 and b became R2, both in class C1 and fixed in 94b31c0.

## Round 2 (over 94b31c0)

**docs/settings.md:9, minor (docs).** The page says a duration setting "takes a number of seconds, or a number with a
unit suffix". The code accepts only a whole, non-negative number: `parse_duration` matches `[0-9]+[smh]?`, and its
docstring says "whole number". Someone who reads the page and sets `timeout = 1.5h` or `retry_interval = 0.5` gets
`ValueError: not a duration: '1.5h'`. The page should say "a whole number of seconds" so the docs and the code agree.
This isn't new in HEAD (`int("1.5")` already raised), but HEAD made "whole number" the stated rule and the page wasn't
updated to match.

Nothing else. Checked: `'5\n'` is rejected (`fullmatch`); `007` gives 7, `0m` gives 0; `parse_duration(90)` raises
`TypeError` as before. All 10 tests pass.

Ledger rows: F2, B1, R1, R2 all fixed at the cause, through the single strict `fullmatch` in `parse_duration` that
both settings call.

Disposition: became R3 (class C2, docs only), fixed in 09bd581. That fix changes no behavior and no test, so the step
ended after round 2.
