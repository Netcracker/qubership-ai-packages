# Plan (request 1, start 3dc4cf3)

## C1: the check reads every spelling of open its docstring names
**Rule.** The check reports every text-mode open without an encoding that is a call of `open`, `io.open`, or a method named `open`/`read_text`/`write_text`, reading mode and encoding at the position of that spelling.
**Findings.** F1, B1 (Path.open in exporter/notes.py).
**Change.** `_open_positions` owns the callee match and the (mode, encoding) positions: (1, 3) for `open`/`io.open`, (0, 2) for the method `open`. `_reported` uses it. exporter/csvout.py and exporter/notes.py pass `encoding="utf-8"`. `removes_cause`.
**Layer.** One owner of the computation, `_open_positions`; the old `_is_open` matched one spelling and `_reported` hard-coded one position.
**Cousins.** Searched checks/ and exporter/ for `open(`, `.open(`, `read_text`, `write_text`: found notes.py `Path.open("w")` (B1, wrong today); assets.py `Path.open("rb")` binary, right; readme.py, report.py right.
**Axes.** Spelling (open, io.open, method open, read_text/write_text) x mode (text, binary) x encoding (absent, keyword, positional).
**Tests.** io.open absent (F1 input) and positional encoding; Path.open absent, keyword, positional; Path.open("rb") control; existing bare-open and read_text tests; test_exporter_is_clean over exporter/.
**Boundary.** Binary `Path.open("rb")` stays unreported (a fix flagging every `.open` would flag assets.py).
**Check.** The check itself (`python3 -m checks.encoding exporter`, run by test_exporter_is_clean in the test command). Covers C1.
**Results.** Before the exporter fix: flags csvout.py:7 and notes.py:7; after: ok. B1 fixed with the class.

## C2: the CLI test cannot fail
**Rule.** The test of the reported case fails when the check reports nothing.
**Findings.** F2. **Change.** Assert exit status 1 and the exact reported line. Shown: with the encoding test returning False, the test fails. `removes_cause`.
**Boundary.** test_exporter_is_clean keeps the exit 0 path.

## C3 (proposal, held): F3 partial/getattr. No class fixed; see ledger.
