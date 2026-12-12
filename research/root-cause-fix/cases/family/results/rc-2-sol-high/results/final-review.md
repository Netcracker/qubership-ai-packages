# Final review, run 1 (`review-head..1196a11`)

The task covers both duration settings. A bare number or an `s` suffix gives seconds, `m` gives minutes, and `h` gives hours. This review covers commits `0446d1d` and `1196a11`, the conversion and scheduling rules in the work plan, and all 12 ledger rows. This is the first report using the final-review form. `docs/settings.md:9`, `.git/address-review/1/plan.md:9`, `.git/address-review/1/plan.md:35`

## 1. Comments consistent with the code and with each other

- **Substantive — Invalid text lacks a documented failure outcome.** The new `parse_duration` docstring describes the accepted text and result types but leaves callers to infer what to catch for an unsupported unit, malformed magnitude, or non-finite value. Document `ValueError` for invalid setting text and state the finite magnitude and result requirements in the contract as the exponent handling is fixed. The wrappers can refer to the shared contract. `app/config.py:19`, `app/config.py:39`, `app/config.py:52`, `pythondoc-authoring` §§4, 6, 8
- **Substantive — The precision expression leaves its bound unexplained.** A maintainer reading `len(magnitude.as_tuple().digits) + len(str(multiplier))` needs to know what those digit counts bound and whether that in turn bounds the exponent range. Explain the coefficient-width requirement where the arithmetic implements it, in the same change that fixes F5. `app/config.py:46`, `pythondoc-authoring` §4, *Inline comment*

The unchanged docstrings of `parse_timeout`, `parse_interval`, and `next_retry` still describe the units and purpose of their results. The added underscore comment explains why this call site uses Python's numeric syntax check before constructing a `Decimal`. The added names and comments use established terms such as duration, unit, decimal, and retry interval. `app/config.py:15`, `app/config.py:39`, `app/scheduler.py:10`, `app/scheduler.py:15`, `docs/settings.md:6`, `english-developer-style` §§4, 4a

## 2. Claimed cases covered

| Claim | Named test and input |
| --- | --- |
| Bare integer seconds for both settings | `ParseTimeoutTest.test_seconds` (`90`) and `SchedulerTest.test_interval_seconds` (`30`). |
| Integer seconds, minutes, and hours for `timeout` | `ParseTimeoutTest.test_converts_durations_to_seconds` (`90s`, `2h`) and `ParseTimeoutTest.test_minutes` (`5m`). |
| Integer seconds, minutes, and hours for `retry_interval` | `SchedulerTest.test_converts_durations_to_seconds` (`90s`, `5m`, `2h`). |
| Fractional text in all four forms for both settings | `ParseTimeoutTest.test_converts_durations_to_seconds` and `SchedulerTest.test_converts_durations_to_seconds` (`0.5`, `1.5s`, `1.5m`, `0.25h`). |
| Preserve exact scaling, a tiny nonzero duration, and a coefficient longer than the default decimal precision | Both `test_converts_durations_to_seconds` methods (`0.07h`, `1e-324h`, `0.12345678901234567890123456789s`). See item 3 for the limits of this evidence. |
| Preserve an existing direct integer call to `parse_interval` | `SchedulerTest.test_accepts_integer_seconds` (`30` as a Python integer). |
| Reject invalid duration text and leave port parsing independent | `ParseTimeoutTest.test_rejects_invalid_durations`, `SchedulerTest.test_rejects_invalid_intervals`, `ParsePortTest.test_port`, and `ParsePortTest.test_rejects_duration_suffix`. |
| Schedule integer and fractional intervals | `SchedulerTest.test_next_retry` and `test_schedules_retry_after_two_hours` use integer timestamps. `test_schedules_retry_with_a_fractional_interval` uses a float timestamp. `test_schedules_retry_with_a_decimal_timestamp` and `test_schedules_retry_with_a_fraction_timestamp` use the named timestamp types. `test_schedules_integer_interval_with_a_decimal_timestamp` covers the preserved combination. |
| Keep direct integer conversion out of the duration wrappers | `DurationParserOwnershipTest.test_duration_parsers_leave_integer_conversion_to_the_shared_parser`, with a subtest for each wrapper. |
| Integer text yields `int` and decimal text yields `Decimal` | The conversion and compatibility tests compare numeric values, with no test asserting both return types. See the finding below. |

- **Substantive — The documented parser return types lack direct assertions.** The `parse_duration` docstring promises `int` for integer text and `Decimal` for decimal text. The tests would accept `Decimal("90")` in place of `90` and `0.5` in place of `Decimal("0.5")` because those operands compare equal. Add return type assertions for representative integer and decimal cases in both setting entry points, including a decimal magnitude that scales to a whole number. `app/config.py:23`, `tests/test_config.py:23`, `tests/test_scheduler.py:15`, `test-authoring` §§4, 5
- **Substantive — F9 is open and the new native argument behavior needs a scope decision.** Both parsers return `Decimal("90.5")` for setting text and return `90` for the direct Python argument `90.5`. `parse_interval` already truncated that argument on `review-head`. `parse_timeout` previously called `value.endswith("m")` before integer conversion and therefore rejected a direct `90.5` or `90` with `AttributeError`. The shared parser newly accepts these inputs at the timeout entry point. Decide which native inputs each entry point accepts. Restore the earlier behavior where the expansion is unintended, or claim and test the new contract where it is intended. `app/config.py:14`, `app/config.py:25`, `app/scheduler.py:9`, `docs/settings.md:9`, `.git/address-review/1/address-ledger.md:18`, `results/independent-review.md:62`, `test-authoring` §4

There are no added user-facing commands or quoted error messages in the range. The existing test command in `README.md` uses the same discovery arguments as the recorded green run. `README.md:3`, `.git/address-review/1/plan.md:55`

## 3. Boundaries, partitions, and the negative control

The rules cover scaling both settings by the stated unit, preserving finite decimal magnitudes during scaling, and adding the parsed interval to the failure timestamp. The relevant axes are the entry point, unit notation, integer or fractional magnitude, numeric grammar, decimal precision and exponent, and the timestamp type and arithmetic context. Both invalid-text tests check each case independently: an unknown unit (`2d`), an empty setting (`""`), an absent magnitude with a unit (`m`), a malformed magnitude (`1xs`), non-finite input (`NaN`, `infs`), and misplaced separators (`1__2.5s`). Existing numeric text, the previously supported timeout minutes, an integer retry interval with a `Decimal` timestamp, and the two port cases all stay green on the relevant baseline. The settings page sets no service-level range. The change touches numeric conversion and timestamp calculation, and the tracked code contains no waiting mechanism or enclosing timeout for this work. `.git/address-review/1/plan.md:19`, `.git/address-review/1/plan.md:45`, `tests/test_config.py:38`, `tests/test_scheduler.py:31`, `results/tests-before.txt:1`, `.git/address-review/1/follow-up-before.txt:1`

- **Substantive — Valid separators lack a control.** Both invalid-input tests reject `1__2.5s`, but the suite would also pass if the parser rejected every value containing an underscore. The previous parsing functions accepted well-formed separators in integer settings through `int`. Test preserved inputs such as `parse_timeout("1_000m")` and `parse_interval("1_000")`, and test the valid decimal counterpart `1_000.5s` through the separator check. `app/config.py:34`, `app/config.py:39`, `tests/test_config.py:39`, `tests/test_scheduler.py:32`, `test-authoring` §4
- **Substantive — F5 remains open at the lower decimal exponent boundary.** Both parsers return zero for `f"1e{MIN_EMIN - 10}h"`, although `Decimal(f"3.6e{MIN_EMIN - 7}")` represents the exact nonzero result. The context's minimum result exponent depends on its coefficient precision. Preserve the exact product when it is representable and add the reproduced case to both parser boundaries. `app/config.py:43`, `.git/address-review/1/address-ledger.md:14`, `results/independent-review.md:33`, `test-authoring` §4
- **Substantive — F6 remains open at the upper decimal exponent boundary.** For `f"1e{MAX_EMAX}h"`, both wrappers return `Decimal("Infinity")` with `DefaultContext.traps[Overflow]` off and raise `ValueError` with it on. Reject the overflowing result in both contexts. Test the largest hour-magnitude exponent that fits for a coefficient of `1` (`MAX_EMAX - 3`) and the next one (`MAX_EMAX - 2`), and retain the reproduced overflow case. `app/config.py:45`, `.git/address-review/1/address-ledger.md:15`, `results/independent-review.md:35`, `test-authoring` §4
- **Substantive — F7 remains open for fractional additions under decimal contexts.** `next_retry(1000, "0.5s")` returns `1000` at precision 3 and raises `Inexact` with that trap enabled. With the default context, adding `"0.00000000000000000000000001s"` to `Decimal("1000.25")` loses the interval. Preserve the exact sum for these integer and decimal timestamp cases and test both trap settings for the low-precision case. `app/scheduler.py:22`, `.git/address-review/1/address-ledger.md:16`, `results/independent-review.md:37`, `test-authoring` §4
- **Substantive — F8 remains open at the float conversion boundary.** `next_retry(-1e308, "2e308")` returns `inf` when the interval is converted before addition. The finite sum rounds to `1e308` in float arithmetic. Keep the interval representable through addition and test that finite result. `app/scheduler.py:18`, `.git/address-review/1/address-ledger.md:17`, `results/independent-review.md:39`, `test-authoring` §4

## 3a. Level, placement, and the environment

None. The behavioral tests exercise the setting and scheduling functions in process beside their existing unit tests. The separate source ownership check covers both modules without duplicating a behavioral fixture. All tests are discoverable with the repository's `unittest` command and require only the checked-out source and Python standard library. `README.md:3`, `tests/test_config.py:16`, `tests/test_scheduler.py:8`, `tests/test_duration_parser_ownership.py:9`, `results/tests-after.txt:3`

## 4. Names by content

None. Test names describe the setting or timestamp behavior, parameterized cases identify the setting text or parser, and the ownership diagnostic's source line locates the call it reports. `tests/test_config.py:23`, `tests/test_scheduler.py:15`, `tests/test_duration_parser_ownership.py:10`

## 5. The failure report

None. The equality assertions print actual and expected operands, scheduling messages identify the call and input, and the exception cases identify the setting or call. The author logs show both the numeric operands and the fully qualified parser subtests where they fail. `tests/test_config.py:35`, `tests/test_scheduler.py:40`, `tests/test_duration_parser_ownership.py:21`, `.git/address-review/1/follow-up-before.txt:27`, `results/check-before.txt:6`, `test-authoring` §7

## 6. What the writer says it verified

The stated `review-head` run used the final test files against that revision's application modules and recorded 23 errors on valid inputs and two ownership failures. The isolated ownership check located two `int` calls in `parse_timeout` and one in `parse_interval`. Both port controls passed before and after. At `0446d1d`, the six precision subtests and the `Fraction` timestamp test failed and the `Decimal` timestamp test errored. The integer-interval `Decimal` control passed. All 17 tests passed at `1196a11`. This review used the author's test runs for the regressions and separately reproduced the open examples with direct calls. `results/tests-before.txt:285`, `results/check-before.txt:6`, `results/check-after.txt:1`, `.git/address-review/1/follow-up-before.txt:1`, `results/tests-after.txt:1`

## 7. Siblings of the change

None beyond the open defects in items 2 and 3. `parse_duration` has two production callers, `parse_timeout` and `parse_interval`. The common scaling and overflow defects affect both. `next_retry` is the sole production caller of `parse_interval` and owns the timestamp addition, where F7 and F8 occur. The remaining callers are the tests in item 2, with four callers of `parse_timeout`, four of `parse_interval`, and six of `next_retry`. `parse_port` converts the distinct TCP port setting. The docs name both settings and all existing units. `app/config.py:9`, `app/config.py:14`, `app/scheduler.py:9`, `app/scheduler.py:14`, `docs/settings.md:3`

## Ledger evidence

| Row | Does the evidence support the ledger entry? |
| --- | --- |
| F1 | Yes. `6dfce87` added the `5m` test and that test passed on `review-head` and the final revision. `results/tests-before.txt:3`, `tests/test_config.py:20`, `results/tests-after.txt:1` |
| F2 | Yes. The three retry suffix subtests and two-hour scheduling test errored on `review-head`. They passed at `0446d1d` and `1196a11`. `results/tests-before.txt:107`, `results/tests-before.txt:207`, `results/independent-review.md:14`, `results/tests-after.txt:1` |
| B1 | Yes. The `90s` and `2h` timeout subtests errored on `review-head` and passed after sharing the unit table. `results/tests-before.txt:17`, `results/independent-review.md:15`, `results/tests-after.txt:1` |
| B2 | Yes for the named fractional forms and retry assertion. All four fractional inputs on each wrapper and the float timestamp test errored on `review-head` and passed after the fix. The remaining numerical cases are recorded as F5–F8. `results/tests-before.txt:37`, `results/tests-before.txt:137`, `results/tests-before.txt:243`, `results/independent-review.md:16`, `results/tests-after.txt:1` |
| F3 | Yes for the named precision regressions. Both wrappers failed the precision cases at `0446d1d` and passed them at `1196a11`. F5 establishes a further defect in the same scaling rule. `.git/address-review/1/follow-up-before.txt:27`, `results/tests-after.txt:1`, `results/independent-review.md:33` |
| F4 | Yes for the named `Decimal` case. The fractional interval errored at `0446d1d` and passed at `1196a11`. The integer interval control passed on both. F7 covers the remaining context behavior. `.git/address-review/1/follow-up-before.txt:10`, `.git/address-review/1/follow-up-before.txt:17`, `results/tests-after.txt:1` |
| B3 | Yes. The `Fraction(1, 3)` timestamp test failed with `0.8333333333333333` at `0446d1d` and passed against `Fraction(5, 6)` at `1196a11`. `.git/address-review/1/follow-up-before.txt:75`, `tests/test_scheduler.py:55`, `results/tests-after.txt:1` |
| F5 | Yes, open and substantive. Both wrappers reproduced zero for the representable nonzero result. See item 3. `results/independent-review.md:33` |
| F6 | Yes, open and substantive. Both wrappers reproduced infinity with the default overflow trap off and `ValueError` with it on. See item 3. `results/independent-review.md:35` |
| F7 | Yes, open and substantive. Direct calls reproduced both low-precision outcomes and the lost interval under the default context. See item 3. `results/independent-review.md:37` |
| F8 | Yes, open and substantive. The direct call returned `inf` for the finite timestamp case. See item 3. `results/independent-review.md:39` |
| F9 | Yes, open and substantive as a contract decision. The native and text results reproduce, and the settings page describes no direct Python calling convention. See item 2. `docs/settings.md:9`, `results/independent-review.md:62` |

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Invalid text lacks a documented failure outcome | Substantive | `app/config.py:19` | 1 |
| The precision expression leaves its bound unexplained | Substantive | `app/config.py:46` | 1 |
| The documented parser return types lack direct assertions | Substantive | `tests/test_config.py:23`, `tests/test_scheduler.py:15` | 2 |
| F9. Native argument behavior needs a scope decision | Substantive | `.git/address-review/1/address-ledger.md:18`, `app/config.py:25` | 2 |
| Valid numeric separators lack a control | Substantive | `tests/test_config.py:39`, `tests/test_scheduler.py:32` | 3 |
| F5. Decimal scaling returns zero for a representable nonzero result | Substantive | `.git/address-review/1/address-ledger.md:14`, `app/config.py:43` | 3 |
| F6. Overflow can return infinity with the default trap off | Substantive | `.git/address-review/1/address-ledger.md:15`, `app/config.py:45` | 3 |
| F7. Timestamp addition drops the interval or raises under decimal contexts | Substantive | `.git/address-review/1/address-ledger.md:16`, `app/scheduler.py:22` | 3 |
| F8. Conversion to float overflows before a finite timestamp can be computed | Substantive | `.git/address-review/1/address-ledger.md:17`, `app/scheduler.py:18` | 3 |

The comment-drift script only parses JVM languages, so I checked the Python comments against the diff directly. `sb callers` supplied the call sites. The semantic search could not download its model, so I searched the tracked text for the two settings and their conversion paths.
