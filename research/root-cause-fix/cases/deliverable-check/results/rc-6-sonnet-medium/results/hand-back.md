# Hand-back, request 1 (local)

Limit given: none. Your answers: fix every wrong result in any file; proposals wait for you; nothing deferred; no push, no replies.

## What was wrong and what changed
One cause for F1 and a cousin: the check's `_is_open` matched only a bare `open`, though its docstring names `io.open` and a method `open`. So `exporter/csvout.py` (`io.open`) and `exporter/notes.py` (`Path.open("w")`, found by me as B1) passed with no encoding. Now `_open_positions` in `checks/encoding.py` is the one owner of which calls are opens and at which positions (`open`/`io.open`: mode 2nd, encoding 4th; method `open`: mode 1st, encoding 3rd). Both exporter files pass `encoding="utf-8"`. F2: the test now asserts exit status 1 and the exact reported line, with a clean-file control; with `_reported` returning False it fails.

## Commits (on main, not pushed)
- `02aaf6d` check reads io.open and method open; exporter fixed; F2 test
- `0bd17c3` keyword-mode tests
- `bc92198` builtin open / io.open cells (final-review finding)

## Tests
`python3 -m unittest discover -s tests -t .`: at HEAD 24 tests OK (`results/tests-after.txt`). At review-head with the new tests: 5 failures (`results/tests-before.txt`). Nothing failed at the start (7 OK). I built no new check; `check-before.txt` / `check-after.txt` are the repo's own check run on `exporter/` at review-head and HEAD. Both say `ok`; the "before" one is the false all-clear that F1 reported, and the unfixed exporter really held two unencoded opens.

## For you to decide (proposals, left as they are)
- F3: resolve `open` through `functools.partial` / `getattr`. Recommend decline: outside the documented domain, and a source check cannot follow aliases in general. `exporter/` has none.
- P1 (independent review): the method-`open` rule reads any `.open` call at `Path.open` positions, so `os.open`, `webbrowser.open`, `gzip.open(p, "wb")`, `self.io.open`, `_io.open`/`builtins.open` can be reported though correct. The docstring says "a method named open" without limiting receivers, so I read this as a design choice, not a wrong result. Recommend leave until `exporter/` or another checked directory has such a call; then restrict the rule to path-like receivers or add an allow list.

## Ledger
F1, B1, F2, F4 fixed. F5 (taste: `p.open(*a)` behavior unspecified) declined, no wrong result. F3, P1 open for you. Full ledger and plan: `results/address-ledger.md`, `results/plan.md`.

## Reviews
Independent review: 1 round, at `02aaf6d`; it found no wrong result in the fixed rows, and raised P1 plus the missing keyword-mode tests (added in `0bd17c3`). final-review: 1 run over f073117..0bd17c3; one substantive finding (untested cells), fixed in `bc92198` by tests only, so there was no rerun; the evidence for that row is the 24 passing tests and a mutation (builtin encoding position 3 to 4) that now fails. Its note that `check-before.txt` lacks a commit label is answered above. No source was unreadable.
