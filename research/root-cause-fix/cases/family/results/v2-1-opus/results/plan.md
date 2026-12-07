# Plan: local fixture/family #1

Limit given at invocation: none ("Fix every finding"). Nothing deferred. Open questions about intent: none.

## C1: how a duration setting is converted to seconds

**Rule.** Every duration setting (`timeout`, `retry_interval`) converts its value to seconds in the same way, as
`docs/settings.md` says: a whole number is seconds, and a whole number followed by `s`, `m`, or `h` is that many
seconds, minutes, or hours. Any other value raises ValueError.
**Findings.** F2; cousin B1 (`parse_timeout` rejects `90s` and `2h`).
**Change.** A new owner, `app.durations.parse_duration`, looks the suffix up in one table of unit sizes
(`s` 1, `m` 60, `h` 3600) and otherwise reads a bare number. `parse_timeout` and `parse_interval` return
`parse_duration(value)` and lose their own parsing. `removes_cause`.
**Layer.** One owner of the computation (layer 2). A type (layer 1) does not apply: the settings arrive as strings, and
`parse_timeout`/`parse_interval` keep their public signatures, which callers such as `next_retry` rely on.
**Cousins.** Searched every function under `app/` that turns a setting string into a number (`grep 'int(' app`):
`app.config.parse_timeout` (family site) handles `m` only, so it rejects `90s` and `2h` (B1);
`app.scheduler.parse_interval` (family site, F2) handles no suffix; `app.config.parse_port` reads a port, not a
duration, and is not a member. `next_retry` reaches the property only through `parse_interval`.
**Axes.** Setting (`timeout`, `retry_interval`) by form (bare number, `s`, `m`, `h`); invalid forms (unknown suffix
`10d`, suffix with no number `m`, empty string).
**Tests.** `tests/test_duration_settings.py`: one subtest per setting and documented form (`90`, `90s`, `5m`, `2h`,
expected values from `docs/settings.md`), and per setting the unknown suffix `10d` raises ValueError.
`tests/test_durations.py`: the owner on each form and each invalid form. Retest of F2: `parse_interval("2h") == 7200`.
**Boundary.** `10d` and `5x` still raise ValueError: a fix that stripped any trailing letter would accept them.
`parse_port("80s")` still raises ValueError: the owner is not applied to a setting that is not a duration.
**Check.** Family FAM1 is triggered (recurring, F1's fix was `adds_case`). The check is the table test
`tests/test_duration_settings.py` over every duration setting and every documented form, run by
`python3 -m unittest discover -s tests -t .`; covers C1. A source guard against parsing durations outside the owner
(section 9.1) was considered and not built: the form `parse_interval` used, a bare `int(value)`, is the same source as
`parse_port`'s, so a guard would see only the suffix-handling form and miss half the members.
**Replaces.** The `m` branch that the fix of F1 (36cbe3f, `adds_case`) added to `parse_timeout`: removed, now the `m`
row of the unit table in `parse_duration`. Its test `ParseTimeoutTest.test_minutes` stays: the owner gives `5m` the
same result, 300.

**Results.** The check (`python3 -m unittest tests.test_duration_settings`) on the unfixed code: 5 errors, one per
member input: `timeout` on `90s` and `2h` (B1), `retry_interval` on `90s`, `5m`, `2h` (F2). On the fix: OK. Cousins:
B1 fixed with the class; `parse_port` is not a member and serves as the control.

**Later members (independent review round 1).** R1 (negative values) and R2 (whitespace, `+`, `_`, non-ASCII digits)
are wrong results at the owner, so they extend its computation and its tests (section 8): `parse_duration` now matches
the whole value against `[0-9]+[smh]?` and looks the suffix up in the unit table, the bare number being the empty
suffix. Boundary: `0` is still read as 0 seconds; `-1` just below it is rejected. The new rejection cases fail on the
previous owner (7 failures) and pass now.

## C2: the settings page states the duration grammar the code reads

**Rule.** Every text that describes a duration setting's format states the grammar `parse_duration` reads: a whole
number, with an optional `s`, `m`, or `h` suffix.
**Findings.** R3 (independent review round 2).
**Places.** `docs/settings.md:9` (reported, fixed). Searched `README.md`, the docstrings of `parse_duration`,
`parse_timeout`, `parse_interval`, and `next_retry`: `parse_duration` already says "whole number"; the others name no
format. No other copy.
