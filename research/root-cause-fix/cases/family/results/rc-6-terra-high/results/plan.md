# Plan

## C1: duration conversion

**Rule.** Each duration setting converts a number of seconds or a number with an `s`, `m`, or `h` suffix to seconds.
**Findings.** F2, B1.
**Change.** Route both entry points through a shared duration parser with a unit multiplier table; replace the minutes branch with the general conversion. Shape: `removes_cause`.
**Layer.** A shared parser owns conversion; a type cannot constrain strings supplied as settings.
**Cousins.** Searched `app`, `tests`, and `docs` for the parsers, `int`, and `endswith`. Both parsers are in reach and decide the property; `next_retry` calls the interval parser. `parse_port` also uses `int` but parses a port, not a duration. No other duration conversion found.
**Axes.** Entry point: timeout, retry interval, scheduler caller. Unit: bare seconds, s, m, h. Invalid strings remain rejected. Integer signs, zero, and fractional numbers are covered.
**Tests.** Both parsers: bare, s, m, h, zero, negative, fractional, and invalid strings; scheduler: a suffixed interval. Existing minutes regression remains. Each changed outcome is exercised on the start version; the port test is the control.
**Boundary.** `parse_port("8080")` remains 8080; unsupported suffix `d` remains rejected.
**Check.** An AST test requires the two duration entry points to return the shared parser result while permitting port conversion. It finds both present bypasses and runs under unittest discovery. Covers C1.
**Replaces.** The `m` branch added in 01de9db becomes part of the shared unit table; its test remains.

**Results.** `results/check-before.txt` flags both entry points; `results/check-after.txt` passes. Both cousins use the shared converter. `results/tests-before.txt` shows the changed outcomes failing on the start code; the full suite passes after the fix.

## C2: finite durations

**Rule.** Duration conversion rejects non-finite numbers and results that overflow the floating-point representation.
**Findings.** F3, F7.
**Change.** Validate the converted floating-point result before returning it; retain integer conversion for exact large integers. Shape: `removes_cause`.
**Layer.** The shared duration parser owns conversion and is the only location producing these values.
**Cousins.** Both settings and `next_retry` use the shared parser; no independent conversion remains in the searched application.
**Axes.** Entry point: both parsers and scheduler. Input: NaN, positive and negative infinity, overflow, finite decimal, integer.
**Tests.** Exact large integer through both parsers in `test_settings_convert_duration_to_seconds`; `test_settings_reject_nonfinite_durations` covers both parsers and all non-finite partitions; `test_next_retry_rejects_nonfinite_interval` covers the scheduler. Existing duration cases cover finite decimals and integers.
**Boundary.** Finite fractional durations remain accepted.

## C3: ownership check

**Rule.** Each duration entry point delegates conversion of its value to the shared duration parser.
**Findings.** F4, F6.
**Change.** Require each entry point's return expression to call the shared parser with its value. Shape: `removes_cause`.
**Layer.** The ownership test examines the two public entry points; no production behavior changes.
**Cousins.** Both entry points are covered; `parse_port` is outside the duration rule.
**Axes.** Entry point: timeout and retry interval; body: delegation, constant, or independent conversion.
**Tests.** Run the check on the original code and on the fixed code, and mutate each entry point to return a constant to demonstrate detection.
**Boundary.** The port parser's direct integer conversion is not flagged.

**Results.** The check fails on each original entry point and each constant-return mutation; it passes on the fix, with the port control unchanged.

## C4: retry timestamp overflow

**Rule.** The scheduler rejects retry times that cannot be represented as finite results.
**Findings.** F5.
**Change.** Validate the sum and translate arithmetic overflow to ValueError. Shape: `removes_cause`.
**Layer.** `next_retry` owns the timestamp addition; the duration parser cannot validate the sum without the timestamp.
**Cousins.** Searched the application for retry calculations; `next_retry` is the only one.
**Axes.** Finite sum, floating overflow, integer-to-float overflow.
**Tests.** Scheduler tests cover each axis; existing tests cover ordinary integer timestamps.
**Boundary.** A large finite sum remains accepted.

**Results.** `results/retry-overflow-before.txt` records both overflow failures at 631ce04; the tests pass after a1de3a2.

**Open after round 3.** F8: the scheduler does not validate non-finite Decimal results or translate Decimal overflow. F9: the ownership check does not verify the binding of `parse_duration`. These need further work after the skill's three-round stop.
