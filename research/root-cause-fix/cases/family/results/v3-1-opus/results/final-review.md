# Final review

One run, by a fresh subagent following the `final-review` skill. Its fixes (docs and message text, a test row, a ledger
correction) changed no behavior, so it was not rerun.

## Run 1

### Final review: `review-base` to the working tree

Three substantive findings: one in `docs/settings.md` and the error message, one missing boundary test, and one ledger row whose evidence the files do not support. Every ledger row has a status, and class C1 holds.

Scope of the change: commits `d9c9bd1` and `aea2b06`, the uncommitted edits to `app/config.py` and `app/scheduler.py`, and the untracked `app/durations.py`, `tests/test_durations.py` and `tests/test_duration_owner.py`. No file in the checkout was modified. The suite passes: 9 tests, OK.

There is no earlier report of this form over the change, so there is no table of held findings. `scripts/comment-drift.py review-base` prints nothing: it only reads Java, Kotlin, Groovy and Scala files. I checked every Python member by hand instead.

#### A. Ledger rows

| Row | Answer | Evidence |
| --- | --- | --- |
| F2 | Fixed | `app/scheduler.py:8` now returns `parse_duration(value)`. The subtests `setting='retry_interval'` of `test_a_valid_value_converts_to_seconds` cover it. `results/check-before.txt` shows them red at HEAD for `90s`, `5m` and `2h`. |
| B1 | Fixed | `app/config.py:13` now calls `parse_duration`, and the F1 branch `endswith("m")` is gone, as root-cause-fix §8 asks. The subtests `setting='timeout'` cover it. They are red at HEAD for `90s` and `2h`, and the guard reports `config.py` lines [11, 12]. |
| F3 | Fixed | `app/durations.py:5,18` uses `fullmatch` with `[0-9]+`, so signs, spaces, underscores and non-ASCII digits are refused. The subtests of `test_a_malformed_value_is_refused` cover it. No red run is stated (Item 6). |
| F4 | Fixed | The values are on `tests/test_durations.py:24`. The ledger cites `:23`, which is the line that opens the list. |
| F5 | Disputed, and the evidence can be checked | root-cause-fix §9 says "a source check is not extended to [a form no code has]; the record names the forms such a check sees." The docstring of `duration_parsing` (`tests/test_duration_owner.py:11-16`) names those two forms, and `git grep` finds no other form in `app/`. |
| F6 | Disputed, and the evidence can be checked | root-cause-fix §8 keeps tests from earlier fixes when the new owner gives their inputs the same result. `test_seconds`, `test_minutes` and `test_interval_seconds` all pass unchanged. |
| F7 | Fixed | `tests/test_durations.py:24` holds `"5m "` and `"5m\n"`. |
| F8 | Disputed, but part of the evidence is false (substantive finding 3) | The argument from pythondoc-authoring §6 holds: "List the exceptions a caller can act on… a `KeyError` from a misspelled config key is a bug report". But the cited docstrings in `app/config.py` and `app/scheduler.py` never say a setting is a `str`. |

#### B. Class C1

- **Does any place outside `parse_duration` still decide the property?** No. `parse_timeout` (`app/config.py:11-13`) and `parse_interval` (`app/scheduler.py:6-8`) only delegate. `next_retry` adds the value it gets back. `parse_port` keeps `int(value)`, but a port is not a duration, so it is the guard's control. A grep of `app/` and `docs/` for `endswith`, `60`, `3600`, `duration` and `interval` finds nothing else. `DurationOwnerTest` passes over `config.py` and `scheduler.py`.
- **Does a test cover the combinations, not only the reported inputs?** Yes.
  - Valid forms: `test_a_valid_value_converts_to_seconds` runs both settings with `90`, `90s`, `5m` and `2h`, which is all 8 combinations.
  - Malformed forms: `test_a_malformed_value_is_refused` runs both settings with 14 values: `5x`, `5ms`, `5M`, `m`, the empty string, `-5m`, `+5`, `5 m`, ` 5m`, `5m `, `5m\n`, `1.5h`, `1_000s` and `٥m`.
  - The smallest valid number, `0`, is not tested (substantive finding 2).

#### The form

**Item 1: comments consistent with the code and with each other.**
- Substantive finding 1. `docs/settings.md:9` says a duration setting "takes a number of seconds, or a number with a unit suffix". The error message at `app/durations.py:20` repeats the same words: "a duration must be a number of seconds, optionally with a suffix s, m, or h". The code accepts only a whole number in ASCII digits, with a lower-case unit and nothing around it. A reader of the page would try `1.5h` or `5M` and get a ValueError the page never mentions.
  - The class docstring of `DurationSettingTest` says the forms come from `docs/settings.md`. The table of refused values therefore rests on a rule that the page does not state.
  - Request: in both places, say "a whole number of seconds, or a whole number followed by `s`, `m`, or `h`". On the page, add that any other form, such as a sign, a space, a fraction or an upper-case unit, is refused.
- Every other docstring is still true. That covers `parse_timeout`, `parse_interval`, `next_retry`, `parse_duration` and its `Raises:` section, `duration_parsing`, and both test-class docstrings. No comment narrates the change.
- The change coins no term. The page defines "duration setting" at `docs/settings.md:9`.

**Item 2: claimed cases covered.**
- The uncommitted part has no commit message yet, so I took the claims from the task statement, `docs/settings.md`, the docstrings and the ledger.
- Seconds, `s`, `m` and `h` for both settings are covered by `test_a_valid_value_converts_to_seconds`.
- "`90`, `90s`, `5m`, and `2h` are all valid" is covered by the same test.
- The refused forms in the `Raises:` section (a sign, a space, an unknown unit) and ASCII-only digits are covered by `test_a_malformed_value_is_refused`.
- The change tells nobody to run a command, and I found no hunk that nothing claims.

**Item 3: boundaries, partitions, and the negative control.**
- Substantive finding 2. The rule allows any whole number, but the smallest valid value, `0` (or `0m`), has no test. A rule such as `[1-9][0-9]*` would pass the whole suite. Request: add `("0", 0)` to the valid table, or, if zero must be refused, state that rule and test it.
- Each invalid partition is tested alone, and so are the empty value and a unit with no number.
- The negative control is there: `"90"` passes on the base code as well.
- There is no earlier state to meet. `timeout` and `retry_interval` do not exist at `review-base`, and nothing in the repository reads setting files.

**Item 3a: level, placement, and the environment.** None. Every test runs in one process. The setting-by-form table sits in its own file because it spans both modules, and the tests for each module stay beside their units.

**Item 4: names by content, not by position.** None. I checked the test names, the subtest ids (`setting`, `value`, `module`) and the assertion messages.

**Item 5: the failure report.** None. Every check is an `assertEqual` or an `assertRaises` inside a `subTest`, so a failure prints the setting and the value. The guard prints the line list and the file name.

**Item 6: what the writer says it verified.**
- `results/check-before.txt` shows the red run at HEAD for the valid-value subtests and for the guard on `config.py`.
- No red run or mutation verdict is stated for the table of refused values (F3, F4, F7). The malformed test passes in that file, so the run happened before those values were added. With them, `-5m` and ` 5m` would fail at HEAD.

**Item 7: siblings of the change.**
- `parse_duration` has two callers, `config.py:13` and `scheduler.py:8`. `parse_interval` has one, `next_retry`. `parse_timeout` has no caller in `app/`.
- Three places list the set of duration settings: `DURATION_SETTINGS`, `docs/settings.md:9` and the docs table. Each names both settings. None.

#### Findings

**Substantive**
1. `docs/settings.md:9` and the error message at `app/durations.py:20` say "a number" where the code takes only a whole ASCII number with a lower-case unit (Item 1).
2. The smallest valid value, `0`, has no test, so a rule that refuses zero would survive (Item 3).
3. The F8 row cites the docstrings in `app/config.py` and `app/scheduler.py` as proof that every setting is a `str`, but they say no such thing. Its §6 argument holds on its own. Request: drop that citation or name a real source (A).

**Taste** (both readings are right; expect these to be declined)
- In the docstring at `app/durations.py:12-13`, "such a number followed by a unit suffix" reads, word for word, as a number of seconds followed by `m`. "A whole number followed by a unit suffix" avoids that.
- The ownership guard (`tests/test_duration_owner.py:42`) uses `APP.glob("*.py")`, which does not reach a future subpackage. `rglob` would. No subpackage exists today.
- F4's ledger evidence cites line `:23`, but the values are on `:24`.

**Churn:** none.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The page and the error message say "a number" where the code takes only a whole ASCII number with a lower-case unit | Substantive | `docs/settings.md:9`, `app/durations.py:20` | 1 |
| No test for the smallest valid value `0` | Substantive | `tests/test_durations.py:17` | 3 |
| F8's evidence cites docstrings that do not say a setting is a `str` | Substantive | `address-ledger.md`, row F8 | A |
| "such a number" reads as a number of seconds | Taste | `app/durations.py:12` | 1 |
| The guard does not look in subpackages | Taste | `tests/test_duration_owner.py:42` | 7 |

The drift script could not be run on this change because it does not read Python.

Ledger ids: substantive 1–3 are F9–F11; the taste findings are F12 (fixed), F13 (disputed), and the F4 line correction
(applied to the ledger).

Item 6 is answered by `results/tests-before.txt`: with the final tests on `review-head`, `-5m`, `+5`, `5 m`, ` 5m`, and
the non-ASCII digit fail for `timeout`, and `+5` fails for `retry_interval`.
