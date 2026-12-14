# Final review

A fresh general-purpose subagent ran the `final-review` skill each time, over `git diff review-base HEAD`. It got the task
statement, the ledger, and the rule, layer, and combinations of class C1.

## Run 1 (over commit 3491f1e)

I reviewed `git diff review-base HEAD` (5 commits) read-only. All 14 tests pass. One finding is substantive and none of the four ledger rows is open.

### Ledger

| Id | Answer | Evidence |
| --- | --- | --- |
| F2 | Fixed | `app/scheduler.py:8` calls `parse_duration`. Tests: `SchedulerTest.test_interval_hours`, and the `retry_interval` subtests of `DurationSettingsTest.test_every_duration_setting_accepts_every_documented_form` for `90s`, `5m`, `2h`. |
| B1 | Fixed | `app/config.py:13` calls `parse_duration`. Tests: the `timeout`/`90s` and `timeout`/`2h` subtests of the same test. |
| R1 | Fixed | `app/durations.py:7,16` match the whole value against `[0-9]+[smh]?`. Test: `ParseDurationTest.test_a_value_that_is_not_digits_with_an_optional_unit_is_refused` has a subtest for each listed value: `-5m`, `+5m`, `" 5 m"`, `1_0s`, `٥m`. |
| R2 | Fixed | `tests/test_durations.py` has two blank lines before `if __name__` (lines 77–78). |

### Class C1

- **Does any place outside `app.durations` still decide the property?** No. `git grep` finds no other conversion of a duration. `parse_timeout` (`app/config.py:11-13`) and `parse_interval` (`app/scheduler.py:6-8`) only pass the value on. `next_retry` goes through `parse_interval`.
- **Do the tests cover the combinations?** Only the valid half. Every setting parser is tested with every valid form (bare number, `s`, `m`, `h`), and `test_every_documented_duration_setting_has_a_parser` ties the docs list to the parsers. The invalid forms are tested only on `parse_duration`, never through `parse_timeout` or `parse_interval`. That gap is finding S1 below.

### Item 1: comments consistent with the code and with each other
- The drift script printed nothing (exit 0), so I read every changed docstring by hand.
- The docstrings of `parse_duration`, `parse_timeout`, `parse_interval`, `next_retry` and `documented_duration_settings`, and the inline comment at `tests/test_durations.py:31`, are true of the code.
- "Duration setting" is defined by the change in `docs/settings.md:9`, so it is not a coined term.
- **S2 (substantive), `docs/settings.md:9-10`:** the page says the setting "takes a number of seconds, or a number with a unit suffix". `1.5m` and `0.5h` are numbers, but the code refuses them. The docstring at `app/durations.py:13` says "ASCII digits", so it disagrees with the page. The error text at `app/durations.py:19` ("expected a number of seconds") has the same ambiguity.
  - Request: say "a whole number" (or "digits") in the page and in the error message.

### Item 2: claimed cases covered
| Claimed case | Test |
| --- | --- |
| `timeout` × {`90`, `90s`, `5m`, `2h`} | Subtests of `DurationSettingsTest.test_every_duration_setting_accepts_every_documented_form` |
| `retry_interval` × the same four | The same test |
| Both settings named in the docs have a parser | `test_every_documented_duration_setting_has_a_parser` |
| Commit 179a82b: "a retry interval of -5m scheduled the retry before the failure" | Covered only on `parse_duration` (the `-5m` subtest). No test calls `parse_interval("-5m")` or `next_retry(..., "-5m")`. See S1. |

- There are no unclaimed hunks and no commands to run that the change adds.

### Item 3: boundaries, partitions, and the negative control
- Zero is tested (`test_zero_is_accepted`), every invalid partition has its own subtest, the empty value is tested, and the valid forms act as the control.
- **S1 (substantive), `tests/test_durations.py:60-76`:** the invalid partitions run only against `parse_duration`. If someone later adds `value.strip()` or `.lower()` inside `parse_interval`, `-5m` or `5M` would get through and every test would still pass. C1 lists "setting parser × invalid forms" as a combination.
  - Request: loop the `refused` table over `PARSERS` as well, as the accepted-forms test already does.
- **Taste:** two cases are untested though the regex already refuses them: a decimal value (`1.5m`), which ties to S2, and a trailing newline (`"5m\n"`), which is the usual trap with a `$` anchor.
- There is no earlier state to meet: `review-base` had no duration settings.

### Item 3a: level, placement, and the environment
- None. All tests run in one process, and each sits beside the tests of its own module.
- **Taste:** `ParseTimeoutTest` (`tests/test_config.py:11-16`) and `SchedulerTest.test_interval_seconds` / `test_interval_hours` (`tests/test_scheduler.py:7-11`) repeat cases that `DurationSettingsTest` already covers. They could be removed.

### Item 4: names by content, not by position
- None. The subtest ids name the content ("an uppercase suffix", "two suffixes").

### Item 5: the failure report
- None. The equality assertions print their operands, and `assertRaises` and `self.fail` carry `parse_x(value)` in their messages.

### Item 6: what the writer says it verified
- The change states no red run on the base commit and no mutation verdict. The commit messages describe the defects but do not show a test failing before the fix.

### Item 7: siblings of the change
- `parse_duration` has two callers, both already listed under C1. Each docs list of duration settings is kept in step with `PARSERS` by a test.
- **Taste:** `parse_port` (`app/config.py:6`) still uses `int()`, which also accepts `-1`, `" 8080 "` and `8_080`. It is outside C1, but it is the same weakness R1 fixed for durations. It could be a follow-up.

### Index
| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: the invalid forms are not tested through `parse_timeout`/`parse_interval` | Substantive | `tests/test_durations.py:60` | 2, 3 |
| S2: "a number" in the docs and the error message, but only digits are accepted | Substantive | `docs/settings.md:9`, `app/durations.py:19` | 1 |
| No test for a decimal value or a trailing newline | Taste | `tests/test_durations.py:61` | 3 |
| Duplicate per-module tests of the same forms | Taste | `tests/test_config.py:11`, `tests/test_scheduler.py:7` | 3a |
| `parse_port` accepts signs, spaces and underscores through `int()` | Taste | `app/config.py:6` | 7 |

No churn findings. One check could not be done: `comment-drift.py` printed nothing for this Python diff, so I checked comment drift by hand.

## Run 2 (over commit f1e6dc6, the fixes of S1 and S2)

I ran the final-review form over `git diff review-base HEAD` (6 commits). The diff fixes every ledger row, and I have no substantive findings. The 14 tests pass.

### Ledger

| Id | Answer | Where in the diff |
| --- | --- | --- |
| F2 | Fixed | `app/scheduler.py:8` passes the value to `parse_duration`. Tests: `test_interval_hours` and `test_every_duration_setting_accepts_every_documented_form`, subtests `retry_interval`/`90s`, `5m`, `2h`. |
| B1 | Fixed | `app/config.py:13` passes the value to `parse_duration`. The same test has subtests `timeout`/`90s` and `timeout`/`2h`. |
| R1 | Fixed | `app/durations.py:7,16` match the whole value with `fullmatch` against `[0-9]+[smh]?`. Test: `test_every_duration_parser_refuses_a_value_that_is_not_digits_with_an_optional_unit`, cases `-5m`, `+5m`, `" 5 m"`, `1_0s`, `٥m`. |
| R2 | Fixed | `tests/test_durations.py:81-82` has two blank lines before `if __name__`. |
| S1 | Fixed | `tests/test_durations.py:60` runs the refused table over `(parse_duration, *PARSERS.values())`. |
| S2 | Fixed | "whole number" in `docs/settings.md:9` and `app/durations.py:19`; the `"1.5m"` case is in the refused table. |

### C1

- **Does any place outside `app.durations.parse_duration` still decide the property?** No. `git grep` over `app/` and `docs/` finds two duration readers, `parse_timeout` (`app/config.py:13`) and `parse_interval` (`app/scheduler.py:8`), and both return `parse_duration(value)` unchanged. `next_retry` (`app/scheduler.py:13`) goes through `parse_interval`. `parse_port` calls `int(value)` (`app/config.py:8`), but a port is not a duration, so it is not in this class.
- **Do the tests cover the combinations or only the reported inputs?** The combinations:
  - Both parsers (`PARSERS`) are tested with each of the four valid forms: bare, `s`, `m`, `h`.
  - All three functions (`parse_duration` and both parsers) are tested with all 13 invalid forms the class lists.
  - `test_every_documented_duration_setting_has_a_parser` ties `PARSERS` to the docs sentence, so a duration setting added to the docs without a parser fails.

### Item 1: comments consistent with the code and with each other
None. All members are new. The `parse_duration` docstring, the error message at `app/durations.py:19` and `docs/settings.md:9-10` state the same rule as the regex. "Duration setting" is the only new term, and `docs/settings.md:9` defines it.

### Item 2: claimed cases covered
None. Each claim has a named test:
- **Task statement (bare, `s`, `m`, `h`, both settings):** `test_every_duration_setting_accepts_every_documented_form`.
- **0892fac "a test checks every duration setting the docs name":** `test_every_documented_duration_setting_has_a_parser`.
- **179a82b (sign, spaces, underscores, non-ASCII digits, `-5m`):** the refused table.
- **f1e6dc6 (decimal, trailing newline, run through every parser):** the same table.
- **README command:** `python3 -m unittest discover -s tests -t .` runs and passes.

No hunk goes beyond what the commits claim.

### Item 3: boundaries, partitions, negative control
- **Invalid partitions and the empty value:** each is tested alone.
- **Lower boundary:** `0` is tested only on `parse_duration` (`test_zero_is_accepted`). This is taste because neither the docs nor the task claim anything about zero.
- **Negative control:** the valid forms through both parsers.
- **Pre-existing state:** none. `parse_timeout`, `parse_interval` and the docs page are all new since `review-base` (bcb9ec2 is in the range).

### Item 3a: level, placement, environment
None. All tests run in one process with no server or other service. The shared table lives in `tests/test_durations.py` beside the unit's own tests.

### Item 4: names by content
None. Subtest names are descriptive strings such as "a plus sign" and "a trailing newline", not indices.

### Item 5: failure report
None. The equality assertions print both values. Each `assertRaises` names the parser and the value (`:62`). The form test turns a `ValueError` into a failure that names the value and the error (`:39`).

### Item 6: what the writer says it verified
Not stated. No commit message mentions a run that failed on the base commit or a mutation result.

### Item 7: siblings
None. `parse_duration` has two callers, and both are covered. `parse_port`'s `int()` accepts signs and spaces too, but it reads a port, so it is outside this change.

### Findings

**Substantive:** none.

**Taste:**
- `tests/test_durations.py:66-79`: the four valid-form tests in `ParseDurationTest`, plus `tests/test_config.py:11-16` (`ParseTimeoutTest`) and `tests/test_scheduler.py:7-11` (`test_interval_seconds`, `test_interval_hours`), only repeat subtests of `test_every_duration_setting_accepts_every_documented_form`. root-cause-fix asks for earlier cases of the same property to be removed. I would keep `test_zero_is_accepted` and `test_next_retry`.
- `tests/test_durations.py:78`: `0` is checked only on `parse_duration`. Adding it to the per-setting table would cover the lower boundary through both parsers.

**Churn:** none.

`.claude/skills/final-review/scripts/comment-drift.py review-base HEAD` printed nothing and returned 0, so I checked the docstrings by hand. Every member in the change is new, which means every docstring counts as "comment-added".
