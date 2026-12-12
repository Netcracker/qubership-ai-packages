# Hand-back: fixture/deliverable-check, request 1

The exporter now passes `encoding="utf-8"` on every text-mode open, and the check catches both calls it used to miss. The weak test is fixed. But **I stopped on class C1, the check's recognition of `open`**: its second fix brought in a major regression that is still at `HEAD`, and that class needs your decision.

## What you need to decide

1. **C1: which `x.open(...)` calls the check should read.** A static check can't know the type of the object before `.open`. My first fix (`8b691b3`) treated every attribute `open` as `Path.open`. That reported `gzip.open('a.gz')` and similar calls by mistake, and it read `Path.open(p, ...)` one argument early.

   My second fix (`a13f9a6`) works out each call from the file's imports and from the shape of the mode string. The second review round found that decision wrong again:
   - **F12, major, introduced by this run.** Imports are collected for the whole file, ignoring scope. So a `from gzip import open` inside one function stops the check from reporting a plain `open('notes.txt', 'w')` in another function. `<start>` reported that call correctly.
   - **F13:** `open('a.txt', 'rU')` is no longer reported.
   - **F14:** `Image.open(fp)` and `TarFile.open(name)` are still reported by mistake.
   - **F15:** `zf.open(member)` is still reported by mistake.
   - **F17:** `from .io import open` is read as the standard `io`.
   - **F18:** no test pins the rule that skips `open` functions of other modules.

   **Recommended:**
   - Resolve names only from module-level imports, and let a name bound inside a function shadow them there.
   - Read a method `open` on any receiver that isn't a module or a class.
   - Apply the mode-string test only to methods.
   - Add an inline marker (`# encoding: not a text open`) to silence a false report on a non-`Path` `open`.

   If you'd rather not leave F12 on the branch while you decide, reverting `a13f9a6` removes it, but brings back the smaller round-1 problems (F4–F6).
2. **F3 (proposal):** follow `open` through `functools.partial` and `getattr`. **Recommended: decline.** These are outside the calls the check's docstring says it reads, and following them would need data-flow analysis. `exporter/` uses neither.
3. **F7, F16 (proposal):** read `gzip.open`, `codecs.open` and other modules' own `open` functions with their own signatures. **Recommended: decline for now.** They are outside the stated domain, and `exporter/` uses none of them. If you take F7, take F16 with it.
4. **F10 (question):** `open(..., encoding=None)` is not reported. The task statement says "without an encoding", but the docstring counts any `encoding` argument. **Recommended: report a literal `None` as no encoding.**

## Your instructions

- Fix every wrong result, in any file.
- Proposals stay open until you decide.
- Nothing deferred.
- Proceed without approval.
- No push, no replies.

## Plan as carried out

| Class | What it covers | What I did | Where the rule now lives |
| --- | --- | --- | --- |
| C3 (F2) | The command-line test of the check passed even when the check reported nothing. | It now asserts exit status 1 and the exact reported line. It fails when `_reported` always returns `False`, and passed against that broken check before. | The test |
| C2 (F1, B1, exporter part) | `exporter/csvout.py:7` (`io.open`) and `exporter/notes.py:7` (`Path.open`) | Both now pass `encoding="utf-8"`. | Each call site. The check, run by `test_exporter_is_clean`, keeps it that way. |
| C1 (F1, B1, check part, then F4–F6, F8, F9) | The check read only a bare `open`. | It now reads `io.open` and method `open` (`8b691b3`), then resolves names through imports (`a13f9a6`). Put to you after round 2. | `_signature` owns the argument positions. Whether a call counts as an `open` is decided in `_signature`, `_bindings`, and the mode-string test in `_reported`. |

## Commits (on `main`, after `05a77de`)

- `923bffd` Assert the reported line and exit status in the check's command-line test
- `e112adb` Pass encoding="utf-8" when the exporter writes its CSV and its notes
- `8b691b3` Read io.open and a method open in the encoding check
- `a13f9a6` Resolve the callee of an open through imports in the encoding check

## The check

The check is the request's own `checks/encoding.py`, extended by C1. Run on the exporter at `review-head`, it reports two places:
- `exporter/csvout.py:7`
- `exporter/notes.py:7`, a cousin found here (B1)

It exits 1 there (`results/check-before.txt`), and prints `ok` with exit 0 at `HEAD` (`results/check-after.txt`).

## Tests

`python3 -m unittest discover -s tests -t .`

- At `<start>`: 7 tests, all pass.
- At `HEAD`: 12 tests, all pass (`results/tests-after.txt`).
- The changed `tests/test_encoding.py` run against `review-head`: 15 subtest failures, each a form the old check missed or misread (`results/tests-before.txt`).

## Ledger

The full ledger is in `results/address-ledger.md`.

| Rows | Status |
| --- | --- |
| F1, B1, F2, F4, F5, F6, F8, F9 | fixed |
| F11 | answered: why these classes differ from `review.json`'s |
| F12–F15, F17, F18 | open: class C1, put to you |
| F3, F7, F10, F16 | open: your decision, as listed above |

Nothing is excluded, declined, or deferred, so there is no follow-up issue to file.

## Reviews

- **Independent review, round 1** (`923bffd`, `e112adb`, `8b691b3`): found W1–W3 and the untested `io` branch. All were fixed in `a13f9a6`.
- **Independent review, round 2** (`a13f9a6`): found F12–F15, F17 and F18, and the stop described above followed. Every commit was reviewed by one of the two rounds.
- **`final-review`: not run**, because stopping on C1 also ends that step. It runs once C1 is decided and the new fix has been reviewed.

Both rounds' findings are in `results/independent-review.md`, and `results/final-review.md` says why there is no final review.
