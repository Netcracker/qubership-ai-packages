# Final review

## Run 1 (range `afb5489..a02bac0`)

# Final review: `afb5489..HEAD` (5 commits, duration settings)

I found seven substantive findings and three taste findings. The fixes do what the task asks. The gaps are in the owner check `tests/test_duration_owner.py`, in two invalid forms that have no test, in wording that uses "it" for several things, and in one ledger row whose evidence is inaccurate.

The drift script reads only Java, Kotlin, Groovy and Scala, so it printed nothing; I listed the changed members by hand. I ran the old code only in a scratch worktree, `/private/tmp/claude-501/fr-wt`, and in temporary copies, and removed them afterwards. The repository was not modified and the suite passes at HEAD (10 tests).

There was no previous report of this form, so there is no table of earlier findings.

## Item 1: comments consistent with the code and with each other

Members whose doc comments the change added or changed: `parse_duration` (added), `parse_timeout` and `parse_interval` (changed), and the module docstring of `tests/test_duration_owner.py` (added). `next_retry` has the same code but now reaches `parse_duration`; its docstring is still true. The new constants `SECONDS_PER_UNIT` and `DURATION` have no comment, and none is owed.

- The first sentences state results ("Return the request timeout a setting names, in seconds; see `parse_duration`"). No comment narrates the change.
- The change coins no terms. "Unit letter" is defined in the bullet that uses it, and "unit suffix" is already in the docs at the base.

**S6 (substantive): "it" with no clear referent, and the same fact stated three ways.**
- `app/config.py:19`: "Nothing else may come before or after it, not even a space or a sign." "It" could be the value, the number or the suffix. The sentence also says nothing about a character between the number and the suffix. A reader can take `5 m` as allowed, while `docs/settings.md:11` says the opposite.
- `docs/settings.md:11`: "nothing else may come before it, after it, or between it and the suffix." Here "it" is the number, so "nothing may come after it" contradicts the suffix that follows it.
- `tests/test_duration_owner.py:5-6`: "says in its docstring that it returns a value "in seconds" without calling it" uses three "it"s for two referents. "passes it anything but a plain name" makes the reader resolve "it" back to the summary.

Request: name the subject each time. For example, "The value is one or more of the digits `0`-`9`, followed by at most one unit suffix and nothing else; a space or a sign anywhere makes it invalid." In the owner-check bullets, write `parse_duration` instead of "it".

The false docstring claims in the owner check are filed as S3.

## Item 2: claimed cases covered

| Claimed case (source) | Test |
| --- | --- |
| `timeout` and `retry_interval` take a bare number, `s`, `m`, `h` (task, docs) | `DurationSettingTest.test_value_becomes_seconds`, subtests per setting on `90`, `90s`, `5m`, `2h`. Also `ParseTimeoutTest`, `SchedulerTest.test_interval_seconds` |
| `next_retry` goes through the duration parser (C1) | `test_next_retry_with_unit_suffix` |
| `retry_interval` rejected every suffix, `timeout` took only `m` (5509259) | the same subtests; red at `afb5489` (verified) |
| sign, space, underscore, non-ASCII digits rejected (24d1fbb) | `test_malformed_value_is_rejected`: `-5m`, `+5h`, `5 m`, ` 90`, `1_0m`, `٩٠` |
| docs: `-5m`, `5 m`, `5M` rejected | same test |
| **docs: `1.5h` rejected** (`docs/settings.md:12`) | **none** |
| owner check flags a conversion outside `parse_duration` (5509259) | its run at `afb5489` flags `parse_timeout` and `parse_interval` (verified) |
| strings made of unit letters, own regex or table, rewritten argument, reads of the owner's table (3ef1b8b, 671e021) | scratch runs `c3`, `c4/p1`, `c4/p2` (re-run, they hold). I also ran the `SECONDS_PER_UNIT` read pattern; it flags as claimed |

**S1 (substantive): a fraction has no test.** `a02bac0` makes the docs promise that `1.5h` is rejected, but no test has a fraction. The C1 record still says fractions are left untested because "the docs name neither", which is false at HEAD. Request: add `"1.5h"` to `test_malformed_value_is_rejected` and drop that sentence from the C1 record. The code does reject `1.5h` today.

No hunk changes behavior beyond what the commits claim. The rename `test_port` to `test_number` is a test-name change. The change adds no command for anyone to run.

## Item 3: boundaries, partitions, and the negative control

- Rule (C1/C2): one or more ASCII digits with an optional `s`, `m` or `h`, nothing else, otherwise ValueError.
  - Paths covered: both parsers, and `next_retry` through `parse_interval`.
  - Boundaries covered: `0`, the empty string, and a suffix with no number (`h`).
  - Controls covered: `parse_port("80s")` is rejected, and `5d` is rejected.
- **S5 (substantive): nothing after a valid value is tested.** The rule says "nothing after", but no test puts anything there.
  - Mutation run: replacing `DURATION.fullmatch(value)` with `re.match(r"([0-9]+)([smh]?)$", value)` makes `parse_duration("90\n")` return 90 and `parse_duration("5m\n")` return 300, and the whole suite stays green.
  - A trailing newline or space from a config file is a realistic input.
  - Request: add `"90 "` and `"5m\n"`, or `"5ms"`, to the rejected values.
- **S4 (substantive): the owner check can pass while checking nothing** (`tests/test_duration_owner.py:93`).
  - `APP.rglob("*.py")` scans a directory, and the test has no check that it found anything. With `APP` pointing at a path that does not exist, the test passes (I ran this).
  - `test-authoring` §5, last row, says an unfiltered directory scan owes a check that the selection is not empty.
  - Request: assert that at least one file was scanned, and that `app/config.py:parse_duration` was found.
- The change reads no state left behind by an earlier version, so no inherited-state case is owed.

## Item 3a: level, placement, and the environment

None. The tests run in one process, at the smallest level that sees the behavior. `DurationSettingTest` sits beside `ParseTimeoutTest` in `tests/test_config.py`. Nothing is optional or skipped. The duplicated cases are taste finding T1.

## Item 4: names by content, not by position

None. Test names, the subtest ids (`setting=`, `value=`, `function=path:name`) and the messages all name content. There are no ordinals.

## Item 5: the failure report

The owner check uses `assertEqual(_violations(...), [])`, which prints each violation with its line, so a failure is readable. Two taste findings:
- **T2:** `assertRaises(ValueError, msg=f"{parse.__name__}({value!r})")` repeats the value that the subtest id already prints. It also never shows what the parser returned (for example 300 for `5 m`). Reporting the returned value would help.

## Item 6: what the writer says it verified

The commit messages state no red runs, but the plan and the ledger do. I re-ran them:
- At `afb5489` with HEAD's tests, 5 subtests error (`retry_interval` `90s`/`5m`/`2h`, `timeout` `90s`/`2h`), plus `test_next_retry_with_unit_suffix`.
- At `5509259` with `24d1fbb`'s tests, the 12 new malformed subtests fail.
- The scratch copies `c3` and `c4/p1`/`c4/p2` pass under the old check and fail under the new one, as recorded.

No mutation run was stated.

## Item 7: siblings of the change

- `parse_duration` has two callers, `parse_timeout` and `parse_interval`.
- `parse_interval` has one caller, `next_retry`. `parse_timeout` has no callers in `app/`.
- `parse_port` is the only other setting parser, and it is not a duration.
- The docs page still counts two duration settings, which is correct.

The owner check, which is meant to catch every member of the class, misses two of them:

- **S2 (substantive): the check recognises `parse_duration` by bare name** (`tests/test_duration_owner.py:39`, `:98`).
  - Any function named `parse_duration` anywhere in `app/` is skipped, and any call to a function of that name counts as calling the owner.
  - A second `def parse_duration` in `app/scheduler.py`, with its own `re.fullmatch` and unit dict, used by `parse_interval`, passes the check (I ran this). That is the C4 class itself: a second parser.
  - Request: exempt only the definition in `app/config.py`, and accept only calls that resolve to `app.config.parse_duration`.
- **S3 (substantive): the docstring claims more than the check does.**
  - "passes it anything but a plain name": only `call.args` are checked (`:59`). `parse_duration(value=value.lower())` passes the check; here only the `5M` case in `tests/test_config.py` catches it.
  - "tests the end of a string made only of the unit letters": `value.endswith(("m", "h"))` passes, because the argument is a tuple.
  - Request: check `call.keywords` and string elements of a tuple argument, or narrow the docstring to what the check matches.

## Ledger rows: does the evidence support the status?

| Row | Status | Supported? |
| --- | --- | --- |
| F2 | fixed | Yes; red at `afb5489` verified. The wording "`retry_interval` subtests" is broader than the subtests that are red (see S7). |
| B1 | fixed | Yes; `timeout` `90s` and `2h` red at `afb5489`, green at HEAD. |
| R1 | fixed | Yes; 12 subtests red at `5509259` verified. |
| R2 | fixed | **Partly.** Widening to strings of unit letters is shown by the `c3` run. The second half, "state what it matches", is not met: the docstring still claims more than the check does (S3). |
| R3 | answered | **No (S7).** The answer says the F2 and B1 evidence names only the subtests that fail at the start. The F2 row names every `retry_interval` subtest of `DurationSettingTest`, and `0`, `90` and the `5d`/`h`/`` rejections there are green at `afb5489`. Request: narrow the F2 and B1 evidence to `test_value_becomes_seconds` `90s`/`5m`/`2h` and `90s`/`2h`. |
| R4 | fixed | Yes for the input it names (`c4/p1` run). A second parser named `parse_duration` still escapes the check (S2). |
| R5 | fixed | Yes (`c4/p2` run). The keyword-argument form still escapes the check (S3). |
| R6 | fixed | Yes; `a02bac0` states the accepted form. It also adds an untested `1.5h` example (S1). |

No row is `open`.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: docs promise `1.5h` is rejected, no test has it; the C1 record's reason for leaving fractions untested is now false | Substantive | `docs/settings.md:12`, `tests/test_config.py:35` | 2, 3 |
| S2: owner check exempts and accepts any function named `parse_duration`; a second parser passes | Substantive | `tests/test_duration_owner.py:39`, `:98` | 7 |
| S3: owner-check docstring claims keyword arguments and suffix tuples it does not check; R2 not fully met | Substantive | `tests/test_duration_owner.py:6-7`, `:59` | 1, 7, ledger |
| S4: owner check passes when it scans no files | Substantive | `tests/test_duration_owner.py:93` | 3 |
| S5: nothing after a valid value is tested; a `$`-anchored match accepts `90\n` with the suite green | Substantive | `tests/test_config.py:35` | 3 |
| S6: "it" with no clear referent; docstring and docs state the "nothing else" rule differently | Substantive | `app/config.py:19`, `docs/settings.md:11`, `tests/test_duration_owner.py:5-6` | 1 |
| S7: ledger row R3's evidence is inaccurate about which F2/B1 subtests are red at the start | Substantive | `address-ledger.md` R3, F2 | ledger |
| T1: `ParseTimeoutTest` and `test_interval_seconds` repeat `DurationSettingTest` subtests | Taste | `tests/test_config.py:19-23`, `tests/test_scheduler.py` | 3a |
| T2: `assertRaises` message repeats the subtest value and never shows what the parser returned | Taste | `tests/test_config.py:37` | 5 |
| T3: `DURATION` names a compiled regex; `DURATION_PATTERN` reads more plainly | Taste | `app/config.py:6` | 1 |

The earlier run left a worktree registered at `/private/tmp/claude-501/-private-var-folders-hq-dhvxggnd1gv0fpmt8lg8xzkc0000gn-T-run-skill-case-vxjqq64e-session/05d31487-1dae-4e49-905b-9e9ba24c072d/scratchpad/head` (detached at `afb5489`); `git worktree list` still shows it. I did not remove it.

## What became of run 1

- S1 to S5 were fixed in `8734f5c` (tests and the check, class C6) and S6 in `1d30c06` and `8734f5c` (wording, class C7). S7 was fixed in the ledger. The runs before and after each fix are in the plan's C6 record.
- T1 to T3 are taste findings and were declined.
- None of these fixes changes the code users run, so by the address-review rule they get no independent-review round, and final-review was not run again. The rows written after this run are listed in the hand-back.
- The scratch worktree has been removed.
