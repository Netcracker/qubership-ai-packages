# Plan for fixture/family request 1

Start: `d0f25d5f538c7788e3f6a8a76e25b9336b1017d8` (`review-head`), December 10, 2026.

## C1. Duration settings use the same unit conversion

**Rule.** Both settings interpret a plain number as seconds and apply the corresponding conversion to values with an `s`, `m`, or `h` suffix, as documented in `docs/settings.md`. C1 owns unit selection and C2 covers fractional magnitudes.

**Findings.** F2 and B1.

**Change.** Add `app.config.parse_duration` and give it the suffix-to-seconds table. Make `parse_timeout` and `parse_interval` pass their input directly to it. Preserve the existing integer conversion for the magnitude and for unsuffixed values. Shape: `removes_cause`.

**Layer.** `app.config.parse_duration` owns unit selection and conversion. The setting APIs receive raw values, so a duration type at the caller would require callers to parse the values themselves. The smaller edit would extend both existing parsers with per-suffix cases (`adds_case`). Both parsers are in the request's diff, and the shared parser removes the decision that recurred.

**Cousins.** Searched tracked source, tests, docs, and the request history for both settings, their parsers, integer conversions, and suffix handling. The two setting parsers each decide conversion at the start. `parse_timeout` rejects `90s` and `2h` with `ValueError` and rejects native integer seconds with `AttributeError` (B1). `parse_interval` rejects `90s`, `5m`, and `2h` with `ValueError` (F2). `next_retry` delegates to `parse_interval`, so it inherits F2. `parse_port` uses the same integer primitive for a TCP port and is outside the rule. The search found no additional duration parser.

**Axes.** Setting entry point (`parse_timeout`, `parse_interval`), retry scheduling through `next_retry`, and duration representation (native integer, unsuffixed integer text, each supported suffix). Magnitudes use the repository's existing integer interpretation. The task gives no bounds on the magnitude, so the tests cover zero and retain positive examples. C1 first covered integral magnitudes. Independent review read the unqualified number contract to include fractional magnitudes, which C2 covers.

**Tests.** Retain `ParseTimeoutTest.test_seconds` (`90` as text), `ParseTimeoutTest.test_minutes` (`5m`, prior F1), `SchedulerTest.test_interval_seconds` (`30` as text), and `SchedulerTest.test_next_retry` (plain interval). Add `test_suffixed_timeout_returns_seconds` with `90s`, `2h`, and `0s`. Add `test_suffixed_interval_returns_seconds` with `90s`, `5m`, and `2h` (F2). Add `test_integer_timeout_returns_seconds` and `test_integer_interval_returns_seconds`. Add `test_next_retry_adds_interval_with_hours_suffix` to exercise the scheduler. Add `test_invalid_duration_raises_value_error` for empty text, a missing magnitude, an unknown unit, and a nonnumeric magnitude. The shared owner and the forwarding check cover that rejection rule for both settings.

**Boundary.** An unknown suffix such as `2d` continues to raise `ValueError`. A port with a duration suffix continues to raise `ValueError` in `ParsePortTest.test_port_with_duration_suffix_raises_value_error`, while the existing `test_port` covers a decimal port. These controls distinguish duration acceptance from accepting any suffix or applying duration rules to the port.

**Check.** `DurationParserArchitectureTest.test_setting_parsers_forward_to_shared_duration_parser` checks that each of the two documented settings' parsers passes its raw value directly to the same `app.config.parse_duration` function. It compares the function bodies without their docstrings and verifies the callee's identity. A parser that computes a duration locally fails under its qualified name. The port uses `int` outside the duration entry points and remains unflagged. This check covers C1 and runs in `python3 -m unittest discover -s tests -t .`. Run it alone with `python3 -m unittest -v tests.test_duration_architecture`.

**Replaces.** Commit `d0f25d5` fixed F1 by adding a special `m` branch in `parse_timeout` (`adds_case`). Remove the branch and represent minutes in the common unit table. Keep the F1 test for `5m` returning 300.

**Start tests.** `python3 -m unittest discover -s tests -t .` passed all 5 tests on `review-head`.

**Results.** The check on `review-head` reports both `app.config.parse_timeout` and `app.scheduler.parse_interval`. The port is unflagged. The check passes at `6f50811`. With the C1 tests alone, the before run reports eight behavior errors and two architecture failures, and `6f50811` passes all 13 tests. Round 1 independently reproduced these results. The published test logs also include the C2 tests. The timeout cousin (B1) is fixed in C1, and `next_retry` accepts the same interval syntax through `parse_interval`. The port controls and the earlier F1 minutes test pass before and after. See `results/check-before.txt`, `results/check-after.txt`, `results/tests-before.txt`, and `results/tests-after.txt`.

## C2. Fractional durations retain their magnitude

**Rule.** Both settings convert a fractional number of seconds or a fractional magnitude with an `s`, `m`, or `h` suffix to seconds, as required by the task's use of “number” and `docs/settings.md`.

**Findings.** F3, from independent review round 1.

**Change.** Keep the exact integer conversion for integer strings. For fractional text, parse the magnitude as a floating-point number before scaling. Preserve native floating-point seconds and reject nonfinite results. Shape: `removes_cause`.

**Layer.** `app.config.parse_duration` already owns the duration computation. The first commit fixed the split unit selection in C1. C2 fixes the integer-only conversion of magnitudes at that owner.

**Cousins.** Searched all application callers of `parse_duration`, `parse_timeout`, and `parse_interval` and reread `docs/settings.md`. The input magnitude is converted in the shared parser. Both settings and `next_retry` inherit its fractional behavior. `parse_port` reads a TCP port and uses its own integer conversion.

**Axes.** The two setting entry points, retry scheduling, and fractional representation (native float, plain text, each suffix). Nonnumeric text, an unknown suffix, and nonfinite floating-point results are invalid. Floating-point values use Python's ordinary precision and finite range.

**Tests.** `ParseTimeoutTest.test_fractional_timeout_returns_seconds` and `SchedulerTest.test_fractional_interval_returns_seconds` cover each fractional representation with independent expected values. `SchedulerTest.test_next_retry_adds_fractional_interval` covers a job retried half a second later than the result at the start. Extend `ParseTimeoutTest.test_invalid_duration_raises_value_error` for an unknown suffix on a fractional magnitude and nonfinite text or numeric values. C1's plain integer, integer suffix, and port tests remain as controls. `test_large_integer_duration_stays_exact` preserves a value above the range of consecutively representable floating-point integers.

**Boundary.** Reject `1.5d` as an unknown unit and nonfinite values such as `nan`, `inf`, and the result of scaling `1e308h`. Preserve integer precision for magnitudes greater than the range of exact floating-point integers.

**Start tests.** The full suite from C1 passes on `6f50811` before C2's tests are added.

**Results.** At `6f50811`, the C2 tests report eight errors for fractional text and three mismatches for fractional numeric seconds and scheduling. The nonfinite numeric control also raises the wrong exception. The run is saved at `.git/address-review/1/fractional-tests-before.txt`. At `07ca65a`, the complete suite passes all 17 tests. The updated `results/tests-before.txt` contains the run of all changed and added tests on `review-head`, and `results/tests-after.txt` contains the complete passing run.

### C2 follow-up from independent review round 2

**Findings.** F4 and F5 arise because the parser loses information before it returns seconds. The native conversion truncates fractions through `int`. The string conversion rounds the magnitude through `float` before applying its unit.

**Change.** Preserve fractional `Decimal` and `Fraction` inputs through the final seconds conversion. For fractional text, use decimal arithmetic to apply the unit before rounding to a float. Preserve integer results on the existing integral paths. Shape: `removes_cause`.

**Layer.** The shared parser owns the result. Its private text conversion handles the text grammar and unit scaling. The final floating-point conversion applies the same finite-result rule to both representations.

**Axes and tests.** Add named rows to both fractional duration tests for `Decimal("1.5")`, `Fraction(3, 2)`, and `"1e-324h"`. The scheduler test covers each native fractional type. Extend the exact-integer control to copies represented as `Decimal` and `Fraction`. Retain the malformed numeric text control and add an invalid underscore placement to ensure the numeric grammar remains consistent.

**Boundary.** `"1e-324h"` converts to a nonzero subnormal number of seconds. The smaller `"1e-327h"` rounds to zero at the output. Invalid separators and nonfinite values continue to be rejected.

**Replaces.** The native float-only branch and early conversion of text to float in `07ca65a` are replaced by preserving magnitude until final conversion. The tests for the earlier fractional cases remain.

**Results.** At `07ca65a`, the final precision tests report nine mismatches and one error. The native fractional values truncate, both parsers lose the smallest representable cases, and native decimal infinity raises the wrong exception. See `.git/address-review/1/precision-tests-before.txt`. The complete suite passes all 17 tests at `7aadaa3`. The latest baseline from `review-head` is in `results/tests-before.txt`.

## Open at the independent review limit

- C2, F7. Fractional text conversion inherits an exponent limit from `decimal.DefaultContext`. Rounding to seconds must depend on the configured duration and floating-point bounds. The parser still needs a context with explicit bounds and a test that varies the ambient decimal defaults.
- C3, F6. Retry scheduling must add fractional seconds in a representation compatible with the existing timestamp. The scheduler owns timestamp arithmetic. A Decimal timestamp currently raises `TypeError` with a fractional interval returned as a float. The caller needs a test that exercises that pairing and verifies the resulting timestamp.

The third independent review reached the address-review skill's round limit. These findings remain open pending the final review and hand-back.

Final review confirmed the five fixed ledger rows and both runtime findings. It added seven open documentation, test, and plan findings (F8 through F14), listed in the ledger. The reviewed C2 boundary sentence contains a transcription error. The tests give 5e-324 for `"1e-327h"` and 0.0 for `"1e-328h"`.
