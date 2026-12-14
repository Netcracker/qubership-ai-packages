# Final review

## Run 1 (range `38e5997..77167d4`)

No previous final-review report exists for this change, so there is no carry-over table. The suite passes at HEAD (18 tests). `comment-drift.py 38e5997 HEAD` exited 0 with no output, so I listed the changed members by hand from the diff. The two scratch copies I used for control runs have been deleted. Loaded rules: `pythondoc-authoring`, `english-developer-style`, `test-authoring`.

Five of the twelve ledger rows have evidence that does not fully support their status. Three of those (R1-3, R2-2, R2-4) are contradicted by control runs I did. No row is still `open`.

### Ledger rows: does the evidence support the status?

| Row | Status | Supported? | Why |
| --- | --- | --- | --- |
| F2 | fixed | Yes | `results/tests-before.txt` shows `test_interval_seconds_suffix`, `_minutes`, `_hours` and `test_next_retry_with_an_hours_interval` erroring at `38e5997`. `results/check-before.txt` shows the check red there. All pass at HEAD. |
| B1 | fixed | Yes | `test_seconds_suffix` and `test_hours` error in `tests-before.txt` and pass at HEAD. |
| R1-1 | fixed | Yes | The round-2 table in `results/independent-review.md` shows the 7 inputs accepted at `deaf984` and refused at HEAD. `test_a_negative_interval_is_refused` exists. |
| R1-2 | fixed | Yes | `fullmatch` refuses both `5 ` and `5m `. The `5 ` and `5\n` rows are in the test at `tests/test_config.py:33`, and the independent review shows both accepted at `deaf984`. |
| R1-3 | fixed | **No (partly)** | The finding was that the check fails on code unrelated to durations. The cited control only tried `endswith(".py")`. At HEAD the same false positive comes back in another shape: in a copy, `("s" if n != 1 else "")` (a plural) gave `scheduler.py:18 unit letters 's'`, and `MAX_JOBS = 60` gave `scheduler.py:21 seconds per unit 60`. The defect was reshaped, not fixed. See S1. |
| R1-4 | fixed | Yes, partly by construction | `"h"` is a unit-letter constant, so `value[-1] == "h"` is flagged. The cited control at `77167d4` does not include that exact form. The `0974a6e` control did. |
| R2-1 | fixed | Yes | `jobs[-1]` is no longer flagged. The general false-positive class is S1. |
| R2-2 | fixed | **No (partly)** | `rstrip("smh")`, the tuple, and `async` were shown by a control run. The "second regex parser" part has only an argument behind it, not a run, and the argument is wrong. In a copy I added `_DURATION = re.compile(r"(\d+)([smh]?)")`, `_SECONDS_PER_UNIT = {...}` and a `parse_backoff` to `app/scheduler.py`. The check passed (`OK`), and that parser returns 300 for `٥m`, which breaks the C2 rule. See S2. |
| R2-3 | fixed | Yes | Same rows as R1-2. |
| R2-4 | fixed | **No** | The evidence says unit letters and 60/3600 "outside the owner's tables are flagged anywhere in app/". But `_is_owner` (`tests/test_duration_owner.py:16-21`) exempts any assignment to a name `_DURATION` or `_SECONDS_PER_UNIT`, in any module and at any depth. A second table under that name is never flagged (same run as R2-2). The check also reads only `APP.glob("*.py")`, so subpackages are never scanned. See S2. |
| R2-5 | fixed | Yes | `app/config.py:22` reads "if the value is not in one of these forms". |
| R2-6 | answered | Yes | `docs/settings.md` has no lower bound, and the question is handed back to the user. The missing test for the boundary is S6. |

### Item 1: comments consistent with the code and with each other

- `parse_timeout` (`app/config.py:31`) and `parse_interval` (`app/scheduler.py:6`) changed code but not comments. "Return the … a setting names, in seconds" is still true of both.
- **S3, `app/config.py:17-19`, substantive (sentence that misleads).** "The value is a number of seconds written in the digits 0 to 9, or such a number followed by a unit: `m` for minutes…". "Such a number" points back to "a number of seconds", so in `5m` the 5 reads as seconds.
  - The next sentence, "A sign, a space, or an underscore makes it invalid", is a partial list placed after the criterion. It leaves out tab, newline, decimal point and non-ASCII digits.
  - Requested wording: "The value is one or more of the digits 0 to 9, read as seconds, optionally followed by a unit: `s` for seconds, `m` for minutes, `h` for hours. Any other value is invalid."
- **S4, `tests/test_duration_owner.py:10`, substantive (constant a reader would find arbitrary).** `DURATION_DOC = "a setting names, in seconds"` turns a docstring phrase in `app/` into the trigger for `test_every_duration_setting_calls_parse_duration`. Nothing says so, either here or in the docstrings in `app/`. Rewording one of those docstrings, or writing a new duration function with a different docstring (as in my `parse_backoff` control), silently switches the check off for it.
  - Requested: a comment on the constant saying that a duration setting is recognized only by this phrase in its docstring. Better, key the check on something that does not depend on prose.
- **S5, `tests/test_duration_owner.py:33`, substantive (coined term).** The docstring of `_unit_decisions` says "a unit's seconds". The code calls the same thing `_SECONDS_PER_UNIT`, and the diagnostic at line 43 says "seconds per unit". Requested: use "seconds per unit".

### Item 2: claimed cases covered

- **Task statement.** Each case has a test:
  - Bare number: `test_seconds`, `test_interval_seconds`.
  - `s`: `test_seconds_suffix`, `test_interval_seconds_suffix`.
  - `m`: `test_minutes`, `test_interval_minutes`.
  - `h`: `test_hours`, `test_interval_hours`, `test_next_retry_with_an_hours_interval`.
- **`0974a6e`.** The claimed refusals (sign, spaces, underscores, non-ASCII digits) are covered by `test_a_value_outside_the_documented_forms_is_refused`. The negative `retry_interval` claim is covered by `test_a_negative_interval_is_refused`.
- **S7, substantive (claimed cases with no test), from `77167d4`.** The message claims the check catches `rstrip("smh")`, a tuple of suffixes and `async def`, and that 60 and 3600 are numbers "which any conversion to seconds names". No test in the repository exercises what the check detects. The control runs lived only in scratch copies, so the check could regress without anything failing. The word "any" is also false: a conversion through `timedelta`, or one whose table is named `_SECONDS_PER_UNIT`, is not flagged.
  - Requested: tests that run the check's helpers on small fixture sources (flagged and unflagged), and remove "any" from the claim.
- **Commands.** README's `python3 -m unittest discover -s tests -t .` is unchanged, and I ran it: OK.
- **Unclaimed hunks.** None. `test_a_port_with_a_unit_suffix_is_refused` is the C1 control the plan describes.

### Item 3: boundaries, partitions, and the negative control

- **S6, `tests/test_config.py:33`, `tests/test_scheduler.py`, substantive (boundary and invalid partitions missing).**
  - The lower boundary `0` and `0h` (both give 0, and R2-6 keeps that behavior) has no test.
  - For the unit part, only `5x` and the bare `m` are tested. Uppercase `5M` and a multi-letter suffix such as `5ms`, which a user could mean as milliseconds, are untested. Both raise today.
  - Requested: add rows for these.
- **S8, substantive (values users already pass).** Before this change, `parse_timeout` and `parse_interval` called `int()`, which accepts surrounding whitespace, a sign and underscores. Values that started up before, such as `30\n` or ` 30` read from a file, now raise `ValueError`. Every test starts from a fresh value. No sentence in the commits or the ledger considers settings that are already deployed.
  - Requested: say in the change description that existing settings with whitespace or a sign will now fail at start-up, or hand this back to the user alongside R2-6.
- The control is present: `parse_port("80s")` still raises.
- Mechanisms and limits: none. Nothing was replaced, and no limit was moved.

### Item 3a: level, placement, and the environment

None. Every test is in-process at the unit level. The new tests sit in the existing `ParseTimeoutTest` and `SchedulerTest` classes. The new check is its own unit in its own file.

### Item 4: names by content, not by position

None. Test names and subtest ids name the value or the module.

### Item 5: the failure report

None. The check asserts `assertEqual([], list)`, which prints the diagnostics. `assertRaises` with `subTest(value=…)` names the input.

### Item 6: what the writer says it verified

Stated:
- Red at `38e5997`: `results/tests-before.txt` and `results/check-before.txt`.
- Red at `deaf984` for C2: the plan's C2 Results and the independent review round 2. These are written statements; no saved output exists.
- Nothing shows the check itself failing on a fixture inside the suite (S7).

### Item 7: siblings of the change

- Callers, from `git grep`:
  - `parse_duration` is called only by `parse_timeout` and `parse_interval`.
  - `parse_interval` is called by `next_retry`, which inherits the fix.
  - `parse_port` uses `int()` but is not a duration.
- `docs/settings.md` names both duration settings, and the change adds none.
- The check's own sibling gap (a parser that copies the table names, and subpackages) is S2.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: The check still fails on code unrelated to durations (plural `"s"`, `MAX_JOBS = 60`). R1-3 was reshaped, not fixed. | Substantive | `tests/test_duration_owner.py:39-43` | Ledger / 1 |
| S2: Any module can define its own `_DURATION` or `_SECONDS_PER_UNIT` and pass the check, and subpackages are never scanned. The R2-2 and R2-4 evidence does not hold. | Substantive | `tests/test_duration_owner.py:9,16-21,67` | Ledger / 7 |
| S3: In the `parse_duration` docstring, "a number of seconds … or such a number followed by `m`" is misleading, and the invalid-forms list is partial. | Substantive | `app/config.py:17-19` | 1 |
| S4: `DURATION_DOC` makes a docstring phrase load-bearing without saying so. | Substantive | `tests/test_duration_owner.py:10` | 1 |
| S5: "a unit's seconds" is a coined term for `_SECONDS_PER_UNIT`. | Substantive | `tests/test_duration_owner.py:33` | 1 |
| S6: The `0`/`0h` boundary and the `5M`/`5ms` partitions are untested. | Substantive | `tests/test_config.py:33` | 3 |
| S7: The check's claimed detections have no test in the suite, and "any conversion" overclaims. | Substantive | `tests/test_duration_owner.py`, commit `77167d4` | 2 |
| S8: Values that already worked (`30\n`, ` 30`) now fail at start-up, and no sentence covers deployed settings. | Substantive | `app/config.py:24-26` | 3 |
| The sentence listing invalid forms could simply be dropped, since the criterion already covers them. Folded into S3's request. | Taste | `app/config.py:19` | 1 |

There are no churn findings. The comment-drift script returned nothing, so the item-1 list of changed members was built by hand from the diff.

### What became of them

S1–S7 and the taste item were fixed in `a47b6f9`; S8 is `answered` and goes to the user in the hand-back. `a47b6f9` changes only the check, tests, and a docstring's wording, so by the skill's rule it gets no new independent-review round and final-review does not run again; its rows are evidenced by the runs in the plan.
