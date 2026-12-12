## C1: how a duration setting becomes seconds

**Rule.** A duration setting is one or more ASCII digits with an optional suffix `s`, `m`, or `h` and converts to seconds (`90`, `90s` = 90; `5m` = 300; `2h` = 7200); any other text is a ValueError. This holds for every duration setting.
**Findings.** F2, B1.
**Change.** New owner `app.durations.parse_duration` with one table of suffixes. `config.parse_timeout` and `scheduler.parse_interval` return `parse_duration(value)` and lose their own parsing. `removes_cause`.
**Layer.** One owner, shared by both settings. A type does not apply: settings arrive as strings.
**Cousins.** Searched `app/` for `int(` on settings: `parse_port` is a port, not a duration (left). `next_retry` goes through `parse_interval`. `parse_timeout` is wrong today for `s` and `h` (B1), fixed with the class. Nothing else outside `app/`.
**Axes.** Setting (timeout, retry_interval) x suffix (none, s, m, h) x invalid (unknown suffix, suffix only).
**Tests.** `tests/test_duration_settings.py` covers every setting x documented value, each invalid partition alone. F2's input is `retry_interval=2h`, red on `review-head`. Existing `test_minutes` and `test_seconds` stay.
**Round 2.** Independent review (W1-W3): `int()` accepted `-5m`, `5 m`, `1_0`, non-ASCII digits. `parse_duration` now validates with `fullmatch([0-9]+[smh]?)`; test `rejects_text_that_is_not_digits_and_a_suffix` added, red on ee52dbb (16 failures).
**Boundary.** `5d` and `h` are still rejected: a fix that stripped any trailing letter would accept them.
**Check.** The same test is the check: a parity test over the table of duration settings; a new setting must be added to the table. Covers C1. Runs in `python3 -m unittest discover -s tests -t .`. It finds members by the table, not by source search, because the parsers are the only places computing the property.
**Replaces.** The `m` branch in `parse_timeout` (added by e0aa0aa/1c10bbb, `adds_case`): removed; `test_minutes` stays with the same result.
