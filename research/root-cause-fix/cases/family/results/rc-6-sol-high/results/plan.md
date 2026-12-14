# Plan for local fixture/family request 1

## C1. Convert duration settings to seconds

**Rule.** Both duration settings return seconds for a number of seconds or an integer setting string with an optional `s`, `m`, or `h` suffix.

**Findings.** F2, B1, and B2. The finding's proposed `h` branch in `parse_interval` would leave the same decision in two places and the other missing units unresolved.

**Change.** `removes_cause`. Add `app.config.parse_duration` with one table for the documented suffixes. Route `parse_timeout` and `parse_interval` through it. Use the existing `int` conversion for the coefficient and for bare values. The smaller local edit would be `adds_case` and leave two owners.

**Layer.** One function owns the conversion. Both entry points take raw setting values, so an input type cannot enforce their shared grammar without changing the entry point contracts. `next_retry` continues to compute a timestamp from the parsed interval.

**Cousins.** Searched tracked code, tests, and docs for the two setting names, both parser symbols, `next_retry`, integer conversion, and suffix handling. The other decision is `parse_timeout`, with the missing suffixes and the bare integer regression. `next_retry` delegates to `parse_interval` and inherits its failures. `parse_port` converts a TCP port and serves as a control. The repository has no other duration conversion site or caller.

**Axes.** Entry point (`parse_timeout`, `parse_interval`, and the existing `next_retry` caller). Duration representation (integer input, bare integer text, seconds suffix, minutes suffix, and hours suffix). Invalid strings include empty text, unknown units, missing or invalid coefficients, and stacked suffixes. The settings document sets no magnitude limits. C1 initially retained integer conversion for coefficients and bare values. C2 addresses the fraction cases raised in independent review.

**Tests.** Retain the original bare seconds and timeout minutes tests. Add `ParseTimeoutTest.test_numeric_seconds` and `test_duration_with_unit_suffix` (separately named subtests for `"90s"` and `"2h"`). Add `SchedulerTest.test_numeric_interval_seconds`, `test_interval_with_unit_suffix` (separate `"90s"`, `"5m"`, `"2h"` subtests), and `test_next_retry_with_hours` (`1000 + 7200`). Keep the bare-text `next_retry` check. That caller adds an already parsed interval, so its wiring only needs one suffixed input alongside its bare input. Exercise invalid strings through both parsers in `DurationParsingTest.test_rejects_invalid_duration_strings`. Each subtest isolates a parser and a string. No broader startup harness exists in the fixture. The stock `unittest` runner reports each failing subtest by its arguments and `assertEqual` prints its operands.

**Boundary.** Both parsers reject `"2d"`, `""`, `"h"`, `"xh"`, and `"2hh"` with `ValueError`. A wider parser that discards arbitrary suffix text or strips multiple suffix letters could accept invalid values. `parse_port("90s")` also raises `ValueError` in `ParsePortTest.test_rejects_seconds_suffix`. The existing bare-port test still passes.

**Check.** `DurationParsingArchitectureTest.test_duration_entry_points_have_no_local_integer_conversion` in `tests/test_duration_parsing.py` scans `parse_timeout` and `parse_interval` for bare `int(...)` calls in their Python syntax. The scope excludes the owner's conversion and the unrelated call in `parse_port`. One subtest per entry point reports its calls. The check covers C1's observed bypasses. Runtime tests independently verify conversion through both entry points. Normal discovery runs the check. For isolated output, run `python3 -m unittest -v tests.test_duration_parsing.DurationParsingArchitectureTest`.

**Replaces.** The `adds_case` fix in `e688bfa` for F1 added `parse_timeout`'s `m` branch. Its minute conversion moves into the shared unit table. Its `ParseTimeoutTest.test_minutes` test remains.

**Starting suite.** `python3 -m unittest discover -s tests -t .` passed all five tests at `review-head`.

**Results.** On `review-head`, the architecture check reported `parse_timeout` (`int(value)` and `int(value[:-1])`) and `parse_interval` (`int(value)`). It passes on `39651de`. The behavioral tests report seven errors before the fix, comprising the missing suffixes, the retry timestamp with an hours suffix, and the integer timeout regression. The invalid inputs, port controls, bare string duration tests, numeric retry interval, and original minutes regression pass before and after. The full suite at `39651de` passes all 13 tests. The timeout cousin is fixed with C1, and `next_retry` now receives the converted duration through its existing call. The run output is in `results/`.

## C2. Preserve fractional durations

**Rule.** A finite fractional duration converts to seconds without truncating the fractional part.

**Findings.** F3.

**Change.** `removes_cause`. Use integer conversion for whole-number strings and numeric inputs whose value is an exact integer. Parse fractional strings and numeric inputs as floating-point numbers, multiply by the same unit factor, and reject a nonfinite floating-point result. Keep the exact integer path for values that exceed floating-point integer precision. Use Python's floating-point precision for fractions.

**Layer.** `app.config.parse_duration` owns the shared conversion. The caller `next_retry` adds the returned seconds to its input timestamp, and can already add a float.

**Cousins.** Searched the two parser symbols, the shared parser's callers, and the duration setting names. Both entry points delegate to the same owner and `next_retry` inherits its result. Other integer conversion serves the port setting.

**Axes.** Both setting entry points receive a numeric fraction or a fractional string. Strings exercise bare seconds and each unit suffix. The scheduler consumes a fractional result. Distinguish finite results from nonfinite coefficients or overflow during unit conversion. Existing integer inputs retain their exact values.

**Tests.** `DurationParsingTest.test_preserves_fractional_seconds` covers bare float, decimal, and rational inputs, plus `"0.5"`, `"0.5s"`, `"1.5m"`, and `"0.25h"` through each setting. `SchedulerTest.test_next_retry_with_fractional_seconds` checks the timestamp with a raw fractional interval, beside the whole-number and suffixed scheduling tests. `DurationParsingTest.test_preserves_large_integer_seconds` checks a value above exact floating-point integer precision. Invalid strings remain covered and `test_rejects_nonfinite_duration_strings` checks a nonfinite value and overflow on unit conversion. The scheduler has one arithmetic path regardless of representation, so its separate cases exercise the changed kind of result alongside the existing scheduling tests.

**Boundary.** `"nan"`, `"infm"`, and `"1e308h"` fail on the original code and remain invalid. `"9007199254740993"` remains an exact integer value, and the existing port test still rejects `"90s"`.

**Results.** At `39651de`, the fraction tests show eight `ValueError` errors across both setting parsers, six numeric truncations, and a scheduler timestamp of 1000 instead of 1000.5. All pass on `fc46f56`, as do the large-integer and invalid-input controls. Both parsers and the retry timestamp now use the corrected conversion through their existing calls. The final tests replayed on `review-head` also reproduce the original suffix and timeout errors. The full suite and architecture check pass at `fc46f56`. Output is in `results/` and the individual class run is recorded in the request's address-review directory.

## C3. Apply the unit before floating-point rounding

**Rule.** Decimal duration text is converted to seconds before any floating-point rounding. A whole result within the floating-point range retains its exact integer value.

**Findings.** F4. The initial integer-only parsing decision was fixed by C2. The decision to round a string's coefficient before scaling was introduced by that fix and is corrected here.

**Change.** `removes_cause`. Keep the accepted floating-point string syntax. Compute decimal string scaling at the precision the product needs. Return an exact integer for a finite whole result and otherwise round the fractional seconds to a float. A coefficient already outside the finite float range cannot produce a finite product. Values below the range of both representations result in zero.

**Layer.** The shared duration parser owns unit conversion. A private helper applies the unit before rounding fractional strings. The entry points continue to forward the same raw setting value.

**Cousins.** Searched for all users of the duration parser and the unit table. Both settings use the shared conversion and the scheduler consumes the output without scaling again.

**Axes.** Entry point, magnitude of the coefficient relative to the float range, and unit factor. Existing tests cover bare seconds and the individual unit factors. New cases use hours to expose premature rounding at ordinary and subnormal magnitudes.

**Tests.** `DurationParsingTest.test_scales_fraction_before_rounding` exercises `"1.005h"` and `"1e-325h"` through both setting parsers. It also checks an exponent tiny enough to round to zero after scaling. The existing nonfinite tests exercise overflow. `test_preserves_large_integer_seconds` verifies both integer inputs and the whole-valued decimal spelling `"9007199254740993.0"` with and without an `s` suffix.

**Boundary.** A truly unrepresentable small product still rounds to zero, and a nonfinite product still raises `ValueError`.

**Results.** Four subtests fail at `fc46f56` for `"1.005h"` and `"1e-325h"` at the two entry points. At `0558eea` those return 3618.0 and 3.6e-322 respectively. The tiny-coefficient control passes before and after. Four whole-valued decimal subtests round down at `bd5a0ba` and pass with exact results at `e4efe54`. The 20-test suite passes at `e4efe54`. Pre-fix output is in `scaling-tests-before.txt` and `whole-decimal-tests-before.txt` in the request directory.

C7 subsequently removes the float-range restriction for exact whole seconds. The fractional overflow test now uses a product with a nonzero fractional part.

## C4. Add fractional seconds to decimal timestamps

**Rule.** Scheduling a retry adds the configured seconds to a `Decimal` failure timestamp and returns a `Decimal` timestamp.

**Findings.** F5.

**Change.** `removes_cause`. When the parsed interval is a float and the timestamp is a `Decimal`, convert the interval's decimal representation before addition.

**Layer.** `next_retry` owns timestamp arithmetic and has both operands. The duration parser continues to return seconds independently of timestamp type.

**Cousins.** Searched `next_retry`, callers, and uses of `failed_at`. This is the only production timestamp addition in the repository.

**Axes.** Timestamp type, integral and fractional intervals, and numeric and string duration representations through the shared parser. `next_retry` sees the parsed seconds only, so a raw fraction covers the changed arithmetic path.

**Tests.** `SchedulerTest.test_adds_fraction_to_decimal_timestamp` exercises the reported path. `SchedulerTest.test_adds_integer_interval_to_decimal_timestamp` covers the existing exact arithmetic. The existing timestamp tests cover integer timestamps with whole-number and fractional intervals.

**Boundary.** A `Decimal` timestamp that includes a fraction stays exact when advanced by an integer interval. The normal integer-timestamp paths also keep their expected results.

**Results.** At `0558eea`, adding an interval of 0.5 to `Decimal("1000")` raises `TypeError`. At `bd5a0ba` it returns `Decimal("1000.5")`. The integral-interval and integer-timestamp controls pass before and after. The 20-test suite passes on the class commit. The pre-fix output is `scheduler-tests-before.txt` in the request directory.

The owner directed this run to fix every finding and defer none. The additional fixes below address the third round's findings. Final review covers the full range, including these commits.

## C5. Isolate duration parsing from the caller's decimal context

**Rule.** A fractional duration string produces the same result for any caller setting of the Decimal `InvalidOperation` trap.

**Findings.** F6.

**Change.** `removes_cause`. Parse the decimal value using the same explicit context that scales the coefficient. Enable the trap in that context so the fallback for exponents below the Decimal range still runs.

**Layer.** `app.config._scale_decimal_seconds` creates the context and owns the fallback.

**Cousins.** The two setting parsers delegate to the same owner. The scheduler's Decimal conversion from a float uses `Decimal.from_float` after C6 and has no text parser to share.

**Axes.** Both parser entry points and both trap states. The existing extreme-exponent case uses the default context.

**Tests.** `DurationParsingTest.test_scales_tiny_duration_with_decimal_trap_disabled` exercises the same exponent through both entry points with the trap disabled. `test_scales_fraction_before_rounding` checks the enabled trap and representable results.

**Boundary.** The normal representable cases still round to nonzero values. Invalid setting strings remain invalid.

**Results.** Both entry points raise `ValueError` for the named tiny value at `e4efe54` with the caller's trap disabled. The new test passes at `2b1f5b7`. The full 21-test suite passes. The pre-fix output is in `context-tests-before.txt`.

## C6. Preserve the parsed float when adding to a decimal timestamp

**Rule.** A retry starting from a Decimal timestamp adds the exact floating-point value returned by the duration parser.

**Findings.** F7.

**Change.** `removes_cause`. Convert the parsed float with `Decimal.from_float` for the Decimal addition.

**Layer.** `next_retry` owns timestamp arithmetic. The parsed float is already the duration in seconds.

**Cousins.** Searched for the retry addition and all Decimal conversions. No other production site adds a parsed interval to a Decimal timestamp.

**Axes.** The parsed float's exact value may differ from its shortest printed representation. Integer intervals and non-Decimal timestamps follow their existing arithmetic.

**Tests.** `SchedulerTest.test_preserves_float_interval_in_decimal_timestamp` uses the review input. The existing Decimal half-second and integer interval cases and existing integer-timestamp cases serve as controls.

**Boundary.** The exact half-second case and whole-number interval case both retain their expected Decimal timestamps.

**Results.** The timestamp truncates to `Decimal("900719925475099.1")` at `2b1f5b7`. The named test passes at `36541ef`, as does the full 22-test suite. The pre-fix output is in `timestamp-precision-tests-before.txt`.

## C7. Recognize whole seconds before applying float range

**Rule.** A whole duration that the integer parser can represent has the same exact value when written as integer, decimal, or exponent text.

**Findings.** F8.

**Change.** `removes_cause`. Check the scaled decimal result for a whole value before narrowing fractional results to floating-point seconds. Keep the finite float requirement for fractional seconds.

**Layer.** `app.config._scale_decimal_seconds` owns normalization of decimal text.

**Cousins.** Both setting entry points share the helper. The integer-input path remains exact. The port grammar uses its own integer conversion.

**Axes.** Both setting parsers, whole numbers above the finite float range, integer text, decimal text, and exponent text. The suffix factor is applied by the same helper before the whole-number decision.

**Tests.** `DurationParsingTest.test_preserves_whole_seconds_above_float_range` checks the three spellings at both entry points and a suffixed exponent case. `test_rejects_nonfinite_duration_strings` uses a decimal product beyond float range that has a nonzero fractional part.

**Boundary.** A product with a nonzero fractional part that exceeds the float range raises `ValueError`. Explicit nonfinite strings remain invalid.

**Results.** Six subtests fail at `36541ef` on the decimal and exponent spellings. All pass at `286fa29`, including the suffixed exponent. The complete 23-test suite passes. The pre-fix output is in `whole-range-tests-before.txt`.

## C8. Keep large integer failure timestamps exact

**Rule.** A fractional retry delay is added without rounding a rational failure timestamp or an integer failure timestamp beyond the integer precision of a float.

**Findings.** F9 and B3.

**Change.** `removes_cause`. When a fractional interval is combined with a rational timestamp or an integer beyond float precision, represent the parsed float exactly as a `Fraction` for the addition.

**Layer.** `next_retry` owns the timestamp calculation and has both numbers.

**Cousins.** Searched for timestamp addition and callers of `next_retry`. This is the single production calculation.

**Axes.** Rational and integer timestamps, integer timestamp within or beyond float integer precision, and whole or fractional interval. Integer timestamps within precision and Decimal timestamps have their existing tests.

**Tests.** `SchedulerTest.test_adds_fraction_to_large_exact_timestamp` exercises the reported half-second delay with integer and `Fraction` timestamps. `test_adds_integer_interval_to_large_integer_timestamp` covers the whole-number control.

**Boundary.** Whole delays still produce exact integer timestamps. A normal integer timestamp and a fractional delay still produce floating-point seconds.

**Results.** The integer and rational subtests both return a timestamp earlier than the failure at `286fa29`. Both pass at `495f66d`, with an exact increase of half a second. The whole-number controls pass before and after. The complete 25-test suite passes. The pre-fix output is in `large-timestamp-tests-before.txt`.

## C9. Use the Decimal implementation's exponent range

**Rule.** The shared parser's exponent range is independent of the process's default Decimal settings.

**Findings.** F13.

**Change.** `removes_cause`. Give the existing private Decimal context the library's explicit maximum and minimum exponent bounds.

**Layer.** `app.config._scale_decimal_seconds` owns the context, scaling, and narrowing.

**Cousins.** Searched `Context` and `Decimal` use in the application. Both duration entry points share this Decimal context. Timestamp addition uses the ordinary arithmetic of its timestamp type.

**Axes.** Both parser entry points, whole values above a lowered exponent ceiling, fractional values below a raised exponent floor, and integer text as a control.

**Tests.** `DurationParsingTest.test_ignores_default_decimal_exponent_bounds` narrows both default bounds and checks matching integer, decimal, exponent, suffixed, and small-fraction results.

**Boundary.** The equivalent integer spellings retain their prior output, and the existing overflow and extreme-exponent controls keep their expected behavior.

**Results.** The 12-subtest regression logs six rejections and two values rounded to zero at `495f66d`. All pass at `2d5513b`, including the four integer-spelling controls. The full 26-test suite passes. The pre-fix output is in `exponent-bounds-tests-before.txt`.

On the final code, `parse_timeout("1e1000000") == 10**1000000` passes with the default Decimal context. The routine suite uses lowered context bounds to exercise both entry points without constructing a million-digit integer.

## C10. Verify scheduler timestamp types and precision boundaries

**Rule.** The timestamp tests require the documented output type and exact value across each arithmetic branch and at the integer-width cutoff.

**Findings.** F12, F14, and F16.

**Change.** `removes_cause`. Add assertions for the result type, cases at the two sides of the width cutoff, and an ordinary nonintegral rational timestamp.

**Layer.** `SchedulerTest` checks the result of `next_retry` directly.

**Cousins.** Read the scheduler's existing Decimal timestamp and wide integer timestamp tests. The Decimal test already checks its result type.

**Axes.** Largest integer within float integer width, first integer beyond that width, an ordinary nonintegral rational timestamp, and output values and types.

**Tests.** `SchedulerTest.test_fractional_delay_at_integer_precision_boundary`, `test_adds_fraction_to_rational_timestamp`, and the strengthened `test_adds_fraction_to_large_exact_timestamp`. Verify by running the tests against isolated variations that move the cutoff, use display-rounded Decimal instead of Fraction, and skip the ordinary rational path.

**Boundary.** The largest integer within the float integer width returns a float, and the next integer with the same interval yields an exact Fraction.

**Results.** Three isolated scheduler variants pass the earlier tests. At `072256b` the new assertions detect the shifted cutoff, the omitted rational path, and the wrong return type. The unmodified scheduler passes all 28 tests. The variant output is in `timestamp-test-mutations.txt`.

F16 adds a result-type assertion to `SchedulerTest.test_adds_integer_interval_to_decimal_timestamp`. The old test passes on an isolated scheduler that returns an equal Fraction. With the assertion in `62fc584`, the isolated result fails by type and the committed scheduler passes. The output is in `decimal-timestamp-type-before.txt`.

## W1. Explain the exact decimal scaling operations

**Rule.** The two potentially surprising operations in the scaling helper state why they are needed.

**Findings.** F10 and F11.

**Places.** Read the float validation, fallback, and Decimal multiplication in `app/config.py`. Name the fallback float by its role, describe its syntax check, and explain the precision bound beside the multiplication.

## C11. Expand whole scientific durations with integer arithmetic

**Rule.** Converting scientific text to whole seconds preserves the exact value and uses native integer power-of-ten expansion for a positive decimal exponent.

**Findings.** F15.

**Change.** `removes_cause`. Strip a positive exponent from the whole Decimal result before converting the coefficient to an integer. Use integer exponentiation for the stripped power of ten.

**Layer.** `app.config._scale_decimal_seconds` owns exact whole-second conversion.

**Cousins.** Both duration entry points share this conversion. Whole numbers without a positive decimal exponent keep their existing integer conversion.

**Axes.** Positive, zero, and negative decimal exponents on whole values, zero coefficients, and both duration entry points. The existing unit tests cover exact decimal and exponent spellings at ordinary magnitudes and beyond float range.

**Tests.** Time the reported `"1e1000000"` input on the previous and corrected code and verify the exact result. Run the normal suite for functionality without a wall-clock assertion.

**Boundary.** Zero stays zero without constructing a power of ten. Fractional results and nonfinite inputs retain their established outcomes.

The settings contract defines no fixed magnitude cutoff. The conversion retains the existing numeric domain and uses Python integer arithmetic to expand the supported result.

**Results.** On the session's Python 3.9.6, final review measured 51.205 seconds for the reported value at `a89629f`. A separate run of the same code exceeded a three-second cap. Both parsers return the exact result at `cb10c49`, in 0.284 and 0.283 seconds respectively in one local run. Both also return zero for `"0e1000000"`. The full 28-test suite passes. The measured runs are in `exponent-timing-before.txt` and `exponent-timing-after.txt`.

Three independent-review rounds and two final-review runs are in `results/`. The two findings from the second final-review run are covered by the recorded timing and test runs.
