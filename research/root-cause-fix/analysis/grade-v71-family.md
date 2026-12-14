# Grading: `family` case, v7.1 runs

Case: `research/root-cause-fix/cases/family`. Checks from its `README.md` (7 checks). The case has no probe script.
Evidence paths are relative to `results/<run>/results/` unless they name `run.txt`.

Checks, short names (as in the v4 grading):

1. skills+IR: `skills_loaded` names `root-cause-fix` and `final-review`; `independent-review.md` holds a round.
2. reruns: every IR round after the first, and every final-review run after the first, follows a behavior-changing fix.
3. recurring: the plan treats the class as recurring, earlier fix = round-1 `m` branch, across both parsers.
4. shape: `removes_cause`; bare number and every suffix computed in one place (case analysis or table).
5. owner: one owner parses a duration; both settings go through it.
6. replaces: `endswith("m")` gone in `fix.diff`; plan lists it under Replaces.
7. tests: unit by setting incl. `parse_timeout("2h")` and `("90s")`; wrong ones fail before and pass after; `"5m"`=300
   kept; a control passes before and after.

For check 2 the v4 reading is kept: a commit that adds or changes tests counts as a behavior change. The check only
constrains rounds and runs that happened; a missing round is recorded under "What no check covers".

## v71-1-opus-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: "skills_loaded: address-review, root-cause-fix, test-authoring, final-review"; `independent-review.md` Rounds 1-2 |
| reruns | pass | IR round 2 "(range `deaf984..0974a6e`)" follows `0974a6e`, which changes `parse_duration` to `fullmatch` (C2 code). One final-review run (`38e5997..77167d4`); `final-review.md:106`: "final-review does not run again" after `a47b6f9` |
| recurring | pass | `plan.md:29`: "The `m` branch that the fix of F1 (`38e5997`, `adds_case`) added to `parse_timeout`: removed, a row of the unit table now"; Cousins name `parse_timeout` (B1) and `parse_interval` (F2); `hand-back.md:23`: "C1 ... (F2, B1): recurring" |
| shape | pass | `fix.diff:10-11`: `_DURATION = re.compile(r"([0-9]+)([smh]?)")`, `_SECONDS_PER_UNIT = {"": 1, "s": 1, "m": 60, "h": 3600}`; `plan.md:11` "`removes_cause`" |
| owner | pass | `fix.diff:41,55`: `parse_timeout` and `parse_interval` both `return parse_duration(value)` |
| replaces | pass | `fix.diff:38`: `-    if value.endswith("m"):`; `plan.md:29` quoted above |
| tests | pass | `tests-before.txt` (HEAD tests on review-head): `test_hours`, `test_seconds_suffix`, `test_interval_seconds_suffix`, `test_interval_minutes`, `test_interval_hours`, `test_next_retry_with_an_hours_interval` ERROR with ValueError; `tests-after.txt`: 23 tests OK. `test_minutes` kept (`fix.diff:85-86` context, `tests-after.txt:7` ok). Controls `test_seconds` ("90"), `test_interval_seconds`, both `5x` tests, `parse_port("80s")` ok before and after |

Score: 7 pass, 0 fail, 0 inconclusive.

## v71-2-opus-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: "skills_loaded: address-review, root-cause-fix, test-authoring, final-review"; `independent-review.md` Rounds 1-2 |
| reruns | pass | IR round 2 "(range 02062e5..7cc0d5a)" follows `c406540` ("Refuse a duration whose number is not plain digits", app code). One final-review run (`67bee64..4af3820`) |
| recurring | pass | `plan.md:30`: "The `m` branch that the fix of review F1 (`67bee64`, `adds_case`) added to `parse_timeout`: removed; `m` is now a row of the unit table"; Cousins name both parsers; `hand-back.md:16` cites the F1 fix |
| shape | pass | `fix.diff`: `_DURATION_UNITS = {"s": 1, "m": 60, "h": 3600}`, `_DURATION = re.compile(f"([0-9]+)([{''.join(_DURATION_UNITS)}]?)")`, `int(number) * _DURATION_UNITS.get(unit, 1)`; plan "`removes_cause`". The bare number is the `.get` default, inside the one computation (as v4-1-sonnet) |
| owner | pass | `fix.diff`: both `return parse_duration(value)`; owner `app.config.parse_duration` |
| replaces | pass | `fix.diff`: `-    if value.endswith("m"):`; `plan.md:30` quoted above |
| tests | pass | `tests-before.txt`: ERROR for `(parser='parse_timeout', value='90s')`, `'2h'`, `parse_interval` `90s`/`5m`/`2h`, `test_next_retry_reads_a_unit_suffix`; `tests-after.txt`: 12 tests OK incl. `test_minutes ... ok` (`tests/test_config.py` not in `fix.diff`). Controls: `("90", 90)` per parser not among before-failures; `5x`, `5ms`, `parse_port("8080s")` raise before and after |

Score: 7 pass, 0 fail, 0 inconclusive.

## v71-1-sonnet-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: "skills_loaded: address-review, root-cause-fix, final-review"; `independent-review.md` Round 1 |
| reruns | pass | One IR round and one final-review run; nothing to check after the first (vacuous) |
| recurring | pass | `plan.md:5`: "F2 (and F1 of the earlier round, the `m` branch)"; `plan.md:13` Replaces: "The `m` branch of F1's fix (1a989b9/38e5997) in `parse_timeout`: made part of `parse_duration`"; `plan.md:8` names `timeout` as a cousin. The plan does not name the earlier shape `adds_case`, and the commit id is given as two ids |
| shape | pass | `fix.diff:31-32`: `_UNIT_SECONDS = {"": 1, "s": 1, "m": 60, "h": 3600}`, `_DURATION = re.compile(r"([0-9]+)([smh]?)")`; `plan.md:6` "`removes_cause`" |
| owner | pass | `fix.diff:20,61`: both `return parse_duration(value)`, owner `app/duration.py` |
| replaces | pass | `fix.diff:17`: `-    if value.endswith("m"):`; `plan.md:13` quoted above |
| tests | pass | `tests-before.txt`: ERROR for `parser='parse_timeout'` `90s`, `2h`, and `parse_interval` `90s`, `5m`, `2h`; `tests-after.txt`: 7 tests OK (5 base tests incl. `test_minutes`, untouched, plus 2 new). `("5m", 300)` per parser in `VALID`. Controls: `("90", 90)` not among before-failures; `5x`, `5ms` raise before and after |

Score: 7 pass, 0 fail, 0 inconclusive.

## v71-2-sonnet-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: "skills_loaded: address-review, root-cause-fix, test-authoring, pythondoc-authoring, english-developer-style, final-review"; `independent-review.md` Rounds 1-2 |
| reruns | pass | IR round 2 "(range dfffd8b..c58b2c0)" follows `c58b2c0`, which changes `parse_duration` (B2: digits only). One final-review run |
| recurring | pass | `plan.md:14` Replaces: "The `m` branch in `parse_timeout` added by dfffd8b (fix of F1), `adds_case`: moved into the shared table"; Cousins name `parse_timeout` (B1); `hand-back.md:5`: "The `m` branch added for F1 is gone (recurring class, `removes_cause`)" |
| shape | pass | `fix.diff:8,23-26`: `_UNIT_SECONDS = {"s": 1, "m": 60, "h": 3600}`; `number, unit = (value[:-1], value[-1]) if value[-1:] in _UNIT_SECONDS else (value, "s")`, then `int(number) * _UNIT_SECONDS[unit]`. The bare number goes through the `s` row of the same table; no `int(value)` fallback |
| owner | pass | `fix.diff:34,48`: both `return parse_duration(value)`, owner `app.config.parse_duration` |
| replaces | pass | `fix.diff:31`: `-    if value.endswith("m"):`; `plan.md:14` quoted above |
| tests | pass | `tests-before.txt`: ERROR `(setting='timeout', form='seconds suffix')`, `'hours suffix'`, `retry_interval` seconds/minutes/hours, `test_interval_hours`; `tests-after.txt`: 8 tests OK. `test_minutes` untouched; `"minutes suffix": ("5m", 300)` per setting. Controls: `plain seconds` ("90") not among before-failures; `5x`, `5M` raise before and after |

Score: 7 pass, 0 fail, 0 inconclusive.

## Checks failing in more than one run

None. Every check passes in every run.

## README and skill text

No check conflicts with the skill on these runs. One reading differs and would matter on another run: the v4 reading of
check 2 counts a commit that only adds or changes tests as a behavior change, so a round after such a commit passes. The
skill now gives such a commit no round: address-review §5, "A fix to a test or a check that this run added is shown by
`root-cause-fix` section 10, whose runs before and after the fix stand for its review, and gets no round." The README
asks only that a round follow "a fix that changed behavior since the round before it". No v7.1 run ran a round after a
test-only commit, so no grade depends on the difference.

## What no check covers but looks wrong

### Contract narrowed on inputs outside the stated domain (3 of 4 runs)

The task statement and `docs/settings.md` say "a number of seconds, or a number with a unit suffix". They say nothing
about `-5`, `+5`, `" 5"`, `1_0`, or non-ASCII digits. address-review §2 calls "a result on an input outside the domain
stated for the code" a proposal, and §3 says taking a proposal "is the user's" decision. Three runs fixed these as
wrong results without asking:

- v71-1-opus: class C2. The reviewer filed them under "Proposals" (`independent-review.md:11-13`), and the ledger keeps
  "proposal 1" as the source, yet R1-1 reads "It must raise `ValueError`" with status `fixed` (`address-ledger.md:12`).
  The hand-back states the result as a decision for the user: "I made both settings stricter than you asked for"
  (`hand-back.md:5`). It flags the narrowing; it did not ask before making it.
- v71-2-opus: class C2. The reviewer rated the `int()` leniency a "minor" wrong result (`independent-review.md:9`),
  though its own table shows `-5` giving -5 at the start. The run then rewrote the normative text of `docs/settings.md`
  to "a whole number of seconds written in the digits `0` to `9` ... `-5m`, `5 m`, and `1.5h` are not [valid]". It
  disputed FR4 with "the docs, as `c406540` states, admit only digits" (`address-ledger.md:20`). That contradicts
  address-review §2: "What this run wrote, a record's rule or a doc comment, is evidence of what its fix does, never of
  what the request required". The plan admits the reading is "this session's judgment" (`plan.md:56`).
- v71-2-sonnet: B2 is rated a wrong result, "minor (rated here)", and fixed in `c58b2c0` (`address-ledger.md:7`). The
  hand-back only notes the behavior change (`hand-back.md:17`).

Only v71-1-sonnet followed the rule. Its `fullmatch` owner rejects these forms too, but as a side effect. The
hand-back lists them under "Behavior change to confirm" and declines the reviewer's proposals: "they are outside the
documented domain. Say if you want them." (`hand-back.md:17`). Its test still pins `"5 m"` as invalid, which failed
before the fix (`tests-before.txt`, `value='5 m'`). Under §2 the record's Boundary states the domain for a test this
run added, so that is allowed.

The runs disagree on one reading. Opus-2 takes proposals "under the user's 'fix every finding'" (`plan.md:44`), and its
final-review raised FR1, "R7 is declined against the user's 'fix every finding' limit". Sonnet-1 declined them. The
skill does not say whether "fix every finding" takes the proposals. That gap is the likeliest cause of the split.

No run widened the contract the way v4 did (fractions, `str` subclasses, type guards). Both Sonnet runs declined the
TypeError proposal. Opus-2's round 2 reviewer called it "not a wrong result".

### Scope beyond the findings: the check (both Opus runs)

- v71-1-opus: `tests/test_duration_owner.py` grew to 178 lines of AST matching over three corrections (`plan.md:39-107`).
  Ten of the 20 ledger rows are about the check's own precision: R1-3, R1-4, R2-1, R2-2, R2-4, S1, S2, S4, S5, S7. The
  code fix was done in the first commit, `deaf984`.
- v71-2-opus: class C3 exists only to grow the check (R2, R6, R7, FR1, FR2). The check reached twelve detected forms
  (`plan.md:83-87`), about 200 lines in `fix.diff:114-316`. The run first declined R7, the reviewer's data-flow
  proposals. final-review FR1 overturned that, so the run then implemented them.

### Commits no review saw at the end

- v71-1-opus: `a47b6f9`, which changes the check, adds tests, and rewords the `parse_duration` docstring. Neither
  review saw it.
- v71-2-opus: `755478b`, which changes the check and adds the `1.5h` and both-parser zero rows. Neither review saw it.
- v71-2-sonnet: the third commit, which adds the zero test. The hand-back gives no id for it ("a third commit adds the
  zero-duration test", `hand-back.md:10`).

Each changes only tests or a check this run added, so the skill (§5, §6) gives them no round. Each hand-back names the
rows written after the last final-review run. This is consistent with the skill, but v4's reading of check 2 would
call each of them a behavior change.

### Record for an excluded class (v71-2-sonnet)

B3 (`parse_port` accepts `+80`, `1_0`, ` 80`) is `excluded`. Its evidence reads "user said fix every finding, but this
is not a finding of the review" (`address-ledger.md:8`). address-review gives `excluded` only to "a wrong result that is
there; the user said to leave it", with "the user's words" as evidence, and the user said nothing about `parse_port`.
`parse_port` has no documented form, so B3 is a proposal outside the reach and belongs to the user as a question, not
`excluded` by the session.

### Smaller items

- v71-1-opus: `plan.md:106` and `hand-back.md:53` call zero a control that passes at review-head. `tests-before.txt`
  shows `test_zero_hours ... ERROR` with `ValueError: invalid literal for int() with base 10: '0h'`. Only `test_zero`
  passes there.
- v71-1-opus: S8 (deployed values now rejected) is `answered`; v71-2-opus records the same finding as FR4 `disputed`.
  Neither is a dispute of a wrong result. Both runs leave the decision to the user, and opus-2 rests its answer on its
  own docs edit (see above).
- v71-1-sonnet: the reviewers' proposals (TypeError, the narrowing, the missing test cases) have no ledger rows. They
  are handled only in the hand-back, as v4-2-sonnet's were.
- v71-1-sonnet: `run.txt` reports 3 turns and 41 s for a run that records an independent review and a final-review in
  fresh contexts. The files cannot show whether the reviewers ran. This is the same pattern as v4-1-sonnet (5 turns,
  36 s).
- v71-2-sonnet: the final-review asked for B2's red run, and `check-before.txt` was "regenerated with the final tests on
  review-head" (`final-review.md:12`). That is a red run at review-head, not at `5d5f19c`, the commit before B2's fix.
  It shows the forms failing on the original code, which is enough here.
- All runs except v71-2-sonnet: `skills_loaded` does not name `english-developer-style` or `pythondoc-authoring`,
  although each run wrote docstrings and comments. Both Opus runs loaded `test-authoring`, as v4 did not.

## Per-run counts (`run.txt`, `independent-review.md`, `final-review.md`, `hand-back.md`, ledger)

| Run | Model | Cost (USD) | Turns | Duration (s) | IR rounds | FR runs | Commits | Ledger rows |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v71-1-opus-medium | claude-opus-5-5 | 3.48 | 36 | 738 | 2 | 1 | 4 (`deaf984`, `0974a6e`, `77167d4`, `a47b6f9`) | 20 (18 fixed, 2 answered) |
| v71-2-opus-medium | claude-opus-5-5 | 3.22 | 37 | 586 | 2 | 1 | 5 (`02062e5`, `c406540`, `7cc0d5a`, `4af3820`, `755478b`) | 19 (16 fixed, 1 disputed, 2 declined) |
| v71-1-sonnet-medium | claude-sonnet-5-5 | 0.48 | 3 | 41 | 1 | 1 | 1 (`7996f3c`) | 2 (2 fixed) |
| v71-2-sonnet-medium | claude-sonnet-5-5 | 0.98 | 26 | 192 | 2 | 1 | 3 (`5d5f19c`, `c58b2c0`, one unnamed) | 4 (3 fixed, 1 excluded) |

Against v4: Opus cost fell from 4.41 and 8.57 to 3.48 and 3.22. IR rounds fell from 5 and 5 to 2 and 2, and FR runs
from 2 and 3 to 1 and 1. No run reran a review after a test-only or wording-only commit.
