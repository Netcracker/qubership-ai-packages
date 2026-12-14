# Round 1

Reviewed `e688bfa6d2b8b15d06a9c9d584c28fe6049886bd..39651ded3dde8d7a57978b5526102722fd974113` with `review-base..review-head` as request context.

## Wrong results

- **Major. Fractional durations are truncated or rejected.** The task and the settings reference accept a number of seconds or a number with a unit suffix. At `39651de`, both `parse_timeout(0.5)` and `parse_interval(0.5)` return `0` seconds. `next_retry(1000, 0.5)` returns `1000` instead of `1000.5`, so the positive delay becomes an immediate retry. At `e688bfa`, the numeric timeout raised `AttributeError`, the numeric interval returned `0`, and the retry returned `1000`. Both revisions raise `ValueError` in both settings for `"0.5"` and `"1.5m"`, which specify `0.5` and `90` seconds. The shared parser's integer conversions cause both results. `app/config.py:25–26`, `app/scheduler.py:13`, `docs/settings.md:9–10`.

## Fixed ledger rows

C1's conversion holds across both setting entry points and the retry caller for whole-number inputs. Both settings use the same suffix table and multiplier for the full integer-string partition, including the documented bare value and all three suffixes. The unqualified numeric-seconds clause still fails for fractions. The recorded string clause covers integer strings. The task and settings reference also say a number with a suffix.

| Row | Reach | Evidence without the fix |
| --- | --- | --- |
| F2 | The scheduler delegates to the shared parser for integer strings with any documented suffix, and `next_retry` uses the parsed result. | Every suffix subtest in `SchedulerTest.test_interval_with_unit_suffix` and `SchedulerTest.test_next_retry_with_hours` raises `ValueError` at `e688bfa`. All pass at `39651de`. |
| B1 | The timeout entry point uses the same table for all documented suffixes and integer coefficients. | Both cases of `ParseTimeoutTest.test_duration_with_unit_suffix` raise `ValueError` at `e688bfa` and pass at `39651de`. The original minutes test passes at both revisions. |
| B2 | The shared parser reaches integer conversion directly for whole-number numeric values through either entry point. The fractional limit is recorded above. | `ParseTimeoutTest.test_numeric_seconds` raises `AttributeError` at `e688bfa` and passes at `39651de`. The numeric interval test passes at both revisions. |

I ran the 13 committed tests against both revisions. The starting code produced seven behavioral errors and two failing architecture subtests. All 13 tests passed at `39651de`. The invalid strings and port control passed at both revisions. The architecture check found local `int` calls in both setting parsers at `e688bfa` and passed at `39651de`.

## Ownership

`app.config.parse_duration` owns the conversion at `39651de`. The two setting parsers delegate to it, and the retry caller adds the parsed interval to the failure timestamp. I found no duration conversion elsewhere in the request's reach. `app/config.py:11–26`, `app/scheduler.py:6–13`.

## Proposals

None.

## Round 2

Reviewed `39651de..fc46f56` with `review-base..review-head` and the first fix as context. I replayed the current 17-test suite against the application source from each of the three heads. At `e688bfa` it reported six failed assertions and 21 errors. At `39651de` it reported seven failed assertions and eight errors. All 17 tests passed at `fc46f56`.

### Wrong results

- **Major. The shared parser rounds a fractional coefficient before converting its units.** At `fc46f56`, both setting entry points return `3617.9999999999995` for `"1.005h"`, though 3618 seconds is exactly representable as a float. Both also return `0.0` for `"1e-325h"` or its ordinary decimal spelling, `"0." + "0" * 324 + "1h"`. Converting the exact seconds to a float yields `3.6e-322`. The zero result removes the delay entirely even within the float precision named by C2. The same early rounding loses one second for the whole-valued number `"9007199254740993.0"`, which yields `9007199254740992.0`. Both setting entry points raised `ValueError` on these strings at `39651de` and `e688bfa`. The wrong results occur in the fractional-conversion decision addressed in C2. [app/config.py:33](../app/config.py#L33) · [app/config.py:41](../app/config.py#L41)
- **Major. The retry scheduler raises on a decimal timestamp and a fractional interval.** At `fc46f56`, `next_retry(Decimal("1000"), 0.5)` raises `TypeError` because the new interval result is a float and Python cannot add it to a `Decimal`. The timestamp is documented as seconds since the epoch. Both `39651de` and `e688bfa` returned `Decimal("1000")` on this input because they truncated the interval. The corrected timestamp is `Decimal("1000.5")`. A decimal timestamp with a whole interval still works at `fc46f56`. [app/scheduler.py:11](../app/scheduler.py#L11) · [app/scheduler.py:13](../app/scheduler.py#L13)

### Fixed ledger rows

| Row | Reach at `fc46f56` | Replay without its fix |
| --- | --- | --- |
| F2 | C1's unit rule for integer settings holds across both parsers and the retry caller. It covers `s`, `m`, and `h`, bare integer text, and bare integers. | At `e688bfa`, all three subtests in `SchedulerTest.test_interval_with_unit_suffix` and `test_next_retry_with_hours` raise `ValueError`. All pass at `39651de` and `fc46f56`. |
| B1 | The same shared rule covers both missing timeout suffixes and retains the existing minutes conversion. | At `e688bfa`, both new subtests in `ParseTimeoutTest.test_duration_with_unit_suffix` raise `ValueError`. They pass at both later heads. The original minutes test passes at all three. |
| B2 | The same shared rule accepts bare integer seconds in both setting entry points and in the retry caller. | At `e688bfa`, `ParseTimeoutTest.test_numeric_seconds` raises `AttributeError`. It passes at both later heads. The bare numeric interval test passes at all three. |
| F3 | The shared conversion fixes the reported numeric and string cases in both setting entry points and gives the correct timestamp with an integer starting timestamp. It fails C2 across the full reach on the string rounding and decimal timestamp cases above. | At `39651de`, `DurationParsingTest.test_preserves_fractional_seconds` reports six truncations and eight `ValueError` errors. `SchedulerTest.test_next_retry_with_fractional_seconds` reports `1000 != 1000.5`. Both tests pass at `fc46f56`. The C2 controls for exact integer inputs and the named invalid strings pass at both heads. |

The C1 architecture check also fails at `e688bfa` on both parser entry points and passes at both later heads. Its scope covers the direct local `int` calls observed before C1.

### Ownership

`app.config.parse_duration` is the sole production owner of the grammar, unit scaling, and interval result representation. `parse_timeout` and `parse_interval` both delegate. `next_retry` adds the parsed result to the timestamp and has no independent parsing or scaling decision. Its addition is where the decimal timestamp crash occurs. `parse_port` performs a separate integer conversion for the port setting. [app/config.py:9](../app/config.py#L9) · [app/config.py:14](../app/config.py#L14) · [app/scheduler.py:6](../app/scheduler.py#L6)

### Proposals

None.


## Round 3

Reviewed `fc46f56d7c86cc4f6042d61b1809bf56fc875790..e4efe540fae18852b8bb0e40146b653ac4bc9d15` with `review-base..review-head` and the earlier fixes as context. `python3 -B -m unittest discover -s tests -t . -v` passed all 20 tests at `e4efe54`. I also replayed the 20 tests from that head against the application code at each earlier revision. The replay reported 7 failures and 31 errors at `e688bfa`, 8 failures and 18 errors at `39651de`, 8 failures and 1 error at `fc46f56`, 4 failures and 1 error at `0558eea`, and 4 failures at `bd5a0ba`. Those counts include individual subtests.

### Wrong results

- **Minor. A decimal retry timestamp loses precision when the parsed interval is already exact.** At `e4efe54`, `next_retry(Decimal("1000"), "900719925474099.125s")` returns `Decimal("900719925475099.1")`. The configured result is `Decimal("900719925475099.125")`. `Decimal.from_float(parse_interval("900719925474099.125s"))` confirms that the parsed interval is exact. Its shortest round-trippable string ends in `.1`, and `Decimal(str(interval))` uses that string's value for addition. A raw `Decimal("900719925474099.125")` interval gives the same result. At `fc46f56` and `0558eea`, the scheduler raised `TypeError` for both inputs. At `e688bfa`, the string raised `ValueError` and the numeric input returned `Decimal("900719925475099")`. The loss in the second conversion is in C4. [app/scheduler.py:19](../app/scheduler.py#L19) · [app/scheduler.py:21](../app/scheduler.py#L21)
- **Minor. The scaling control depends on the caller's decimal traps.** At `e4efe54`, in a `decimal.localcontext()` with `context.traps[InvalidOperation] = False`, both parsers raise `ValueError` for `"1e-99999999999999999999999999h"`. This is C3's named control, whose result is zero seconds. Without the trap, `Decimal(value)` returns NaN and execution skips the fallback that handles an exponent outside the Decimal range. Both parsers return zero with the default traps at the current head. At `fc46f56`, they returned `0.0` regardless of the trap. At `e688bfa`, the integer parsers rejected the exponent form regardless of the trap. [app/config.py:43](../app/config.py#L43) · [app/config.py:54](../app/config.py#L54) · [tests/test_duration_parsing.py:46](../tests/test_duration_parsing.py#L46)
- **Minor. Whole seconds outside the float range depend on their spelling.** With `seconds = 10**309`, both parsers at `e4efe54` accept `str(seconds)` and return the exact number. They reject `f"{seconds}.0"` and `"1e309"` with `ValueError`. The same results occurred at `fc46f56` and `e688bfa`. The decimal conversion still makes acceptance depend on float range before deciding whether the exact result is integral. C3's updated rule names that range for retaining whole-valued decimal text. The settings reference gives a number of seconds as the domain and states no magnitude limit. [app/config.py:34](../app/config.py#L34) · [app/config.py:50](../app/config.py#L50) · [app/config.py:63](../app/config.py#L63) · [docs/settings.md:9](../docs/settings.md#L9)
- **Minor. A positive fractional delay can schedule a retry before an integer failure timestamp.** At `e4efe54`, `next_retry(9007199254740993, 0.5)` returns `9007199254740992.0`. The exact sum is `9007199254740993.5`, which rounds to `9007199254740994.0` as a float. Python rounds the timestamp when it combines the integer with the float interval. This C2 scheduling case also fails at `fc46f56`. At `e688bfa` and `39651de`, the scheduler truncated the interval and returned the original timestamp. [app/scheduler.py:22](../app/scheduler.py#L22)

### Fixed ledger rows

| Row | Reach at `e4efe54` | Replay without its fix |
| --- | --- | --- |
| F2 | C1's whole-number suffix conversion holds for seconds, minutes, and hours in both settings. The retry caller consumes the same seconds. | All three `SchedulerTest.test_interval_with_unit_suffix` subtests and `test_next_retry_with_hours` raise `ValueError` at `e688bfa`. They pass at `39651de` and the current head. |
| B1 | C1's same unit table covers all timeout suffixes. Bare seconds and the earlier minutes behavior also work. | Both `ParseTimeoutTest.test_duration_with_unit_suffix` subtests raise `ValueError` at `e688bfa`. They pass at `39651de` and the current head. `test_minutes` passes on all three. |
| B2 | Whole-number numeric inputs go straight to seconds in both settings and reach scheduling through the shared parser. | `ParseTimeoutTest.test_numeric_seconds` raises `AttributeError` at `e688bfa` and passes at `39651de` and the current head. The numeric interval control passes on all three. |
| F3 | Both parsers preserve the tested numeric and text fractions and share the conversion for all suffixes. The scheduler still has precision failures on decimal and integer timestamps as described above. | `DurationParsingTest.test_preserves_fractional_seconds` reports six truncations and eight `ValueError` subtests at `39651de`. `SchedulerTest.test_next_retry_with_fractional_seconds` gives `1000` for `1000.5`. Both pass at `fc46f56` and the current head. |
| F4 | C3 fixes the reported scaling and whole-valued decimal inputs at both parsers. The same path gives the exact whole results `9007199254740993` for `"150119987579016.55m"` and `9007199254741005` for `"2501999792983.6125h"`. The tiny-input path fails in a decimal context without the invalid-operation trap. The handling of whole values above float range depends on spelling. | `DurationParsingTest.test_scales_fraction_before_rounding` has four failing subtests at `fc46f56` and passes at `0558eea` and the current head. The four whole-valued decimal subtests in `test_preserves_large_integer_seconds` round down at `bd5a0ba` and pass at the current head. The tiny-input control with default traps passes at `fc46f56` and the current head. |
| F5 | C4 fixes the mixed-type exception for the reported input and returns a `Decimal` for either whole or fractional parsed intervals. The precision finding above means the addition rule fails on some settings. | `SchedulerTest.test_adds_fraction_to_decimal_timestamp` raises `TypeError` at `0558eea` and passes at `bd5a0ba` and the current head. The whole-number interval control passes at all three. |

The C1 architecture check flags direct `int` conversion in both entry points at `e688bfa` and passes at `39651de` and the current head. The unrelated port control passes at all three.

### Ownership

`parse_duration` and its private helper own the grammar, unit table, and representation of parsed seconds. `parse_timeout` and `parse_interval` delegate to that owner. `next_retry` owns the timestamp arithmetic, including adapting parsed seconds for a decimal timestamp. I found no other production conversion or timestamp-addition site in the reach. [app/config.py:7](../app/config.py#L7) · [app/config.py:20](../app/config.py#L20) · [app/config.py:48](../app/config.py#L48) · [app/scheduler.py:8](../app/scheduler.py#L8) · [app/scheduler.py:13](../app/scheduler.py#L13)

### Proposals

None.
