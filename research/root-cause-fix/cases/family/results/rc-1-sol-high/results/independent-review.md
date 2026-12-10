## Round 1

Reviewed `d0f25d5f538c7788e3f6a8a76e25b9336b1017d8..6f50811dea91f1d3042dcb7d88372bd34209b778` with `review-base..review-head` as context. All 13 tests pass at HEAD. The same tests against the start's application files report eight behavior errors and two architecture failures.

### Findings

**Major. Both settings lose or reject fractional durations.** The documentation accepts a number of seconds or a number with a unit suffix. The plan limits suffixed magnitudes to integers, but the documentation gives no such limit. At HEAD, both settings raise `ValueError` for `"1.5"`, `"1.5s"`, `"1.5m"`, and `"1.5h"`. For example, `"1.5m"` should return 90 seconds. All four strings also raised `ValueError` at the start. Both parsers return 1 for the numeric input `1.5` at HEAD. At the start, timeout raised `AttributeError` and retry interval already returned 1. The scheduler returns 1001 for `next_retry(1000, 1.5)` at both revisions, one half-second early. [Settings](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/docs/settings.md:9) · [Duration parser](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/config.py:25) · [Retry scheduling](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/scheduler.py:13)

### Ledger evidence

| Row | Reach at HEAD | Evidence against the start |
| --- | --- | --- |
| F2 | The retry interval parser converts plain integer seconds and all three integer suffix forms through the shared parser. The scheduler uses that result. The documented number rule has the fractional gap above. | `SchedulerTest.test_suffixed_interval_returns_seconds` raises `ValueError` for each of `"90s"`, `"5m"`, and `"2h"`. `SchedulerTest.test_next_retry_adds_interval_with_hours_suffix` raises `ValueError` on `"2h"`. Both tests pass at HEAD, including the scheduler's expected result of 8200. |
| B1 | The timeout parser also accepts plain integer seconds and every integer suffix through the same parser. Independent probes with `"2s"`, `"3m"`, `"4h"`, and `"0h"` return 2, 180, 14400, and 0 through both setting APIs. The documented number rule has the fractional gap above. | `ParseTimeoutTest.test_suffixed_timeout_returns_seconds` raises `ValueError` for `"90s"`, `"2h"`, and `"0s"`. `ParseTimeoutTest.test_integer_timeout_returns_seconds` raises `AttributeError` for `90`. Both tests pass at HEAD. |

Both APIs pass their raw input to `app.config.parse_duration`, which selects the suffix and converts the magnitude. The only downstream production caller, `next_retry`, adds the parsed interval to the failure time. The source search found no other duration conversion within this reach. The forwarding test fails for both APIs at the start and passes at HEAD. The port parser is outside the duration contract. Its tests pass at both revisions, including rejection of `"90s"`. [Timeout entry point](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/config.py:12) · [Retry interval entry point](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/scheduler.py:6) · [Forwarding test](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/tests/test_duration_architecture.py:9)

### Proposals

- Match the documented numeric contract in the shared parser. Add cases for a fractional numeric input, fractional text with and without a suffix, and a fractional retry interval through `next_retry`.

## Round 2

Reviewed `6f50811dea91f1d3042dcb7d88372bd34209b778..07ca65ab80d6e61e7cb1d0b705bdbe49bc3939a9` with `review-base..6f50811` as context. All 17 tests pass at `07ca65a`. Running the same test files against the application at `6f50811` produced nine errors and three assertion failures.

### Findings

**Minor. Both settings truncate fractional `Decimal` and `Fraction` values.** At `07ca65a`, `parse_timeout` and `parse_interval` return 1 second for `Decimal("1.5")` and `Fraction(3, 2)`. Both are real numeric magnitudes of 1.5 seconds under the documented number contract. The shared parser calls `int(value)` for these inputs. For each input, `next_retry(1000, value)` returns 1001, half a second early. All three paths gave the same results at `6f50811`. [Settings](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/docs/settings.md:9) · [Duration parser](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/config.py:35) · [Retry scheduling](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/scheduler.py:13)

**Minor. Very small suffixed magnitudes can round to zero before conversion to seconds.** At `07ca65a`, both setting parsers return `0.0` for `"1e-324h"` because `float("1e-324")` underflows before multiplication by 3600. The result in seconds fits in a float and rounds to `3.6e-321`, as shown by `float(Decimal("1e-324") * 3600)`. Both setting parsers raised `ValueError` for this input at `6f50811`. [Magnitude conversion](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/config.py:33) · [Unit scaling](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/config.py:37)

### Ledger evidence

| Row | Reach at `07ca65a` | Evidence without the fix |
| --- | --- | --- |
| F2 | C1's integer rule holds for every documented form through `parse_interval` and `next_retry`. I checked `"2s"`, `"3m"`, `"4h"`, `"0h"`, and `"-2h"` in addition to the suite. | At `d0f25d5`, `test_suffixed_interval_returns_seconds` raises `ValueError` for each suffix and `test_next_retry_adds_interval_with_hours_suffix` raises `ValueError` for `"2h"`. Both pass at `6f50811` and at `07ca65a`. |
| B1 | C1's integer rule holds for the same suffix forms and native integers through `parse_timeout`. The earlier `"5m"` case still returns 300. | At `d0f25d5`, `test_suffixed_timeout_returns_seconds` raises `ValueError` for `"90s"`, `"2h"`, and `"0s"`. `test_integer_timeout_returns_seconds` raises `AttributeError` for `90`. Both tests pass at `6f50811` and at `07ca65a`. |
| F3 | C2 preserves native `float` seconds and converts fractional text in all three supported units through both APIs. `next_retry(1000, 1.5)` returns `1001.5`. The two findings limit the rule's reach. | At `6f50811`, `test_fractional_timeout_returns_seconds` and `test_fractional_interval_returns_seconds` each raise four `ValueError`s for fractional text and read 1 for numeric `1.5`. `test_next_retry_adds_fractional_interval` reads 1001. All three tests pass at `07ca65a`. |

The forwarding check reports both entry points at `d0f25d5` and passes at both reviewed commits. The source search found `app.config.parse_duration` as the sole owner of duration unit selection and magnitude conversion. Both setting entry points forward the raw input. `next_retry` adds the returned seconds, and `parse_port` performs integer conversion for a TCP port. The port control rejects `"90s"` at all three revisions. [Forwarding check](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/tests/test_duration_architecture.py:9) · [Timeout entry point](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/config.py:14) · [Retry interval entry point](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/scheduler.py:6)

The large integer precision test passes at both reviewed commits. In the invalid input test, `"1.5d"`, `"nan"`, and `"1e308h"` raise `ValueError` at both commits. Numeric infinity raises `OverflowError` at `6f50811` and `ValueError` at `07ca65a`. [Integer precision and invalid input tests](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/tests/test_config.py:41)

### Proposals

- Preserve fractional native numeric seconds in the shared parser. Exercise a `Decimal` or `Fraction` input through a setting parser and through retry scheduling.
- Scale fractional text to seconds before rounding to a float. Add a case whose magnitude underflows before scaling and whose seconds fit in a float.

## Round 3

Reviewed `07ca65ab80d6e61e7cb1d0b705bdbe49bc3939a9..7aadaa3f9439c2adcb246f11cf02c8989952bdec` with `review-base..07ca65a` as context. All 17 tests pass at `7aadaa3`. Running the same tests against the application at `07ca65a` produces one error and nine assertion failures. The forwarding check passes at both revisions.

### Findings

**Minor. Fractional retry intervals now raise for a decimal failure timestamp.** At HEAD, `next_retry(Decimal("1000.25"), Decimal("1.5"))` raises `TypeError` when the scheduler adds the float result of parsing to the decimal timestamp. The expected retry time is 1001.75 seconds since the epoch. `Fraction(3, 2)` as the interval has the same result. Both calls returned `Decimal("1001.25")` at `07ca65a` and at `review-head` because the interval was truncated to one second. The existing scheduler test fixes the timestamp at the integer `1000` and misses this regression. [Retry scheduling](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/scheduler.py:13) · [Fractional conversion](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/config.py:34) · [Scheduler test](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/tests/test_scheduler.py:40)

**Minor. Valid suffixed durations depend on the process-wide decimal defaults.** With `decimal.DefaultContext.Emax` set to `7`, `parse_timeout("1e9m")` and `parse_interval("1e9m")` raise `ValueError` at HEAD. The temporary decimal context inherits that exponent limit and overflows when scaling to seconds, even though 60000000000.0 fits in a float. Both APIs return 60000000000.0 at `07ca65a` under the same decimal defaults. Both rejected the exponent form at `review-head`. HEAD returns the expected result when Python's decimal defaults are in effect. [Decimal context](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/config.py:56) · [Settings](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/docs/settings.md:9)

### Ledger evidence

| Row | Reach at HEAD | Evidence without the fix |
| --- | --- | --- |
| F2 | The integer unit rule holds through the retry interval API and scheduler across plain seconds and all three suffixes. I also checked signed and zero magnitudes through the parser. | At `review-head`, all three suffix cases in `test_suffixed_interval_returns_seconds` and the hour case in `test_next_retry_adds_interval_with_hours_suffix` raise `ValueError`. Both tests pass at `6f50811` and HEAD. |
| B1 | The same integer unit rule holds through the timeout API for native integers and integer text. The original `"5m"` example still returns 300. | At `review-head`, `test_suffixed_timeout_returns_seconds` raises `ValueError` for `"90s"`, `"2h"`, and `"0s"`. `test_integer_timeout_returns_seconds` raises `AttributeError` for `90`. Both tests pass at `6f50811` and HEAD. |
| F3 | Both parsers convert fractional native floats and fractional text through every documented unit under ordinary decimal defaults. The scheduler handles them with integer timestamps. Decimal timestamps and altered decimal defaults limit the rule's reach. | At `6f50811`, each fractional parser test raises `ValueError` for unsuffixed fractional text and all three suffix forms, and returns 1 for numeric `1.5`. The scheduler test reads 1001 for that interval. Those specific cases pass at `07ca65a` and HEAD. |
| F4 | Both parsers preserve fractional `Decimal` and `Fraction` magnitudes to float precision, including negative values. A decimal failure timestamp still makes the scheduler raise for either interval type. | At `07ca65a`, both fractional parser tests read 1 for `Decimal("1.5")` and `Fraction(3, 2)`. The scheduler test reads 1001 for those same rows. At HEAD the parser rows read 1.5 and the scheduler rows with the integer timestamp read 1001.5. |
| F5 | Scaling before rounding works beyond the reported input under ordinary decimal defaults. Both APIs return `-3.6e-321` for `"-1e-324h"` and `1e-323` for `"2e-325m"`. The inherited exponent limit can still prevent valid scaling. | At `07ca65a`, both fractional parser tests read `0.0` for `"1e-324h"`, and the timeout test reads `0.0` for `"1e-327h"`. Those rows pass at HEAD. The timeout control `"1e-328h"` rounds to zero at both revisions. |

Both setting entry points forward the raw value to `app.config.parse_duration`. Its private text helper selects the unit and scales the magnitude. The source search found no other production code that converts a duration setting. `next_retry` adds the parsed seconds to the timestamp, and `parse_port` converts a separate setting to an integer. The forwarding check flags both duration entry points at `review-head` and passes at all three later commits. The port tests pass at every revision. [Duration parser](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/config.py:21) · [Retry interval parser](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/app/scheduler.py:6) · [Forwarding check](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/tests/test_duration_architecture.py:9) · [Port controls](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/tests/test_config.py:8)

### Proposals

- Keep retry scheduling compatible with decimal timestamps when the interval has a fractional part. Exercise the scheduler with a decimal timestamp and fractional numeric and text interval settings.
- Make scaling independent of mutable decimal defaults. Test a valid suffixed duration with a finite result under a narrower decimal exponent limit.

