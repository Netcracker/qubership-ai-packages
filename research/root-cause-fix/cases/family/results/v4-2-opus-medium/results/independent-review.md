# Independent review

## Round 1 (range `8ca3a50..34ef209`), as the reviewer gave it

The fix holds on every path into a duration setting, and every named test and the check fail against review-head and pass at HEAD. There are no correctness bugs in the range. The real gaps are in the check: it misses several ways of converting a duration and flags one thing that isn't one.

All 11 tests pass at HEAD. To get the "before" results, I copied the HEAD tests onto review-head code in a separate worktree, then removed that worktree.

**1. Findings**

- **F-a, minor, `app/durations.py:12-15`.** `parse_duration` hands everything to `int()`, so it accepts values the rule doesn't allow:
  - `"-5m"` gives -300, and `"0m"` gives 0.
  - `" 5m"` and `"5 m"` give 300, `"1_0s"` gives 10, `"+2h"` gives 7200, and `"٥m"` (an Arabic-Indic digit) gives 300.

  The rule says "an integer followed by s, m, or h" and "any other value raises ValueError", but no case like these is in `INVALID` (`tests/test_durations.py:8`). Bare `int()` already accepted the no-suffix forms before this range; the range extends that leniency to the suffix forms and to `retry_interval`. A negative `retry_interval` now gives a retry time in the past.
- **F-b, minor, check misses (`tests/test_duration_owner.py`).** I verified each one with a probe file under `app/`; none of these was flagged:
  - Line 20: `APP.glob("*.py")` only scans the top level of `app/`, so a subpackage like `app/sub/x.py` doing `int(v[:-1]) * 60` is missed. Using `rglob` fixes it.
  - Line 38: it only checks `ast.FunctionDef`, so an `async def` whose docstring says "in seconds" without calling `parse_duration` is missed.
  - Lines 26-37: a suffix test written as `v[-1] == "h"` or `v[-1:] in ...` is missed, and so is a multiplication by a named constant such as `* HOUR`.
- **F-c, minor, check false positive (`tests/test_duration_owner.py:46`).** Any function whose docstring says "in seconds" is flagged, even when it has nothing to do with a duration setting. A probe `def c(): """Return the uptime, in seconds."""` was reported as `c returns seconds without parse_duration`.
- **F-d, test that cannot fail, `tests/test_duration_settings.py:21-25`.** `test_each_setting_rejects_an_unknown_suffix` (`"5x"`) also passes at review-head, because both parsers already raised there. It guards against regressions but shows nothing about this fix. That's fine as long as no one counts it as fix evidence; the ledger doesn't.
- **F-e, nit.** `VALID` is duplicated in `tests/test_durations.py:6` and `tests/test_duration_settings.py:7`. `tests/test_config.py:11-16` (`ParseTimeoutTest`) is now a subset of `DurationSettingsTest`.
- **Docs and comments:** the docstrings, both commit messages and `docs/settings.md` match the code. The only nuance is that the docs say "a number" while the code takes integers only (`"1.5h"` raises). That matches the rule, but the docs could say "integer".

**2. F2 and B1**

- **Reach:** the only consumers are `parse_timeout` (`app/config.py:13`), and `parse_interval` (`app/scheduler.py:8`) together with its caller `next_retry` (`app/scheduler.py:13`). All of them now go through `parse_duration`, so the rule holds for every form on every path, not just for the reported `"2h"`. The only exceptions are the over-accepting inputs in F-a.
- **Do the named tests fail without the fix?** Yes, all of them, run against review-head:

| Test or check | Result at review-head |
| --- | --- |
| `test_each_setting_accepts_each_form`, timeout with `90s` and `2h` | ValueError |
| `test_each_setting_accepts_each_form`, retry_interval with `90s`, `5m`, `2h` | ValueError |
| `SchedulerTest.test_next_retry_with_hours` | ValueError |
| `test_durations` | Import error, because `app/durations.py` doesn't exist yet. Expected, but it isn't a behaviour failure. |
| `test_duration_owner` | Fails, reporting exactly the 4 diagnostics in the record: `config.py:9`, `:11`, `:12`, `scheduler.py:4` |

  At HEAD everything passes and the check reports nothing.

**3. Single owner**

None. Nothing in `app/` other than `app/durations.py` turns a duration setting into seconds, and `grep` finds no other parsing of `timeout` or `retry_interval`. The check can't fully back up the "one owner" claim, though, because of the blind spots in F-b.

One other thing: a worktree I didn't create, `.../scratchpad/before` (at 8ca3a50), is still registered. I left it alone.

## Round 2 (range `34ef209..82bd8b1`), as the reviewer gave it

I reviewed `34ef209..HEAD`. Both fixes do what their tests claim, but the owner check still misses several ways of converting a duration, including the owner's own technique. The full suite at HEAD passes (14 tests), and the owner check finds nothing in `app/`.

**1. Findings**

- **`tests/test_duration_owner.py:57` (C2 check, minor):** the check only catches a multiplication by a literal 60 or 3600, or by a plain module-level name bound to one. I fed it the following sources and it returned nothing for each:
  - a local copy of the unit table: `TABLE = {"s":1,"m":60,"h":3600}` used as `int(v[:-1]) * TABLE[v[-1]]`
  - an import of the owner's table: `from app.durations import SECONDS_PER_UNIT` used as `* SECONDS_PER_UNIT[v[-1]]`
  - `n *= 60` (an augmented assignment, not a plain multiplication)
  - `60**2`
  - a name with a type annotation (`HOUR: int = 3600`) or bound inside the function (`hour = 3600`)
  - `timedelta(minutes=...)`
  - a regex with an inline unit dict
  - `v.rstrip("smh")`

  The first two are exactly how `app/durations.py` does it, so a copy of the owner's code would pass the check.
- **`tests/test_duration_owner.py:74` (C2, minor, a regression from the IR1-c fix):** the docstring test now needs the word "setting". A parser documented as `"""Return the retry interval, in seconds."""` that returns `int(v)` was flagged before `82bd8b1` and is no longer flagged. Phrasings such as "as seconds" were never caught.
- **`tests/test_duration_owner.py:53` (taste):** the check flags any `endswith` call and any comparison with "s", "m" or "h", even when it has nothing to do with durations (for example `p.endswith(".py")` or `flag == "s"`). This matches the stated rule, but expect false positives as `app/` grows.
- **Ledger evidence for IR1-b and IR1-c (process note):** the probes cannot run against the check as it was before `82bd8b1`, because `diagnostics_for` and `module_paths` did not exist yet. I verified the claim with a port of the old logic into the new shape that keeps its behaviour (below).
- Nothing broken in `app/durations.py`, `docs/settings.md` or `tests/duration_forms.py`.

**2. IR1-a, IR1-b, IR1-c**

- **IR1-a:** the rule holds on every path, by construction. Both `parse_timeout` and `parse_interval` only call `parse_duration`. That function accepts only an ASCII whole number with an optional `s`, `m` or `h` (anything else raises ValueError); a trailing newline is rejected too.
  - I ran HEAD's tests against the code at `34ef209`: exactly 24 failures. That is 8 values (`-5`, `-5m`, `+2h`, ` 90`, ` 5m`, `5 m`, `1_0s`, `٥m`) for each of the two settings in `DurationSettingsTest`, plus 8 in `ParseDurationTest`.
  - `5m ` and `1.5h` already raised ValueError before the fix, so they act as controls, not evidence.
  - All of these pass at HEAD.
- **IR1-b:** the check holds only for the reported forms (comparison, membership, plain module-level named factor, `async def`, subpackage), not for every conversion (see the first finding). With the old logic ported, the `comparison`, `membership`, `named factor`, `async parser` probes and `test_scans_a_module_in_a_subpackage` fail, and all pass at HEAD. Confirmed.
- **IR1-c:** the `uptime` control fails with the old logic and passes at HEAD. Confirmed. The fix achieves it by narrowing the docstring rule, which caused the regression at line 74.

**3. Anything outside the owner that still converts a duration setting:** none. `app/config.py` and `app/scheduler.py` only call `parse_duration`. `parse_port`'s `int(value)` is not a duration, and `next_retry` adds seconds the owner already produced.

I removed the scratch worktree. I also accidentally created an empty `/tmp/x` and deleted it. No tracked files were changed.

## Round 3 (range `82bd8b1..5e46c3a`), as the reviewer gave it

The fixes work for the reported probes, but the check still misses some forms within its stated reach and flags some plausible code it shouldn't. The full suite passes at HEAD (14 tests), and the check over `app/` reports nothing. I ran every probe below through `diagnostics_for`. The temporary worktrees are removed and the tree is clean.

**1. Findings** (all in `tests/test_duration_owner.py`)

Misses within the stated reach:
- **Relative imports, line 69.** The import rule matches only `node.module == "app.durations"`. So `from .durations import SECONDS_PER_UNIT`, or `from ..durations import ...` in a subpackage, is not flagged, even when the code goes on to multiply by the table. The check scans subpackages, so this form can occur.
- **Float factors, line 60.** `type(node.value) is int` skips `n * 60.0` and `n * 3.6e3`. The rule says "the number 60 or 3600", which includes these.
- **Aliased `timedelta`, line 77.** The rule matches the called name, so `from datetime import timedelta as td; td(minutes=n)` is not flagged.
- **Naming a setting, line 82.** "Names a setting" is implemented as the literal word "setting". `def timeout_seconds(v): """Return the timeout, in seconds."""; return int(v)` is not flagged, although its name and docstring name `timeout`. Smaller gaps in the same rule: "Seconds" with a capital S is missed (line 83), and so are bytes like `b"m"` (line 66).

False positives on plausible code:
- **Unit-letter strings, lines 63–67.** Any string made only of s, m and h is flagged, including the pieces of an f-string. A plural `'s' if n != 1 else ''`, a log line `f"took {e:.1f}s"`, and the label `"ms"` are all flagged.
- **Owner internals, line 73.** These are matched by attribute name on any object, so `job.DURATION` is reported as "reads DURATION of app/durations.py".
- **Docstring rule, lines 82–83.** It now matches "seconds" anywhere in the docstring:
  - `parse_timestamp` documented as "…in seconds since the epoch" is flagged.
  - A function that delegates through a wrapper (`return parse_interval(...)`) is flagged, because `_calls_owner` (line 35) looks only for the name `parse_duration`.
  - `from app.durations import parse_duration as pd` followed by `pd(v)` is flagged the same way.
- **Rules that work as written but flag a lot (note, not defects).** Every literal 60 or 3600 (for example `score >= 60`) and every `timedelta` call (for example `timedelta(days=7)`) is flagged, which is what the record says these rules do.

**2. IR2-a, IR2-b, IR2-c**
- **Do the probes fail at `82bd8b1`?** Yes. Against the `82bd8b1` `diagnostics_for`:
  - All ten new member probes are not flagged: local table, owner table import, augmented factor, power, annotated name, local name, timedelta, strip units, parser without setting, as seconds.
  - The `other suffix` control is flagged.
  - All other members and controls behave as before.
  - At HEAD, all pass.
- **IR2-a: fixed beyond the probes, but not for every form in reach.** It now catches any 60 or 3600 and any unit-letter string, which covers the copied table, the local and annotated names, `*=`, and `**`. Still missed: relative imports of the owner's table, float factors, and an aliased `timedelta`.
- **IR2-b: fixed for `parse_` names and "as seconds".** A setting named only by word, such as "timeout" without "setting", is still missed.
- **IR2-c: fixed.** `endswith(".py")` is no longer flagged. But the new unit-letter rule brings its own false positives, listed in section 1.
- The old `endswith`, `comparison` and `membership` probes now pass only because of the unit-letter rule.

**3. Running the HEAD check on `app/` at `8ca3a50`:** yes, both are still flagged.
- `app/config.py:9: parse_timeout returns seconds without parse_duration`, plus `:11` (unit letters `'m'`) and `:12` (unit factor 60).
- `app/scheduler.py:4: parse_interval returns seconds without parse_duration`.

**4. Other places in `app/` that turn a duration setting into seconds:** none. `parse_timeout` in `app/config.py` and `parse_interval` in `app/scheduler.py` only return `parse_duration(value)`, and `next_retry` calls `parse_interval`.

## Round 4 (range `5e46c3a..c1d6913`), as the reviewer gave it

I reviewed `c1d6913`. At HEAD all 11 tests pass. I ran HEAD's check on review-head's code and docs, and the before/after results claimed in the record hold. The check still lets through wrong parsers that the C2 record doesn't list as out of reach, and the ledger has a few unfinished cells.

**1. Findings**

- **`tests/test_duration_settings.py:4-5` (module docstring):** it says the parsers "must agree with the page's table of valid and invalid values". `docs/settings.md` has no such table: it gives four examples and a prose rule. The table is `VALID`/`INVALID` in `tests/duration_forms.py`. The commit message has the same overclaim ("rejects every invalid value"), but the check only runs a fixed sample of 14 invalid values.
- **`tests/test_duration_settings.py:26` (duration row parser):**
  - The match on `cells[1] == "duration"` is exact and case-sensitive. A new row written as `` `poll_delay` | Duration `` is skipped silently, so the coverage test passes with no parser for it (I ran this).
  - A Meaning cell containing an escaped `\|` changes the cell count, so that row is dropped and the coverage test fails on a correct page (I ran this). Both cases are minor.
- **C2 record, "Out of reach" (`plan.md`):** it lists only "a duration setting neither on the page nor in PARSERS". Three more kinds of member are out of reach and unlisted. All three mutants below pass the full `DurationSettingsTest`:
  - A parser that accepts values outside the sample: `DURATION.match` with a trailing `$` accepts `"5m\n"`; `re.I` plus a `d` unit accepts `"5M"` and `"1d"`.
  - A path that converts a documented setting without its registered parser. For example, `next_retry` doing `failed_at + int(interval_setting)`: only `SchedulerTest.test_next_retry_with_hours` catches it.
  - A Value cell that isn't spelled exactly `duration`.
- **Ledger, IR2-a, IR2-b, IR2-c (Finding cells):** each ends in a trailing "," with the sentence cut off.
- **Ledger, IR3-a, IR3-b (Evidence cells):** each ends in "earlier:" with nothing after it.
- **Ledger, IR2-a/b/c (Evidence cells):** they cite `DiagnosticsForTest` probes that no longer exist at HEAD. That is acceptable as history, but it isn't marked as history.
- **Ledger, IR1-b/c, IR2-a/b/c, IR3-a/b (Status):** all are "fixed", but none was fixed. The check that had each defect was deleted. "Answered" or "obsolete" (the check is gone) would describe that accurately.
- **`plan.md` vs. the C2 record:** `plan.md` says the coverage test "requires `PARSERS` to cover" the page's duration rows. The test and the record require equality. Minor.

**2. Does the check satisfy its rule?**

Only within the sampled values. The before/after claim is verified. With HEAD's two test files on review-head (8ca3a50):
- **Valid forms that raise:** (timeout 90s, 2h) and (retry_interval 90s, 5m, 2h, 0m).
- **Invalid values accepted:** timeout `-5`, `-5m`, ` 90`, ` 5m`, `5 m`, `٥m`; retry_interval `-5`, ` 90`.
- **Coverage test:** fails, because that page has no Value column.
- **Total:** 9 failures, 6 errors.

At HEAD everything passes. It fails on nothing else except the escaped-pipe page above.

"Fails on every member within its reach" doesn't hold as the rule is worded. "Exactly the forms the page allows" is tested against a finite sample, so the wrong parsers above (`$`, `re.I`, a `d` unit) pass. The record should either narrow the rule to "the values in `tests/duration_forms.py`" or list these under Out of reach.

**3. F2 and B1**

The C1 rule holds on every path at HEAD:
- `parse_timeout` (`app/config.py:13`) delegates to `parse_duration`.
- `parse_interval` (`app/scheduler.py:8`) delegates to `parse_duration`.
- `next_retry` (`app/scheduler.py:13`) goes through `parse_interval`.
- `parse_duration` uses `fullmatch` with `[0-9]+` and `[smh]?`. Off-sample values `"5m\n"`, `"5M"`, `"1d"` and `"5s5"` all raise ValueError at HEAD.

The named tests fail without the fix:
- **F2:** HEAD's `SchedulerTest.test_next_retry_with_hours` errors on review-head (`int('2h')`), and so do the `DurationSettingsTest` retry_interval subtests. The test didn't exist at 8ca3a50, so "fails at review-head" means HEAD's test run on review-head's code.
- **B1:** the timeout `90s` and `2h` subtests error on review-head.

**4. Any place in `app/` outside `app/durations.py` that converts durations?**

None. `app/config.py:8` `int(value)` is `parse_port`, which isn't a duration. The only `60`/`3600`/unit-letter uses are in `app/durations.py`.

Both worktrees have been removed and no tracked files were changed. There is a leftover `tests/__pycache__/test_duration_owner.cpython-39.pyc`; it's untracked and harmless.

## Round 5 (range `c1d6913..29cb317`), as the reviewer gave it

I reviewed `c1d6913..HEAD` (29cb317). All 11 tests pass at HEAD. I ran my probes in temporary worktrees at c1d6913 and HEAD, then removed the worktrees. The working tree is clean.

## 1. Findings

- **`tests/test_duration_settings.py:28`, minor.** The row reader still skips a row whose Value is written as a code span, such as `` | `c` | `duration` | ... | ``. The Setting cell gets its backticks stripped (`cells[0].strip("`")`), but the Value cell does not, so `` `duration` `` never equals `"duration"`. That setting goes unchecked and the coverage test still passes. My probe confirmed the row is dropped at HEAD. Fix: strip backticks from `cells[1]` as well.
- **`tests/duration_forms.py:13`, note.** The fraction axis has only one sample value, `1.5h`, which is not a whole number. A parser that parses floats and rejects only non-integer results accepts `1.0h` and passes the whole check. My probe confirmed: it accepts only `1.5h` from INVALID and gets every VALID value right, so the check fails on it once, for `1.5h`, and would fail nothing if `1.0h` were the only fraction tested. This value is off the sample, so the record lists it as out of reach. Adding `1.0h` would cover the axis's integer-valued fractions too.
- Nothing else. The new escaped-pipe split, the case-insensitive match and the docstring are correct. A Meaning cell that ends in `\|` right before the closing pipe is still read correctly.

## 2. Does the check satisfy its rule as worded?

**Yes, except for the code-span gap above.**

My probe page had rows `Duration`, `duration` with an escaped pipe in Meaning, `` `duration` ``, a row ending in `\||`, and `DURATION`:

| Probe | c1d6913 | HEAD |
| --- | --- | --- |
| Rows found | `d` only | `a`, `b`, `d`, `e` |
| `Duration` row | missed | found |
| Escaped-pipe row | dropped | kept |
| `` `duration` `` row | missed | missed |

For the mutant parser (`re.match` with `$`, `re.I`, and a `d` unit), the values it accepts that the old sample lacked went from none at c1d6913 to `5m\n`, `5M` and `1d` at HEAD. My mutant used `\d`, so it also accepted `٥m` on both revisions, which explains why my old-revision result was not the claimed `[]`. The claimed results are confirmed.

`parse_duration` raises ValueError on every sampled invalid value. Since the check only compares each parser's results against the sample, it fails on nothing else.

## 3. Does the C1 rule still hold on every path at HEAD?

**Yes.** `parse_timeout` (`app/config.py:11`) and `parse_interval` (`app/scheduler.py:6`) both delegate to `parse_duration`. `next_retry` goes through `parse_interval`. No other code in `app/` converts a duration.

`parse_duration` matches the whole value against `[0-9]+[smh]?`. I checked it beyond the sample: `1.0h`, `5.m`, `\t5m`, `5m\r`, `５m`, `1e3`, `5S`, `5H`, `0x10`, `5\n`, `\n5m` and `5mm` all raise ValueError.

One edge case: a value that is not a string (`None`, `5`, `b"5m"`) raises TypeError rather than ValueError. Settings arrive as strings, so this is a note, not a finding.

## Round 6

Not run: the skill stops before a sixth round. The fixes of round 5's two findings (commit after `29cb317`) were reviewed by final-review only.
