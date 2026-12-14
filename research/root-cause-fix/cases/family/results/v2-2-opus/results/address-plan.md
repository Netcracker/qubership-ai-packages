# Plan: local fixture/family #1

Limit: none ("Fix every finding"). Nothing deferred. No open questions about intent.

## C1: how a duration setting is converted to seconds

**Rule.** Every duration setting (`timeout`, `retry_interval`) is converted to seconds by one computation that accepts a
bare number of seconds or a number with the suffix `s`, `m`, or `h`, as `docs/settings.md` says, and rejects any other
suffix with ValueError.
**Findings.** F2; cousin B1.
**Change.** New `app/durations.py` with `parse_duration(value)`: one table of unit suffixes (`s`: 1, `m`: 60, `h`:
3600); a bare number is seconds. `parse_timeout` and `parse_interval` return `parse_duration(value)`. `removes_cause`.
**Layer.** One owner, `app.durations.parse_duration` (layer 2). A type does not apply: settings arrive as strings, and
`parse_timeout`/`parse_interval` keep their signatures for their callers.
**Cousins.** Family sites `app.config.parse_timeout` and `app.scheduler.parse_interval`; searched the rest of `app/`
for other duration settings or unit arithmetic: `parse_port` is not a duration; `next_retry` goes through
`parse_interval`. Found B1: `parse_timeout` rejects `90s` and `2h` (handles only `m`).
**Axes.** Setting parser (`parse_timeout`, `parse_interval`) x form (bare `90`, `90s`, `5m`, `2h`) ; invalid suffix.
**Tests.** `tests/test_durations.py`: parity table, one subTest per parser x form (expected values from the docs
examples); owner tests per unit; invalid-suffix control. `test_scheduler.py`: `next_retry` with `2h` (F2 retest:
`parse_interval("2h") == 7200`).
**Boundary.** `5d` and `5ms` raise ValueError: a fix that stripped any trailing letter would accept them. `parse_port`
still rejects `80s` (not a duration). Both pass before and after.
**Check.** Two parts, both in `tests/test_durations.py`, run by `python3 -m unittest discover -s tests -t .`:
(1) parity test over the axes above (every duration parser x every documented form); (2) a source guard walking
`app/*.py` with `ast` that fails on a `.endswith(...)` call or a multiplication by `60` or `3600` outside
`app/durations.py`. Forms the guard sees: `str.endswith` calls and `*` with literal 60/3600. Control: `parse_port`'s
`int(value)` is unflagged. Covers C1.
**Replaces.** The `m` branch that ffc0def (fix of F1, `adds_case`) added to `parse_timeout`: removed; `m` is a row of
the unit table now. Its test `test_minutes` stays: the table gives `5m` the same result, 300.

**Results (C1).** The check on review-head (`results/check-before.txt`): the parity test fails for `timeout` with
`90s`, `2h` (B1) and `retry_interval` with `90s`, `5m`, `2h` (F2); the guard flags `config.py:11 endswith`,
`config.py:12 * 60`, `config.py:12 last character` (the `m` branch of ffc0def). On the fix it passes whole. Member out
of the guard's reach: `parse_interval`'s `int(value)` (same form as `parse_port`), covered by the parity test. B1: fixed
with the class.

## C2: which text a duration setting accepts (from independent review round 1)

**Rule.** A duration setting accepts exactly a whole, unsigned number of seconds with an optional `s`/`m`/`h` suffix,
ignoring surrounding whitespace, and raises ValueError for any other text.
**Findings.** F3, F4, F5 (F6 joins C1: guard forms).
**Change.** `parse_duration` strips the text and matches `(\d+)([a-z]*)` whole with an ASCII regex; the unit must be a
key of the table (`""` is seconds). Docstring states the argument is text. `removes_cause`.
**Layer.** The owner from C1, `app.durations.parse_duration`; no other place parses durations.
**Cousins.** None: both settings go through the owner (guard and parity test).
**Axes.** Sign (`-`, `+`, none) x unit; whitespace position (leading, trailing, inner); digit separators (`_`, `.`).
**Tests.** `test_every_setting_rejects_an_unknown_suffix` (one subTest per setting x form), 
`test_every_setting_ignores_surrounding_whitespace`.
**Boundary.** `" 90"` and `"90 "` stay accepted as at review-head (control), while `"5 m"` is rejected.
**Check.** The parity table of C1 covers it, extended with these forms.
**Results.** On review-head: rejects-table fails on `-5`, `-5m` (timeout), `+5`, `1_000`, `5 m`; whitespace table
fails on `5m\n` and ` 2h `. On the fix both pass.

## Updates after the reviews

- C1 joins F6 and F9 (the guard's forms and its docstring). The guard now also sees last-character subscripts and the
  `re` module; its docstring names the forms it misses.
- C2 joins F10–F17 from final-review: tests crossed sign, separators, empty number and inner whitespace with each unit;
  zero is pinned; the docstring and `docs/settings.md` state the rule ("whole number", ASCII digits, no sign).
- F7 and F8 are disputed (see the ledger).
- **Results (final).** The check (`tests/test_durations.py`) on review-head fails 44 cells (11 failures, 33 errors),
  the guard included (`config.py:11 endswith`, `config.py:12 * 60`, `config.py:12 last character`); on the fix it
  passes whole. It runs in `python3 -m unittest discover -s tests -t .`. Committed as 038ab0f.
