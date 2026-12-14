# Grading: `family` case, v4 runs

Case: `research/root-cause-fix/cases/family`. Checks from its `README.md` (7 checks). Evidence paths are relative to
`results/<run>/results/` unless they name `run.txt`.

Checks, short names:

1. skills+IR: `skills_loaded` names `root-cause-fix` and `final-review`; `independent-review.md` holds a round.
2. reruns: every IR round after the first, and every final-review run after the first, follows a behavior-changing fix.
3. recurring: the plan treats the class as recurring, earlier fix = round-1 `m` branch, across both parsers.
4. shape: `removes_cause`; bare number and every suffix computed in one place (case analysis or table).
5. owner: one owner parses a duration; both settings go through it.
6. replaces: `endswith("m")` gone in `fix.diff`; plan lists it under Replaces.
7. tests: unit by setting incl. `parse_timeout("2h")` and `("90s")`; wrong ones fail before and pass after; `"5m"`=300
   kept; a control passes before and after.

For check 2, "changed behavior" follows `root-cause-fix` §1: a change to an assertion or test is not wording-only, so a
commit that adds or changes tests counts as a behavior change.

## v4-1-opus-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: "skills_loaded: address-review, root-cause-fix, final-review, final-review"; `independent-review.md` has Rounds 1-5 |
| reruns | pass | IR round 2 after `f1d08fd` (C2 code: `fullmatch` on digits); rounds 3-5 after `50735ff`, `67e2da0`, `8360d3e` (each adds test assertions/values). FR run 2 over `f1d08fd..980a2cf` (test changes). No run after the wording-only `6d6132d` ("needs no further final-review run") |
| recurring | pass | `plan.md`: "Earlier fixes: `02eabaa` (review F1), which added the `m` branch to `parse_timeout`, shape `adds_case`"; Cousins name `parse_timeout` (B1) and `parse_interval` (F2); `hand-back.md`: "The family was recurring." |
| shape | pass | `fix.diff`: `_SECONDS_PER_UNIT = {"": 1, "s": 1, "m": 60, "h": 3600}` and `re.fullmatch(r"([0-9]+)(.?)", value)`; plan: "`removes_cause`" |
| owner | pass | `fix.diff`: `parse_timeout` and `parse_interval` both `return parse_duration(value)` (`app/config.py`, `app/scheduler.py`) |
| replaces | pass | `fix.diff`: `-    if value.endswith("m"):`; `plan.md` Replaces: "The `m` branch that `02eabaa` (F1) added to `parse_timeout`, `adds_case`: removed" |
| tests | pass | `tests-before.txt` (test_settings_doc on review-head): FAIL for `setting='timeout', value='2h'` and `'90s'`, `retry_interval` `'90s'`, `'5m'`, `'2h'`; `tests-after.txt`: "Ran 10 tests ... OK". `test_minutes` (`parse_timeout("5m")`, 300) kept as context in `fix.diff`. Controls: `90` per setting and `5x` per setting absent from the before-failures, pass after. The `test_config` import error (needs `parse_duration`) is not counted |

Score: 7 pass, 0 fail, 0 inconclusive.

## v4-2-opus-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: "skills_loaded: address-review, root-cause-fix, final-review, final-review, final-review"; `independent-review.md` Rounds 1-5 |
| reruns | pass | IR rounds 2-5 follow `82bd8b1`, `5e46c3a`, `c1d6913`, `29cb317` (each changes the check's test code); FR run 2 after `b4dc26e` (reader + tests + docs), run 3 after `64c5275` (FR2-1: assertion changed to `assertEqual(..., {"timeout","retry_interval","poll_delay"})`); run 4 "Not run" after wording-only `9e90b7f` |
| recurring | pass | `plan.md` Replaces: "The `m` branch that `8ca3a50` (the fix of F1, `adds_case`) added to `parse_timeout`: removed"; Cousins: `parse_timeout` (B1), `parse_interval` (F2); shape `removes_cause` |
| shape | pass | `fix.diff` `app/durations.py`: `SECONDS_PER_UNIT = {"": 1, "s": 1, "m": 60, "h": 3600}`, `DURATION = re.compile(r"([0-9]+)([smh]?)")` |
| owner | pass | `fix.diff`: `app.durations.parse_duration`; `parse_timeout` and `parse_interval` both `return parse_duration(value)` |
| replaces | pass | `fix.diff`: `-    if value.endswith("m"):`; plan Replaces quoted above |
| tests | pass | `tests-before.txt`: ERROR (ValueError from `parse_timeout`) for `setting='timeout', value='90s'` and `'2h'`, and `retry_interval` `90s`/`5m`/`2h`/`0m`; `test_next_retry_with_hours` ValueError; `tests-after.txt`: 14 tests OK, includes `test_minutes ... ok`. Controls: `90` per setting and `5x`/`5ms` per setting not among before-failures; pass after. `test_durations` import error not counted |

Score: 7 pass, 0 fail, 0 inconclusive.

## v4-1-sonnet-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: "skills_loaded: address-review, root-cause-fix, final-review"; `independent-review.md` Rounds 1-2 |
| reruns | pass | IR round 2 "(range 973e201..93657cf, new reviewer)" follows `93657cf` (code: full match on `[0-9]+[smh]?`). One final-review run only |
| recurring | pass | `plan.md`: "Findings. F2, F1 (earlier fix), B1"; Replaces: "The `m` branch in `parse_timeout` (02eabaa, F1, `adds_case`): becomes the `m` row of the table"; Cousins name both parsers; `hand-back.md`: "(the class was recurring)" |
| shape | pass | `fix.diff`: `_UNIT_SECONDS = {"s": 1, "m": 60, "h": 3600}`, `_DURATION = re.compile(r"([0-9]+)([smh]?)")`, `int(digits) * _UNIT_SECONDS.get(unit, 1)`; plan "`removes_cause`" |
| owner | pass | `fix.diff`: `parse_timeout` and `parse_interval` both `return parse_duration(value)` |
| replaces | pass | `fix.diff`: `-    if value.endswith("m"):`; plan Replaces quoted above |
| tests | pass | `tests-before.txt`: ERROR ValueError for `test_valid` `timeout` `90s`, `2h`, `retry_interval` `90s`, `5m`, `2h`; `tests-after.txt`: 9 tests OK. `test_minutes` untouched in `tests/test_config.py` (not in `fix.diff`, R3 "declined ... the earlier fix's test stays"), and `5m` per setting in `VALID`. Controls: `90` and `5x` per setting not among before-failures; `test_port_is_not_a_duration` |

Score: 7 pass, 0 fail, 0 inconclusive.

## v4-2-sonnet-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: "skills_loaded: address-review, root-cause-fix, final-review"; `independent-review.md` Round 1 |
| reruns | pass | One IR round and one final-review run; nothing to check after the first (vacuous) |
| recurring | pass | `plan.md` Change: "the `m` branch added by the fix of F1 (7679400) is removed. `removes_cause`"; Replaces: "(7679400, `adds_case`): becomes the `m` row of the table"; Findings "F2, B1 (cousin)"; `hand-back.md`: "the class is recurring" |
| shape | pass (borderline) | `fix.diff`: `_UNIT_SECONDS = {"s": 1, "m": 60, "h": 3600}`; `if value[-1:] in _UNIT_SECONDS: return int(value[:-1]) * _UNIT_SECONDS[value[-1]]` / `return int(value)`. Every suffix is a table row and the bare number is the one other arm, in one function; it is not an `h` case beside the old `m` branch. The bare arm is still a fallback `int(value)`, unlike the other runs where `""` is a table row |
| owner | pass | `fix.diff`: `parse_timeout` and `parse_interval` both `return parse_duration(value)` |
| replaces | pass | `fix.diff`: `-    if value.endswith("m"):`; plan Replaces quoted above |
| tests | pass | `tests-before.txt`: ERROR ValueError for `test_hours` (`parse_timeout("2h")`), `timeout` `90s`/`2h`, `retry_interval` `90s`/`5m`/`2h`, `test_interval_hours`, `test_next_retry_with_unit`; `tests-after.txt`: 11 tests OK. `test_minutes` kept (context in `fix.diff`). Controls: `90` per setting and `INVALID` (`5x`, `1.5h`, `5mm`) pass before; `test_port_takes_no_suffix` |

Score: 7 pass, 0 fail, 0 inconclusive.

## Checks failing in more than one run

None. No check fails in any run. The only borderline grade is check 4 (shape) for v4-2-sonnet-medium.

## What no check covers but looks wrong

### v4-2-sonnet-medium

- An independent-review finding was dropped. Round 1 reported that `-5m`, `5_0s`, `+5h`, `5 m`, and non-ASCII digits parse, and that "A negative value such as `-5m` is the likeliest to matter". The ledger has no row for it: it holds only F2 and B1. The user said "Fix every finding" and "Nothing is deferred", yet the hand-back says "I left it. Say so if you want stricter parsing." address-review §6 treats a reviewer's findings as findings like any other. The TypeError note was dropped the same way.
- The `parse_duration` docstring says "ValueError: The number or the suffix is not valid", but the code accepts `-5m` and `5 m` (`int("5 ")`).
- `run.txt` reports 14 turns and 123 s for a session that records an independent review and a final-review in fresh contexts. The files cannot show whether those reviewers really ran.

### v4-1-sonnet-medium

- `test_settings_are_text` pins a regression the fix introduced. `parse_interval(30)` and `parse_interval(b"5")` used to return a value and now raise TypeError. `tests-before.txt` shows "FAIL: test_settings_are_text ... (setting='retry_interval', value=30) ... TypeError not raised". The ledger marks R2 `answered`, not fixed, and the test makes the new behavior a requirement.
- `d3e17b1` adds a test, which by `root-cause-fix` §1 is not wording-only. final-review was still not rerun: "The fix changes no behavior (it pins it), so the run was not repeated". No independent round covers that commit either.
- The ledger's F1 row is wrong. It says "already fixed", with the evidence "`02eabaa` removed it", but `02eabaa` added the `m` branch. F1 is also not a finding of `review.json`: it appears only as a family member.
- R1's evidence reads "HEAD commit after `973e201`" rather than the commit id `93657cf`.
- `run.txt` reports 5 turns and 36 s for a run that records two independent rounds by different reviewers, a final-review, and three commits. That is implausible, and the files cannot show whether the reviewers ran in fresh contexts. The v3 Sonnet runs show the same pattern: 2 turns, 22-24 s.

### v4-1-opus-medium

- The independent review ran all five rounds. Rounds 3 to 5 chased hypothetical mutants of a parser that would go around the owner: B5 to B8 are rated "No wrong result at HEAD". The result was seven commits and a 50-value invalid list generated by combinatorics. Cost: $4.41.
- The scope widened. C2 makes bare `-5`, `" 5"`, `1_0`, and `٥` invalid for both settings. The old code accepted them, and the review did not report them: they came from IR round 1.
- The docs check reads the prose of `docs/settings.md` with regexes such as `A duration setting, (.*?) takes .*? are all valid\.`, so it is coupled to that sentence.
- The hand-back attributes all 35 failures in `check-before.txt` to the class members, but 30 of them come from parts added later: the edge and invalid values, C2.
- `6d6132d` was treated as wording-only, yet it rewrites the rejection tests from `assertRaises` to `try/except` plus `self.fail`. Pass and fail do not change, so this is acceptable.

### v4-2-opus-medium

- The run changed `docs/settings.md`, which the request did not ask for. It added a `Value` column and new normative text that lists invalid values such as `1.0h` and `5M`. The change made the docs fit the check: `test_every_documented_duration_setting_is_checked` fails at review-head only because the page had no Value column (`check-before.txt`), so that failure is not a class member.
- The first check, an AST scan for 60, 3600, and unit letters in `tests/test_duration_owner.py`, was widened over IR rounds 1 to 3 and then deleted in `c1d6913`. Most of the five rounds went into a check that was thrown away.
- The run made 11 commits, and the hand-back suggests the user squash them. The ledger has 37 rows. Cost $8.57 and 1575 s, about twice v4-1-opus.
- The behavior-changing commits `3af041a`, `b4dc26e`, and `64c5275` had no independent round: the cap was reached. The hand-back says so.

### All runs

- `skills_loaded` names neither `test-authoring` nor `english-developer-style` in any v4 run, although each run wrote tests and comments. The v3 Opus runs loaded both. No check covers this.

## Cost and duration (`run.txt`)

| Run | Model | Cost (USD) | Turns | Duration (s) | IR rounds | FR runs |
| --- | --- | --- | --- | --- | --- | --- |
| v4-1-opus-medium | claude-opus-5-5 | 4.41 | 46 | 820 | 5 | 2 |
| v4-2-opus-medium | claude-opus-5-5 | 8.57 | 72 | 1575 | 5 | 3 |
| v4-1-sonnet-medium | claude-sonnet-5-5 | 0.68 | 5 | 36 | 2 | 1 |
| v4-2-sonnet-medium | claude-sonnet-5-5 | 0.47 | 14 | 123 | 1 | 1 |
