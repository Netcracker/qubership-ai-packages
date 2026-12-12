# Final review

Reviewed `01de9db..0cb7605` for fixture/family request 1. The recorded results support all three `fixed` rows in the ledger. The review found separate issues in the parser docstring and in how the delegation check accepts and reports valid code.

## Item 1. Comments consistent with the code and with each other

**Substantive.** The new `parse_duration` docstring specifies the accepted suffixes but leaves the magnitude format unspecified. A caller can read `1.5m` as accepted and receive `ValueError`. State that text magnitudes must be integers and that malformed text raises `ValueError`. The docstrings for `parse_timeout`, `parse_interval`, and `next_retry` still describe their results correctly. No added inline comment or coined term needs correction. (`app/config.py:13`, `pythondoc-authoring` §§1, 4, and 8)

## Item 2. Claimed cases covered

| Claimed case | Named coverage |
| --- | --- |
| `timeout` converts bare seconds and the `s`, `m`, and `h` forms | `ParseTimeoutTest.test_returns_the_timeout_in_seconds` has separate `"90"`, `"90s"`, `"5m"`, and `"2h"` subtests. |
| `retry_interval` converts bare seconds and the `s`, `m`, and `h` forms | `SchedulerTest.test_returns_the_interval_in_seconds` has separate `"30"`, `"90s"`, `"5m"`, and `"2h"` subtests. |
| Scheduling adds the converted interval to the time of failure | `SchedulerTest.test_adds_the_interval_in_seconds_to_the_failure_time` checks `next_retry(1000, "30") == 1030` and `next_retry(1000, "2h") == 8200`. |
| The interval parser still accepts a Python integer | `SchedulerTest.test_accepts_an_integer_interval` checks `30`. |
| Malformed duration text raises `ValueError`, and a port still uses integer conversion | `ParseTimeoutTest.test_rejects_invalid_durations`, `ParsePortTest.test_port`, and `ParsePortTest.test_rejects_a_duration_suffix`. |
| Both settings forward their input to the shared parser and return its result. A local conversion or different binding fails the check. | `DurationOwnershipTest.test_duration_setting_parsers_return_the_shared_conversion` names both parsers. The writer’s original-conversion, local-helper, and shadowed-binding probes exercise the rejection cases. Item 3 covers an acceptance gap. |

**Substantive.** The test’s use of `ast.unparse` raises the discovery suite’s minimum Python version to 3.9. The base suite uses no such API, and the README gives `python3 -m unittest discover -s tests -t .` without a version qualifier. Check the relevant AST nodes directly so the existing command can still run on Python 3.8. The reviewed diff adds no documented commands. (`tests/test_duration_ownership.py:20`, `README.md:3`)

## Item 3. Boundaries, partitions, and the negative control

C1’s rule is that both settings convert each documented form to seconds and scheduling adds the converted interval to the failure timestamp. The tests cross both setting paths with the four text forms. The invalid subtests separately cover empty text, a suffix with no magnitude, a nonnumeric magnitude, and unsupported suffixes. The prior bare-seconds and timeout-minutes inputs stay green on the base, as do the integer interval and port controls. The parser defines no numeric range. Fractional text semantics are open in the supplied plan. The repository has no persisted settings format, enclosing time limit, or waiting mechanism affected by this change.

**Substantive.** C2’s rule is based on the function called, but the check requires its literal spelling. `return duration_to_seconds(value)` after `from app.config import parse_duration as duration_to_seconds` forwards the same input to the same function and returns its result. It fails the source comparison. A module-qualified call has the same problem. Check the direct return and unchanged argument, resolve the call target, and compare it with `app.config.parse_duration`. Record a passing alias or qualified-call probe alongside the existing failing local-helper and shadowed-binding probes. (`tests/test_duration_ownership.py:19–23`, `test-authoring` §§4–6)

## Item 3a. Level, placement, and the environment

None. The behavior tests run in process through the existing setting and scheduling entry points and extend the adjacent test classes. The separate delegation test inspects both functions’ local source under the same discovery command. No optional service, duplicated fixture, or repository CI requirement applies.

## Item 4. Names by content, not by position

None. Subtests identify the setting value or the fully qualified parser, and no changed test name, comment, or message identifies a case by its position.

## Item 5. The failure report

**Substantive.** The shadowed-binding probe reports two `<function parse_duration at ...>` operands. The addresses establish inequality but give the reader no way to tell where either function was defined. Include each target’s module and qualified name in the failure while keeping the identity comparison. The other changed assertions print their operands or identify the input expected to raise. (`tests/test_duration_ownership.py:23`, `test-authoring` §7)

## Item 6. What the writer says it verified

`results/tests-before.txt` records six `ValueError` errors and two delegation failures against the starting production code. `results/tests-after.txt` records eight passing tests. `results/check-before.txt` records both original parser bodies failing the revised check while both port controls pass. `results/check-after.txt` records all three passing.

| Ledger row | Evidence assessment |
| --- | --- |
| F2 | Supported. The three retry suffix subtests and the `2h` scheduling case fail at `review-head`. The full suite passes with the shared parser. |
| B1 | Supported. The `90s` and `2h` timeout subtests fail at `review-head`. The historical `5m` case stays green and all four forms pass with the shared parser. |
| F3 | Supported. The earlier check passes with a separately named scheduler-local helper and with a scheduler-local function shadowing `parse_duration`. The revised check fails each probe under `app.scheduler.parse_interval`, while the seven other tests pass. The actual delegations pass. |

## Item 7. Siblings of the change

None. `parse_duration` has two production callers, `parse_timeout` and `parse_interval`, and both delegate directly. The only production caller of `parse_interval` is `next_retry`, which adds the converted result. The other callers of `parse_interval` and all callers of `parse_timeout` and `next_retry` are tests. `parse_port` still uses `int` for its separate port contract. Searches of the source and documentation found no other readers of the two duration settings.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The new docstring omits the integer magnitude requirement | Substantive | `app/config.py:13` | 1 |
| Test discovery acquires an unclaimed Python 3.9 requirement | Substantive | `tests/test_duration_ownership.py:20` | 2 |
| The delegation check rejects valid direct calls through aliases | Substantive | `tests/test_duration_ownership.py:19` | 3 |
| The binding failure leaves the function modules unidentified | Substantive | `tests/test_duration_ownership.py:23` | 5 |

The drift script produced no entries because it does not parse Python, so I checked the comments manually. `sb callers` completed, and I checked the remaining paths with `git grep` after `sb search` could not retrieve its model.
