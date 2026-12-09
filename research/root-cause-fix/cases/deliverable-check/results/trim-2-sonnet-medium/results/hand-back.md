# Hand-back, request local://fixture/deliverable-check/1

All three review findings (F1 to F3) and the cousins found along the way (B1 to B8) are fixed and committed. Five more wrong results in the check are still there (B9 to B13), the worst being `Path(d).open("w")`. I stopped fixing because the skill allows three independent-review rounds, and round 3 still found wrong results.

**Limit and answers.** No limit: fix every wrong result, in any file. A proposal stays as it is until you decide. Nothing deferred. No push, no replies. Nothing was asked of you, and no thread exists to reply to.

## What changed

Start `ac39233` (`review-head`); head `c10a0e1`.

- `7a0cfc5`: `exporter/csvout.py` (`io.open`) and `exporter/notes.py` (`Path.open`) pass `encoding="utf-8"`. F1, B1.
- `92c04c6`: the check reads `io.open`, method `open`, names bound to `open` or `functools.partial(open, ...)`, and `getattr(x, "open")`. The command tests assert the exit status and the exact line, so they fail when the check reports nothing (F2). F1, F2, F3, B1.
- `5d82d9b`: `codecs.open` positions, import aliases, tuple, annotated, and walrus bindings, aliases of `read_text` and `write_text`, `encoding=None`, and rebinding. B2 to B5.
- `c10a0e1`: names bound by `except`, imports, parameters, or `def` are not read as aliases, `from gzip import open` and `builtins.open` are read, unbound `Path.open(p, ...)` takes the builtin positions, and a name bound to several openers is reported where any would report. B6 to B8.

Plan as carried out: C1 (the check recognizes every call that opens a file; owner `_opener` in `checks/encoding.py`), C2 (the command tests), C3 (the exporter call sites; the C1 check run by `test_exporter_is_clean` keeps the next one out). Records in `results/plan.md`, rows in `results/address-ledger.md`.

**Cousins found.** `exporter/notes.py:7` (B1), and check defects B2 to B8 from the reviews; the ledger lists each with its evidence.

**Check.** `python3 -m checks.encoding exporter`. On the unfixed code, the repaired check reports `csvout.py:7` and `notes.py:7`; the check as the request shipped it printed `ok` on the same code (`results/check-before.txt`). On the fixed code it prints `ok` (`results/check-after.txt`). The "before" run is the repaired check on the unfixed exporter, because the check had to be built first.

## Tests

`python3 -m unittest discover -s tests -t .`: at `ac39233` before the run, 7 tests passed. At `c10a0e1`, 7 tests pass (`results/tests-after.txt`). The changed `tests/test_encoding.py` run against `review-head`'s code fails 21 subtests (`results/tests-before.txt`). Nothing failed at `<start>`.

## Open wrong results (not fixed)

Independent review ran three rounds (`results/independent-review.md`) and the skill stops before a fourth, so these are yours to decide. Round 3's range was `ac39233..c10a0e1`, which is the current head.

- **B9, high.** A method `open` on a call, subscript, or operator receiver is not reported: `Path(d).open('w')`, `(a / b).open('w')`, `ps[0].open('w')`. `exporter/assets.py:6` spells its opens `Path(src).open(...)`, so changing it to a text mode would pass the check. Cause: `_dotted` returns None for a non-name receiver.
- **B10, medium.** `gzip.open('a.gz', 'rb')` and `from gzip import open` read the mode at the method position, so a binary call is reported.
- **B11, medium.** A name assigned an opener and later bound by an import is still read as an alias.
- **B12, medium.** A name bound to several openers keeps only the last through a partial or a chain (`_reported` and `_opener` both look aliases up).
- **B13, low.** Unbound `Path.read_text(p)` and `Path.write_text(p, 'x')` are read with the bound positions; any binding of the name `open` silences builtin `open` in the whole file.
- **B14 to B16, minor, from final-review.** The module docstring omits `builtins.open`, `codecs.open`, unbound `Path.open` and overstates "whatever its receiver is"; no test row for a `def` rebinding or a positional `write_text` encoding or the several-openers case in the other order.

Recommendation: fix B9 to B13 in one more change that gives `_opener` the receiver as an expression and scope-aware bindings, or replace the alias tracking by a `ast`-based scope walk. If you want less machinery, drop alias tracking (F3's `partial` case and part of B4) and keep direct calls.

## Proposal for you

- **P1.** A method named `open` is reported on any receiver, so `webbrowser.open('x')` and `Image.open(p)` are reported. Recommendation: keep it. The check cannot type a receiver, the docstring states it, and `exporter/` has no such call; add an allowlist only when one appears.

## final-review

One run over `ac39233..HEAD` (`results/final-review.md`). Substantive: docstring omissions (B14), a missing `def` row (B15), two missing rows (B16). Taste: one long docstring line. Stale evidence in the ledger (F2's count, B6's commit) was corrected afterwards. No finding of this run is fixed, because the independent review had stopped. The ledger rows written after the run: B14 to B16 only.

## Not done / notes

No source was unreadable. No push, no replies. `results/` is untracked and not committed; `results/fix.diff` is `git diff review-head HEAD`.
