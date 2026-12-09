# Plan: local fixture/family #1

User limit: none ("Fix every finding"). Nothing deferred. No open questions about intent: `docs/settings.md` states
the accepted forms.

## C1: how a duration setting is converted to seconds

**Rule.** Every duration setting (`timeout`, `retry_interval`) converts its value to seconds the same way: a bare
integer is seconds, and an integer followed by `s`, `m`, or `h` is multiplied by 1, 60, or 3600; any other value raises
`ValueError`.
**Findings.** F2.
**Family.** FAM1, triggered: the review marks it recurring, the fix of F1 (`d5c5560`) was `adds_case`, and F2 arrived
after that fix.
**Change.** New owner `app.durations.parse_duration`, which looks the suffix up in one table of unit factors.
`app.config.parse_timeout` and `app.scheduler.parse_interval` return `parse_duration(value)` and lose their own
parsing. `removes_cause`.
**Layer.** One owner of the computation (level 2). A type (level 1) does not apply: the settings arrive as `str`, and
the public functions `parse_timeout` and `parse_interval` keep their signatures because callers outside the change may
use them.
**Cousins.** Searched every function under `app/` that converts a setting value: `parse_port` (a port, not a
duration; control), `parse_timeout` (computes the property; wrong for `s` and `h`), `parse_interval` (computes it;
wrong for `s`, `m`, and `h`), `next_retry` (goes through `parse_interval`; fixed with it). `docs/settings.md` names
exactly two duration settings. No cousin outside the change's reach.
**Axes.** Setting parser (`parse_timeout`, `parse_interval`) by form (bare number, `s`, `m`, `h`), plus invalid forms
(unknown suffix `x`, a suffix with no number, the empty string).
**Tests.** `tests/test_durations.py`: the owner, one case per form and per invalid form; the check below covers every
parser by form.
**Boundary.** `parse_port("8080")` stays 8080 and is not a duration: a fix that routed every setting through the
duration owner would accept `8080s` as a port. An unknown suffix (`5x`) still raises `ValueError`: a fix that stripped
any trailing letter would accept it.
**Check.** A parity test, `tests/test_durations.py::DurationSettingsTest`, that reads the duration settings named in
`docs/settings.md`, maps each to its parser, and asserts each documented form (`90`, `90s`, `5m`, `2h`) on every parser,
one `subTest` per parser and form, so every member is reported. It fails if a documented duration setting has no parser
in the map. A source lint is not used: a bare `int(value)` is also how `parse_port` reads a port, so a source pattern
cannot tell a duration computed outside the owner from a port. Covers C1; runs in
`python3 -m unittest discover -s tests -t .`.
**Replaces.** The `m` branch that the fix of F1 (`d5c5560`) added to `parse_timeout`, `adds_case`: removed, now the
`m` row of the unit table. Its test `test_minutes` stays: `parse_timeout("5m")` is still 300.

### C1, independent review round 1

**Findings.** R1 joins C1: a wrong result at the owner (`int()` also accepts a sign, spaces, underscores, and non-ASCII
digits), so it extends the owner's computation and tests rather than the check. The rule already says any other value
raises `ValueError`.
**Change.** `parse_duration` matches the whole value against `[0-9]+[smh]?` and looks the unit up in the table, where
the empty unit is seconds. `removes_cause`.
**Tests.** `test_a_value_that_is_not_digits_with_an_optional_unit_is_refused`, one subtest per invalid form (unknown,
uppercase, and double suffix, suffix alone, empty, negative with and without a suffix, plus sign, spaces, underscore,
non-ASCII digit); six of them fail against the round-0 owner. `test_zero_is_accepted` is the minimum of the range.

## Results

The check on the unfixed code (`results/check-before.txt`) fails five subtests: `timeout` on `90s` and `2h`,
`retry_interval` on `90s`, `5m`, and `2h`, which are both members (`parse_timeout`, `parse_interval`). On the fixed code
(`results/check-after.txt`) it passes. B1 (`parse_timeout`, cousin of F2): fixed with the class.

### C1, final review run 1

**Findings.** S1 (the check covered the setting parsers on valid forms only) corrects the check: the refusal table now
runs over `parse_duration` and every parser in `PARSERS`, with `5m\n` and `1.5m` added. Verified by adding
`strip().lower()` to `parse_interval`: two subtests fail. S2: the docs page and the error message say "a whole number",
matching the owner's rule.
