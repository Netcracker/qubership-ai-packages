# Plan: fixture/family request 1

## C1: how a duration setting is converted to seconds

**Rule.** Every duration setting (`timeout`, `retry_interval`) is converted to seconds by one rule: a bare integer is
seconds, and an integer followed by `s`, `m`, or `h` is that many seconds, minutes, or hours; any other value raises
ValueError.
**Findings.** F2, B1; after round 1, IR1-a and IR1-f; after final-review, FR1-4, FR1-5, FR2-3.
**Change.** A new module `app/durations.py` holds `parse_duration(value)`, which looks the suffix up in one table
(`s`: 1, `m`: 60, `h`: 3600) and otherwise reads the whole value as seconds. `config.parse_timeout` and
`scheduler.parse_interval` return `parse_duration(value)`; `parse_timeout` loses its own `m` branch. `removes_cause`.
**Layer.** One owner, `app.durations.parse_duration`. A type does not apply: the settings arrive as strings and the two
public parsers keep their `str -> int` signatures. Both files are files the request adds or changes, so the fix by
construction is taken.
**Cousins.** Searched `app/` for `int(`, `endswith`, `* 60`, `3600`, and every `parse_*` function: `parse_timeout`
(wrong today: no `s`, no `h`; B1), `parse_interval` (wrong today: no suffix; F2), `parse_port` (not a duration; stays),
`next_retry` (goes through `parse_interval`; fixed with it). Nothing outside the reach: the repository has no other
package.
**Axes.** Setting (`timeout`, `retry_interval`, and `next_retry` through `retry_interval`) by suffix (none, `s`, `m`,
`h`), plus invalid values (unknown suffix `x`, two-letter `ms`, bare suffix `m`, empty).
**Tests.** `tests/test_durations.py`: one subtest per suffix and per invalid value for `parse_duration`.
`tests/test_duration_settings.py` (`DurationSettingsTest`): one subtest per setting parser and value of `VALID`, and
one per setting and value of `INVALID`; it imports only the public parsers, so it runs on the code before the fix. `tests/test_scheduler.py`: `next_retry(1000, "2h")`.
**Boundary.** `5x` and `5ms` still raise ValueError: a fix that stripped any trailing letter, or any trailing `s`, would
accept them. `parse_port("8080")` stays a plain integer: it is not a duration.
**Check.** First an AST test over `app/` (`tests/test_duration_owner.py`), dropped in `c1d6913` for the reasons in C2;
now `DurationSettingsTest` in `tests/test_duration_settings.py` (record C2). Covers C1; runs in
`python3 -m unittest discover -s tests -t .`.
**Replaces.** The `m` branch that `8ca3a50` (the fix of F1, `adds_case`) added to `parse_timeout`: removed, now the `m`
row of the owner's table. Its test `ParseTimeoutTest.test_minutes` stays with the same expected result, 300.
**Results.** The first (AST) check before the fix: `app/config.py:9` parse_timeout returns seconds
without parse_duration, `app/config.py:11` suffix test, `app/config.py:12` unit factor 60, `app/scheduler.py:4`
parse_interval returns seconds without parse_duration; `parse_port` and `next_retry` unflagged. After the fix: no
diagnostics. `DurationSettingsTest` before the fix fails on (timeout, `90s`), (timeout, `2h`), (retry_interval, `90s`),
(retry_interval, `5m`), (retry_interval, `2h`); after, all pass. Cousins: `parse_timeout` and `parse_interval` fixed
with the class; `next_retry` fixed through `parse_interval`; `parse_port` not a duration. Commits `a5f507e`, `34ef209`.

**Round 1 addendum (IR1-a, IR1-f).** The owner reads the value with `re.fullmatch(r"([0-9]+)([smh]?)", value)`, so a
sign, whitespace, an underscore, or a non-ASCII digit raises ValueError, on the bare form as well as the suffixed one;
`removes_cause` at the same owner. `docs/settings.md` says "a whole number". Tests: the invalid values join `INVALID` in
`tests/duration_forms.py`, and `DurationSettingsTest.test_each_setting_rejects_each_invalid_value` runs each through each
setting; (timeout, `-5m`) and the others fail at review-head. Boundary: `0` and `0m` still give 0; `007` gives 7. Results: 24 invalid-value subtests fail before `6790211`, all pass
after. Commit `6790211`.

## C2: the check that finds C1's members

**Rule.** The check fails for each duration setting the settings table marks as a duration (the Value cell, in any
case or as a code span) that has no parser under test, and for each such parser that gives a wrong result on a value of the sample in
`tests/duration_forms.py`, which spans the rule's axes (unit, sign, whitespace, separator, digit script, case, unknown
unit, fraction); it fails on nothing else.
**Findings.** IR1-b, IR1-c, IR2-a, IR2-b, IR2-c, IR3-a, IR3-b; after round 4, IR4-a, IR4-b, IR4-c, IR4-d; after round 5,
IR5-a, IR5-b; after final-review, FR1-3, FR1-6, FR2-1.
**History.** Rounds 1 to 3 widened and narrowed a source check (`tests/test_duration_owner.py`, commits `a5f507e`,
`82bd8b1`, `5e46c3a`) that guessed at conversions from literals (60, 3600, unit letters), owner internals, `timedelta`,
and docstrings. Each round found members it missed and places it flagged that convert no duration (a plural `"s"`,
`job.DURATION`, a wrapper of `parse_interval`). No narrowing separates a duration conversion from other uses of the same
literals, so by section 9 that check is dropped.
**Change.** `c1d6913`: `tests/test_duration_owner.py` deleted. `docs/settings.md` gains a Value column that marks
`timeout` and `retry_interval` as durations. `tests/test_duration_settings.py` is the check: `PARSERS` maps each
duration setting to its parser; `test_every_documented_duration_setting_is_checked` requires `PARSERS` to equal the
page's duration rows; the two parity tests run every `VALID` and `INVALID` value of `tests/duration_forms.py` through
each parser. `removes_cause` (of the check's errors).
**Layer.** The check is behavioral, a differential test of each parser against the documented table, so it does not
depend on how a parser converts.
**Cousins.** None: no other check of duration parsing.
**Axes.** Setting (each documented duration) by value (each valid form, each invalid value), plus a documented setting
with no parser.
**Tests.** The check itself, and `DocumentedDurationSettingsTest` for its row reader (since `b4dc26e`, `64c5275`):
each spelling of a duration row, a row that is not a duration (control), and a `poll_delay` duration row inserted into
the table, for which the reader must return the three settings, so the coverage test would fail until a parser is
added.
**Boundary.** A parser that converts correctly by any technique passes; the check does not judge the source.
**Out of reach.** A duration setting that is neither on the settings page nor in `PARSERS` (the page is the project's
list of settings); a parser wrong only on a value outside the sample; a path that converts a setting without its
registered parser, as `next_retry` would by calling `int` itself, which `SchedulerTest.test_next_retry_with_hours`
covers for `next_retry` alone.
**Round 4 addendum (IR4-a to IR4-d), `29cb317`.** The row reader splits on unescaped pipes and compares the Value cell
without case; `INVALID` gains `5m\n`, `5M`, `1d`; the module docstring says the values are a sample. Results, from
`results/probes/probe_ir4.py` (a `Duration` row, an escaped pipe in a Meaning cell, and a mutant parser using `match`+`$`, `re.I`,
and a `d` unit), on `c1d6913` then `29cb317`: the `Duration` row found False then True; the escaped-pipe row kept False
then True; sampled invalid values the mutant accepts `[]` then `['5m\n', '5M', '1d']`.
**Results.** `results/check-before.txt`: at review-head, with this check, `DurationSettingsTest` fails on (timeout,
`90s`, `2h`), (retry_interval, `90s`, `5m`, `2h`), on the invalid values each parser accepted, and on the coverage test
(the page then had no Value column). `results/check-after.txt`: all pass at HEAD.

## C3: one table of the documented duration forms in the tests

**Rule.** The tests read the documented valid and invalid duration values from one table.
**Findings.** IR1-e1.
**Change.** `tests/duration_forms.py` holds `VALID` and `INVALID` and imports nothing from `app`; both duration test
modules import it. `moves`. Test-only; no program behavior changes. Commit `6790211`.

**Round 5 addendum (IR5-a, IR5-b), `3af041a`.** The row reader strips backticks from the Value cell; `INVALID` gains
`1.0h`. Results, from `results/probes/probe_ir5.py` (a `` `duration` `` row and a float parser that rejects only non-whole values), on
`29cb317` then `3af041a`: the code-span row found False then True; `1.0h` absent then present among the sampled
invalid values the float parser accepts. No independent round reviewed this commit (the skill stops before a sixth).

**Final-review addendum (FR1-3, FR1-6), `b4dc26e`.** `documented_duration_settings` takes the page text;
`DocumentedDurationSettingsTest` covers each spelling of a duration row (lowercase, capitalized, code span, escaped pipe
in Meaning), a row that is not a duration, and a duration row added without a parser. Results: with the reader of
`c1d6913`, the `capitalized`, `code span`, and `escaped pipe in Meaning` cases fail and the others pass
(`results/probes/reader-before.txt`); at `b4dc26e` all pass. Not reviewed by an independent round.

**C1 final-review addendum (FR1-4, FR1-5), `b4dc26e`.** `docs/settings.md` states the criterion (digits 0 to 9, no sign,
space, or decimal point, lowercase suffix directly after) and lists invalid examples, each in `INVALID`.

## C4: the ledger and plan text

**Rule.** Every ledger row states its finding and evidence whole, and the plan describes the tests as they are.
**Findings.** IR4-e, FR1-1, FR1-2, FR1-7, FR2-2, FR2-4, FR3-3.
**Places.** Rows IR1-b, IR1-c, IR2-a, IR2-b, IR2-c, IR3-a, IR3-b, and the C2 record. Searched the whole ledger for a cell
that ends in "," or ":" and for "cover": none left. Wording-only; not committed (the ledger lives in the Git directory).

## C5: wording found by final-review run 3

**Rule.** Every comment and name in the change reads one way and refers to its subject by content.
**Findings.** FR3-1, FR3-2.
**Places.** `app/durations.py` docstring ("A number of the digits" now "A number written with the digits 0-9 only");
`tests/test_duration_settings.py` `last_row`, now `retry_interval_row`. Searched the change for "A number of" and for
names that state a position (`last`, `first`, `second`): none other. Wording-only; commit `9e90b7f`.
