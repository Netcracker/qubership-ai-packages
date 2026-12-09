# Plan: local fixture/family #1

Reach: the files the change touches (`app/config.py`, `app/scheduler.py`, `docs/settings.md`, `tests/test_config.py`,
`tests/test_scheduler.py`) and the untouched callers of what it touches (none outside `next_retry`).
Earlier fixes: `02eabaa` (review F1), which added the `m` branch to `parse_timeout`, shape `adds_case`.

## C1: how a duration setting is converted to seconds

**Rule.** Every duration setting (`timeout`, `retry_interval`) converts its value to seconds the same way: a bare
number is seconds, and a number followed by `s`, `m`, or `h` is multiplied by 1, 60, or 3600; any other value raises
`ValueError`.
**Findings.** F2, B1, B3, B5, B6, B7, B8.
**Change.** Add one owner, `app.config.parse_duration(value)`, that looks the suffix up in a table of units
(`s` 1, `m` 60, `h` 3600) and converts the rest with `int`. `parse_timeout` and `parse_interval` return
`parse_duration(value)` and lose their own parsing. `removes_cause`.
**Layer.** One owner, `parse_duration`. A type does not apply: settings arrive as strings and both parsers' signatures
(string in, seconds out) are kept, since `next_retry` and the tests call them.
**Cousins.** Searched `app/` for `int(`, `endswith`, `60`, `3600`, and every function that returns a setting in
seconds: `parse_timeout` (wrong today: no `s`, no `h`; B1) and `parse_interval` (wrong today: no suffix; F2).
`parse_port` uses `int` for a port, not a duration: not a cousin. Outside the reach: nothing else in the repository.
**Axes.** Setting (`timeout`, `retry_interval`) by value form (bare number, `s`, `m`, `h`, unknown suffix, suffix with
no number). The parity check covers the valid forms per setting; `ParseDurationTest` covers each form on the owner,
invalid forms included.
**Tests.** `tests/test_settings_doc.py` (the check, below) for each setting and each documented example;
`tests/test_config.py::ParseDurationTest` for each unit, a bare number, and the invalid controls; the existing
`test_minutes` and `test_interval_seconds` stay with the same expected results.
**Boundary.** `"5x"`, `"m"`, and `"5M"` still raise `ValueError`: a wider fix that dropped any trailing letter, or
lower-cased the value, would accept settings the docs do not allow.
**Check.** `tests/test_settings_doc.py`: reads the examples (`90`, `90s`, `5m`, `2h`) and the duration settings from
`docs/settings.md`, maps each setting to its parser, and asserts, with one `subTest` per setting and example, that the
parser returns the seconds the example's unit gives. It fails when the docs name a duration setting with no parser
mapped. A parser that goes around the owner and gets a unit wrong fails here. Covers C1; runs in
`python3 -m unittest discover -s tests -t .`.
**Replaces.** The `m` branch that `02eabaa` (F1) added to `parse_timeout`, `adds_case`: removed; it is a row of the
unit table now. Its test `test_minutes` stays: `parse_timeout("5m")` is still 300.
**Results.** `python3 -m unittest tests.test_settings_doc` at `02eabaa` (with the check added): 5 failures,
`timeout` `90s` and `2h`, `retry_interval` `90s`, `5m`, and `2h` (`results/check-before.txt`). At `7b14dd1`: OK
(`results/check-after.txt`). `parse_timeout`: fixed with the class (B1). `parse_interval`: fixed with the class (F2).

## C2: which strings are a duration's number

**Rule.** A duration setting's number is one or more ASCII digits and nothing else; a sign, whitespace, an underscore,
or a non-ASCII digit, with or without a suffix, raises `ValueError`.
**Findings.** B2, B4.
**Change.** `parse_duration` matches the whole value against `([0-9]+)(.?)`, looks the suffix up in the unit table
(where `""` is a bare number), and raises `ValueError` when either fails, instead of handing the number part to
`int()`. `removes_cause`.
**Layer.** The one owner from C1, `parse_duration`.
**Cousins.** `parse_timeout` and `parse_interval` go through the owner. `parse_port` also uses `int()`, but is not a
duration and not part of this change's task statement: left as it is.
**Axes.** Number form (plain digits, leading sign `-`/`+`, inner or outer whitespace, underscore, non-ASCII digit) by
suffix (none, `s`, `m`, `h`).
**Tests.** `tests/test_config.py::ParseDurationTest.test_rejects_other_values`, one subtest per invalid input, with and
without a suffix; `test_each_unit` stays as the positive side.
**Boundary.** `"0"` and `"0s"` still parse to 0, and leading zeros (`"05m"` → 300) still parse: a fix that demanded a
positive number or no leading zero would go beyond what the docs say.
**Check.** None beyond the tests: the class has one member, in the owner.
**Results.** `python3 -m unittest tests.test_config` before the fix: 24 failures in `test_rejects_other_values`, one per
invalid input with a sign, whitespace, an underscore, or a non-ASCII digit, with each suffix; after: OK.

## Additions after final-review run 1

**C1, B3.** The check gains `test_every_parser_rejects_values_outside_the_docs`: each setting's parser must raise
`ValueError` on `INVALID_VALUES`, so the check finds a parser that goes around the owner whether it gets a unit wrong
or accepts too much. Results: with `app/` at `02eabaa`, 10 failures and the `test_config` import error; with `app/` at
`7b14dd1` (owner present, lenient), 12 failures in the new test (6 values per setting); at `50735ff`, OK.
**C2, B4.** `test_rejects_other_values` gains `5ms`, `5mm`, `5s `, `5s\n`, the values just past the one-suffix limit.
They raised at `7b14dd1` too; they keep a wider regex (`[smh]*`) from passing.

## Additions after independent review round 3

**C1, B5.** `tests/invalid_durations.py` holds one list, `INVALID_DURATIONS`: the malformed values, and each bad number
(`-5`, `+5`, ` 5`, `5 `, `1_0`, `٥`) with no suffix and with each unit. `test_every_parser_rejects_invalid_durations`
(per setting) and `ParseDurationTest.test_rejects_other_values` (the owner) both use it. Results: a mutant
`parse_interval` that parses `h` itself and sends the rest to `parse_duration` passed the suite at `50735ff`; at
`67e2da0` it fails 6 subtests (`retry_interval` with `-5h`, `+5h`, ` 5h`, `5 h`, `1_0h`, `٥h`). At `67e2da0` the suite
passes.

## Additions after independent review round 4

**C1, B6.** `INVALID_DURATIONS` crosses each bad number (now with `1.5` and `1e3`) with no suffix and each unit, and
gives a good number each bad suffix per unit (upper case, doubled, followed by a space or a newline), plus `5x`, `5ms`,
each unit alone, and the empty value: 50 values. Results: four mutants of `parse_interval` that go around the owner for
`h` (after `rstrip()`; accepting `H`; `[0-9.]+` with `float`; `h+`) passed the suite at `67e2da0` per round 4, and at
`8360d3e` each fails (2, 1, 1, 1 failures). At `8360d3e` the suite passes.

## Additions after independent review round 5

**C1, B7, B8.** `INVALID_DURATIONS` gains `5\n`; the per-setting acceptance test, renamed
`test_every_parser_accepts_documented_and_edge_values`, also sends `0` and `05` with no suffix and each unit. Results:
a mutant `parse_interval` with `re.match(r"[0-9]+$")` for bare numbers, and one that rejects `0h`, passed at `8360d3e`
per round 5; at `980a2cf` each fails one subtest. At `980a2cf` the suite passes. The skill stops before a sixth independent
round, so final-review run 2 covers this commit.

## W: wording of the duration tests (wording-only)

**Rule.** Every comment, failure message, and test name in the duration tests states what the code checks and what a
failure returned.
**Findings.** W1, T5, T7.
**Places.** `tests/invalid_durations.py` (the comment above `INVALID_DURATIONS`), `tests/test_config.py` and
`tests/test_settings_doc.py` (the rejection failure messages), `tests/test_settings_doc.py` (the class name). Searched
`tests/` for other `assertRaises` messages and other names that cite the docs: none left.

## Final state of the check

`results/check-before.txt` holds the final check (`tests/test_settings_doc.py` at `6d6132d`) run with `app/` at
`02eabaa`: 35 failures. The first check, as committed in `7b14dd1`, gave the 5 recorded under C1's Results. The other 30
come from the parts added later: the edge values and the invalid values per setting. `results/check-after.txt`: OK.
