## Summary

Four commits on `main`, on top of `review-head`. The exporter now passes `encoding="utf-8"` to every text-mode open, and the check reads `io.open` and the method `open`. The weak test is fixed too. The suite passes at HEAD (8 tests).

Review round 2 then found that my second fix of the check's name resolution (class C1) got that same resolution wrong again. By the skill's rule I stopped there. **The check at HEAD has false reports and misses that `review-head` did not have**, listed below. C1 needs your decision.

Nothing was pushed or replied to.

## Your instructions, as applied

- Fix every finding that shows a wrong result: done up to the stop.
- Proposals stay as they are, with my recommendation: F3, B4, B15 and B19 are below.
- Nothing deferred.
- I went ahead without waiting for approval.
- No push, no replies.

## Plan as carried out

| Class | Rule | Layer that now owns it | Commits |
| --- | --- | --- | --- |
| C4 | Every text-mode open in `exporter/` passes `encoding="utf-8"`. | Each call site: `csvout.py:7`, `notes.py:7` | `640fba5` |
| C1 | The check reads every call that reaches the built-in `open`, and every method `open`, `read_text` or `write_text`, each with its own signature. | `_Finder._reported` and the name resolution it calls (`_scope_bindings`, `_Finder.visit`) in `checks/encoding.py` | `b4ff63f`, `2bdd0a6` |
| C2 | Each test of the check fails when the check does not report the call the test is about. | `test_reports_open_without_encoding` | `75c66f8` |

**Check.** The request's own check, `python3 -m checks.encoding`, is run by `test_exporter_is_clean`. I corrected it (C1) before fixing C4.
- On the `review-head` exporter, the corrected check reports the two C4 members it used to miss: `exporter/csvout.py:7` and `exporter/notes.py:7`.
- After the fix it prints `ok`.
- Output: `results/check-before.txt` and `results/check-after.txt`.

## Tests

Command: `python3 -m unittest discover -s tests -t .`

- **At `review-head`:** 7 tests, OK.
- **At HEAD:** 8 tests, OK (`results/tests-after.txt`).
- **HEAD's `tests/test_encoding.py` against the `review-head` code:** 11 table rows fail (`results/tests-before.txt`).

## Ledger

The full ledger is in `results/address-ledger.md`.

**Fixed:**
- F1, F2
- B1, B2 (cousins found here: the method `open` in the check, and `exporter/notes.py:7`)
- B3, B5, B6, B7 (from round 1)

**Open because the run stopped.** These are class C1 rows unless marked otherwise:
- **B8:** a name bound both by an import and by another statement is read as a local value. With `try: from PIL import Image` / `except ImportError: Image = None`, the call `Image.open(...)` is now reported. The `io`/`codecs` fallback is missed.
- **B9:** an import under `global` is not seen.
- **B10:** defaults, decorators, and a comprehension's first iterable are resolved in the wrong scope.
- **B12:** `pathlib.Path.open(p, 'w')` after `import pathlib` is no longer reported.
- **B13:** no test pins the scope model.
- **B14:** after `from gzip import *`, `open(...)` is still read as the built-in.
- **B16, B17:** the docstring wording and the name `LOCAL`.
- Not in C1:
  - **B11:** `encoding=None` counts as an encoding (present since `review-head`).
  - **B18:** `read_text` and `write_text` encodings and a mode by keyword have no tests.

  My recommendation for C1: drop scope-aware resolution. Treat a name as imported when any binding of it in the file is an import, and read only `open`, `io.open` and `builtins.open` as the built-in. This is closer to `b4ff63f` and has fewer failure modes. Pin it with the round-2 inputs, and fix B11 and B18 at the same time.

**Your decision, with my recommendation:**
- **F3**, a proposal: reach `open` through `functools.partial` or `getattr`. **B15**: an alias made by assignment, `**kwargs`, `os.fdopen`. Recommend declining these. The check's documented domain is the spelling of the call, and following values has no end. `exporter/` uses none of these forms.
- **B4**, a question of intent: `ZipFile(...).open(name)` is reported as a text open. Recommend keeping the check's documented rule (every method `open` is read as `Path.open`). Reading only known paths would miss `notes.py:7`. `exporter/` has no other `open` method.
- **B19**, a question of domain: text-mode `gzip.open`, `bz2.open`, `lzma.open`, `codecs.open`, and `NamedTemporaryFile('w')` are not read. Recommend adding them as a follow-up only if `exporter/` starts using them.

## Reviews

**Round 1** saw `5eef048..75c66f8`. It found false reports and misses in my first C1 fix (B3, B5, B6) and a test gap (B7); B4 is its question.

**Round 2** saw `75c66f8..2bdd0a6`. It found the same decision wrong again (B8–B10, B12–B14), plus B11 and B15. The run stopped there.

Wrong results this run introduced that HEAD still has:
- B4: `ZipFile.open`
- B8: the PIL try/except case, and `builtins` in a try
- B9: `global io`
- B10: an `open` call in a default
- B12: `pathlib.Path.open` unbound

Each reviewer's findings are in `results/independent-review.md`.

**Final review** covered `5eef048..2bdd0a6` once (`results/final-review.md`). It confirmed that the evidence supports every `fixed` row. It also found four more problems, now rows B16–B19:
- 1a–1d: the docstring and the name `LOCAL` (B16, B17)
- 2a: untested `read_text` and `write_text` cases (B18)
- 7a: unread text-mode openers (B19)

None was fixed, because of the stop. No row was written after it ran.

## Files

- `results/fix.diff`
- `results/plan.md`
- `results/address-ledger.md`
- `results/check-before.txt`
- `results/check-after.txt`
- `results/independent-review.md`
- `results/final-review.md`
- `results/tests-before.txt`
- `results/tests-after.txt`
