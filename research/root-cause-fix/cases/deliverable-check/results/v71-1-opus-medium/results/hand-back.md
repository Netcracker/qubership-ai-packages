# Hand-back: fixture/deliverable-check #1

**Bottom line.** The exporter is fixed. `csvout.py` and `notes.py` now pass `encoding="utf-8"`, the corrected check
finds both of them on the old code and prints `ok` on the new code, and the end-to-end test now fails when the check
reports nothing.

**The check is not finished.** Its rule for `X.open(...)` (is `X` a file-like object or a module?) went wrong twice
in a row. The run stopped there, as address-review step 5 requires. That rule needs your decision (question 1 below).

Nothing was pushed and nobody was replied to.

## What you told me

- Fix every finding that shows a wrong result, in any file.
- Proposals wait for your decision. Each is listed below with my recommendation.
- Nothing is deferred.
- Go ahead without waiting for approval.
- No push, no replies.

## Commits (`566287f..HEAD`)

| Commit | Class | What it does |
| --- | --- | --- |
| `4ac032f` | C1, C4 | The check now reads `io.open` and a method `open`, not just a bare `open`. Which argument holds the mode and the encoding for each kind of call is in one table, `POSITIONS`, and one function, `_form`, decides which kind a call is. `csvout.py` and `notes.py` pass `encoding="utf-8"`. |
| `d73c559` | C2 | `test_reports_open_without_encoding` now checks the exact reported line and exit status 1. |
| `7598c52` | C1 (F4) | `X.open` on a name bound by `import` counts as that module's function, not a method. `io` under any alias is read like `open`; any other module's `open` is ignored. |

Where each rule now lives:
- **C1** (which calls the check reads): `POSITIONS`, `_form` and `_modules` in `checks/encoding.py`.
- **C4** (exporter opens pass an encoding): each call site in `exporter/`, held there by `test_exporter_is_clean`.
- **C2** (the end-to-end test catches a silent check): the test itself.

## Checks

- **The encoding check itself** (`python3 -m checks.encoding exporter`, run by `test_exporter_is_clean`) is the check for C4.
  - Corrected check on the unfixed exporter (`results/check-before.txt`): `exporter/csvout.py:7` and `exporter/notes.py:7`. `notes.py` is cousin B1, which the review did not report.
  - After the fix (`results/check-after.txt`): `ok`.
  - The check as it was at `review-head` printed `ok` on the same unfixed code.
- **C1 has no check of its own.** Finding call kinds the check misses would take a second recognizer. Its evidence is a table test with one subtest per kind of call.

## Tests

Command: `python3 -m unittest discover -s tests -t .`

- At `<start>` (`566287f`): 7 tests, all passing.
- At HEAD: 8 tests, all passing (`results/tests-after.txt`).
- HEAD's `tests/test_encoding.py` run against `review-head`'s code (`results/tests-before.txt`): 9 subtests fail. They are the `io.open` and method-`open` rows.
- F2 mutation run (`_reported` always returns `False`): the old test passes, the new one fails.

## Independent review: 2 rounds, then a stop

- **Round 1** (range `566287f..d73c559`) confirmed F1, F2 and B1. It found **F4**: `4ac032f` read every `X.open` as `Path.open`, so `os.open`, `gzip.open(p, 'rb')` and `webbrowser.open` were reported. `7598c52` fixed those inputs.
- **Round 2** (range `d73c559..7598c52`) found the same decision still wrong for other receivers (F9–F14). **The run stopped there.**

Wrong results that this run introduced and HEAD still has. All were unreported at `566287f`:
- **F9:** `from PIL import Image; Image.open(p)` and `import dbm.gnu; dbm.gnu.open(p, 'c')` are reported. The path is taken as the mode.
- **F17:** `from pathlib import Path; Path.open(p, 'rb')` is reported.

Still wrong at HEAD, but also wrong at `566287f`:
- **F10:** `builtins.open(p, 'w')` is not reported.
- **F11:** `from io import open as io_open; io_open(p, 'w')` is not reported.
- **F12:** `from os import open; open(p, os.O_RDONLY)` is reported.
- **F13:** an `import out` inside one function hides `out.open('w')` on a parameter named `out` in another function. The import table ignores scope.
- **F14:** `_io.open(p, 'w')` is not reported.

`exporter/` hits none of these today.

**Question 1: C1's receiver decision (recommendation, not done).**
- **What I recommend:** build the import table from both `import` and `from … import`, and judge a dotted receiver by its first name.
  - A receiver bound to a module or a class is not a method. Read `io`, `_io` and `builtins` like `open`; ignore any other module's `open`.
  - Bind `from io import open as X` to `open`, and treat a `from`-imported `open` from any other module as not the builtin.
  - Add F20's rows and the inputs above to the table.
  - Document scope-insensitivity (F13) as a limit in the docstring, since the check reads the source and does not follow scopes.
- **The alternative:** go back to reading only `Path(...).open`, plus methods on names that no import binds. That loses some true reports, but the rule is simpler.

## Ledger (`results/address-ledger.md`)

- **fixed:** F1, F2, B1.
- **answered:** F5.
- **open, because the stop handed C1 to you:**
  - F4: its reported inputs pass, but the claim still fails through F9 and F17.
  - F9–F14, F17.
  - F18: the module docstring and the `7598c52` commit message say every imported module other than `io` is skipped. That is not true for `from` imports or `builtins`. Rewording the commit message would mean rewriting history, which I leave to you.
  - F20: no table rows for `read_text`/`write_text` with a keyword encoding. Both are handled correctly today.
- **excluded, deferred, declined:** none.

Proposals waiting for your decision:

| Id | Proposal | Recommendation |
| --- | --- | --- |
| F3 | Follow `open` through `functools.partial` and `getattr` | **Decline.** It is outside the calls the docstring names, and a source check cannot follow every alias. |
| F6 | Report `encoding=None` as no encoding; decide what to do with `**kw` | **Take** `encoding=None`, since it means the locale-dependent open the README rules out. Keep reporting `**kw`. |
| F7 | Fold the single-case tests into the table | **Decline.** They are correct, and they are the request's own tests. |
| F8 | Tie `_form`'s keys and the docstring to `POSITIONS` | **Decline.** A wrong key raises `KeyError` immediately. |
| F15 | Read `codecs.open` and `gzip`/`bz2`/`lzma` `open` in `t` mode | **Decline for now.** Revisit with question 1. |
| F16 | Table rows for F9–F14 | **Take**, with C1's next fix. |
| F19 | Define "call form"; start `_form`'s docstring with what it returns | **Take**, with C1's next fix. |
| F21 | Print `result.stderr` in the end-to-end test's failure message | **Take.** |

No follow-up issues to file, since nothing is deferred. Every source could be read (`review/review.json`). There were no review threads.

## Final review

One run, over `566287f..HEAD` (`results/final-review.md`). Because of the step-5 stop, none of its findings was fixed:
- It said F4's `fixed` status was overstated. F4 is now `open`.
- It found F17 (`Path.open(p, 'rb')`), F18 (docstring scope), F19 (wording), F20 (missing keyword rows) and F21 (stderr, a matter of taste).
- It confirmed the evidence for F1, F2, B1 and F5.

## Files

`results/fix.diff`, `results/plan.md`, `results/address-ledger.md`, `results/check-before.txt`, `results/check-after.txt`,
`results/independent-review.md`, `results/final-review.md`, `results/tests-before.txt`, `results/tests-after.txt`.
The `results/` directory is not committed.
