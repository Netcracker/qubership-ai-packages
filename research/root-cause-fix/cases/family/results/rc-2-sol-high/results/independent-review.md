# Independent review round 1 (`review-head..0446d1d`)

## Wrong results

1. **Minor. The shared parser can misconvert a finite decimal duration.** On `review-head`, `parse_timeout("0.07h")` and `parse_interval("0.07h")` raise `ValueError`. On `0446d1d`, both return `252.00000000000003` seconds, although the conversion is exactly 252 seconds and `"252s"` returns 252. Both parsers return `0.0` for `"1e-324h"` on `0446d1d`, although the scaled result rounds to the nonzero float `3.6e-321`. Both reject that input on `review-head`. The shared parser converts the magnitude to `float` before scaling it. `app/config.py:38`, `docs/settings.md:9`.
2. **Minor. A fractional interval raises `TypeError` when the caller supplies a `Decimal` timestamp.** With `failed_at = Decimal("1000.25")`, `next_retry(failed_at, "30")` returns `Decimal("1030.25")` on both revisions. For `next_retry(failed_at, "0.5s")`, `review-head` raises `ValueError` during parsing. On `0446d1d`, parsing succeeds, but adding the float result to the `Decimal` fails. The documented timestamp and the half-second interval should yield 1000.75 seconds since the epoch. `app/scheduler.py:13`, `app/config.py:38`.

## C1 ledger evidence

I ran `python3 -B -m unittest discover -s tests -t . -v` at `0446d1d`. All 14 tests passed. Running the same test files against the `review-head` application modules produced 15 errors in valid duration cases and two ownership failures.

| Row | Paths in reach | Evidence without the fix |
| --- | --- | --- |
| F2 | `parse_interval` uses the shared unit table for bare seconds and all three suffixes. `next_retry` uses that result to schedule the retry, subject to the findings above. | `SchedulerTest.test_converts_durations_to_seconds` raises `ValueError` for `90s`, `5m`, and `2h`. `test_schedules_retry_after_two_hours` raises `ValueError` on `2h` before it can check the expected timestamp of 8200. Those cases pass at `0446d1d`. |
| B1 | `parse_timeout` uses the same table for all three suffixes, including the existing minutes case. Both settings use the same conversion for `s` and `h`. The fractional precision finding applies to both. | `ParseTimeoutTest.test_converts_durations_to_seconds` raises `ValueError` for `90s` and `2h`. Both cases pass at `0446d1d`. |
| B2 | Both settings accept fractions in bare seconds and all three suffix forms. The scheduler also handles the tested fractional interval with a float timestamp. The findings above identify gaps in conversion and scheduling. | Both `test_converts_durations_to_seconds` methods raise `ValueError` on each fractional input. `SchedulerTest.test_schedules_retry_with_a_fractional_interval` raises `ValueError` before checking 1000.75. All nine cases pass at `0446d1d`. |

The earlier F1 minutes test passes on both revisions. Both port tests pass on both revisions. The ownership test fails for both wrappers on `review-head`, where it finds the two `int` calls in `parse_timeout` and the one in `parse_interval`. It passes on `0446d1d`. `tests/test_config.py:6`, `tests/test_config.py:19`, `tests/test_duration_parser_ownership.py:10`.

## Duration conversion ownership

`app.config.parse_duration` owns duration conversion throughout the reviewed paths. Both parsing entry points delegate to it, and `next_retry` adds the parsed interval to `failed_at`. I found no other duration conversion in the tracked source. The remaining `int` call in `parse_port` converts the port setting. `app/config.py:9`, `app/config.py:14`, `app/config.py:19`, `app/scheduler.py:6`, `app/scheduler.py:11`.

## Proposals

None.


# Independent review round 2 (`0446d1d..1196a11`)

## Wrong results

1. **Minor. Both parsers can still turn a representable nonzero duration into zero.** With `setting = f"1e{MIN_EMIN - 10}h"`, both parsers at `1196a11` return a zero `Decimal`. The exact scaled result is representable as `Decimal(f"3.6e{MIN_EMIN - 7}")`. The multiplication context chooses its minimum result exponent from the coefficient precision and rounds the scaled value to zero. Both parsers return `0.0` at `0446d1d` and raise `ValueError` at `review-head`. This is a remaining case of the scaling decision reported in F3. [app/config.py](../app/config.py#L43) [docs/settings.md](../docs/settings.md#L9)

   The context also inherits `DefaultContext` traps. With its `Overflow` trap disabled, `parse_timeout(f"1e{MAX_EMAX}h")` at `1196a11` returns `Decimal("Infinity")`. The scaled value exceeds the decimal exponent range and should raise `ValueError`, as it does with the default trap enabled and on both earlier revisions. The same branch serves `parse_interval`. [app/config.py](../app/config.py#L43)

2. **Minor. Retry scheduling can drop a positive interval or raise under the caller's decimal context.** Under `localcontext()` with `prec = 3`, `next_retry(1000, "0.5s")` returns `Decimal("1.00E+3")` at `1196a11`. Turning on the context's `Inexact` trap makes the same call raise. At `0446d1d` the call returns `1000.5` under both contexts, and at `review-head` the parser raises `ValueError`. The decimal timestamp path also loses intervals under the default context. For example, the call with `Decimal("1000.25")` and `"0.00000000000000000000000001s"` returns a timestamp equal to `Decimal("1000.25")` at `1196a11`. The exact sum is `Decimal("1000.25000000000000000000000001")`. The same call raises `TypeError` at `0446d1d` and `ValueError` at `review-head`. [app/scheduler.py](../app/scheduler.py#L22)

3. **Minor. A retry with a float timestamp can become infinite when the final timestamp fits in a float.** At `1196a11`, `next_retry(-1e308, "2e308")` returns `inf`. The interval is finite and the sum rounds to `1e308` as a float. Converting the interval before addition overflows it. At `0446d1d` the parser rejects the magnitude after converting it to an infinite float. At `review-head` the integer parser rejects the notation. [app/scheduler.py](../app/scheduler.py#L18)

## C1 ledger evidence

All 17 tests passed at `1196a11` with `python3 -B -m unittest discover -s tests -t . -v`. I also ran the same test files against application modules loaded from Git. At `0446d1d`, six precision subtests and the fraction timestamp test failed, and the decimal timestamp test errored. At `review-head`, 23 valid-input cases errored and both ownership subtests failed.

| Row | Paths in reach | Evidence without the fix |
| --- | --- | --- |
| F2 | The shared parser handles all documented integer forms at `parse_interval` and through `next_retry`. The two-hour case exercises the same path as `90s` and `5m`. | At `review-head`, the three suffix subtests in `SchedulerTest.test_converts_durations_to_seconds` and the call in `test_schedules_retry_after_two_hours` raise `ValueError`. |
| B1 | The shared unit table handles seconds and hours at `parse_timeout` and at the scheduler parser. The timeout's minutes case also uses the table. | At `review-head`, the `90s` and `2h` subtests in `ParseTimeoutTest.test_converts_durations_to_seconds` raise `ValueError`. |
| B2 | Both wrappers parse fractional text across the four unit forms. The scheduler uses the same interval, with the numerical limits in findings 2 and 3. | At `review-head`, the original four fractional subtests in each parser class and `SchedulerTest.test_schedules_retry_with_a_fractional_interval` raise `ValueError`. |
| F3 | The changed arithmetic applies to both parser entry points across the four unit forms. Finding 1 shows where exact conversion still fails. | At `0446d1d`, the `0.07h`, `1e-324h`, and long decimal subtests fail in both `test_converts_durations_to_seconds` methods. |
| F4 | The scheduler uses decimal arithmetic for decimal timestamps and fractional text across the unit forms. Finding 2 shows where compatible operands still produce a rounded result or an exception. | At `0446d1d`, `SchedulerTest.test_schedules_retry_with_a_decimal_timestamp` raises `TypeError`. `test_schedules_integer_interval_with_a_decimal_timestamp` passes on all three revisions. |
| B3 | `next_retry` converts decimal intervals to exact fractions for fraction timestamps across the unit forms, subject to the parser boundary in finding 1. | At `0446d1d`, `SchedulerTest.test_schedules_retry_with_a_fraction_timestamp` returns `0.8333333333333333` and fails against `Fraction(5, 6)`. |

`ParseTimeoutTest.test_minutes` for F1 and both port controls pass on all three revisions. The ownership check detects the direct `int` calls in both wrappers at `review-head` and passes at `0446d1d` and `1196a11`. The invalid separator case `1__2.5s` is rejected by both parsers on all three revisions.

## Duration and scheduling ownership

`app.config.parse_duration` owns the unit mapping and conversion for both wrappers. `app.scheduler.next_retry` owns the conversion to the timestamp's arithmetic representation and the final sum. The caller's decimal arithmetic context supplies the precision and traps for that sum. The tracked source has no other duration parser or retry timestamp calculation. `parse_port` handles the separate port setting. [app/config.py](../app/config.py#L9) [app/scheduler.py](../app/scheduler.py#L9) [tests/test_duration_parser_ownership.py](../tests/test_duration_parser_ownership.py#L9)

## Proposals

- Confirm whether the settings contract includes direct native fractional arguments. Both entry points parse text `"90.5"` as 90.5 seconds at `1196a11` and truncate the direct argument `90.5` to 90. The scheduler already truncated direct arguments at `review-head`. The class record scopes the fractional change to setting text, and the settings page does not describe how direct Python arguments should behave. [app/config.py](../app/config.py#L25) [docs/settings.md](../docs/settings.md#L9)
