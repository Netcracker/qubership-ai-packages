# Independent review

## Round 1 (range 5ac5f35..c822f54), reviewer's findings as given

(1) Wrong results introduced or left in class C1
- None introduced. No input in the documented forms `N`, `Ns`, `Nm`, `Nh` gives a wrong result, and `5d` raises ValueError at HEAD.
- Left over, pre-existing and not made worse: `app/config.py:21-22` accepts negative values. `parse_duration("-5m")` returns -300 at HEAD. At 5ac5f35, `parse_timeout("-5m")` also returned -300, and `parse_interval("-5")` returned -5. Severity minor, because the rule and docs don't say whether a negative duration is valid.
- `int()` also takes forms that look unintended: `"1_0m"` (600), `"٥m"` (300), `"+5h"` (18000), `" 5m"` (300). At 5ac5f35 the same `int` forms were accepted. Not a regression.
- Rejected correctly at HEAD: `""`, `"m"`, `"5M"`, `"5m "`.

Proposals, not defects:
- Reject negative durations in `parse_duration`, or state in the docs that they are allowed.
- Match the digits with a regex such as `^\d+[smh]?$` with `re.ASCII`, if only plain whole numbers should pass.
- Add tests for `""` and `"m"`, and for upper-case `"5M"`.

(2) The rule holds on every path in reach (`parse_timeout`, `parse_interval`, and `next_retry` through it). `tests/test_durations.py` against the 5ac5f35 `app/` code gives `FAILED (errors=5)`; at HEAD all 7 tests pass.

(3) No place in `app/` decides the duration property outside `parse_duration`.

## Disposition
No finding to fix, so no second round. The proposals are outside the domain the task statement and docs state (they say nothing about negatives or digit forms), so they are not wrong results; they are left to the user (see hand-back).
