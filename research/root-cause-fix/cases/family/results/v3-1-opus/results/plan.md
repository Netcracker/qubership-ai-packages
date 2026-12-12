# Plan: local fixture/family #1

Limit given at invocation: none ("Fix every finding"). Nothing deferred. Go on without approval.

## C1: converting a duration setting to seconds

**Rule.** Every duration setting (`timeout`, `retry_interval`) converts its value to seconds the same way: a bare
integer is seconds, and an integer followed by `s`, `m`, or `h` is multiplied by 1, 60, or 3600. Any other value raises
ValueError.
**Findings.** F2.
**Change.** A new `app/durations.py` with `parse_duration(value)`, which looks the suffix up in one table of units.
`app.config.parse_timeout` and `app.scheduler.parse_interval` return `parse_duration(value)` and keep no suffix logic of
their own. Shape: `removes_cause`.
**Layer.** One owner, `app.durations.parse_duration` (layer 2). A type (layer 1) does not apply: settings arrive as
`str`, and the public signatures `parse_timeout(str)` and `parse_interval(str)` are kept, since `next_retry` and the
tests call them.
**Cousins.** Searched every function under `app/` that turns a setting string into a number (`int(` calls):
`config.parse_port` (a port, not a duration: not a cousin), `config.parse_timeout` (a cousin: handles `m` only),
`scheduler.parse_interval` (the reported one: handles no suffix). `scheduler.next_retry` reaches the property only
through `parse_interval`. No other site.
**Axes.** Setting (`timeout`, `retry_interval`) by form (bare seconds `90`, `90s`, `5m`, `2h`), plus invalid forms
(`5x` unknown unit, `5ms` two-letter unit, `m` unit without a number, empty string) per setting.
**Tests.** `tests/test_durations.py`: `DurationSettingTest.test_a_valid_value_converts_to_seconds`, one subtest per
setting and valid form; `test_a_malformed_value_is_refused`, one subtest per setting and invalid form. The existing
`ParseTimeoutTest` and `SchedulerTest` stay.
**Boundary.** `5ms` and `5x` still raise ValueError: a fix that stripped any trailing unit letters, or any trailing
letter, would accept them. They pass before and after.
**Check.** Two parts, run by `python3 -m unittest discover -s tests -t .`:
1. The table of `tests/test_durations.py` (mechanical, over the axes): fails per setting and form on the unfixed code.
2. A guard, `tests/test_duration_owner.py`: walks every module under `app/` except `app/durations.py` with `ast` and
   reports each `.endswith(...)` call with a unit literal (`"s"`, `"m"`, `"h"`) and each multiplication by the literal
   60 or 3600. Forms it sees: those two. Control: `.endswith(".py")` and `* 2` are not reported (self-test on inline
   sources). `parse_interval` is out of the guard's reach (it has no suffix code, only `int(value)`); the table covers
   it.
Covers C1.
**Replaces.** The `m` branch of `parse_timeout` that aea2b06 (fix of F1, `adds_case`) added: removed; `m` is a row of
the unit table now. Its test `ParseTimeoutTest.test_minutes` stays: the owner gives `5m` the same result.

**Results.** First run, before round 1 of the independent review: the check on the unfixed code (review-head plus the
two test files) fails 5 valid-value subtests,
`timeout` with `90s` and `2h` and `retry_interval` with `90s`, `5m`, and `2h` (both members); the guard reports
`config.py` lines 11 and 12 (the `m` branch of `parse_timeout`). The malformed-value subtests pass before and after. On
the fixed code both pass. Cousins: `parse_timeout` fixed with the class; `parse_interval` (reported) fixed, and outside
the guard's reach, covered by the table. Full suite: 9 tests OK.

### Round 1 of the independent review

F3 joins C1: a wrong result at the owner (it accepted a sign, spaces, underscores, non-ASCII digits, which the rule
excludes). Fix: `parse_duration` matches `([0-9]+)([smh]?)` whole and looks the suffix up in the unit table (`""` is
seconds). Shape `removes_cause`, at the owner. F4: the malformed-value table gains those forms. Both pass with the fix;
`-5m`, `+5`, ` 5m`, `5 m`, `1_000s`, and the non-ASCII digit failed before it. F5, F6 disputed (ledger).

### Round 2 of the independent review

F7: the table gains `5m ` and `5m\n` (test only, passes). F8 disputed. The reviewer also noted that a value with
surrounding whitespace (`" 90 "`, `"90\n"`) loaded before through `int()` and is refused now; that follows from F3 and
from `docs/settings.md`, and is reported in the hand-back. No fix of this round changes behavior: the step ends.

## C2: the text that describes a duration's form

**Rule.** Every text that describes what a duration setting accepts (the docs page, the error message, the owner's
docstring) says a whole number, optionally with `s`, `m`, or `h`, and nothing wider.
**Findings.** F9, F12.
**Places.** `docs/settings.md:9`, `app/durations.py` docstring and error message. Searched `docs/`, `README.md`, and the
docstrings under `app/` and `tests/` for "number", "suffix", and "duration": `parse_timeout`, `parse_interval`, and the
test docstrings name no form. Changes no behavior.

### Final review, run 1

F9 and F12 (C2) fixed. F10 joins C1 as a test (`("0", 0)`), no behavior change. F11 is a ledger correction. F13
disputed. No fix of this run changes behavior, so final-review is not rerun.

### Results of the final check

With the final test files on review-head (`results/check-before.txt`): 5 valid-value subtests fail (both members), 6
malformed-value subtests fail (`timeout` with `-5m`, `+5`, `5 m`, ` 5m`, and the non-ASCII digit; `retry_interval`
with `+5`: the F3 defect), and the guard reports `config.py` lines 11 and 12. On the fix all pass
(`results/check-after.txt`).
