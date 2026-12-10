# Address review of fixture/family request 1

Platform `local`. Run started at `6dfce87f51f7cc0ce0c499c90a1ef8f0afff5859` (`review-head`) on December 10, 2026. Review base `0f6750c3a6f493d7a6875eacabcf6589d15a149e` (`review-base`).

The owner asked to fix every finding, authorized tests and changes to how they run, approved proceeding with the plan, and deferred nothing. The request has no platform threads. The task is to support a number of seconds or a number with an `s`, `m`, or `h` suffix for `timeout` and `retry_interval` as documented in `docs/settings.md`.

## C1. Convert duration settings to seconds

**Rule.** Both duration settings convert a number to seconds using seconds for a bare number or `s`, minutes for `m`, and hours for `h`.

**Findings.** F2, B1, and B2. F1 is the earlier minutes case in the same recurring class.

**Change.** Add a shared parser in `app.config` with one table for `s`, `m`, and `h`. Use it from both existing parsing functions and preserve the scheduler's call through `parse_interval`. Keep the integer conversion for existing inputs accepted by `int` and support finite fractions in setting text under the documented term “number.” `removes_cause`. Adding an `h` branch to `parse_interval` would be `adds_case` and would leave the other suffixes and the duplicate conversion in place.

**Layer.** One function, `app.config.parse_duration`, owns numeric parsing and suffix conversion. Settings arrive as raw values, so a normalized type would still need a parser at this boundary and would add a representation the caller does not need.

**Cousins.** Searched tracked source, tests, and documentation for the settings, `parse_timeout`, `parse_interval`, `next_retry`, `parse_port`, and `int(`. `parse_timeout` repeats the duration decision and rejects `s` and `h`. Both parsers reject fractional text. `next_retry` already calls `parse_interval` and inherits its result. `parse_port` converts a different setting and is the negative control. No caller or duration conversion was found outside the reach.

**Axes.** Setting (`timeout` and `retry_interval`), notation (bare, `s`, `m`, `h`), and magnitude (integer or fractional). Invalid text includes an unknown unit, a missing or malformed number, and a non-finite value. The scheduling path consumes the result as an offset from an epoch timestamp. Retain the existing direct integer input to `parse_interval`.

**Tests.** Keep `ParseTimeoutTest.test_seconds`, `ParseTimeoutTest.test_minutes`, `SchedulerTest.test_interval_seconds`, and `SchedulerTest.test_next_retry`. Add `test_converts_durations_to_seconds` in both parser test classes with the missing integer suffixes and fractional numbers across all four forms. In `ParseTimeoutTest.test_rejects_invalid_durations` and `SchedulerTest.test_rejects_invalid_intervals`, cover an unknown suffix, missing magnitude with and without a unit, a malformed magnitude, and a non-finite value. Add `SchedulerTest.test_accepts_integer_seconds`, `test_schedules_retry_after_two_hours`, and `test_schedules_retry_with_a_fractional_interval`. Preserve the existing port test and add `ParsePortTest.test_rejects_duration_suffix`. The docs give no duration minimum or maximum. Native non-string representations beyond a direct integer use the scheduler's existing `int` conversion and are outside the documented setting text.

**Boundary.** `2d` stays invalid for a duration. `5m` stays invalid for a port, which should continue to parse `8080` as `8080`.

**Check.** `DurationParserOwnershipTest.test_duration_parsers_leave_integer_conversion_to_the_shared_parser` inspects `parse_timeout` and `parse_interval` for local calls to `int`, with diagnostics for each of the existing calls. A port's call to `int` is outside this rule. The check covers C1, runs in `python3 -m unittest discover -s tests -t .`, and guards the known independent conversion pattern at the two settings' parsing boundaries. The behavioral tests cover calculation and accepted forms.

**Replaces.** `6dfce87` (F1, `adds_case`) added a minutes-only branch at `parse_timeout`. Its branch is replaced by the `m` entry in the shared conversion table, and `ParseTimeoutTest.test_minutes` remains.

**Baseline.** `python3 -m unittest discover -s tests -t .` passed all 5 tests at `review-head`.

**Results.** `0446d1d` makes both parsers use `app.config.parse_duration`. `next_retry` now schedules suffixed intervals through its existing caller path. `python3 -m unittest -v tests.test_config tests.test_scheduler tests.test_duration_parser_ownership` ran the new tests on `review-head` with 15 errors on valid duration cases and 2 ownership failures. The isolated check ran with `python3 -m unittest -v tests.test_duration_parser_ownership tests.test_config.ParsePortTest`. It found `int` calls in `app.config.parse_timeout` at lines 12 and 13 and in `app.scheduler.parse_interval` at line 6. On the fix it reports no violations, and both port controls pass on both revisions. `parse_timeout` and `parse_interval` were fixed together. The full suite passed all 14 tests on the fix.

### Independent review follow-up for C1

**Rule.** Both settings scale a finite decimal magnitude to seconds without rounding it before conversion. The scheduler adds the parsed interval to the failure timestamp using compatible numeric operands.

**Findings.** F3, F4, and B3.

**Change.** Replace the shared parser's binary float representation for decimal text with `Decimal`. Keep integer parsing and use enough decimal precision for the multiplication. At timestamp addition, convert a decimal interval to a float or fraction when the timestamp uses that representation. `removes_cause`. A rounding rule for the reported product or an exception handler for adding to a `Decimal` would leave the lossy duration representation in place.

**Layer.** `app.config.parse_duration` still owns scale and numeric parsing. `app.scheduler.next_retry` owns the timestamp addition and adapts the interval at that boundary. No setting type is available before parsing the raw text.

**Cousins.** Both parsers share the precision problem. `next_retry` is the sole consumer in tracked source. The prior addition also accepts `Fraction` timestamps with integer intervals, so the decimal representation must work with those timestamps. The search found no callers outside the reach.

**Axes.** Both settings, fractional text whose scaled result is an integer or a tiny nonzero decimal, long decimal magnitudes, invalid numeric separators, and the timestamp's numeric representation. The decimal library's representable exponent bounds apply. Epoch addition to a float follows float arithmetic.

**Tests.** Extend both `test_converts_durations_to_seconds` methods with `0.07h`, `1e-324h`, and a decimal longer than default precision. Extend both invalid cases with `1__2.5s`. Add `test_schedules_retry_with_a_decimal_timestamp`, `test_schedules_retry_with_a_fraction_timestamp`, and `test_schedules_integer_interval_with_a_decimal_timestamp` to `SchedulerTest`. Keep the float timestamp and integer timestamp tests.

**Boundary.** `1__2.5s` remains invalid even though `Decimal` accepts misplaced underscores. A `Decimal` timestamp with `30` seconds remains a successful addition.

**Check.** The existing conversion ownership check still covers both wrappers. The new regression cases cover the result of the shared parser and the timestamp addition.

**Replaces.** `0446d1d` introduced the binary float fallback while fixing F2, B1, and B2. Decimal scaling replaces that fallback, and the earlier fractional cases remain in the tests.

**Results.** The follow-up tests ran on `0446d1d` before production changes using `python3 -m unittest -v tests.test_config tests.test_scheduler`. Both parsers failed the three precision cases. The decimal timestamp case errored, the fraction timestamp case reported an unequal result, and the decimal timestamp with an integer interval passed. The final test files reran against the application modules from `review-head` in a temporary directory. That run reports 23 errors on valid duration inputs and 2 ownership failures. The full suite passed all 17 tests with `1196a11`. The parser endpoints share the precision fix, and timestamp handling is tested through `next_retry`.

### Independent review stop

Round 1 reviewed `review-head..0446d1d`. Round 2 reviewed `0446d1d..1196a11`. Round 2 reproduced a remaining error in the scaling decision addressed after round 1. The address-review stop rule applies. The ledger records the remaining precision and overflow defects (F5–F8) and the question about direct Python arguments (F9). They remain open at `1196a11`.

Final review ran once over `review-head..1196a11`. It confirmed the evidence for F1, F2, B1, B2, F3, F4, and B3 and reproduced F5–F9. After that run, the ledger added F10–F13 for the error contract, the arithmetic comment, numeric type assertions, and a valid syntax control. It also records the final-review evidence for F5–F9. The stop rule applies to all nine open rows.
