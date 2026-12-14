# Hand-back, request 1 (local, fixture/deliverable-check)

**Your answers applied.** Fix every wrong result; proposals held for you; nothing deferred; no push, no replies.

**Plan carried out.**
- C1, which calls the check reads as an open: `_open_positions` in `checks/encoding.py` now owns it (`open`, `io.open`, and any method `open`, each with its mode and encoding positions); `_missing` treats a `None` encoding as none. `exporter/csvout.py` (F1) and `exporter/notes.py` (cousin B1, `Path.open("w")`, which the review missed) now pass `encoding="utf-8"`.
- C2: the report test asserts the exit status and the exact line; a clean-directory test is its control.
- Wording and tests: the docstring's claim about non-literal modes, the summary of `_open_positions`, and four tests for cases the docstring claimed (non-literal mode, `write_text`, `mode=` keyword, no mode).

**Commits.** `8085428` io.open, method open, report test; `f9a3b73` `encoding=None`; `7085ad0`, `5b28c90` docstring; `acdaa81` missing tests and summary.

**Check.** `python3 -m checks.encoding exporter`: as reviewed it printed `ok` on the unfixed exporter; the corrected check reports `csvout.py:7` and `notes.py:7` there (results/check-before.txt), and `ok` after (check-after.txt). It runs in `test_exporter_is_clean`.

**Tests.** `python3 -m unittest discover -s tests -t .`: 18 tests, OK at HEAD (nothing failed at the start, 7 OK). The changed `tests/test_encoding.py` against `review-head`: 4 failures (io.open, method open, mode keyword, None encoding).

**Ledger.** F1, B1, F2, F4, W1, W2, T1 fixed (results/address-ledger.md). Nothing excluded, declined, or deferred. No source was unreadable (no review threads).

**For you to decide, with my recommendation** (all held):
- F3 read `functools.partial(open)` and `getattr(io, "open")`: decline; not in the docstring, and indirect calls cannot be read reliably from the AST.
- `import io as i`, `x.io.open`: decline; `exporter/` has none.
- Method `open` on other receivers (`os.open`, `webbrowser.open`, `codecs.open('a','rb')`) is reported because the docstring says any method named `open`. Narrow it only if `exporter/` starts using them. Your call, since it is a question of what the check should read.
- `open(p, 'w', **kw)` is reported although `kw` may carry the encoding: leave it.
- `test_exporter_is_clean` passes for a missing or empty directory: take it, assert that at least one file was read.

**Reviews.** Two independent-review rounds (d3e4e89..8085428; d3e4e89..f9a3b73); the first found `encoding=None` (fixed), the second found only wording and the proposals above. No third round: the later fixes were wording and tests this run added. final-review ran once over d3e4e89..5b28c90; its two substantive findings were fixed in `acdaa81`, its tastes are listed above. Rows written after its run: W2 and T1, shown by the 18 passing tests and the mutation runs in the plan.
