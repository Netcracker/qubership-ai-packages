# Hand-back, request 1 (local fixture/deliverable-check)

**Not done: three open wrong results in the check, one a crash.** The check's name resolution still gets some inputs wrong, and I did not fix them. The skill stops fixing after the third independent-review round, and each round found the same decision wrong again. The findings are rows B5 to B7 below. The one to read first is B5: `open = open` followed by `open('a','w')` makes `checks.encoding` raise `RecursionError` and abort the whole directory run. Round 3 introduced it.

**Your answers.** Fix every finding that shows a wrong result; proposals wait for you; nothing deferred; no push, no replies. No question needed the review threads.

**The two review findings and what they exposed**
- F1 and F3 (the check missed `io.open` and `partial`/`getattr` forms), B1 (`Path.open`, a cousin found in `exporter/notes.py`), and B2 to B4 (found by the rounds) are one class, C1: the check decided what an "open" is by one syntactic form. One owner now decides it: `Scope.lookup` with `_shape_of` in `checks/encoding.py`.
- F2: the report test now asserts the exact line and exit status. A run with `_reported` returning False fails it.
- `exporter/csvout.py` and `exporter/notes.py` now pass `encoding="utf-8"`. The check reports both on the old code (`results/check-before.txt`) and nothing after (`results/check-after.txt`).

**Commits**: 1674b03 (check reads every spelling; F1, F2, F3, B1; exporter fixes), 0a16e11 (names resolve through imports; B2, B3), 0d44cac (per-scope names; B4), 1af70d3 (untrack a .pyc that 1674b03 added by mistake).

**Tests**: `python3 -m unittest discover -s tests -t .` gives 12 tests OK on HEAD (`results/tests-after.txt`). At `<start>` (4f95440) the 7 tests then in the suite passed. The tests I added or changed, run against review-head, give 20 failures in 10 tests (`results/tests-before.txt`).

**Independent review**: three rounds, ranges 4f95440..1674b03, ..0a16e11, ..0d44cac. Stopped before a fourth. Wrong results this run introduced that HEAD still has:
- B5: `open = open` or `a = b; b = a` raises `RecursionError`.
- B6: `class A: def open(self)` hides a module-level `open('a','w')`; `open = partial(open, mode='w')` is missed.
- B7: comprehension targets, function defaults and decorators, `global` rebinds, `o: object = open`, `(o := open)` and `a, o = 1, open` resolve wrongly.

**final-review** (one run, over HEAD): found five substantive items and nothing else of substance; none is fixed, per the stop. B8: the check prints `ok` for a missing or empty directory, so `test_exporter_is_clean` can pass vacuously. B9: `self.open()` is reported as `Path.open`. B10: a docstring line that says non-literal modes are reported (not true for `p.open(m)`), and one dense sentence. B11: untested axes (`write_text`, `read_text` with encoding, keyword mode, non-literal mode, variable encoding). Rows B3 and B4 hold only for the cases tested. Rows written after the last review: none.

**Questions for you**
1. B5 to B7 and B8 to B11: fix them in a follow-up run? I recommend yes, B5 and B8 first. For B5 to B7 I recommend replacing the hand-written scope code with Python's `symtable` module (proposal P2). It settles scope, class, comprehension and `global` binding together.
2. P1: follow a partial of a partial, `f = p.open; f('w')`, a receiver bound to a module, `getattr(p,"open",None)`, unbound `partial(...)()`? I recommend declining. The docstring states these limits.

**Ledger and plan**: `results/address-ledger.md` and `results/plan.md`. Reviews: `results/independent-review.md`, `results/final-review.md`. Nothing was pushed or posted. `gh` and `glab` were not run, since the request is local and has no threads.
