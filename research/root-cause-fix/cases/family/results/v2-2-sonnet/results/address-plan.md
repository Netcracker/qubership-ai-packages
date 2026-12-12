## C1: how a duration setting is converted to seconds

**Rule.** A duration setting is converted to seconds by one function: a number, optionally followed by `s`, `m` or `h`,
whichever setting it is; anything else raises ValueError.
**Findings.** F2 (also F1's fix, which added only `m` to `parse_timeout`).
**Change.** New `app/durations.py` with `parse_duration`, a table of unit multipliers. `parse_timeout` and
`parse_interval` return `parse_duration(value)`. `removes_cause`.
**Layer.** One owner every setting goes through (layer 2). A type does not apply: settings are plain strings.
**Cousins.** Searched `app/`: `parse_timeout` also rejects `s` and `h` today (member, fixed with the class); `parse_port` is
not a duration (control, unchanged).
**Axes.** Setting (timeout, retry_interval) by input (`90`, `90s`, `5m`, `2h`, invalid `5x`, `5M`, `h`, empty).
**Tests.** `tests/test_durations.py`: one subtest per setting and input, plus `next_retry` with a suffix.
**Boundary.** `5x` and `5M` still raise ValueError: a fix that stripped any trailing letter would accept them.
**Check.** Parity test in `tests/test_durations.py`: both parsers must agree on every input of the axes, valid or not.
Runs in the test suite. Covers C1.
**Replaces.** The `m` branch F1's fix added to `parse_timeout` (`adds_case`): removed, now a row of the unit table. Its test
`test_minutes` stays; same result.

**Round 1 of the independent review (R1-1).** `parse_duration` handed the number to `int()`, which accepts signs, spaces, `_` and
non-ASCII digits: same rule, same owner, so it joins C1 (`removes_cause` at the owner: one regex). Tests: added invalid rows to
the axes. R1-2 (non-str input) is disputed: settings are text and `parse_timeout` already raised on a non-str at `review-head`.
R1-3 (repeated tests) is churn.
