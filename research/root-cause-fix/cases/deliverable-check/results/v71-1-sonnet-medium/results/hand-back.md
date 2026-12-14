# Hand-back, request 1 (local, fixture/deliverable-check)

**Limit and answers.** No limit; fix every wrong result in any file; proposals wait for you; nothing deferred; no push, no replies.

**Plan carried out.**
- C1 (F1, cousin B1): the check now reads `io.open` and a method named `open` with each form's mode and encoding positions; one owner, `_open_positions` in `checks/encoding.py`. `exporter/csvout.py` and `exporter/notes.py` (the cousin the review did not name) now pass `encoding="utf-8"`.
- C2 (F2): the test asserts exit status 1 and the exact reported line; it fails when `_reported` returns False.
- Wording and tests (B2, from final-review): the docstring's non-literal mode rule is corrected, and `write_text` and non-literal modes have tests.

**Commits.** `f101c89` (C1), `a54ed5f` (C2), then three small commits for the final-review findings (docstring, tests, a newline escape I broke and repaired, a rewrap).

**Check.** The check itself, run by `test_exporter_is_clean`. On the unfixed exporter it reports `csvout.py:7` and `notes.py:7` (`results/check-before.txt`); on the fixed one it prints ok. The cousin it found: `notes.py`.

**Tests.** `python3 -m unittest discover -s tests -t .` on HEAD: 19 tests, OK. Added or changed tests against `review-head`: 2 fail (`test_io_open_...`, `test_path_open_...`), as expected. Nothing failed at the start.

**Proposals for you to decide** (all still open in the ledger):
- F3: read `open` reached through `functools.partial` / `getattr`. Recommend decline: outside the check's stated domain, no instance in `exporter/`.
- P2: a method named `open` is read by name alone, so `webbrowser.open(url)` or `tarfile.open(p)` are reported. The docstring says so. Recommend decline until a false positive appears in `exporter/`.
- P3: `import io as i` makes `i.open(...)` read at the method positions. Recommend decline.
- P4: `encoding=None` counts as an encoding. Recommend take: a literal `None` is the locale default.

**Notes.** The two UTF-8 write tests pass on the old exporter on a UTF-8 locale, so they guard other locales only. A syntax error in a file under `exporter/` makes the check raise. I briefly lost my check edit with a `git checkout` and redid it; the commits are unaffected.

**Reviews.** One independent-review round: no wrong result in `exporter/`; the findings above are proposals or ledger corrections. final-review run 1: three substantive findings, fixed or corrected; two taste items left (`read_text` encoding negative case; plan ids). Rows written after it (B2, the F1/B1 evidence) are shown by the tests in the ledger, which pass. Sources: `review/review.json` only; no threads exist.
