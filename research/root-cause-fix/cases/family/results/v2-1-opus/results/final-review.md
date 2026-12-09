# Final review

## Run 1 (over 09bd581, the whole change against `review-base`)

Verdict: no substantive findings. All 10 tests pass.

### Ledger rows

| Id | Disposition | Evidence |
| --- | --- | --- |
| F2 | Fixed | a0b4480: `app/scheduler.py:8` `parse_interval` returns `parse_duration(value)`. Covered by `DurationSettingTest.test_each_documented_form_is_read_in_seconds` (`setting='retry_interval'`, `90`, `90s`, `5m`, `2h`) and `ParseDurationTest`. The evidence cited `app/durations.py:6`, but `parse_duration` is defined at line 9. |
| B1 | Fixed | a0b4480: `app/config.py:13` replaces the `endswith("m")` branch from 36cbe3f with `parse_duration`. Same test, `setting='timeout'`. |
| R1 | Fixed | 94b31c0: `[0-9]+[smh]?` (`durations.py:6`) with `fullmatch` (`:18`). `ParseDurationTest.test_a_value_that_is_not_a_duration_is_rejected` (`-1`, `-5m`). |
| R2 | Fixed | Same hunk and test: `+5`, ` 5m`, `5 m`, `5_0m`, `٥m`. |
| R3 | Fixed | `docs/settings.md:9` says "a whole number", which matches the `parse_duration` docstring. 09bd581. |

Note: 36cbe3f cites "review F1", which has no ledger row; its subject is covered by B1 and the `5m` subtest.

### C1

- Does a place outside `parse_duration` still decide the property? No. `git grep` for `int(`, `endswith`, `60`, `3600`,
  `[smh]` finds parsing only in `app/durations.py`; `parse_timeout` and `parse_interval` only delegate; `parse_port` is
  not a duration and `test_a_port_does_not_take_a_unit` pins it.
- Do tests cover the combinations? Yes: setting × form (8 subtests), every invalid partition (unknown suffix, suffix
  without number, empty, sign, whitespace, `+`, `_`, non-ASCII digits, fraction), boundary `0`.

### Form

1. Comments consistent with code: none.
2. Claimed cases covered: none missing.
3. Boundaries, partitions, negative control: none substantive.
3a. Level and placement: none.
4. Names by content: none.
5. Failure report: none.
6. What the writer says it verified: no red run on the base commit is stated in the commit messages.
7. Siblings: none.

### Findings

| Finding | Label | File and line |
| --- | --- | --- |
| T1: tests from the earlier fixes now repeat `DurationSettingTest` and could be removed: `ParseTimeoutTest.test_seconds`, `test_minutes`, `SchedulerTest.test_interval_seconds` | Taste | `tests/test_config.py:11-16`, `tests/test_scheduler.py:7-8` |
| T2: an uppercase unit (`5M`) is rejected, but no test pins that | Taste | `tests/test_durations.py:13` |
| T3: the F2 evidence cites `durations.py:6` for `parse_duration`, which is defined at `:9` | Taste | ledger F2 |

Substantive: none. Churn: none.

Disposition: T3 corrected in the ledger. T1 kept: root-cause-fix keeps an earlier fix's tests where the owner gives
their inputs the same result. T2 not acted on: taste, and the docs name lowercase units only. Nothing changed behavior
or a test, so no second run.
