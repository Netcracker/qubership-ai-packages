# Plan

## C1: duration conversion

**Rule.** Both duration settings convert a number of seconds or a number suffixed with `s`, `m`, or `h` to seconds.
**Findings.** F2, B1, F3, F5.
**Change.** Route both parsers through one duration conversion function with a unit multiplier table; removes_cause.
**Layer.** One shared owner in app.config; a type cannot constrain strings supplied by settings. Both callers are in changed files.
**Cousins.** Searched app and tests for duration, timeout, interval, int and callers: parse_timeout and parse_interval are the two conversions; next_retry calls parse_interval. parse_port converts a different property.
**Axes.** Setting: timeout and retry interval; suffix: absent, s, m, h; values: zero, positive integers, and fractions; path: direct parsers and next_retry. Invalid suffix and empty numeric part remain rejected.
**Tests.** Table of documented examples and fractional forms through both parsers, zero, invalid strings, and next_retry with hours. Existing minute and seconds tests stay.
**Boundary.** parse_port still parses a plain port; an unknown suffix must not be accepted.
**Check.** Architecture test scans the two setting parsers for direct `int` calls; parse_port is the control. It covers C1 and runs in unittest discovery. It catches the two existing independent conversion decisions; a new form of bypass would require extending it.
**Replaces.** The minute-specific branch in de2b933 (review F1) is replaced by the shared unit table; its test remains.
**Results.** The check flagged both parsers before the fix and passes afterward; parse_port remained unflagged. The behavioral tests fail on the starting revision and the suite passes after the fix. Both duration parsers were fixed; next_retry reaches the shared owner through parse_interval. Outputs are in results/check-before.txt, results/check-after.txt, results/tests-before.txt, and results/tests-after.txt.

**Round 1 extension.** The shared owner will accept fractional numeric strings, preserving integer conversion for integer strings; removes_cause. The same tests cover each suffix and no suffix for both settings, including fractional seconds. No additional conversion sites were found by independent review.
**Round 1 results.** At review-head, fractional inputs raise ValueError in both parsers; after 797a26b, both parsers pass the fractional cases and the complete suite passes. See results/tests-before.txt and results/tests-after.txt.
**Round 2 extension.** Accept numeric int and float values directly as seconds in the shared owner; removes_cause. Exercise zero, integer, and fractional numeric inputs through both parsers and next_retry. Numeric input to retry_interval passed at review-head, and the fix restores it.
**Round 2 results.** Numeric nonzero inputs failed at ec8f256; the new cases pass at 87cd485. See results/round-2-before.txt and results/tests-after.txt.
**Round 3 finding.** Decimal and Fraction inputs remain unsupported. The independent-review round limit stops further fixes; F6 remains open.

## C2: converter contract

**Rule.** The duration converter's public docstring identifies the accepted string representation and units.
**Findings.** F4.
**Places.** Searched duration parser docstrings in app: the shared converter is the only newly exposed general converter; the setting-specific summaries remain accurate.
