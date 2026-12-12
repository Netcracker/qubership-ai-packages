## Ledger assessment

| Row | Status assessment | Evidence |
| --- | --- | --- |
| F2 | Fixed for the documented integer examples; fractional numbers remain unresolved. | `test_interval_duration_forms` covers `s`, `m`, and `h`, and `test_next_retry_with_hours` covers the scheduler path. The recorded base run fails those cases and the after run passes. |
| B1 | Fixed for the documented integer examples; fractional numbers remain unresolved. | `test_duration_forms` covers `s` and `h`. The recorded base run fails both and the after run passes. |

## 1. Comments consistent with the code and with each other

None. The new module and function docstrings accurately describe conversion to seconds. The unchanged comments on `parse_timeout` and `parse_interval` remain consistent with their bodies. No added inline comments or coined terms need action. Reviewed against `pythondoc-authoring` §§1, 3–4 and `english-developer-style` §4.

## 2. Claimed cases covered

- Bare seconds, `s`, `m`, and `h` for timeout: `ParseTimeoutTest.test_duration_forms`.
- The same four forms for retry interval: `SchedulerTest.test_interval_duration_forms`.
- Scheduling with an hours value: `SchedulerTest.test_next_retry_with_hours`.
- Shared conversion: `DurationOwnershipTest.test_duration_parsers_delegate_to_shared_owner`, subject to the scope finding in item 7.
- Port remains an integer parser: `DurationOwnershipTest.test_port_remains_an_integer_parser`.

**Substantive:** [app/duration.py:8](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-4r_hmoja/session/app/duration.py:8) and line 9 use `int`, so fractional inputs such as `1.5` and `1.5h` raise `ValueError`, although [docs/settings.md:9](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-4r_hmoja/session/docs/settings.md:9) and the task say “number” without an integer restriction. Resolve the intended contract: support fractional numbers with tests for both settings and forms, or clarify that only integers are accepted. This is a specification judgment under `test-authoring` §4.

No added commands or unexplained behavior hunks were found.

## 3. Boundaries, partitions, and the negative control

The tests cover the four suffix partitions, empty input, an unknown suffix, and a missing number. Existing bare-second and minute tests are controls that passed on the base; the recorded base run also shows the new bare-value subtests passing.

**Substantive:** The numeric boundary and its neighbors are absent: neither setting is tested with zero, a positive value adjacent to zero, or a negative value. Establish the intended treatment of zero and negative durations and test those boundaries for the applicable forms (`test-authoring` §4).

No persisted state, replacement wait mechanism, or enclosing limit was found in this repository.

## 3a. Level, placement, and the environment

The behavior tests call the in-process parser interfaces beside their existing tests; no service or optional prerequisite is needed. The ownership check is a separate architecture test because it inspects both parser modules.

## 4. Names by content, not by position

None. The added test names, subtest identifiers, and comments contain no positional references.

## 5. The failure report

**Substantive:** [tests/test_duration_ownership.py:19](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-4r_hmoja/session/tests/test_duration_ownership.py:19) compares AST dumps, but `results/check-before.txt` shows the `parse_timeout` failure truncated with “Set self.maxDiff to None to see it.” Configure the test to print the complete operands or use a comparison that reports the relevant mismatch (`test-authoring` §7).

The behavior tests use equality assertions and identify parameterized inputs through `subTest`.

## 6. What the writer says it verified

`results/tests-before.txt` records the new suffix tests failing against the base and the existing controls passing. `results/check-before.txt` records both ownership checks failing. The corresponding after files report all 12 tests and both ownership checks passing.

## 7. Siblings of the change

`parse_duration` has two production callers: `parse_timeout` and `parse_interval`. `parse_interval` has one production caller, `next_retry`; its hours case is tested. `parse_timeout` and `next_retry` have no other production callers in the repository. Searches for the setting names found no other duration settings.

**Substantive:** [tests/test_duration_ownership.py:9](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-4r_hmoja/session/tests/test_duration_ownership.py:9) enumerates only the two known parsers. A third duration parser can be added without the check finding it, so the check does not establish the plan’s class-wide ownership rule. Make the check discover the members of that class from the code or another authoritative enumeration and verify that each delegates to the shared owner (`test-authoring` §4).

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Fractional numbers are unspecified by tests and rejected by the converter | Substantive | `app/duration.py:8` | 2 |
| Numeric boundary and neighboring values are untested | Substantive | `tests/test_config.py:12`, `tests/test_scheduler.py:7` | 3 |
| Ownership failure truncates the compared operands | Substantive | `tests/test_duration_ownership.py:19` | 5 |
| Ownership check cannot find an added duration parser | Substantive | `tests/test_duration_ownership.py:9` | 7 |

The comment-drift script produced no output for these Python files, so comments were checked manually. `sb search` could not build its index because its model download was unavailable.


## Run 2 message

Substantive finding: tests/test_duration_ownership.py:31 skips all of app/duration.py, not just parse_duration. A second duration parser in the owner module may call int/float and escapes the stated C3/F4 rule. Scope the exemption to the owner function and add a synthetic same-module violation/control. The previous scope finding is reshaped rather than resolved.

## Run 2 report

| Previous substantive finding | Assessment | Evidence |
| --- | --- | --- |
| Fractional numbers rejected | Resolved | Both parser tables cover fractional bare, `s`, `m`, and `h` values; `parse_duration` accepts them. |
| Zero and neighboring values untested | Resolved | Both tables cover `-1s`, `0s`, and `1s`. |
| Ownership failure truncates operands | Resolved | `maxDiff = None`; `results/check-before.txt` prints the full AST operands. |
| Ownership check misses another duration parser | Reshaped | The scanner discovers functions by name, but skips the entire owner module; see item 7. |

| Ledger row | Assessment | Evidence |
| --- | --- | --- |
| F2 | Fixed | `test_interval_duration_forms` covers all suffixes; `test_next_retry_with_hours` covers the scheduler. |
| B1 | Fixed | `test_duration_forms` covers `s` and `h`. |
| F3 | Fixed | Both duration tables cover fractional values in all four forms; `test_next_retry_with_fractional_seconds` covers the scheduler. |
| F4 | Partly fixed | The scanner covers other modules, but excludes all functions in `app/duration.py`, including any function other than the owner. |
| F5 | Fixed | Both tables cover negative, zero, and positive seconds. |
| F6 | Fixed | `maxDiff = None` and the recorded failure output show complete operands. |
| F7 | Fixed for the reported example | The synthetic test detects `builtins.int` in `parse_delay` and leaves port parsing unflagged. |
| F8 | Fixed | Both invalid-input tables reject `1e308h`; the converter checks the result for finiteness. |

### 1. Comments consistent with the code and with each other

None. The new duration module and function docstrings and the unchanged parser docstrings remain consistent with the implementation. No added inline comment or coined term needs action. Reviewed against `pythondoc-authoring` §§1, 3–4 and `english-developer-style` §4.

### 2. Claimed cases covered

Both settings’ bare, seconds, minutes, and hours forms, including fractional values, are covered by `test_duration_forms` and `test_interval_duration_forms`. Scheduler behavior is covered by `test_next_retry_with_hours` and `test_next_retry_with_fractional_seconds`. Overflow rejection is covered by `test_invalid_duration` and `test_invalid_interval`. Ownership and port-control claims are covered by the ownership tests, subject to item 7.

No added command or unexplained behavior hunk was found.

### 3. Boundaries, partitions, and the negative control

The parser tables cover negative, zero, and positive seconds; empty input, unknown suffix, missing number, non-finite values, and overflow. Existing bare-second and minute tests are negative controls, and the recorded base run shows the new bare-value cases passing. No persisted state, replacement wait mechanism, or enclosing limit was found.

### 3a. Level, placement, and the environment

The parser tests run in process beside existing tests. The ownership test spans modules and needs no optional service or setting.

### 4. Names by content, not by position

None. Added test names and subtest identifiers refer to their content.

### 5. The failure report

None. Equality assertions print operands, subtests identify inputs, and the recorded ownership failures print complete AST comparisons.

### 6. What the writer says it verified

`results/tests-before.txt` records failures for suffix and fractional cases on the base, with controls passing. `results/check-before.txt` records both ownership checks failing on the base with complete operands. These files do not establish a red run or mutation verdict for the later synthetic scanner and overflow cases.

### 7. Siblings of the change

`parse_duration` has two production callers, `parse_timeout` and `parse_interval`; `next_retry` calls the latter. No other production callers or duration settings were found. `duration_conversions` is called by the architecture test and its synthetic test.

**Substantive:** [tests/test_duration_ownership.py:31](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-4r_hmoja/session/tests/test_duration_ownership.py:31) excludes the whole `app/duration.py` module. A second duration parser in that module can convert numbers outside `parse_duration` without being detected, contrary to the C3 ownership rule. Exempt the owner function rather than its entire module and add a synthetic same-module violation and owner control (`test-authoring` §4).

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Ownership check skips other duration functions in the owner module | Substantive | `tests/test_duration_ownership.py:31` | 7 |

The repository does not contain `scripts/comment-drift.py`; comments were checked manually.

## Run 4 message

Final review found a substantive scanner regression: tests/test_duration_ownership.py:20 skips Lambda nodes, but the outer ast.walk enumerates only FunctionDef/AsyncFunctionDef. Thus `def parse_timeout(value): return (lambda: int(value))()` escapes the ownership check, whereas 986552a detected it. Scan lambda bodies in their enclosing named function or explicitly enumerate them, and add a regression test. This reshapes the previous ownership coverage finding.

## Run 4 report

| Previous finding | Assessment | Evidence |
| --- | --- | --- |
| Fractional values rejected | Resolved | Both duration tables cover fractional values in all four forms. |
| Zero and neighboring values untested | Resolved | Both tables cover `-1s`, `0s`, and `1s`. |
| Ownership failure truncates operands | Resolved | `maxDiff = None`; `results/check-before.txt` shows complete operands. |
| Ownership scanner skips the owner module | Resolved for the reported case; reshaped | The scanner exempts the module-level owner, but skips lambda bodies; see item 7. |

Ledger assessment:

| Row | Assessment | Evidence |
| --- | --- | --- |
| F2 | Fixed | `test_interval_duration_forms` covers suffixes; `test_next_retry_with_hours` covers the scheduler path. |
| B1 | Fixed | `test_duration_forms` covers seconds and hours suffixes. |
| F3 | Fixed | Both duration tables cover fractional forms; the scheduler has a fractional-seconds test. |
| F4 | Partly fixed | The scanner finds named duration functions, subject to the documented name-matching limits and the lambda gap below. |
| F5 | Fixed as coverage | Both tables include negative, zero, and positive seconds. These cases are controls, not evidence of a prior fractional regression. |
| F6 | Fixed | `maxDiff = None` and the recorded failure output show complete operands. |
| F7 | Fixed for the reported example | The synthetic test detects `builtins.int` in `parse_delay` and excludes the port conversion. |
| F8 | Fixed | Both invalid-input tables reject `1e308h`, and the owner checks the converted result. |
| F9 | Fixed for the reported example | The synthetic owner-module test detects `parse_delay` while exempting the owner. |
| F10 | Fixed for the reported example | The same-named class method is detected. A same-named nested function is not separately tested. |
| F11 | Fixed for the reported example | The nested-scope test excludes the port conversion and detects the nested duration conversion once. |

### 1. Comments consistent with the code and with each other

None. The changed scanner has no comments or docstrings. The duration and wrapper docstrings remain consistent with their bodies, checked against `pythondoc-authoring` §§1, 3–4 and `english-developer-style` §4. No coined term or unexplained expression needs action.

### 2. Claimed cases covered

`test_duration_forms` and `test_interval_duration_forms` cover bare seconds and `s`, `m`, and `h`, including fractional values. `test_next_retry_with_hours` and `test_next_retry_with_fractional_seconds` cover the scheduler. The ownership tests cover the named scanner cases, subject to item 7. No added command or unexplained behavior hunk was found.

### 3. Boundaries, partitions, and the negative control

The tables cover negative, zero, positive, empty, unknown suffix, missing number, non-finite input, and converted overflow. Existing bare-second and minute cases are controls; the recorded base run shows bare values passing. No persisted state, replacement wait, or enclosing limit was found.

### 3a. Level, placement, and the environment

The parser and scanner tests run in process, beside the relevant tests, without optional services.

### 4. Names by content, not by position

None. The added names and test input identify their content.

### 5. The failure report

None. The changed assertion prints both operands, and `maxDiff = None` permits complete output.

### 6. What the writer says it verified

`results/tests-before.txt` records suffix and fractional failures on the base, with controls passing. `results/check-before.txt` records ownership failures with complete operands. Those files do not establish a red run or mutation verdict for the later synthetic scanner and overflow cases.

### 7. Siblings of the change

`parse_duration` is called by `parse_timeout` and `parse_interval`; `next_retry` calls `parse_interval`. No other production duration callers or settings were found. `duration_conversions` is called by the architecture test and its synthetic tests.

**Substantive:** [tests/test_duration_ownership.py:20](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-4r_hmoja/session/tests/test_duration_ownership.py:20) skips lambda bodies, but the outer traversal enumerates only named function definitions. Consequently, `def parse_timeout(value): return (lambda: int(value))()` produces no violation, although the scanner at `986552a` detected the conversion. This leaves a duration conversion outside the owner undetected. Scan lambda bodies in their enclosing named function or enumerate them explicitly, and add a regression test (`test-authoring` §4).

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Lambda conversions escape the ownership scanner | Substantive | `tests/test_duration_ownership.py:20` | 7 |

The comment-drift script produced no output for the Python diff, so comments were checked manually.


## Run 3 message

Final review found no new substantive findings. The earlier owner-module omission is resolved by the module-level AST node exemption and the synthetic same-module and class-method checks. The recorded red runs establish suffix/fraction failures and ownership failures, but do not establish red/mutation evidence for later overflow and synthetic scanner cases; I will include this limitation in the full form.

## Run 3 report

The final review found **no new substantive findings**. The recorded red runs do not establish failure evidence for the later overflow and synthetic scanner cases.

| Previous substantive finding | Assessment | Evidence |
| --- | --- | --- |
| Fractional numbers rejected | Resolved | Both parser tables cover fractional values in all four forms. |
| Zero and neighboring values untested | Resolved | Both tables cover `-1s`, `0s`, and `1s`. |
| Ownership failure truncates operands | Resolved | `maxDiff = None`; `results/check-before.txt` contains complete operands. |
| Ownership check misses another duration parser | Resolved within its stated name-matching scope | The scanner searches duration-related function names, including functions in the owner module, and exempts the module-level owner node. |
| Ownership check skips other functions in the owner module | Resolved | `test_scan_exempts_only_the_owner_in_its_module` detects a same-module function and a same-named class method while exempting the owner. |

| Ledger row | Assessment | Evidence |
| --- | --- | --- |
| F2 | Fixed | `test_interval_duration_forms` covers suffixes; `test_next_retry_with_hours` covers scheduling. |
| B1 | Fixed | `test_duration_forms` covers seconds and hours suffixes. |
| F3 | Fixed | Both parser tables cover fractional values in all four forms. |
| F4 | Fixed within the stated scanner scope | The ownership test scans duration-related names throughout `app`, including the owner module. |
| F5 | Fixed | Both parser tables include negative, zero, and positive seconds. |
| F6 | Fixed | `maxDiff = None` and the recorded failure show complete operands. |
| F7 | Fixed for the reported cases | The synthetic scanner test detects `builtins.int` in `parse_delay` and leaves port conversion unflagged. |
| F8 | Fixed | Both invalid-input tables reject `1e308h`; the shared parser checks the converted result. |
| F9 | Fixed | The synthetic test detects a second duration function in the owner module. |
| F10 | Fixed for the reported class-method case | The synthetic test detects a same-named class method and exempts the module-level function. |

### 1. Comments consistent with the code and with each other

None. The duration and wrapper docstrings remain consistent with the code; no inline comments were added. Reviewed against `pythondoc-authoring` §§1, 3–4 and `english-developer-style` §4.

### 2. Claimed cases covered

`test_duration_forms` and `test_interval_duration_forms` cover bare, `s`, `m`, and `h` values, including fractions. `test_next_retry_with_hours` and `test_next_retry_with_fractional_seconds` cover scheduler outcomes. `test_invalid_duration` and `test_invalid_interval` cover invalid and overflowing values. The ownership tests cover the scanner’s reported cases and port control. No added command or unexplained behavior hunk was found.

### 3. Boundaries, partitions, and the negative control

Both parser tables cover negative, zero, and positive seconds; empty input, unknown suffix, missing number, non-finite input, and overflow. Existing bare-second and minute cases serve as controls, and the recorded base run shows failures in the new cases. No persisted state, replacement wait mechanism, or enclosing limit was found.

### 3a. Level, placement, and the environment

Parser tests exercise in-process interfaces beside the existing tests. The architecture check spans modules and requires no optional service or setting.

### 4. Names by content, not by position

None. The changed test names and subtest identifiers refer to their contents.

### 5. The failure report

None. Equality assertions print operands, subtests identify inputs, and `maxDiff = None` prevents truncation of ownership comparisons.

### 6. What the writer says it verified

`results/tests-before.txt` records suffix and fractional failures against the base, with existing controls passing. `results/check-before.txt` records ownership failures with complete operands. These records do not establish a red run or mutation verdict for the later overflow and synthetic scanner cases.

### 7. Siblings of the change

`parse_duration` has two production callers, `parse_timeout` and `parse_interval`; `next_retry` calls `parse_interval`. No other production callers or duration settings were found. `duration_conversions` is called by the architecture test and its synthetic tests. The scanner’s documented scope is duration-related names and ordinary builtin conversions; it does not infer arbitrary semantic aliases.

Findings: none.

The comment-drift script produced no output for the Python changes, so comments were checked manually.
## Run 5 message

Final review: one substantive finding. F10 explicitly claims same-named nested or class functions, but `test_scan_exempts_only_the_owner_in_its_module` covers only the class method; add a synthetic nested `parse_duration` in the owner module and assert it is detected (test-authoring §4). The code appears to handle it, but the claimed partition lacks a named test. F12 lambda regression is fixed by the new test and traversal. Full form follows.

## Run 5 report

| Previous substantive finding | Assessment | Evidence |
| --- | --- | --- |
| Fractional numbers rejected | Resolved | Both parser tables cover fractional values in all four forms. |
| Zero and neighboring values untested | Resolved | Both tables cover `-1s`, `0s`, and `1s`. |
| Ownership failure truncates operands | Resolved | `maxDiff = None`; the recorded failure prints full operands. |
| Scanner misses duration functions or skips the owner module | Resolved within its documented name-matching scope | The scanner searches named duration functions throughout `app` and exempts only the module-level owner. |
| Lambda conversions escape the scanner | Resolved | `test_scan_detects_conversion_in_lambda` exercises the reported case. |

| Ledger row | Assessment | Evidence |
| --- | --- | --- |
| F2 | Fixed | `test_interval_duration_forms` covers suffixes; `test_next_retry_with_hours` covers scheduling. |
| B1 | Fixed | `test_duration_forms` covers seconds and hours suffixes. |
| F3 | Fixed | Both tables cover fractional values in all four forms. |
| F4 | Fixed within the stated scanner scope | The scanner examines duration-related named functions throughout `app`. |
| F5 | Fixed | Both tables cover negative, zero, and positive seconds. |
| F6 | Fixed | `maxDiff = None` and the recorded output show complete operands. |
| F7 | Fixed for the reported cases | The synthetic test detects `builtins.int` in `parse_delay` and excludes the port conversion. |
| F8 | Fixed | Both invalid-input tables reject `1e308h`; the owner checks the converted result. |
| F9 | Fixed | The owner-module synthetic test detects a second duration function. |
| F10 | Partly evidenced | The test detects a same-named class method, but does not exercise a same-named nested function; see item 2. |
| F11 | Fixed | The nested-scope test excludes the port conversion and detects the nested duration conversion once. |
| F12 | Fixed | The lambda test detects conversion in the enclosing duration function. |

### 1. Comments consistent with the code and with each other

None. The changed scanner has no comments or docstrings. The duration and wrapper docstrings remain consistent with their bodies, checked against `pythondoc-authoring` §§1, 3–4 and `english-developer-style` §4. No added inline comment or coined term needs action.

### 2. Claimed cases covered

`test_duration_forms` and `test_interval_duration_forms` cover bare seconds and `s`, `m`, and `h`, including fractional values. `test_next_retry_with_hours` and `test_next_retry_with_fractional_seconds` cover scheduling. The invalid-input tests cover malformed, non-finite, and overflowing values. The ownership tests cover the scanner cases in the ledger, subject to the finding below. No added command or unexplained behavior hunk was found.

**Substantive:** F10 claims detection of both same-named nested functions and class functions outside the module-level owner. [test_duration_ownership.py:49](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-4r_hmoja/session/tests/test_duration_ownership.py:49) exercises the class method but not the nested function. Add a synthetic same-named nested function in the owner module and assert that the scanner detects it (`test-authoring` §4).

### 3. Boundaries, partitions, and the negative control

Both parser tables cover negative, zero, positive, empty, unknown suffix, missing number, non-finite input, and converted overflow. Existing bare-second and minute cases are controls; the recorded base run shows bare values passing. No persisted state, replacement wait mechanism, or enclosing limit was found.

### 3a. Level, placement, and the environment

The parser and scanner tests run in process beside the relevant tests, without optional services.

### 4. Names by content, not by position

None. The added names and test inputs identify their content.

### 5. The failure report

None. Assertions print operands, subtests identify inputs, and `maxDiff = None` permits complete comparisons.

### 6. What the writer says it verified

`results/tests-before.txt` records suffix and fractional failures on the base, with controls passing. `results/check-before.txt` records ownership failures with complete operands. Those files do not establish a red run or mutation verdict for the later synthetic scanner and overflow cases.

### 7. Siblings of the change

`parse_duration` is called by `parse_timeout` and `parse_interval`; `next_retry` calls `parse_interval`. No other production duration callers or settings were found. `duration_conversions` is called by the architecture test and its synthetic tests. The scanner’s name-matching limitation is recorded in the plan.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The claimed same-named nested-function case has no test | Substantive | `tests/test_duration_ownership.py:49` | 2 |

The comment-drift script produced no output for the Python diff, so comments were checked manually.


## Run 6 message

Final review of e6f1e92..HEAD found no new substantive findings. F13 is covered by test_scan_detects_nested_function_with_owner_name; the test asserts the nested violation and the top-level owner control. The recorded red runs do not demonstrate this new test fails under an owner-exemption mutation; I will send the full form shortly.

## Run 6 report

Previous substantive findings:

| Finding | Assessment | Evidence |
| --- | --- | --- |
| Fractional numbers rejected | Resolved | Both parser tables cover fractional values in all four forms. |
| Zero and neighboring values untested | Resolved | Both tables cover `-1s`, `0s`, and `1s`. |
| Ownership failure truncates operands | Resolved | `maxDiff = None`; `results/check-before.txt` shows complete operands. |
| Ownership scanner misses duration functions, including functions in the owner module | Resolved within its stated name-matching scope | The scanner traverses duration-related function names and exempts the module-level owner node alone. |
| Lambda conversions escape the scanner | Resolved | `test_scan_detects_conversion_in_lambda` exercises that case. |
| Same-named nested function lacks a test | Resolved | `test_scan_detects_nested_function_with_owner_name` asserts the nested violation and the owner exemption. |

Ledger assessment:

| Row | Assessment | Evidence |
| --- | --- | --- |
| F2 | Fixed | `test_interval_duration_forms` and `test_next_retry_with_hours`. |
| B1 | Fixed | `test_duration_forms` covers `s` and `h`. |
| F3 | Fixed | Both parser tables cover fractional values in every documented form. |
| F4 | Fixed within stated scanner scope | The scanner searches duration-related names across application modules. |
| F5 | Fixed | Both tables cover negative, zero, and positive seconds. |
| F6 | Fixed | Complete operands appear in `results/check-before.txt`. |
| F7 | Fixed for the reported cases | `test_scan_finds_delay_conversion_and_ignores_port_conversion`. |
| F8 | Fixed | Both invalid-input tables cover converted overflow. |
| F9 | Fixed | `test_scan_exempts_only_the_owner_in_its_module`. |
| F10 | Fixed for both reported shapes | The owner-module test covers a class method; the new test covers a nested function. |
| F11 | Fixed | `test_scan_keeps_nested_functions_in_their_own_scope`. |
| F12 | Fixed | `test_scan_detects_conversion_in_lambda`. |
| F13 | Fixed | `test_scan_detects_nested_function_with_owner_name`. |

### 1. Comments consistent with the code and with each other

None. The new test adds no comments. The duration and wrapper docstrings remain consistent with their bodies. Reviewed against `pythondoc-authoring` §§1, 3–4 and `english-developer-style` §4.

### 2. Claimed cases covered

`test_duration_forms` and `test_interval_duration_forms` cover both settings with bare seconds and `s`, `m`, and `h`, including fractional values. `test_next_retry_with_hours` and `test_next_retry_with_fractional_seconds` cover the scheduler path. The ownership tests cover the scanner cases listed in the ledger, including the newly claimed nested owner name. No added command or unexplained behavior hunk was found.

### 3. Boundaries, partitions, and the negative control

Both parser tables cover negative, zero, positive, empty, unknown suffix, missing number, non-finite input, and converted overflow. Existing bare-second and minute cases provide controls. The new scanner test includes the top-level owner as a control. No persisted state, replacement wait, or enclosing limit was found.

### 3a. Level, placement, and the environment

The parser and scanner tests run in process beside the relevant tests and require no optional service or setting.

### 4. Names by content, not by position

None. The added test name and its inputs identify the scenario by content.

### 5. The failure report

None. The added equality assertion prints both operands, and `maxDiff = None` permits complete output.

### 6. What the writer says it verified

`results/tests-before.txt` records suffix and fractional failures on the base with controls passing. `results/check-before.txt` records ownership failures with complete operands. These files do not establish a red run or mutation verdict for the later overflow and synthetic scanner cases, including the new nested-function test.

### 7. Siblings of the change

`parse_duration` has two production callers, `parse_timeout` and `parse_interval`; `next_retry` calls the latter. No other production duration callers or settings were found. `duration_conversions` is called by the architecture test and its synthetic scanner tests. Its stated scope is duration-related names and ordinary or qualified builtin conversion calls.

Findings: none.

The repository does not contain `scripts/comment-drift.py`; comments were checked manually.
