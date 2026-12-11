# Run 1 (3a3779f..ce80477)

## Comments consistent with the code and with each other

None. The unchanged comments on `parse_timeout` and `parse_interval` remain accurate, and the added module docstring is consistent with the implementation. No added inline comments or coined terms require changes.

## Claimed cases covered

`DurationSettingsTest.test_duration_forms` covers bare seconds and the `s`, `m`, and `h` suffixes at both setting parsers. `test_scheduler_uses_duration` covers the reported `2h` retry case through the scheduler. `test_invalid_durations` covers malformed strings.

The ledger’s **F2**, **B1**, and **B2** fixed statuses are supported for their stated string inputs by those tests and the recorded red and green runs. There is no platform pull request to assess.

## Boundaries, partitions, and the negative control

**Substantive — app/duration.py:6.** The change breaks an input accepted by the previous interval parser: `parse_interval(30)` previously returned `30`, but now raises `TypeError` because the shared parser indexes the integer. `next_retry(1000, 30)` is affected too. The class record says existing forms accepted by `int` remain accepted. Preserve the previous interval behavior and add coverage for a nonzero integer at the parser and scheduler paths. This is a defect caused by the change under `test-authoring` §4.

The string tests cover zero, positive and signed values, empty input, missing magnitude, unsupported suffix, and multiple suffixes. Existing bare-second tests and the port check provide controls that passed on the base.

## Level, placement, and the environment

None. The parser behavior is tested in process through the setting parser interfaces, with a scheduler test for the caller. The recorded full discovery run passed all 10 tests.

## Names by content, not by position

None. The added test names and subtest identifiers describe their inputs or behavior.

## The failure report

None. Equality assertions print both operands, and subtests identify the parser and value.

## What the writer says it verified

The recorded `results/tests-before.txt` shows the missing suffix cases and scheduler case failing on the base, and `results/tests-after.txt` shows all 10 tests passing. The recorded ownership check failed on both parsers before the change and passed afterward; its port control passed in both runs.

## Siblings of the change

`parse_duration` has two production callers: `parse_timeout` and `parse_interval`. `parse_interval` is called by `next_retry`. Both settings use the shared parser; the numeric interval regression above also reaches `next_retry`. `parse_port` converts a port and is outside the duration rule. The settings documentation already states the intended suffix behavior.

**Substantive — tests/test_duration.py:25.** The class check hardcodes the two already-known parsers, so it cannot discover a newly added duration-setting parser that repeats the same direct conversion. The class record’s check establishes that these two members delegate, but does not find members of the class across the source scope. Add a check that discovers applicable duration-setting conversion sites while retaining `parse_port` as a negative control.

## Cases added at one site

None. The reviewed range has one commit touching each changed file, too few steps to establish the repeated-case pattern.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Numeric retry intervals accepted before the change raise `TypeError` | Substantive | `app/duration.py:6` | 3 |
| The class check cannot discover another duration parser | Substantive | `tests/test_duration.py:25` | 7 |

The comment-drift script produced no Python member output; the Python comments and commit history were checked manually.

# Run 2 (ce80477..6b5871e)

| Prior finding | Status | Evidence |
| --- | --- | --- |
| Numeric retry intervals raise `TypeError` | Holds | `app/duration.py:6` accepts non-string inputs, and `test_scheduler_accepts_numeric_interval` passes at both entry paths. |
| The ownership check cannot discover another duration parser | Partly | The check discovers named functions recursively, but its owner exclusion also skips distinct same-named functions in the owner module, as described below. |

## Comments consistent with the code and with each other

None. The changed parser has no member comment, and the unchanged module docstring remains accurate. No comments were added.

## Claimed cases covered

`test_duration_forms` covers bare seconds and each `s`, `m`, and `h` suffix for both setting parsers. `test_scheduler_uses_duration` covers the `2h` scheduler case. `test_invalid_durations` covers malformed strings. `test_scheduler_accepts_numeric_interval` covers the numeric interval parser and scheduler paths.

The ledger’s F2, B1, B2, and F3 fixed statuses are supported by those tests and the recorded runs. F4 is supported for the temporary new parser and the original parsers by `check-probe.txt` and `check-before.txt`. F5 is supported for its two recorded probes, but its broader rule remains incomplete as described under siblings. There is no platform pull request or changed command to assess.

## Boundaries, partitions, and the negative control

None. The duration tests cover zero, positive and signed strings, empty input, missing magnitude, unsupported suffix, multiple suffixes, and a nonzero numeric interval. Bare seconds and the port conversion provide controls. The parser delegates other accepted non-string numeric forms to `int`, preserving that conversion by construction.

## Level, placement, and the environment

None. The tests exercise the setting parsers in process and the retry through its scheduler caller. `python -m unittest discover -v` passed all 11 tests.

## Names by content, not by position

None. The changed test names and subtest identifiers describe the behavior or input.

## The failure report

None. Equality assertions print operands, and the ownership subtests identify the file and function.

## What the writer says it verified

`numeric-before.txt` records the numeric parser failing on the prior head, and `numeric-after.txt` records the test passing. `check-reach-before.txt` shows both reach probes passing when they should have been detected; `check-reach-after.txt` shows both detected. The recorded ownership check also detects both original parsers and retains the port control.

## Siblings of the change

`parse_duration` has two production callers, `parse_timeout` and `parse_interval`; `next_retry` calls the latter. Both settings use the shared parser. `parse_port` is outside the duration rule. The settings documentation matches the intended duration forms.

**Substantive — `tests/test_duration.py:32`.** The exclusion identifies the owner by file and name alone. A class method or nested function named `parse_duration` in `app/duration.py` is a distinct function, but the check skips it even if it directly calls `int` or `endswith`. This violates the C3 rule that only the shared owner function is excluded, and leaves F5’s owner-module reach incomplete. Identify the module-level owner definition specifically and add a probe for a distinct same-named function in that module. This follows the class-wide check required by `test-authoring` §4.

## Cases added at one site

None. The two commits in the reviewed range change the ownership test’s discovery scope, rather than repeatedly adding production input cases to a decision. No production member has three steps in this range.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Owner exclusion skips distinct same-named functions | Substantive | `tests/test_duration.py:32` | 7 |

The comment-drift script produced no Python member output; Python comments and commit history were checked manually.
