# Hand-back: fixture/deliverable-check, request 1

**Your instructions.** Fix every wrong result in any file. Leave each proposal open, with my recommendation. Defer
nothing. Go ahead without your approval. No push, no replies. I followed all of these. Two things stop short of
them, because the address-review skill requires it. First, I could not fix the last five wrong results (T1–T5,
below). Second, final review did not run.

## What was done

Seven commits on `main` after `review-head` (`bf113a4`):

| Commit | Class | What it does |
| --- | --- | --- |
| `9770853` | C2 (F2) | The command test now checks the exact reported line and exit status 1. |
| `7866d7d` | C1 (F1, B1) | The check now reads `io.open`, `builtins.open`, and a method `open` (as `Path.open`), each at its own argument positions, and leaves `os.open` alone. `exporter/csvout.py` and `exporter/notes.py` now pass `encoding="utf-8"`. |
| `a478528` | C3 (F3) | The check now follows `getattr(x, "open")`, `functools.partial`, `from io import open`, and names bound once. |
| `d52464e` | C4 (B2) | `encoding=None` now counts as no encoding. |
| `43fde78` | C1, C3 (R1–R3, R5, R6) | Fixes round 1's findings. Names are looked up in their own scope. An `open` of another module, a from-imported name, or a relative import is left alone. Aliases of `partial` are followed. |
| `ff7e06d` | C1, C3 (S1–S6) | Fixes round 2's findings. Comprehensions get their own scope. `global` is honored and annotations are read. A doubly imported `io` is still a module. `read_text` and `write_text` are read again on module attributes. |
| `9fddceb` | C5 (T8), wording | The `_Scope` docstring now lists comprehensions. |

**Who owns what.** One resolver in `checks/encoding.py` decides what a callee stands for. `_Collector` builds the
scopes and `_Resolver.value` does the resolving. `_reported` reads the mode and the encoding at the positions the
resolver gives. The test `test_reports_open_without_encoding` covers C2.

**Check output.** On review-head's `exporter/`, the old check prints `ok`. The fixed check reports
`exporter/csvout.py:7` and `exporter/notes.py:7` and exits with 1. At HEAD it prints `ok`. Both of those calls were
cousins the cousin search found, and both are fixed. `exporter/assets.py:6` opens in binary mode and is correctly
not reported.

**Tests.** I ran `python3 -m unittest discover -s tests -t .`. At review-head, all 7 tests passed. At HEAD, all 11
pass. When HEAD's `tests/test_encoding.py` runs against review-head's code, 25 subtests fail
(`results/tests-before.txt`).

## Review rounds

- **Round 1** reviewed `bf113a4..d52464e`. It found 3 regressions from my fixes, fixed in `43fde78`:
  - R1: an assignment to `open` anywhere hid the builtin `open`.
  - R2: `Image.open` and `dbm.dumb.open` were read as `Path.open`.
  - R3: a class attribute named `io` broke `io.open`.

  It also raised two proposals that turned out to be wrong results, so I fixed them (R5, R6).
- **Round 2** reviewed `d52464e..43fde78`. It found 6 problems, fixed in `ff7e06d` (S1–S6):
  - S1: `read_text` and `write_text` on a module attribute were no longer reported.
  - S2: comprehension variables were bound in the enclosing scope.
  - S3: `io` imported twice broke `io.open`.
  - S4: `global` was ignored.
  - S5: a comprehension in a class body saw the class's names.
  - S6: calls in annotations were skipped.
- **Round 3** reviewed `43fde78..ff7e06d`. It found no blocker or major problems, but 5 minor wrong results, all in
  C3's scope handling (T1–T5). Because the same decision came back wrong after its second fix, the skill stops here
  and puts the class to you. No fourth round runs, and final review does not run.

**Not reviewed by any round:** `9fddceb`, which only rewords a docstring.

## Your decisions

**C3's remaining scope cases, T1–T5 (all minor):**
- T1: `global` in a class body is applied to the functions nested in that class.
- T2: if a name is bound both by an import and by an assignment, its `.open` is never read.
- T3: `nonlocal` rebinding is not tracked.
- T4: a bare `open: Callable` annotation hides the builtin `open`.
- T5: a local annotation is read, and so is any annotation under `from __future__ import annotations`.

I recommend fixing all five in one more change. Each has a precise input in `results/independent-review.md` and is
a small change to `_Scope.lookup` or `_Collector`. After that, run one more review round and then final review.
Another option is to stop following names beyond the module scope and a single function. That makes the check
simpler, but it misses openers bound in nested scopes.

**Proposals, still open:**
- R4 and T7: a method `open` on a receiver that is not a `Path` is read with `Path.open`'s positions. Examples are
  `ZipFile(p).open("m")` and the unbound `Path.open(p, "rb")`. **Decline.** The request's docstring reads every
  method `open` as `Path.open`, and a source check can't tell the receiver's type.
- R7: also report `os.fdopen`, `io.TextIOWrapper`, and `tempfile.NamedTemporaryFile` in text mode. **Take it, as a
  separate change.** None of them appears in `exporter/`.
- S7: read `LOG_PATH.open("w")` when `LOG_PATH` comes from `from settings import LOG_PATH`. **Decline.**
  Review-head did not report it either, and reading it would bring back R2's false reports.
- S10: say in the docstring that `open(p, "w", **kw)` is reported. **Take it.** It is one sentence.
- T6: add a test row for each of six parts of `ff7e06d` that no test pins. **Take it, together with T1–T5.**

**Not done by this skill:** nothing was pushed and no replies were posted. No source was unreadable, and the request
has no review threads. The full ledger is in `results/address-ledger.md` and the plan with each class record is in
`results/plan.md`.
