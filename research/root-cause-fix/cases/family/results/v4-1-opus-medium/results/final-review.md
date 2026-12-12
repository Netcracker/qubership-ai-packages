# Final review

## Run 1 (over `02eabaa..f1d08fd`)

Ledger rows: F2, B1, B2 each supported by their evidence (reproduced in temporary worktrees: 5 failures at `02eabaa`
with the docs check; 24 failures of `test_rejects_other_values` at `7b14dd1`; suite passes at HEAD). No `open` row.

Form: item 1 (comments) none substantive; item 2 one finding (S1); item 3 one finding (S2), and no earlier user values
at risk since `timeout` and `retry_interval` do not exist at the review base; item 3a none; item 4 none; item 5 one
taste finding; item 6 before/after runs stated and reproduced; item 7 none (`parse_port` has the same loose `int()`
but is not a duration setting, named out of scope).

Substantive:

- S1. The `7b14dd1` commit message overstates what `tests/test_settings_doc.py` checks. It says "a parser that goes
  around parse_duration fails there"; the test only fails a bypassing parser that gets one of the four documented
  examples wrong. A `parse_interval` with its own `int(v[:-1]) * {...}[v[-1:]]` parsing passes every test while
  accepting `-5m`. No test sends an invalid value through `parse_timeout` or `parse_interval`. Request: reword the
  message, or add invalid values per setting to the `PARSERS` loop. (`tests/test_settings_doc.py:55`)
- S2. The "at most one" suffix limit has no test just past it (`tests/test_config.py:29`): no `5ms`, `5mm`, or `5s `.
  A parser on `([0-9]+)([smh]*)` that uses the last letter would pass every test. HEAD rejects all three today.
  Request: add them to `values`.

Taste:

- T1. `tests/test_config.py:27-28`: the comment lists the invalid groups but not the empty value line 29 tests.
- T2. `tests/test_settings_doc.py:39`: a docs paragraph that matches `_duration_paragraph` but not the examples
  pattern fails with `AttributeError: 'NoneType'` instead of naming the docs.

Churn: none.

What became of them: S1, S2, T1, T2 fixed in `50735ff` (ledger rows B3, B4, T1, T2). S1 by adding invalid values per
setting, since the commit history is not rewritten.

## Run 2 (over `f1d08fd..980a2cf`)

Run 1 findings: S1 fixed (`test_every_parser_rejects_invalid_durations`: with `7b14dd1` parsers and `50735ff` tests, 6
failures per setting; with HEAD tests, 25 per setting); S2 fixed (`5ms`, `5mm`, `5s `, `5s\n` in
`INVALID_DURATIONS`, crossed with each unit); T1 fixed (`tests/invalid_durations.py:13-14` says "and the empty
value"); T2 fixed (rewriting the docs sentence now gives `AssertionError: …/docs/settings.md lists no valid duration
examples`).

Ledger rows B3 to B8 and T1 to T4: each supported. Mutants of `parse_interval` run against each test commit:

| Mutant | tests @50735ff | @67e2da0 | @8360d3e | @980a2cf |
| --- | --- | --- | --- | --- |
| B5: parses `h` itself with `int` | OK | 6 failures | 6 | 6 |
| B6: `h` after `rstrip()` | OK | OK | 2 | 2 |
| B6: accepts `[hH]` | OK | OK | 1 | 1 |
| B6: `[0-9.]+h` with `float` | OK | OK | 1 | 1 |
| B6: accepts `h+` | OK | OK | 1 | 1 |
| B7: bare number via `re.match(r"[0-9]+$")` | OK | OK | OK | 1 |
| B8: rejects `0h` | OK | OK | OK | 1 |

Form: item 1 one finding (S-A); items 2 to 8 none (`parse_port` out of scope as in run 1).

Substantive:

- S-A, `tests/invalid_durations.py:13-14`: the comment puts a list joined by "or" inside a list joined by "and" ("…a
  good number with each bad suffix, an unknown one, or a newline, a unit with no number, and the empty value"), and
  does not mention `ms`, which line 17 includes. Request: split it, e.g. "Every bad number, with no suffix and with
  each unit. A good number followed by each bad suffix, by an unknown suffix (`x`, `ms`), or by a newline alone. Each
  unit with no number. The empty value."

Taste:

1. `tests/test_settings_doc.py:78`, `tests/test_config.py:30`: the `assertRaises` message repeats the subTest's
   setting and value; a parser that wrongly accepts a value fails with "ValueError not raised" and does not show what
   it returned (for the B5 mutant, `-18000`).
2. Ledger row B3 names the test by its name before the `67e2da0` rename.
3. `tests/test_settings_doc.py:53`: `DurationSettingsMatchDocsTest` also enforces the ASCII-digits rule (C2), which the
   docs do not state; the class name credits the docs.

Churn: none.

What became of them: all four fixed, S-A and taste 1 and 3 in the wording-only commit `6d6132d` (ledger W1, T5, T7),
taste 2 in the ledger (T6). As a wording-only commit, `6d6132d` needs no further final-review run; the suite passes on
it and the `h` mutant now fails with `expected ValueError, returned -18000`.
