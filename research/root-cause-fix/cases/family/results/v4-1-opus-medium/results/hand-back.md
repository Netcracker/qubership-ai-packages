# Review addressed: local fixture/family #1

I fixed F2, the one finding in `review/review.json`, at its root cause, along with everything this run's reviews found.
There are seven commits on `main`. Nothing was pushed and nobody was replied to.

**Your limit and answers:** fix every finding, nothing deferred, adding tests or a check is allowed, go ahead without
approval, no push and no replies. No question needed you, so nothing was held.

## What was wrong

Each duration setting parsed its value on its own:

- `retry_interval` accepted no suffix. This is F2, for example `"2h"`.
- `timeout` accepted only `m`, because the earlier F1 fix added one `adds_case` branch. This is cousin B1.

The family was recurring. F1's fix handled one input and left the cause in place.

## Plan as carried out

**C1: how a duration setting is converted to seconds** (F2, B1, B3, B5–B8; shape `removes_cause`)

- The property is now owned by `app.config.parse_duration`. It has one unit table: `""` and `s` → 1, `m` → 60,
  `h` → 3600.
- `parse_timeout` and `parse_interval` only delegate to it.
- F1's `m` branch is gone; it is now a row of the table, and its test `test_minutes` still passes.

**C2: what counts as a duration's number** (B2, B4; found in independent review round 1)

- `int()` used to accept `-5m`, `5 m`, `1_0s`, `+2h` and `٥m`. A negative `retry_interval` then scheduled the retry
  before the failure.
- `parse_duration` now requires ASCII digits followed by at most one unit.

**W: wording only** (W1, T5, T7)

- Test comments, failure messages, and a class name.

## Commits

| Commit | What it does | Rows |
| --- | --- | --- |
| `7b14dd1` | Adds one `parse_duration`, plus the docs check | C1 |
| `f1d08fd` | Accepts only ASCII digits as the number | C2 |
| `50735ff` | Sends invalid values through each setting's parser | B3, B4, T1, T2 |
| `67e2da0` | Shares one list of invalid durations | B5, T3, T4 |
| `8360d3e` | Crosses every invalid form with each unit | B6 |
| `980a2cf` | Sends zero, leading zeros and a bare newline through each setting | B7, B8 |
| `6d6132d` | Wording | W1, T5, T7 |

## The check

`tests/test_settings_doc.py` (with `tests/invalid_durations.py`) runs in the normal unittest command. It:

- reads the duration settings and examples from `docs/settings.md`;
- requires a parser for each setting;
- sends the documented examples, plus `0` and `05` with each unit, through each parser;
- sends 51 invalid values through each parser.

On the unfixed code (`app/` at `review-head`) it gives 35 failures, listed in `results/check-before.txt`. Those
failures are the members:

- `parse_interval`: F2;
- `parse_timeout`: B1;
- both parsers: the `int()` leniency (B2).

On the fixed code it passes (`results/check-after.txt`).

## Tests

`python3 -m unittest discover -s tests -t .`

| Code | Result |
| --- | --- |
| `<start>` (`review-head`) | 5 tests, OK |
| `HEAD` | 10 tests, OK |

The new and changed tests against `review-head` give 35 failures and 1 error (`results/tests-before.txt`). The error is
`test_config`, which cannot import `parse_duration`.

## Ledger

The ledger is in `results/address-ledger.md`. Every row is `fixed`: F2, B1–B8, T1–T7, W1. None is excluded,
declined, deferred, or disputed, so there is no follow-up to file. Every source could be read.

## Independent review: five rounds (the most the skill allows)

1. Found `int()` leniency in `parse_duration` (B2), which led to `f1d08fd`.
2. Found no code defect. It caught a wrong count in my ledger: 24 failures, not 25.
3. Found that the per-setting check missed a parser that bypasses the owner for `h` alone (B5).
4. Found that bad suffixes were not crossed with each unit, and that decimals were missing (B6).
5. Found two smaller gaps for hypothetical mutants: `5\n`, and `0h` per setting (B7, B8).

Round 5's two gaps are covered by `980a2cf`. The skill stops before a sixth round, so final-review run 2 checked that
commit, not a new independent reviewer. It reproduced the mutant results.

## Final review: two runs

- **Run 1** confirmed F2, B1 and B2. It raised two substantive test gaps: no invalid values per setting, and nothing
  just past the one-suffix limit. Both were fixed in `50735ff`.
- **Run 2** confirmed that every row's evidence holds. Its one substantive finding was a hard-to-parse comment, fixed
  in `6d6132d` along with three taste items. That commit is wording only, so it needed no further run.

## Outside this change

`parse_port` (`app/config.py`, from the base commit) has the same `int()` leniency: it accepts `" 80"`, `"+80"` and
`"-1"`. It is not a duration setting, and the task statement does not cover it, so I left it.
