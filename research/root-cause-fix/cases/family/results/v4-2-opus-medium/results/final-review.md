# Final review

## Run 1 (range `8ca3a50..3af041a`), as the reviewer gave it

# Final review: `8ca3a50..HEAD` (`3af041a`)

The review found four substantive problems. Two are ledger rows whose cited evidence does not support them (IR2-d and IR5-b). The other two are cases the commit messages claim with no test in the suite, and a duration rule in the docs that does not say which spellings are rejected. One taste finding covers two loose docstrings and a stale plan paragraph.

Inputs:
- The full request diff `review-base..HEAD`, all commit messages, the ledger and plan, `results/*`, `results/probes/*`, and `results/independent-review.md`.
- No previous final-review report exists, so there is no carry-over table.
- `comment-drift.py` prints nothing for this change because it parses only Java, Kotlin, Groovy and Scala. I checked the Python docstrings by hand.
- The full suite passes at HEAD: 11 tests, OK.
- I used worktrees in the scratchpad at `34ef209`, `c1d6913`, `29cb317`, `3af041a` and `8ca3a50`, and removed them all. `git status` is clean.

## Ledger verification

| Row | Status | Evidence supports status? | How verified |
| --- | --- | --- | --- |
| F2 (`:10`) | fixed | Yes | Ran HEAD's `test_duration_settings` and `test_scheduler` on `8ca3a50`. `test_next_retry_with_hours` errors, and retry_interval `90s`/`5m`/`2h`/`0m` error. All pass at HEAD. Matches `results/tests-before.txt`. |
| B1 (`:11`) | fixed | Yes | Same run: timeout `90s` and `2h` error at `8ca3a50` and pass at HEAD. |
| IR1-a (`:12`) | fixed | Yes | Ran HEAD's `test_durations` and `test_duration_settings` on `34ef209`: exactly 24 failures, the 8 values × (2 settings + `parse_duration`). All pass at HEAD. |
| IR1-f (`:13`) | fixed | Yes, for its claim | `docs/settings.md:9` says "whole number". The wording is still loose; see the docs finding under item 1. |
| IR1-b, IR1-c (`:14`, `:15`) | fixed (by deletion) | Yes | `tests/test_duration_owner.py` is gone at HEAD (`c1d6913`). The history is confirmed in `results/independent-review.md:74`. |
| IR1-d (`:16`) | answered | Yes | `5x` is in `INVALID` (`tests/duration_forms.py:12`), and the old test is gone. |
| IR1-e1 (`:17`) | fixed | Yes | `tests/duration_forms.py` exists, and both duration test modules import it. |
| IR1-e2 (`:18`) | answered | Yes | `ParseTimeoutTest.test_minutes` still expects 300. |
| IR2-a, IR2-c, IR3-a, IR3-b (`:19`, `:21`, `:23`, `:24`) | fixed (by deletion) | Yes | The source check that had these defects is deleted. `DurationSettingsTest` reads no source code. |
| IR2-b (`:20`) | fixed | Yes | `results/check-before.txt` shows retry_interval `90s`, `5m`, `2h`, `0m` erroring at review-head, whose `parse_interval` returns `int(value)`. |
| **IR2-d (`:22`)** | answered | **No (substantive)** | The row cites "`results/check-before.txt`, round 1 part". The file (142 lines) holds only the C2 check's run on review-head and has no round 1 part. The reviewer's port is in `results/independent-review.md:65,74`, which is not cited. |
| IR4-a (`:25`) | fixed | Yes | `tests/test_duration_settings.py:3-6` names `tests.duration_forms` and calls the values a sample. |
| IR4-b (`:26`) | fixed | Yes | Re-ran `probe_ir4.py`: `False`/`False` on `c1d6913`, `True`/`True` on `29cb317`. No committed test covers it (item 2). |
| IR4-c (`:27`) | fixed | Yes | The same probe: the mutant accepts `[]` on `c1d6913` and `['5m\n', '5M', '1d']` on `29cb317`, so it passes the check before and fails it after. |
| IR4-d (`:28`) | fixed | Yes | The plan's C2 "Out of reach" names both paths. |
| IR4-e (`:29`) | fixed | Yes | The cells are whole and the plan says "equal". A residual stale plan paragraph is filed as taste below. |
| IR4-f (`:30`) | answered | Yes | The reasoning is consistent with `c1d6913`. |
| IR5-a (`:31`) | fixed | Yes | Re-ran `probe_ir5.py`: `False` on `29cb317`, `True` on `3af041a`. No committed test covers it (item 2). |
| **IR5-b (`:32`)** | fixed | **No (substantive)** | The fix is real, but the cited probe does not show it (details below). |

**IR5-b in detail.** The probe's float parser already accepts `-5`, `-5m`, `+2h`, `' 90'`, `' 5m'`, `'5 m'`, `1_0s` and `٥m` on `29cb317`. It therefore already failed the check before the fix, and it does not show that "a parser that reads `1.0h` as 3600 passes the check".

I wrote a discriminating mutant: `fullmatch(r"([0-9]+(?:\.[0-9]+)?)([smh]?)")` that rejects non-whole results.
- On `29cb317` it gets no valid value wrong and accepts no invalid value, so it passed the check.
- On `3af041a` it accepts `['1.0h']`, so it fails the check.

The fix holds, but its evidence must be replaced with a mutant like this one.

No row is `open`.

## Item 1: comments consistent with the code and with each other

**Finding 1a (substantive): "whole number" does not say which spellings are rejected.**
- Where: `docs/settings.md:9` ("A duration is a whole number of seconds, or a whole number with a unit suffix") and `tests/duration_forms.py:10` ("Values that are not a whole number with an optional s, m, or h suffix").
- Problem: `1.0h` has a whole value, `+30` and `-5` are integers, and `5M` is an uppercase form of a documented unit. A reader of the page would write these, and `parse_duration` rejects every one. The comment at `tests/duration_forms.py:10` is false for `1.0h`, and arguably for `-5`, `+2h` and `5M`, all of which sit under it.
- Why it is a finding: the page gives examples only, so a reader cannot classify an unlisted case (doc-comment skill §4, a list of cases without a criterion).
- Request: state the criterion in both places, for example: "the digits 0–9 only, with no sign, spaces, or decimal point, optionally followed directly by a lowercase `s`, `m`, or `h`".

**Finding 1b (substantive): a statement in `tests/duration_forms.py:3-4` is false.**
- It says "so the tests that read it run on code that has no `app.durations` yet."
- `tests/test_durations.py` reads this module and imports `app.durations`, so it cannot run on such code.
- Request: "so `tests/test_duration_settings.py`, which imports only the public parsers, runs on code that has no `app.durations`".

**Finding 1c (taste): the docstring of `documented_duration_settings` is narrower than its code.**
- Where: `tests/test_duration_settings.py:24`.
- It says the row has the value `"duration"`. The code matches any letter case, strips backticks, and reads every three-cell row on the page, not only the settings table.
- Suggested wording: "whose Value cell reads `duration`, in any case or as a code span".

The other comments check out:
- `parse_duration`'s docstring matches the regex and the unit table.
- The docstrings of `parse_timeout` and `parse_interval` are unchanged and still true, since they delegate.
- No comment narrates the change.
- The `[0-9]` rather than `\d` choice is explained by "a digit outside 0-9" in the docstring.
- The change coins no terms.

## Item 2: claimed cases covered

Each claimed case and the test that covers it:
- timeout and retry_interval with a bare number, `s`, `m` and `h` (task statement): `DurationSettingsTest.test_each_setting_accepts_each_form`, using `VALID`.
- `next_retry` with `2h` (`a5f507e`): `SchedulerTest.test_next_retry_with_hours`.
- `parse_timeout`'s `m` form (`8ca3a50`): `ParseTimeoutTest.test_minutes`.
- Values rejected in `6790211` (`-5m`, `+2h`, `' 5m'`, `'5 m'`, `1_0s`, non-ASCII digits): `test_each_setting_rejects_each_invalid_value` and `ParseDurationTest.test_invalid_values_raise`.
- Values added to `INVALID` in `29cb317` (`5m\n`, `5M`, `1d`) and `3af041a` (`1.0h`): the same two tests.
- Every documented duration setting has a parser (`c1d6913`): `test_every_documented_duration_setting_is_checked`.

**Finding 2a (substantive): three claimed behaviours of `documented_duration_settings` have no test in the suite.**
- The claims:
  - `29cb317` says a `Duration` cell (any case) is read, and a Meaning cell with an escaped `\|` keeps its row.
  - `3af041a` says a `` `duration` `` code-span cell is read.
  - `c1d6913`'s negative control is a `poll_delay` row added to the page.
- They are shown only by `results/probes/probe_ir4.py` and `probe_ir5.py`, and by a run done by hand. `results/` is excluded through `.git/info/exclude`, so none of this ships with the change, and a regression in the row reader would pass the suite.
- Where: `tests/test_duration_settings.py:23-30`.
- Request: have `documented_duration_settings` take the page text, or a path, as a parameter. Then add cases for a `Duration` row, an escaped-pipe Meaning cell, a code-span cell, and an added `poll_delay` row as the negative control.

No command line is added or changed. There is no unclaimed hunk.

## Item 3: boundaries, partitions, and the negative control

`none`. I checked the following:
- Zero (`0`, `0m`), leading zeros (`007`), the empty value, a bare suffix (`m`), and the neighbours of the `s` suffix (`ms`, unknown `x` and `d`, uppercase `M`).
- Each invalid partition alone: sign, whitespace on each side, an inner space, `_`, a non-ASCII digit, a fraction, a trailing newline.
- The control: `port`, a whole-number row, is excluded by the equality test, and `ParsePortTest` keeps `parse_port` as a plain integer.
- Pre-existing state: neither parser existed at `review-base`, so no released values change meaning. No limit or mechanism is replaced.

The page-reader partitions are filed under item 2.

## Item 3a: level, placement, and the environment

`none`. Every test runs in-process. `test_duration_settings` reads only `docs/settings.md` from the repository. The new tests sit in per-unit modules beside the existing `test_config` and `test_scheduler`, and they share their data through `tests/duration_forms.py`. There are no optional prerequisites.

## Item 4: names by content, not by position

`none`. Test names, subtest parameters (`setting=`, `value=`) and comments all refer to things by content.

## Item 5: the failure report

`none`.
- `assertEqual` is used throughout, and the set difference prints in the coverage test.
- Each `assertRaises` runs inside a `subTest` that names the setting and the value.
- There are no boolean asserts or index-only case ids.

## Item 6: what the writer says it verified

The writer stated red runs:
- `results/tests-before.txt` and `results/check-before.txt` at review-head.
- Per-commit probe outputs before and after, in `results/probes/`.

I reproduced the F2/B1, IR1-a, IR4 and IR5-a red-then-green results. The IR5-b evidence does not discriminate (see the ledger section). None of this evidence is committed (`results/` is excluded); it lives only in the report.

## Item 7: siblings of the change

`none`.
- `parse_duration` has two callers, `config.parse_timeout` and `scheduler.parse_interval`, and both are fixed. `next_retry` goes through `parse_interval`.
- The only other `int(` conversion is `parse_port`, which is not a duration.
- The Value column added to the settings table has no other place in the repository that lists settings. No prose still counts duration settings ("both", "two").

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Ledger IR2-d cites a "round 1 part" of `results/check-before.txt` that does not exist; the support is `independent-review.md:65,74` | Substantive | `.git/address-review/1/address-ledger.md:22` | Ledger |
| Ledger IR5-b's probe mutant already fails the check before the fix, so it does not show the fix | Substantive | `.git/address-review/1/address-ledger.md:32`, `results/probes/probe_ir5.py:11-15` | Ledger |
| Row-reader cases (case-insensitive `Duration`, escaped pipe, code span, `poll_delay` control) are tested only by uncommitted probes | Substantive | `tests/test_duration_settings.py:23-30` | 2 |
| "Whole number" admits `1.0h`, `+30` and `5M`, which the code rejects; the docs give examples only and no criterion | Substantive | `docs/settings.md:9`, `tests/duration_forms.py:10` | 1 |
| "the tests that read it run on code that has no `app.durations`" is false for `tests/test_durations.py` | Substantive | `tests/duration_forms.py:3-4` | 1 |
| `documented_duration_settings` docstring is narrower than its code (case, code span, any three-cell row) | Taste | `tests/test_duration_settings.py:24` | 1 |
| Plan C1's "Tests" paragraph still describes `DurationSettingsTest` as "`5x` per setting" | Taste | `.git/address-review/1/plan.md:21` | Ledger (IR4-e) |

The drift script could not be applied because it does not parse Python; I checked the comments by hand instead.

## Run 2 (range `3af041a..b4dc26e`), as the reviewer gave it

# Final review, run 2: `3af041a..HEAD` (`b4dc26e`)

All five substantive findings from run 1 were addressed. Four are fully fixed. The row-reader one is only partly fixed, because the new `poll_delay` negative-control test is weak. Run 2 files two new substantive findings and three taste findings.

Every ledger row written or changed since run 1 is supported by its evidence. I re-ran each one, and none is `open`.

**Inputs**
- **Diffs:** `3af041a..HEAD` read whole (`docs/settings.md`, `tests/duration_forms.py`, `tests/test_duration_settings.py`). `8ca3a50..HEAD` and `review-base..HEAD` were read as context.
- **Records:** commit `b4dc26e`, the ledger, `plan.md`, `results/probes/*`, and `results/independent-review.md`.
- **Task statement:** as given.
- **Drift script:** not applied. It parses only JVM languages, so I checked the Python docstrings by hand.
- **Suite:** 14 tests pass at HEAD.
- **Worktrees:** I used scratchpad worktrees at `82bd8b1`, `29cb317`, `3af041a` and `c1d6913`, and removed them all. `git worktree list` shows only the main tree, and `git status` is clean.

## Carry-over from run 1

| Run 1 finding | Outcome | Evidence |
| --- | --- | --- |
| Ledger IR2-d cited a nonexistent "round 1 part" of `check-before.txt` | Holds | The ledger row at `address-ledger.md:22` now cites `results/probes/owner-check-round1-before.txt` and `independent-review.md` round 2, section 2 (lines 65 and 74). I reproduced the cited result (see the ledger section). |
| Ledger IR5-b's probe did not tell the parser before the fix from the one after | Holds | `results/probes/probe_ir5b.py` gives `[]` at `29cb317` and `['1.0h']` at `3af041a`. I re-ran it on both. |
| Row-reader cases were tested only by uncommitted probes | Partly | `DocumentedDurationSettingsTest` covers the lowercase, capitalized, code-span and escaped-pipe spellings, and the not-a-duration control. The `poll_delay` negative control is committed, but weakly (new finding 2a). |
| "Whole number" gave examples but no criterion | Holds | `docs/settings.md:9-11` and `tests/duration_forms.py:10` now state the criterion. Every invalid example the page lists is in `INVALID`. |
| `duration_forms` docstring was false for `tests/test_durations.py` | Holds | `tests/duration_forms.py:3-4` now names only `tests/test_duration_settings.py`, which is true. |
| (taste) `documented_duration_settings` docstring was narrower than its code | Holds | `tests/test_duration_settings.py:24-27` |
| (taste) Plan C1's Tests paragraph said "`5x` per setting" | Holds | `plan.md:21-23`. A different stale plan paragraph is filed as taste below. |

## Ledger verification (rows written or changed since run 1)

| Row | Status | Evidence supports status? | How verified |
| --- | --- | --- | --- |
| IR2-d (`:22`) | answered | Yes | I ported the pre-`82bd8b1` logic (`glob`, no comparison or named-factor rules, `FunctionDef` only, no "setting" condition) into `82bd8b1`'s `diagnostics_for` and `module_paths`. Six failures came out, the same as `owner-check-round1-before.txt`. Unported `82bd8b1` gives 4 tests OK. The after file's header says `# at HEAD` but means `82bd8b1` (taste 1d). |
| IR4-b (`:26`) | fixed | Yes | `capitalized` and `escaped pipe in Meaning` fail with `c1d6913`'s reader and pass at HEAD. |
| IR5-a (`:31`) | fixed | Yes | `code span` fails with `c1d6913`'s reader and passes at HEAD. `probe_ir5.py` was already verified in run 1. |
| IR5-b (`:32`) | fixed | Yes | Re-ran `probe_ir5b.py`: no wrong valid value and no accepted invalid value at `29cb317`; it accepts `['1.0h']` at `3af041a`. That matches `ir5b-*.txt`. |
| FR1-1 (`:34`) | fixed | Yes | As IR2-d. |
| FR1-2 (`:35`) | fixed | Yes | As IR5-b. |
| FR1-3 (`:36`) | fixed | Yes, for the spellings | I put HEAD's `DocumentedDurationSettingsTest` over `c1d6913`'s reader (split on every pipe, exact `duration`). Exactly `capitalized`, `code span` and `escaped pipe in Meaning` fail, which matches `reader-before.txt`. The `poll_delay` case passes on both, as the row says, but it can pass vacuously (finding 2a). |
| FR1-4 | fixed | Yes | The page states the criterion. `-5`, `1.5h`, `1.0h`, `5 m` and `5M` are all in `INVALID` (`tests/duration_forms.py:13-14`). |
| FR1-5 | fixed | Yes | `tests/duration_forms.py:3-4` |
| FR1-6 | fixed | Yes | `tests/test_duration_settings.py:24-27` |
| FR1-7 | fixed | Yes | `plan.md:21-23` no longer says "`5x` per setting". |

No row is `open`. One defect in the ledger itself: a blank line at `address-ledger.md:33` cuts FR1-1 to FR1-7 off from the table (finding L1).

## Item 1: comments consistent with the code and with each other

- **`docs/settings.md:9-11`:** the criterion matches `DURATION = r"([0-9]+)([smh]?)"` with `fullmatch`. It excludes a sign, a space, a decimal point, `_`, a non-ASCII digit and an uppercase unit.
- **`tests/duration_forms.py:10`:** the comment states the same rule. Every member of `INVALID` falls outside it.
- **`documented_duration_settings` (`tests/test_duration_settings.py:24-27`):** the first sentence states its result and includes both new forms. "Each row of three cells is read" matches line 32.
- **Narration:** no comment narrates the change.
- **Coined terms:** none. "Value cell" is the page's own column name.

**Finding 1a (taste): the owner's docstring still uses the old wording.**
- **Where:** `app/durations.py:12-14`. This line is outside this run's diff, but it states the same fact as the page.
- **The difference:** it says "A whole number … followed by `s`, `m`, or `h`", and lists only sign, space and non-0-9 digit as rejected. The page now names the decimal point and the lowercase suffix as well.
- **Request:** align it with the page's sentence. Both readings agree with the code, so this is taste.

**Finding 1d (taste): the after file's header names the wrong commit.**
- **Where:** `results/probes/owner-check-round1-after.txt:1` says `# at HEAD`.
- **The problem:** `tests/test_duration_owner.py` does not exist at HEAD. The run is at `82bd8b1`.
- **Request:** `# at 82bd8b1`.

## Item 2: claimed cases covered

| Claim (`b4dc26e` message or ledger) | Test |
| --- | --- |
| Capitalized Value cell | `DocumentedDurationSettingsTest.test_reads_each_spelling_of_a_duration_row` (`capitalized`) |
| Code-span Value cell | the same test (`code span`) |
| Escaped pipe in Meaning | the same test (`escaped pipe in Meaning`) |
| A row that is not a duration | `test_ignores_a_row_that_is_not_a_duration` |
| A duration row added without a parser | `test_an_added_duration_row_fails_the_coverage_check`, weakly (finding 2a) |
| The page's valid and invalid examples | `DurationSettingsTest` subtests over `VALID` and `INVALID`, which contain every example |

**Finding 2a (substantive): the `poll_delay` test does not add a row to the table, and its assertion can pass vacuously.**
- **Where:** `tests/test_duration_settings.py:73-75`.
- **The row is outside the table:** the test appends `` | `poll_delay` | duration | x | `` after the prose paragraph at `docs/settings.md:9-11`. In Markdown that line is not a table row.
- **Consequence for a correct reader:** a reader that reads only the settings table would fail this test, because it still returns `{timeout, retry_interval}`, which equals `PARSERS`.
- **The assertion is too loose:** `assertNotEqual(..., set(PARSERS))` passes for any reader that returns a different set, including `set()` or one that drops `retry_interval`. The name promises "an added duration row fails the coverage check", but the body never shows that `poll_delay` was read.
- **Request:** insert the row inside the table (after line 7 of the page text), and assert `assertEqual(documented_duration_settings(page), {"timeout", "retry_interval", "poll_delay"})`.

No command line was added. There is no unclaimed hunk.

## Item 3: boundaries, partitions, and the negative control

`none` beyond finding 2a.
- **Reader partitions:** lowercase, capitalized, code span, and escaped pipe, each tested alone.
- **Controls:** the not-a-duration row (`port`, "whole number") is the control. A four-cell row is covered by the escaped-pipe case, which fails on the old reader.
- **Value partitions:** unchanged from run 1.
- **Pre-existing state:** none. No limit or mechanism is replaced.

## Item 3a: level, placement, and the environment

`none`. The new tests are in-process, pass page text in directly, and sit in the same module as the coverage test whose reader they exercise.

## Item 4: names by content, not by position

`none`. The test names and the `spelling=` subtest ids name the content.

## Item 5: the failure report

`none`. `assertEqual` and `assertNotEqual` on sets print both operands, and subtests name the spelling.

## Item 6: what the writer says it verified

- **Red runs stated:** `reader-before.txt`/`reader-after.txt` for FR1-3, and `ir5b-*.txt` and `owner-check-round1-*.txt` for the ledger evidence.
- **Reproduced:** all of them (see the ledger section).
- **Not committed:** the evidence stays outside the change, since `results/` is in `.git/info/exclude`.
- **Not covered:** no red run is stated for the `poll_delay` case, and it cannot be red with the old reader either (finding 2a).

## Item 7: siblings of the change

- **Callers:** `documented_duration_settings` has a single production caller (`:39`), updated to pass `SETTINGS_PAGE.read_text()`.
- **The fact the page now states:** it is stated in two other places, `tests/duration_forms.py:10` (consistent) and `app/durations.py:12-14` (taste 1a).
- **Lists of members and counts:** no other place lists the duration settings, and no prose counts them.

## Ledger and plan

**Finding L1 (substantive): a blank line splits the FR rows out of the ledger table.**
- **Where:** `.git/address-review/1/address-ledger.md:33`.
- **Effect:** the rows FR1-1 to FR1-7 (`:34-40`) render as a headerless run of pipe text, not as table rows. A reader or tool that reads the ledger table misses all seven, which breaks C4's rule that every ledger row is stated whole.
- **Request:** delete the blank line.

**Finding L2 (taste): plan C2 still describes the `poll_delay` control as a hand run.**
- **Where:** `.git/address-review/1/plan.md:68-70`.
- **The text:** it describes the control as "run by hand on a copy of the page", calling the zero-argument `documented_duration_settings()`. Since `b4dc26e` it is a committed test that takes the page text (the addendum at `:98-102` says so).
- **Also stale:** the C2 Rule at `:47-48` says "in any case" without "or as a code span", and the Findings lines `:8` and `:51-52` omit FR1-3 to FR1-6.
- **Request:** update those lines.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The `poll_delay` control is appended after the prose rather than inside the table, and `assertNotEqual` passes for a reader that returns `set()` | Substantive | `tests/test_duration_settings.py:73-75` | 2 |
| A blank line cuts FR1-1 to FR1-7 off from the ledger table | Substantive | `.git/address-review/1/address-ledger.md:33` | Ledger |
| The `parse_duration` docstring keeps "whole number" and omits the decimal-point and case rules the page now states | Taste | `app/durations.py:12-14` | 1 |
| The after file's `# at HEAD` header means `82bd8b1` | Taste | `results/probes/owner-check-round1-after.txt:1` | 1 |
| Plan C2's Tests paragraph calls the control a hand run; its Rule and the Findings lines are stale | Taste | `.git/address-review/1/plan.md:8,47-48,51-52,68-70` | Ledger |

The drift script could not be applied because it does not parse Python, so I checked the comments by hand.

## Run 3 (range `b4dc26e..64c5275`), as the reviewer gave it

# Final review, run 3: `b4dc26e..HEAD` (`64c5275`)

The review found three substantive problems. Two are in the code: an ambiguous sentence in the `parse_duration` docstring, and a test variable named by its position. The third is ledger row FR2-4, whose cited evidence ("plan C2 rewritten") does not support its `fixed` status. Ledger rows FR2-1, FR2-2 and FR2-3 are supported, and no row is `open`.

**Inputs**
- **Diffs:** I read `b4dc26e..HEAD` whole (`app/durations.py`, `tests/test_duration_settings.py`), with `8ca3a50..HEAD` and `review-base..HEAD` as context.
- **Records:** commit `64c5275`, the ledger, `plan.md`, `results/final-review.md` (runs 1 and 2) and `results/probes/fr2a.txt`.
- **Task statement:** as given.
- **Drift script:** `comment-drift.py b4dc26e HEAD` prints nothing because it does not parse Python. I checked the docstrings by hand.
- **Suite:** 14 tests, OK, at HEAD.
- **Worktrees:** none needed. I ran the probe as a scratchpad script that swaps the reader in memory, then deleted the script. `git status` is clean.

## Carry-over from run 2

| Run 2 finding | Outcome | Evidence |
| --- | --- | --- |
| 2a (substantive): the `poll_delay` row is appended outside the table, and `assertNotEqual` passes for a reader that returns `set()` | Holds | `tests/test_duration_settings.py:73-80` inserts the row before the `retry_interval` row and asserts `assertEqual(..., {"timeout", "retry_interval", "poll_delay"})`. My probe results are under the ledger table. |
| L1 (substantive): a blank line split FR1-1 to FR1-7 off from the ledger table | Holds | `address-ledger.md:8-43` is now one block with no blank line. |
| 1a (taste): the `parse_duration` docstring keeps the old wording | Reshaped | The criterion is now stated (`app/durations.py:12-15`), but the new first sentence opens with "A number of the digits", which reads two ways. Refiled as finding 1. |
| 1d (taste): the probe header says `# at HEAD` | Holds | `results/probes/owner-check-round1-after.txt:1` now reads `# The owner check at 82bd8b1 with its probes`. |
| L2 (taste): plan C2 is stale | Partly | The Tests paragraph (`plan.md:68-71`) and the Findings lines (`:8`, `:51-52`) are fixed. The Rule (`:47-50`) still has "(the Value cell, in any case)", and the code-span clause was appended to the end of a different sentence. Refiled as finding L1. |

## Ledger verification (FR2-1 to FR2-4)

| Row | Status | Evidence supports status? | How verified |
| --- | --- | --- | --- |
| FR2-1 (`:40`) | fixed | Yes | `fr2a.txt` matches my run (results below). The probe covers both halves of run 2's finding: the vacuous assertion and the row outside the table. |
| FR2-2 (`:41`) | fixed | Yes | I read `address-ledger.md:8-43`. There is no blank line inside the table. |
| FR2-3 (`:42`) | fixed | Yes, for its claim | `app/durations.py:12-15` now names the decimal point and the lowercase, directly attached suffix, which matches `docs/settings.md:9-11`. The new wording has its own defect (finding 1). |
| FR2-4 (`:43`) | fixed | **No, only partly** | The probe header is fixed. But "plan C2 rewritten" does not hold for the Rule, which run 2's L2 named (finding L1). |

FR2-1 probe results. "New test" is HEAD's `test_reads_a_duration_row_added_to_the_settings_table`. "Old assertion" is `b4dc26e`'s `assertNotEqual` on the appended row.

| Reader | New test | Old assertion |
| --- | --- | --- |
| HEAD's reader | pass | pass |
| returns `set()` | fail | pass |
| drops `retry_interval` | fail | pass |
| reads only the table | pass | **fail** |

## Item 1: comments consistent with the code and with each other

I checked the changed docstring of `parse_duration` (`app/durations.py:10-16`) against `DURATION = r"([0-9]+)([smh]?)"` used with `fullmatch`. The facts are true:
- The decimal point, the sign, whitespace and an uppercase unit are all rejected.
- "Including" leaves room for `_`, `\n` and an unknown unit.

The fact is also stated in `docs/settings.md:9-11` and `tests/duration_forms.py:10`, and all three agree. The callers' docstrings (`app/config.py:12`, `app/scheduler.py:7`) say "in seconds", which is still true. No comment narrates the change, and the change coins no term.

**Finding 1 (substantive): the docstring's first sentence reads two ways.**
- **Where:** `app/durations.py:12`, "A number of the digits 0-9 is seconds; such a number followed directly by …".
- **The problem:** "A number of" is the English idiom for "several", so a reader first parses "several of the digits 0-9 is seconds". That is a sentence read twice (`english-developer-style` §4).
- **Request:** use the page's wording, for example: "A number written with the digits 0-9 only is that many seconds; the same number followed directly by a lowercase `s`, `m`, or `h` is that many seconds, minutes, or hours."

## Item 2: claimed cases covered

| Claim (`64c5275` message) | Test |
| --- | --- |
| The row is inserted into the table | `DocumentedDurationSettingsTest.test_reads_a_duration_row_added_to_the_settings_table` (`:73-80`). It fails for a reader that reads only the table, which the old test did not. |
| The test expects exactly the three duration settings | the same test, `assertEqual` on the full set |
| `parse_duration`'s docstring states the page's criterion | Not a test case. Checked under item 1. |

No command lines were added, and no hunk is unclaimed.

## Item 3: boundaries, partitions, and the negative control

None. The not-a-duration row (`test_ignores_a_row_that_is_not_a_duration`) remains the control, and the reader's spelling partitions are unchanged from run 2. The new test checks that the page still has the `retry_interval` row (`assertIn`, `:76`), so the insertion cannot silently do nothing. No pre-existing state, limit or replaced mechanism is involved.

## Item 3a: level, placement, and the environment

None. The test runs in-process on the page text and sits in `DocumentedDurationSettingsTest` beside the other reader tests.

## Item 4: names by content, not by position

**Finding 2 (substantive): a test variable is named by its position.**
- **Where:** `tests/test_duration_settings.py:74`, `last_row = "| \`retry_interval\` |"`.
- **The problem:** the variable holds the `retry_interval` row, and the test does not depend on that row being last. Once a setting is added after it, the name is false, and the reader may think the test inserts at the end of the table.
- **Request:** rename it `retry_interval_row`.

## Item 5: the failure report

None. `assertEqual` on sets prints the differing items (as `fr2a.txt` shows), and `assertIn` prints both operands.

## Item 6: what the writer says it verified

`results/probes/fr2a.txt` is the red run: the new test fails with a reader that returns `set()`, and the old assertion passed with that reader. I reproduced it and went further, with a table-only reader and a reader that drops `retry_interval` (results under the ledger table). No red run is stated for the docstring, and none is owed.

## Item 7: siblings of the change

- **The docstring's fact:** its siblings are `docs/settings.md:9-11` and `tests/duration_forms.py:10`, and all agree.
- **The probe pattern:** `git grep` finds no other test that appends to `SETTINGS_PAGE.read_text()`.
- **Lists and counts:** no list of members or count of members changed.

## Ledger and plan

**Finding L1 (substantive): ledger FR2-4 says `fixed`, but plan C2's Rule is still stale and now garbled.**
- **Where:** `.git/address-review/1/plan.md:47-50`.
- **The problem:** the parenthetical still reads "(the Value cell, in any case)" without the code span. The fix appended "the Value cell read in any case or as a code span" after the list of the sample's axes, where it attaches to the sample, not to the setting criterion. The sentence has to be read twice.
- **Effect on the ledger:** the row's evidence, "plan C2 rewritten", does not support `fixed` for that part.
- **Request:** change the parenthetical to "(the Value cell, in any case or as a code span)" and delete the appended clause. Then FR2-4's evidence holds.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The `parse_duration` docstring opens with "A number of the digits 0-9", which reads as "several of the digits" | Substantive | `app/durations.py:12` | 1 |
| `last_row` names the `retry_interval` row by its position | Substantive | `tests/test_duration_settings.py:74` | 4 |
| Ledger FR2-4 is `fixed`, but plan C2's Rule still says "in any case" only and has the code-span clause appended out of place | Substantive | `.git/address-review/1/plan.md:47-50`; `address-ledger.md:43` | Ledger |

There are no taste or churn findings. The drift script could not be applied because it does not parse Python, so I checked the docstrings by hand.

## Run 4

Not run. Run 3's findings were fixed by wording-only changes (`app/durations.py` docstring, a test variable's name, plan text), which change no behavior, so address-review does not rerun final-review for them.
