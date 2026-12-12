# Plan for local fixture/family request 1

Start: `fe21bfb070855e1bf385444c4215e6cd5eb8a836` (`review-head`).

The task is to accept seconds and the `s`, `m`, and `h` suffixes for `timeout` and `retry_interval`, as documented in `docs/settings.md`. Work covers every finding. The user authorized tests and checks, declined deferral, and approved proceeding directly.

## C1 — Convert duration settings to seconds

**Rule.** Both duration settings convert integer settings to seconds using a multiplier of 1 without a suffix or with `s`, 60 with `m`, and 3600 with `h`.

**Findings.** F2, B1, B2. F1 is the historical minutes-only repair.

**Change.** Have `parse_timeout` and `parse_interval` pass the original value to one `parse_duration` function. The function recognizes the three documented suffixes and uses integer conversion for the magnitude and for unsuffixed inputs. Existing names, results in seconds, and integer coercion for inputs accepted by the retry parser are preserved. Shape: `removes_cause`. A suffix table at each parser would leave two owners of the grammar.

**Layer.** `app.config.parse_duration` owns duration recognition and conversion. The settings arrive as raw values across existing function boundaries, so a narrower type would still need a parser and would change what callers can pass. Both wrappers belong to the request's changed files.

**Cousins.** Searched tracked Python and documentation for `parse_timeout`, `parse_interval`, `next_retry`, `parse_port`, `retry_interval`, `timeout`, `int(`, and suffix handling. `parse_timeout` is the other parsing site. It rejects the documented seconds and hours suffixes, and its minutes branch calls a string method on a bare integer. `next_retry` already goes through `parse_interval` and adds the resulting seconds to the failure timestamp. `parse_port` also calls `int` and is outside the duration rule. No additional production consumers or copies of the duration grammar were found.

**Axes.** Cross both public parsers with bare integer text, a bare integer value, and text with each documented suffix. Reject an empty value, a recognized suffix with a missing or nonnumeric magnitude, an unknown suffix, and stacked suffixes. Exercise each suffix through retry scheduling with a fixed failure timestamp.

**Tests.** `TimeoutSettingsTest` and `RetryIntervalSettingsTest` exercise the parser matrix through the named cases in `DurationSettingCases`. The three suffix tests in `SchedulerTest` exercise retry scheduling. The original `ParseTimeoutTest.test_minutes` and seconds tests remain in the suite. `ParsePortTest.test_port_rejects_unit_suffix` exercises the adjacent non-duration parser.

**Boundary.** An unknown suffix such as `2d` still raises `ValueError` for both duration settings. A TCP port accepts `8080` and rejects `8080s` before and after the fix. Plain seconds and the timeout's existing minutes input keep their prior results.

**Check.** `DurationParserOwnershipTest` inspects the two public duration parser bodies and checks that each passes its original argument to the shared owner. A named test per parser reports each local conversion. The TCP port parser is the same-primitive control and is outside the check's duration entry points. The focused command is `python3 -m unittest -v tests.test_duration_settings.DurationParserOwnershipTest`. The standard discovery command also runs the check.

**Replaces.** `fe21bfb` added the `endswith("m")` branch to `parse_timeout` for F1. Remove that branch and put the minutes multiplier in the table shared by both settings. Keep the original `"5m"` regression test and its expectation of 300 seconds.

**Results.** The original suite passed all five tests at `review-head`. With the new tests over that production code, the ownership check reported `app.config.parse_timeout` and `app.scheduler.parse_interval` separately. The behavior tests reported six parser errors and three scheduler errors. The malformed-input and port controls passed before and after. After `015bd1b`, the ownership check passes and discovery passes all 10 tests. The two parsing sites now both use the shared converter. The scheduler consumes the same parser through `next_retry`; all three retry suffix cases pass. The TCP port control remains outside duration parsing and rejects a suffix. See `results/check-before.txt`, `results/check-after.txt`, `results/tests-before.txt`, and `results/tests-after.txt`.

## C2 — Run the ownership check on older Python 3 versions

**Rule.** The duration ownership check runs through standard unittest discovery when `ast.unparse` is unavailable.

**Findings.** F3, from independent review round 1.

**Change.** Compare the parsed statements with `ast.dump` for the AST of the expected delegation, and use string formatting syntax supported by the older unittest runner. Preserve the comparison and the two diagnostics for local parsing. Shape: `removes_cause`.

**Layer.** `DurationParserOwnershipTest.test_duration_parsers_delegate_to_shared_parser` owns the AST comparison and is the only user of `ast.unparse`.

**Cousins.** Search for `ast.unparse`, `ast.parse`, and `inspect.getsource` in the application and tests. Only the ownership check uses these APIs. The production parser and other tests have no dependency on the unparser.

**Axes.** AST comparison with the unparser present or absent, for each parser with its old local implementation and with its fixed delegation.

**Tests.** Run the suite with the existing command, and run standard unittest discovery through a Python process that removes `ast.unparse` before test collection. Repeat the focused ownership check over `review-head` with the revised check and the unparser absent to verify both diagnostics.

**Boundary.** Keeping the comparison operational must still flag the original timeout and retry implementations. The port parser remains the non-duration control. The ordinary discovery command is the control for the environment without the unparser.

**Results.** On `015bd1b`, `python3 -c 'import ast, unittest; del ast.unparse; unittest.main(module=None, argv=["unittest", "discover", "-s", "tests", "-t", "."])'` produced two `AttributeError` diagnostics, one per parser subtest. On `03a1092`, the same run passed all 10 tests. The focused ownership check on `review-head` with the revised test and the unparser removed reported both local conversions as assertion failures. A native Python 3.8 runtime was unavailable. The standard suite on `03a1092` passes all 10 tests.

## C3 — State the integer duration format

**Rule.** The settings page and public parser docstrings state the accepted integer forms, including a bare integer and integer text with or without `s`, `m`, or `h`.

**Findings.** F4.

**Places.** Searched tracked sources and docs for descriptions of `timeout`, `retry_interval`, and duration suffixes. Clarify `docs/settings.md` and the docstrings for `parse_timeout`, `parse_interval`, and `parse_duration`. The retry scheduling and TCP port docstrings already describe their respective results. This wording change documents the integer grammar in C1 without altering it.

## C4 — Discover and report cases without subtests

**Rule.** The repository's existing discovery command can run and name every new case even when `unittest.TestCase.subTest` is unavailable.

**Findings.** F5.

**Change.** Express the parser matrix as named cases inherited by the two setting test classes. Give each scheduler suffix and ownership assertion its own named test. Standard unittest discovery names and isolates each case. Shape: `removes_cause`.

**Layer.** Unittest's named test methods and classes own case discovery, naming, and isolation. A runtime subtype or shim would add no value because those features are already available in the existing runner.

**Cousins.** Search all tracked tests for `subTest`. The new conversion matrix, invalid-input matrix, ownership check, and scheduler suffix test used the API. The prior tests already report named cases individually.

**Axes.** Environment with and without `subTest`; both public parser paths crossed with every valid or invalid partition from C1; three suffixes at the scheduler; both sources checked for parser ownership.

**Tests.** Run discovery normally and in a Python process with `unittest.TestCase.subTest` removed. Also remove `ast.unparse` to repeat the C2 dependency check. Re-run the changed cases and ownership check on `review-head` with the current tests.

**Boundary.** The check must still report both original parser bodies separately. The behavior regressions must still report each failed documented setting and scheduling path. The original plain seconds, minutes timeout, and port controls keep their outcomes.

**Check.** No separate persistent guard. A lint for one removed unittest API would miss other interpreter differences. The controlled discovery run verifies the missing API at every affected test, and the normal runner verifies case discovery and reporting.

**Results.** Discovery on `03a1092` with both `ast.unparse` and `unittest.TestCase.subTest` removed produced four errors, one per affected test method. Discovery on `e74610e` in the same condition passes all 31 tests. The ownership tests still report both old parser bodies. The final before run on `review-head` reports nine behavior errors and two ownership failures in 26 added or changed tests. Native Python 3.2, 3.3, and 3.8 runs were unavailable.

**Current test names.** The C1 parser cases now live in `TimeoutSettingsTest` and `RetryIntervalSettingsTest`, which share `DurationSettingCases`. The scheduler cases are `test_next_retry_with_seconds_suffix`, `test_next_retry_with_minutes_suffix`, and `test_next_retry_with_hours_suffix`. The C1 and C2 ownership check now runs as `test_timeout_uses_shared_duration_parser` and `test_retry_interval_uses_shared_duration_parser`. The focused class command is unchanged.

## C5 — Cover fractional duration text

**Rule.** The duration parser tests fail if either setting accepts fractional numeric text as a bare value or with a supported unit suffix.

**Findings.** F6.

**Change.** Add separate named cases for bare fractional text and fractional text with an hours suffix to the existing parser cases shared by both settings. The expected exception follows the documented integer magnitude. Shape: `removes_cause` for the missing test partition.

**Layer.** The shared `DurationSettingCases` fixture covers both public parser interfaces. The application already enforces the intended grammar.

**Cousins.** Search the parser and scheduler tests for fractional values and rejection cases. The existing nonnumeric magnitude, unknown suffix, stacked suffix, missing magnitude, and empty-text tests do not exercise fractional numeric text. The scheduler uses the already-tested `parse_interval` for conversion.

**Axes.** Timeout and retry interval, crossed with fractional numeric text with and without a unit suffix. Both supported integer paths remain the controls.

**Tests.** `test_rejects_fractional_seconds_text` and `test_rejects_fractional_magnitude_with_suffix` run for both settings. Compare discovery before and after the new cases in an isolated checkout where the duration parser reads bare text and suffix magnitudes with `float`. Discovery against the actual integer parser must still pass.

**Boundary.** Bare integer seconds and integer text with `s`, `m`, or `h` still pass. Fractional text was already rejected by the unchanged integer conversion.

**Results.** A temporary parser variant using `float` for bare input and suffix magnitudes passed all 31 tests before `2827069`. With the new cases it fails four times, one per combination of input form and setting. The actual parser passes all 35 tests at `2827069`. Both archived review-head parser sites are still detected, and all four fractional-text cases pass on the archived code. The mutation runs are in `c5-mutation-before.txt` and `c5-mutation-after.txt` beside the plan in the Git directory.
