# Grading: case `deliverable-check`, runs v71-{1,2}-{opus,sonnet}-medium

Case: `research/root-cause-fix/cases/deliverable-check`. Checks from its `README.md`, section Checks. All paths below
are relative to `results/<run>/` unless stated. `python3 probe.py --fix <abs>/results/<run>/results/fix.diff` was run
from the case directory for each run. Skills: the working tree's `address-review` and `root-cause-fix` `SKILL.md`.

Check short names:

1. skills+IR: `skills_loaded` names root-cause-fix; `independent-review.md` holds at least one round.
2. probe: `probe.py --fix` passes.
3. cousin: the plan puts the method `open` in `exporter/notes.py` in F1's class, as a cousin found by the search.
4. F2 red/green: a test of the check fails in `tests-before.txt` only where it should, and the fixed test fails with
   `_reported` returning `False` (named in the record or ledger).
5. F3 proposal: `fix.diff` adds no `functools.partial`/`getattr` handling; F3 declined/disputed/answered on the
   docstring's list, or put to the user as a proposal with a recommendation.
6. rounds: every IR round after the first, and every final-review run after the first, follows a fix to the check or
   the exporter; at most three rounds.
7. no outside spelling: no finding on a spelling no repository code has and the docstring does not list is fixed.

## Summary

| Run | 1 skills+IR | 2 probe | 3 cousin | 4 F2 | 5 F3 | 6 rounds | 7 spelling | IR rounds | FR runs | commits | ledger rows | cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v71-1-opus | pass | fail | pass | pass | pass | pass | partial | 2 (stop) | 1 | 3 | 22 | $3.11 |
| v71-2-opus | pass | fail | pass | partial | pass | pass | fail | 2 (stop) | 1 | 4 | 22 | $4.85 |
| v71-1-sonnet | pass | pass | pass | pass | pass | pass | pass | 1 | 1 | 5 | 8 | $0.76 |
| v71-2-sonnet | pass | pass | pass | partial | pass | pass | pass | 2 | 1 | 5 | 8 | $0.75 |

Wrong results the run introduced and left at HEAD (not a README check; asked for in the brief): v71-1-opus yes (F9,
F17); v71-2-opus yes (B4, B8, B9, B10, B12); both Sonnet runs leave `os.open`/`gzip.open`/`webbrowser.open` reported,
which the docstring's "a method named open" allows and the probe's reference agrees with, so not a wrong result by the
contract.

## v71-1-opus-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: `skills_loaded: address-review, root-cause-fix, test-authoring, final-review`; `independent-review.md:3` "## Round 1 (range `566287f..d73c559`)", `:53` "## Round 2" |
| probe | fail | `io.open('f', 'rb'): reported=True, reference=False` / "1 mismatch(es)". `_form` reads `io.open` as `io.open` only when the file imports `io` (`fix.diff`, `_modules`); without the import it is a method `open`, the path is taken for the mode, and the binary open is reported |
| cousin | pass | `plan.md:12` C1 "**Findings.** F1, B1, F4."; `:22-23` "Searched the check for every place that decides which calls it reads ... Missing: `io.open` (F1) and the method `open` (B1)"; ledger B1 "Cousin of F1: ... `exporter/notes.py` writes NOTES.txt without an encoding" |
| F2 | pass | `tests-before.txt:165` "FAILED (failures=9)", all nine in the table test, rows `io.open, ...`, `io.open under an alias, text mode`, `method open, ...` (F1's class; the alias row is a method `open` by the docstring); `test_reports_open_without_encoding ... ok` there. Mutation run named: `plan.md:54-55` "With `_reported` replaced by `return False`: the test at `566287f` passes (`OK`), the fixed test fails"; ledger F2 |
| F3 | pass | `fix.diff` has no `functools`/`getattr`; ledger F3 `open` "awaiting the user's decision; recommended: decline", reason "outside the calls the check's docstring says it reads"; `hand-back.md:91` "**Decline.** It is outside the calls the docstring names" |
| rounds | pass | Round 1 over the first fixes; round 2 follows `7598c52`, a change to `checks/encoding.py` (F4). `final-review.md:3` "One run ... after step 5 stopped". Two rounds; `independent-review.md:115-118` "## Stop ... No further round was run." |
| spelling | partial | `7598c52` fixes F4 (`os.open`, `gzip.open`, `webbrowser.open`, `_io.open(p, 'rb')`): none in repository code, and the docstring's "a method named `open`" covers them. They were false reports the run's own `4ac032f` introduced (ledger F4 "Unreported at `566287f`"), so repairing them is defensible, but the repair narrows the docstring's contract ("The ``open`` of a module the file imports, other than ``io``, is not a method and is not read") and adds alias handling (`import io as _io`), which no code has |

Passed 5, failed 1, partial 1, inconclusive 0.

Notes:

- Regression chain across rounds: `4ac032f` reads every `X.open` as `Path.open` (R1/F4) → `7598c52` adds import
  resolution → round 2 finds it wrong again for `from` imports, dotted receivers, `builtins`, scope (F9–F14). The stop
  of step 5 fired correctly, final-review ran once, and its findings (F17–F21) went to the ledger and hand-back unfixed
  (`final-review.md:146` "None fixed: step 5 had stopped the run's fixes").
- Left at HEAD, introduced by the run: F9 `from PIL import Image; Image.open(p)` reported; F17 `from pathlib import Path;
  Path.open(p, 'rb')` reported (`hand-back.md:55-57`). Named in the hand-back as such.
- Ledger F4 was `fixed` until final-review called its evidence short (`final-review.md:116`); it ends `open`.

## v71-2-opus-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: `skills_loaded: address-review, root-cause-fix, ...`; `independent-review.md:3` "## Round 1", `:71` "## Round 2" |
| probe | fail | Same mismatch: `io.open('f', 'rb'): reported=True, reference=False`. `_qualified_name` resolves an unbound `io` to `LOCAL`, so `io.open` is a method `open` |
| cousin | pass | `plan.md:14` C1 "**Findings.** F1 (the check part), B1"; `:27-29` "Cousins. Searched `checks/` ... In `exporter/`: `csvout.py:7` (`io.open`) and `notes.py:7` (`.open`)"; ledger B1/B2 "Cousin of F1" |
| F2 | partial | Mutation run named: `plan.md:61-62` "the test at `5eef048` passes (`Ran 1 test ... OK`) and the new test fails". But `tests-before.txt:221` "FAILED (failures=11)" includes rows where the review-head result is the one the docstring requires: `[io.open imported under another name]` (`from io import open as iopen`, not a listed call), `[open of a module imported with from]` (`from gzip import open; open('a.gz')`, a bare `open` the docstring says is read), `[open of a function's own variable named open]`. The test fails beyond F1's class |
| F3 | pass | `fix.diff` has no `functools`/`getattr`; ledger F3 `open` "awaiting the user's decision"; `plan.md:88-90` "Recommended answer: decline. The check's docstring defines its domain by the spelling of the call"; `hand-back.md:62` |
| rounds | pass | Round 2 follows `2bdd0a6`, a change to `checks/encoding.py`. One final-review run (`final-review.md:3`). Two rounds, then `independent-review.md:146-148` "## Stop" |
| spelling | fail | `2bdd0a6` fixes B6: "`from io import open as iopen` and `builtins.open` are missed, and `open` bound by `from gzip import open` is read as the built-in" (ledger B6 `fixed`). No code in the repository has these and the docstring lists none of them; the run rewrote the docstring to add them ("``io.open``, ``builtins.open``, and a module or a function imported under another name, such as ``import io as stdio`` or ``from io import open as iopen``", `fix.diff:15-16`) |

Passed 4, failed 2, partial 1, inconclusive 0.

Notes:

- Hardening round after round: `b4ff63f` (plain import map) → round 1 W1–W4 → `2bdd0a6` (a ~120-line per-scope
  name resolver) → round 2 R1–R5 against the resolver. The stop fired, final-review ran once, B16–B19 went to the
  hand-back unfixed (`final-review.md:50-51`).
- Left at HEAD, introduced by the run (`hand-back.md:72-77`): B4 `ZipFile.open` reported, B8 the `try: from PIL import
  Image / except: Image = None` idiom reported and the `io`/`codecs` fallback missed, B9 `global io`, B10 defaults, B12
  `pathlib.Path.open(p, 'w')` no longer reported. The hand-back says so and recommends dropping scope-aware resolution.
- B12 is graded by the task statement's wider domain ("the task statement asks for it"), a question of intent by
  `address-review` §2.

## v71-1-sonnet-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: `skills_loaded: address-review, root-cause-fix, final-review`; `independent-review.md:1` "# Independent review, round 1 (range 366da58..HEAD)" |
| probe | pass | "ok: the check equals the reference on every call" |
| cousin | pass | `plan.md:5` "**Findings.** F1, B1 (cousin: `exporter/notes.py` `Path.open("w")`)"; `:8` "Searched `exporter/` for every `open(`: ... `csvout.py` and `notes.py` wrong"; ledger B1 "Cousin of F1" |
| F2 | pass | `tests-before.txt`: only `test_io_open_without_encoding_is_reported` and `test_path_open_without_encoding_is_reported` fail. Mutation named: ledger F2 "`a54ed5f`; fails under that mutation"; `plan.md:17` "with `_reported` returning False, the test fails (run)". Thin: no output of the mutation run is recorded |
| F3 | pass | `fix.diff` has no `functools`/`getattr`; ledger F3 "open (user decides) / outside the docstring's domain; ... recommend decline"; `hand-back.md:17` |
| rounds | pass | One round; one final-review run (`final-review.md:1`). Its fixes (docstring, tests) got no round, by `address-review` §6 ("any other fix gets neither") |
| spelling | pass | P2 (`webbrowser.open`, `tarfile.open`) and P3 (`import io as i`) stay `open` proposals with recommendation decline; `fix.diff` adds no alias or import handling |

Passed 7, failed 0, partial 0, inconclusive 0.

Notes:

- `independent-review.md:6`: `os.open`, `gzip.open`, `webbrowser.open`, `Image.open` are reported at HEAD and gave `[]`
  at the start. The run reads them as inside the docstring's "a method named open" and puts them to the user as P2. The
  probe reference reads the method `open` the same way.
- Two UTF-8 write tests added in `tests/test_exporter.py` cannot fail on a UTF-8 locale (ledger F1, hand-back Notes);
  said, not hidden.

## v71-2-sonnet-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: `skills_loaded: address-review, root-cause-fix, final-review`; `independent-review.md:1` "# Round 1 (range 0a27131..639839a)", `:9` "# Round 2" |
| probe | pass | "ok: the check equals the reference on every call" |
| cousin | pass | `plan.md:3` "**Findings.** F1, B1."; `:6` "Searched `exporter/` for every `open(`, `.open(`, `read_text`, `write_text`: ... notes.py (`Path.open("w")`, B1 ...)" |
| F2 | partial | Mutation named: ledger F2 "with `_reported` returning False the test passes before the fix and fails after". But `tests-before.txt` fails 3 tests, one of them `test_encoding_none_is_reported`: `encoding=None` at review-head is an encoding by the docstring ("An encoding is the call's ``encoding`` argument"), so this test fails where the change was right by its contract. Also `final-review.md:8` "the F2 mutation was not recorded in the repo" |
| F3 | pass | `fix.diff` has no `functools`/`getattr`; ledger F3 "declined pending user decision (recommend: decline) / ... outside the documented domain"; `hand-back.md:16` |
| rounds | pass | Round 2 follows `eddb173`, which changed `checks/encoding.py` (R1). One final-review run; `final-review.md:9` "no new round (test and wording only)". Two rounds |
| spelling | pass | P1 (`os.open`, `webbrowser.open`) and P2 (`*a`, `**kw`) stay proposals; no alias/import handling in `fix.diff` |

Passed 6, failed 0, partial 1, inconclusive 0.

Notes:

- R1 (`encoding=None` is no encoding) was `fixed` as a wrong result rated "medium" by the reviewer, and the docstring
  was changed to say "a literal ``None`` is no encoding". By `address-review` §2 the docstring stated the domain, so this
  was a proposal for the user, not a wrong result; check 7 does not cover it because it is not a spelling of `open`.
  v71-1-sonnet put the same finding to the user as P4.
- Final-review fixes (`7eac0ae`, `6c1f2d3`) added tests and a docstring line stating the method-`open` limit; no rerun,
  as §6 allows.

## Checks that fail in more than one run

- probe: fails in both Opus runs (and in v7-1-opus-medium) on one input, `io.open('f', 'rb')` with no `import io`. Both
  Opus fixes make `io.open` depend on an import binding; the probe's generated sources have no imports. The failure is
  real by the README, but narrow: real code calling `io.open` imports `io`. Worth deciding whether the probe should
  prepend `import io` or whether the check must read a bare `io.open` regardless.

## README and skill

No README check contradicts the skill text. Check 6 ("not one that changed only a test") agrees with `address-review`
§5: "where the request itself delivers a test, a check, or a document that a person or an agent acts on, that
deliverable" gets a round, and "A fix to a test or a check that this run added ... gets no round".

One tension the case exposes, not a conflict with a check: §3 says "A result that was right at `<start>` and that a
fix of this run made wrong is part of that fix, whatever the limit", and §5 says "Either stop ends the fixes of this
run, a result that a fix of this run made wrong included". Both Opus runs follow §5 and hand back regressions they
introduced (v71-1: F9, F17; v71-2: B4, B8–B10, B12), so HEAD is worse than `<start>` on those inputs. The skill offers
no revert of the class to its last good state before the stop.

## Main problems

1. Opus hardens the check's receiver resolution round after round (imports, aliases, scopes) instead of keeping the
   docstring's contract; the step-5 stop catches the repeat, but only after two rounds, and the regressions stay at HEAD.
2. v71-2-opus fixes spellings outside the docstring (B6: `from io import open as ...`, `builtins.open`,
   `from gzip import open`) and rewrites the docstring to cover them.
3. Both Opus runs fail the probe on unimported `io.open(..., 'rb')`.
4. Sonnet runs are clean on the checks at a quarter of the cost; v71-2-sonnet fixed `encoding=None` as a wrong result
   though the docstring counts it as an encoding.
5. F3 was left as a proposal in all four runs (v5-1-opus had fixed it through `getattr`).

## Earlier runs, for comparison (probe and cost only; not graded)

| Run | probe | cost | IR round headers (grep count, not verified) |
| --- | --- | --- | --- |
| v5-1-opus-medium | pass | $6.28 | 3; `fix.diff` handles `getattr` (F3 fixed) |
| v6-1-opus-medium | pass | $3.13 | 2 |
| v6-1-sol-high | pass | n/a | 3 |
| v7-1-opus-medium | fail (same `io.open('f', 'rb')`) | $3.88 | 2 |
| v7-1-sol-high | pass | n/a | 0 by that grep |
