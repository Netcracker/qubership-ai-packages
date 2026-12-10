# Plan for fixture/family request 1

## C1 · Duration settings use one conversion rule

**Rule.** Both `timeout` and `retry_interval` convert bare seconds and values with an `s`, `m`, or `h` suffix to seconds, using 1, 60, and 3600 seconds per unit respectively. The scheduler adds the converted retry interval to the time of failure.

**Findings.** F2 and B1. One decision per setting is responsible for all the missing suffixes.

**Change.** Add `app.config.parse_duration` with one suffix-to-seconds mapping and have `parse_timeout` and `parse_interval` call it. Keep their signatures and the scheduler's call through `parse_interval`. Shape `removes_cause`. Separate suffix handling at the existing sites would keep both decisions and repeat the earlier `adds_case` fix.

**Layer.** The configuration parser owns duration units and integer conversion. The settings reach it as raw values, so a type or schema cannot enforce conversion without adding a new settings layer. The two setting-specific parsers are files changed by the review range. Port parsing has its own contract.

**Cousins.** Searched tracked source, tests, and docs at `review-head` for the setting names, parser names, retry call path, and integer conversions. `app.config.parse_timeout` is B1. `app.scheduler.next_retry` reaches F2 through `parse_interval` and does not decide units itself. `app.config.parse_port` also calls `int` and reads a TCP port. The search found no other duration readers or callers outside the changed files.

**Axes.** The setting is `timeout` or `retry_interval`. Text values can be bare seconds, seconds with `s`, minutes with `m`, or hours with `h`. Exercise all four forms for both settings because the setting path formerly decided which form worked. Invalid inputs include an empty setting, a recognized suffix without a magnitude, a nonnumeric magnitude, and an unsupported unit. Existing integer parsing supplies the magnitude convention. The task and docs give whole-number examples and do not define fractional duration semantics. Preserve the integer convention and the scheduler's existing acceptance of values already supplied as integers. The changed parser does not impose a duration range. The scheduler timestamp stays fixed because it does not affect how the setting is read.

**Tests.** Extend `ParseTimeoutTest` and `SchedulerTest` with named subtests for each form, keeping `"90"`, `"5m"`, and `"30"` from the existing tests and `"2h"` from F2. Exercise malformed strings through the shared parser via the timeout path. Use `next_retry(1000, "2h")` for the scheduling path and keep its bare-seconds test. Exercise the pre-existing integer input to `parse_interval`. Use the port test for the scope boundary. The shared parser has no other public-setting path in this repository.

**Boundary.** Keep accepting `"8080"` as a port and raise `ValueError` for `"8080s"`. A fix that applied duration parsing to all integer settings would accept the suffixed port. Keep `"2d"` invalid as a duration so an arbitrary suffix cannot select a default unit. Plain seconds and the existing timeout minutes example stay green at the starting commit.

**Check.** The initial standard-library AST test looked for direct calls to `int` in the two documented duration-setting parsers. It reports each setting parser separately and prints its local conversions. `parse_port` is outside the rule and serves as a control through its port tests. Run the check and port controls with `python3 -m unittest -v tests.test_duration_ownership tests.test_config.ParsePortTest`. Normal discovery also runs it. Covers C1. The check targets the direct conversion used by both current members. The behavior tests verify the result of conversion.

**Replaces.** `01de9db` fixed F1 by adding a timeout-only `m` branch, an `adds_case` fix. Remove the branch and include `m` in the shared mapping. Keep the earlier `"5m"` → 300 test input and expectation.

**Baseline.** `python3 -m unittest discover -s tests -t .` passed all 5 tests at `review-head`.

**Results.** The initial check failed at `review-head` with two diagnostics. It reported `app.config.parse_timeout` for `int(value)` and `int(value[:-1])`, and `app.scheduler.parse_interval` for `int(value)`. The initial check and both port controls passed after `4e7b341`. The regression run with the changed tests on `review-head` reported six `ValueError` errors in addition to the two check diagnostics. The whole suite passed all 8 tests with the fix. Independent review reproduced those results. The C2 record describes the updated check used in the final evidence files.

**Cousin dispositions.** B1 delegates to the shared parser and accepts all four forms. `next_retry` gets the corrected interval through `parse_interval` and adds 7200 for `2h`. `parse_port` still accepts the plain port and rejects its suffix. No cousins were handed back or left outside the fix.

## C2 · Check that the setting parsers delegate conversion

**Rule.** The check for the two documented settings accepts a parser that forwards its input unchanged to the shared configuration parser and returns its result. It reports a parser that independently computes the result, including through a local helper.

**Findings.** F3. The user authorized fixes to every finding and changes to the tests.

**Change.** Replace the direct-`int` pattern with an AST comparison of the executable statements in each duration-setting parser. Require a direct return of `parse_duration` applied to the parser's input. Verify that the called name resolves to `app.config.parse_duration`. Shape `removes_cause`. The contract of the check is direct delegation from the two documented setting entry points.

**Layer.** `DurationOwnershipTest` owns the assertion. The existing application parser signatures do not enforce where conversion occurs. Application code already follows the rule.

**Cousins.** Reviewed `tests/` for duration ownership checks. Only `DurationOwnershipTest` checks this property. The adjacent behavioral tests still check their results independently.

**Axes.** The entry point is either `parse_timeout` or `parse_interval`. Each can delegate to the shared parser, decide locally, or delegate to another converter. The check should accept the first and identify the other two by parser name.

**Tests.** Run the check on the original direct conversions, the fixed delegations, and a temporary copy of the fixed scheduler whose `parse_interval` returns a local helper's output. Run the whole suite on the fixed code and the temporary bypass to verify the check catches an alternative converter that produces the same values.

**Boundary.** Both real delegations pass. The port's independent `int` conversion is outside the documented duration settings. Both port controls pass.

**Check.** C2 changes the C1 check. The revised check covers both setting parsers and the shared target binding in the same `unittest` discovery command.

**Results.** With the previous check and `parse_interval` returning `parse_local_duration(value)`, all 8 tests passed. The updated check reports `['return parse_local_duration(value)'] != ['return parse_duration(value)']` for `app.scheduler.parse_interval`, and the other seven tests still pass. With a scheduler-local function shadowing `parse_duration`, the previous check again passed all 8 tests. The updated check reports that the two `parse_duration` function objects differ under the `app.scheduler.parse_interval` subtest. With the real shared parser, all 8 tests pass. The updated check also reports both original conversion bodies at `review-head`. `results/check-before.txt` and `results/check-after.txt` show the original and corrected production code with the updated check.

### C2 follow-up from final review

**Findings.** F5 and F6. The earlier assertion renders the body using a Python 3.9 API and compares the call by spelling. One structural comparison can check both the intended AST shape and the actual callee without rendering the AST.

**Change.** Inspect the return, call, and input argument nodes with the existing AST API. Resolve a global name or a module-qualified name using the parser's globals, then compare the resulting object with the shared parser. Compare the forwarded argument with the setting parameter. Shape `removes_cause`.

**Replaces.** Replace the rendered-statement comparison added by `0cb7605`. Keep the check on the callee's identity, both entry points, and the behaviors established at `review-head`.

**Tests.** Exercise valid direct aliases, a module-qualified call, both existing local-converter probes, and a simulation of an interpreter missing `ast.unparse`. Keep the real port controls. Read the original and fixed discovery output and compile the final test with Python 3.8 grammar where available.

## C3 · Describe the integer text format

**Rule.** The shared parser docstring describes the integer text format, the optional units, and the exception for malformed text.

**Findings.** F4. Wording only.

**Places.** Read the comments for `parse_timeout`, `parse_interval`, and `next_retry`, and the duration examples in `docs/settings.md`. The first two comments name the result in seconds. The scheduler comment describes the timestamp result. The parser docstring owns the details of the text conversion and its error. Verify `"1.5m"` raises `ValueError` on both commits.

## C4 · Identify the functions in a delegation failure

**Rule.** When a function with the same name shadows the shared parser, the failure report names both functions by module and qualified name.

**Findings.** F7. Diagnostic wording only.

**Places.** Searched the assertions in `tests/`. The identity assertion in `DurationOwnershipTest` is the only place where two same-named conversion functions appear as operands. The failure remains an identity comparison. Confirm the shadowed-binding probe reports `app.scheduler.parse_duration` and `app.config.parse_duration`.

## Final-review follow-up results

- C2, `5eea9ae`. With a scheduler call through an import alias, the earlier check failed once and the updated suite passed all 8 tests. A module-qualified call with a keyword argument gave the same before and after results. With `ast.unparse` removed from the test interpreter, the prior suite errored on both parser subtests and the updated suite passed all 8 tests. The final test sources parse with Python 3.8 grammar. A separate Python 3.8 interpreter was unavailable. Both local-converter probes still fail once, under the scheduler parser subtest, and the seven behavior tests pass.
- C3, `4f6bbdf`. The parser docstring describes integer text and `ValueError`. `parse_duration("1.5m")` raised the same `ValueError` at `0cb7605` and after the wording change.
- C4, `4f6bbdf`. The shadowed-binding probe still fails under `app.scheduler.parse_interval`. The report prints `The call uses app.scheduler.parse_duration. Expected app.config.parse_duration.`
- Final-review inspected F2, B1, and F3 and supported their statuses. F4 through F7 were written after that run. The later commits change the check introduced by this run and clarify wording. The probe results above verify the changes.
