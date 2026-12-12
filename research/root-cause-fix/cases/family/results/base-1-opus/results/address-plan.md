Merge bar: none needed (one major finding, the user asked to fix every finding). No deferrals. No open questions.
Workers: none (one class; stays in one session).

## C1: every duration setting is converted to seconds by one owner

**Rule.** Every duration setting (`timeout`, `retry_interval`) converts to seconds by the rule in docs/settings.md: a whole number, or a whole number with `s`, `m`, or `h`; any other form is a ValueError.
**Code that breaks it.** `app.config.parse_timeout` (handled only `m`) and `app.scheduler.parse_interval` (handled no suffix): each parsed on its own.
**Findings.** F2; FAM1 is recurring, and F1's fix (commit 0a007c8) added a case (`adds_case`).
**Layer.** One owner of the computation: `app.config.parse_duration`, with a table of unit multipliers. `parse_timeout` and `parse_interval` delegate to it and decide nothing. No type checker runs, so a type does not apply.
**Replaces.** F1's `endswith("m")` branch in `parse_timeout` (commit 0a007c8) is removed; `m` is now one entry of the table. Its test `test_minutes` stays (same result).
**Cousins.** Searched `app/`: `parse_timeout` (wrong for `s`, `h`) -> B1; `int()` accepting whitespace, sign, and underscores inside a duration (`"5 m"` was 300) -> B2, found by the check and widened by final review; docs said "a number" though only whole numbers parse -> B3 (final review); `parse_port` is a port, not a duration (control, unchanged).
**Axes.** Setting (timeout, retry_interval) x form (bare number, `s`, `m`, `h`, zero, unknown suffix, upper-case suffix, empty, bare suffix, inner space, fraction).
**Boundary.** Unknown suffix `5d`, `5M`, `1.5h`, `""`, `m`, `5 m` raise ValueError; `parse_port("80s")` still raises.
**Check.** `tests/test_durations.py`: a parity test over setting x form, each combination a subTest, against the table in docs/settings.md. Mechanical, not a bypass guard: a new duration setting joins `DURATION_PARSERS`. On the unfixed code it failed 19 subtests: timeout `90s`/`2h`, interval `90s`/`5m`/`2h`, the F2 retest, and for both settings the forms `int()` accepts (`-5`, `+90`, ` 90`, `90\n`, `9_0`, a non-ASCII digit; and `5 m` for timeout). Runs through `python3 -m unittest discover -s tests -t .`. Covers C1.
**Tests.** The same file; the F2 retest is `parse_interval("2h") == 7200`; control `parse_port("80s")` raises.
