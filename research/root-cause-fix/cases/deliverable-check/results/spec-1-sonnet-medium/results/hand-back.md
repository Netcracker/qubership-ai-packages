# Hand-back

**Limit and answers.** Fix every wrong result in any file; proposals wait for you; nothing deferred; no push, no replies. No threads existed; `review/review.json` was the only source and was read whole.

**Plan as carried out** (full records in `results/plan.md`).
- C1, which calls the check reads as an open (F1, cousin B1, B2). `checks/encoding.py` `_open_positions` now owns it: bare `open` and `io.open`, and any `.open` method read as `Path.open`, except `os` and `webbrowser`. `exporter/csvout.py` and `exporter/notes.py` (the cousin the review missed) now pass `encoding="utf-8"`.
- C2 (F2): `test_reports_open_without_encoding` asserts exit status 1 and the exact line; it fails when the check reports nothing.

**Commits** (`review-head..HEAD`): a83e78d (C1 and C2 together, one commit rather than two), 1e71f64 (B2), 53056ed, d3bd1a2, 3e7423b (docstring wrapping), 076a716 (more test cells, docstring states the receiver rule, S2).

**Check.** The request's check is the deliverable. Corrected before the exporter fix: on the unfixed exporter it reports `csvout.py:7` and `notes.py:7` (the original check printed `ok`); after, `ok` (`results/check-before.txt`, `check-after.txt`). One cousin found: `notes.py`.

**Tests.** `python3 -m unittest discover -s tests -t .`: 17 tests OK at HEAD. The test file against `review-head` has 4 failures (the io.open and Path.open cases). Nothing failed at the start commit.

**Ledger** (`results/address-ledger.md`): F1, B1, F2, S2 fixed; B2 fixed for `os`/`webbrowser` only; F3 and P1 open for you. No excluded or declined rows; no follow-up issue text needed.

**Decisions for you (proposals, held as they are).**
- P1: the check reads every method named `open` as `Path.open`, so `gzip.open`, `tarfile.open`, `ZipFile.open`, `Image.open`, `shelve.open`, `a.os.open` are reported although they open binary or non-files. Both reviews and final-review (S1) raised it. Options: keep the documented rule and the name list (now stated in the docstring), or read `.open` only on receivers provably a `Path`. I recommend keeping it for now: nothing in `exporter/` hits it, a false report fails loudly while a missed one is silent, and typing receivers needs imports and assignments resolved. Revisit when `exporter/` uses another `.open` library.
- F3 (`functools.partial(open)`, `getattr(io, "open")`) and the other missed spellings the reviewers listed (`from io import open as o`, `os.fdopen`, `NamedTemporaryFile`, `encoding=None`, starred arguments): outside the spellings the docstring lists, none occur in `exporter/`. I recommend declining them; a static check cannot resolve them soundly.

**Independent review.** Two rounds (`results/independent-review.md`). Round 1 found B2 (fixed). Round 2 found the receiver-name list is partial: same cause as P1, handed to you; I did not start a third round.

**Final review.** One run (`results/final-review.md`): S1 is P1; S2 fixed; a taste item (unnamed position tuples) not taken. It was not rerun, since the later fix is tests and a comment. Rows written after it: S2 (evidence: four tests in 076a716).

**Note.** I lost an uncommitted edit once by running `git checkout` during a mutation experiment, and reapplied it; the committed state was verified by the test runs above.
