# Plan: fixture/family #1

Earlier fixes: `afb5489`, the fix of the earlier review's F1, added an `m` branch to `parse_timeout` (`adds_case`).

## C1: how a duration setting becomes seconds

**Rule.** A duration setting, `timeout` or `retry_interval`, is an integer with an optional unit
suffix `s`, `m`, or `h`, and becomes that number times 1, 60, or 3600 seconds; any other value raises ValueError.
**Findings.** F2, B1.
**Change.** Add `app.config.parse_duration(value)`, one table of suffixes to factors; `parse_timeout` and
`app.scheduler.parse_interval` return `parse_duration(value)` and lose their own parsing. `removes_cause`.
**Layer.** One owner, `parse_duration`. A type does not apply: the settings arrive as `str` and the callers' public
signatures (`parse_timeout`, `parse_interval`, `next_retry`) stay.
**Cousins.** Searched `app/` for functions that return a value in seconds and for suffix or `* 60` arithmetic:
`parse_timeout` (wrong today on `s`, `h`: B1), `parse_interval` (F2). `next_retry` reaches the property only through
`parse_interval`. `parse_port` computes no duration. Nothing outside the reach (the repository is `app/` alone).
**Axes.** Setting path: `parse_timeout`, `parse_interval`, and `next_retry` through it. Form of the value: bare number,
`s`, `m`, `h`. Invalid forms: unknown suffix (`5d`), suffix without number (`h`), empty string.
**Tests.** `tests/test_config.py` `DurationSettingTest`: each of the two parsers on `90`, `90s`, `5m`, `2h` (subtests per
parser and value; `2h` on `parse_interval` is F2's input, red on the base; `90s`/`2h` on `parse_timeout` are B1's, red
on the base), and on `5d`, `h`, `` raising ValueError. `tests/test_scheduler.py`: `next_retry(1000, "2m")` is 1120.
Uppercase suffixes (`5M`) and fractions (`1.5h`) are rejected by C2's rule and tested since `671e021` and `8734f5c`.
**Boundary.** `parse_port("80s")` still raises ValueError: a wider fix that sent every setting through the duration
parser would accept a suffix on the port. `5d` raises: a fix that stripped any trailing letter would accept it.
**Check.** `tests/test_duration_owner.py`: walks `app/` with `ast` and fails, per function, on (a) a function whose
docstring says it returns a value "in seconds" and that does not call `parse_duration`, (b) an `endswith` call or a
slice-comparison on a unit-suffix literal `s`/`m`/`h`, (c) a multiplication by 60 or 3600, outside `parse_duration`.
Controls: `parse_port` (calls `int` on a setting, no duration) and `next_retry` ("seconds since the epoch") stay
unflagged. Covers C1; runs in `python3 -m unittest discover -s tests -t .`.
**Replaces.** The `m` branch that `afb5489` added to `parse_timeout`: removed, a row of the suffix table now. Its test
`test_minutes` stays with the same expected value.
**Results.** Commit `5509259`. The check at `afb5489` flags `app/config.py:parse_timeout` (no `parse_duration` call, an
`endswith("m")`, a `* 60`) and `app/scheduler.py:parse_interval` (no `parse_duration` call); `parse_port` and
`next_retry` stay unflagged. After the fix it passes. `DurationSettingTest` at `afb5489` with the new tests: five
subtests error with ValueError (`timeout` `90s`, `2h`; `retry_interval` `90s`, `5m`, `2h`) and
`test_next_retry_with_unit_suffix` errors; all pass after. Tests before: 5 pass at `afb5489`. `parse_timeout`: fixed with
the class (B1).

## C2: which values a duration setting accepts (proposal R1, taken)

**Rule.** `parse_duration` accepts only one or more ASCII digits followed by an optional `s`, `m`, or `h`, with nothing
before or after; any other value raises ValueError.
**Findings.** R1.
**Change.** `parse_duration` matches the value against `([0-9]+)([smh]?)` with `re.fullmatch` and raises ValueError on
no match, instead of passing the rest to `int()`. `removes_cause`.
**Layer.** The owner from C1, `parse_duration`.
**Cousins.** `parse_timeout`, `parse_interval`, `next_retry`: all through the owner. `parse_port` is not a duration
setting; it keeps `int()` (out of the rule).
**Axes.** Malformed form: space before the suffix, leading space, sign (`-`, `+`), underscore, non-ASCII digits. Path:
both parsers.
**Tests.** `DurationSettingTest.test_malformed_value_is_rejected` gains `5 m`, ` 90`, `-5m`, `+5h`, `1_0m`, `٩٠`; each
fails at `5509259` for both parsers. `0` is still 0 (the low end of the digits).
**Boundary.** `0` and `90` are still accepted: a fix that rejected all but positive numbers, or required a suffix, would
break them.
**Check.** None: one member, one place.
**Results.** Commit `24d1fbb`. At `5509259` the twelve new subtests fail (six values, two parsers); after, all pass.
`docs/settings.md` now states the stricter form.

## C3: what the owner check matches (proposal R2, taken)

**Rule.** The check flags any function outside `parse_duration` that tests a string made only of unit letters
(`s`, `m`, `h`), and its docstring states what it matches.
**Findings.** R2.
**Change.** `_is_suffix_literal` accepts any non-empty string made of the unit letters; `in` comparisons are already
`Compare` nodes. Module docstring lists what is matched. `removes_cause`.
**Layer.** `tests/test_duration_owner.py`.
**Tests.** A run of the check on a scratch copy of `app/scheduler.py` holding `value[-1] in "mh"`: flagged after, not
before. Its controls `parse_port`, `next_retry` stay unflagged.
**Results.** Commit `3ef1b8b`. On a scratch copy of `app/` with `uses_long_unit` testing `value[-1:] in "mh"`, the
check at `24d1fbb` passes and the new check flags `app/scheduler.py:uses_long_unit`. The new check at `afb5489` still
flags `parse_timeout` and `parse_interval` alone, and passes at HEAD.

## C4: what else the owner check matches (proposals R4, R5, taken)

**Rule.** The check flags a function outside `parse_duration` that parses a duration by its own regular expression or
unit table, reads the owner's `SECONDS_PER_UNIT` or `DURATION`, or passes `parse_duration` anything but a plain name.
**Findings.** R4, R5.
**Change.** `tests/test_duration_owner.py` gains those four patterns, and its docstring lists every pattern it flags.
`tests/test_config.py` adds `5M` to the rejected duration values. `removes_cause`.
**Layer.** `tests/test_duration_owner.py`.
**Tests.** Runs on two scratch copies of `app/`: one whose `parse_interval` has its own `re.fullmatch(r"(\d+)([smh]?)")`
and unit dict under a docstring without "in seconds", one whose `parse_interval` calls `parse_duration(value.lower())`.
**Results.** Commit `671e021`. The check at `3ef1b8b` passes on both copies. The new check flags the pattern and the
table in the first copy and the rewritten argument in the second, and the `5M` subtest fails on the second. At `afb5489`
the new check still flags `parse_timeout` and `parse_interval` alone, with `parse_port` and `next_retry` unflagged. At
HEAD it passes.

## C5: the settings page states the accepted form (proposal R6, taken; wording-only)

**Rule.** `docs/settings.md` states that a duration value is digits `0`-`9` with an optional suffix and nothing else.
**Findings.** R6.
**Places.** `docs/settings.md`; the `parse_duration` docstring already says it. Searched the repository for other
descriptions of the duration format (`README.md`, docstrings in `app/`): none.

## C6: the gaps final review found in the tests and the check (S1 to S5)

**Rule.** Every form `docs/settings.md` and C2's rule reject has a test, a value with anything after it included; the
owner check flags every form its docstring names, flags a second `parse_duration`, and fails when it scans nothing.
**Findings.** S1, S2, S3, S4, S5.
**Change.** `tests/test_config.py`: rejected values gain `90 `, `5m\n`, `1.5h`. `tests/test_duration_owner.py`: exempts
only `parse_duration` in `app/config.py` and flags any other function of that name; checks keyword arguments to the
owner and tuple elements passed to `endswith`, `rstrip`, `removesuffix`; asserts that the owner was found; docstring lists
each pattern. `removes_cause`.
**Layer.** The tests.
**Tests.** Runs on scratch copies, check at `a02bac0` (old) and at `8734f5c` (new): a second `parse_duration` in
`app/scheduler.py`; `parse_duration(value=value.lower())`; `value.endswith(("m", "h"))`; `APP` set to a missing path.
Mutation of `parse_duration` to `re.match(r"([0-9]+)([smh]?)$", value)` against the old and new `tests/test_config.py`.
**Results.** Commit `8734f5c`. Old check: passes on all four copies. New check: flags "defines a second parse_duration",
"rewrites the value it passes to parse_duration", "tests a unit suffix with endswith", and fails with "no parse_duration
in /nonexistent/config.py". Mutation: old tests pass, new tests fail on `5m\n` for both settings. The new check at
`afb5489` flags `parse_timeout` and `parse_interval` and reports that the owner is missing; at HEAD it passes.

## C7: the duration format sentences name their subject (S6; wording-only)

**Rule.** Each sentence that states the duration format names the value, the number, or the suffix, not "it".
**Findings.** S6.
**Places.** `app/config.py` `parse_duration` docstring, `docs/settings.md`, the `tests/test_duration_owner.py`
docstring. Searched the repository for the other statements of the format (`README.md`, docstrings in `app/`): none.
