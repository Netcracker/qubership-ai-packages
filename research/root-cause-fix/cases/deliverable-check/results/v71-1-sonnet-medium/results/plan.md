# Plan, request 1 (start 366da58)

## C1: which calls the encoding check reads
**Rule.** The check reports every call of `open`, `io.open`, or a method named `open` (and `read_text`/`write_text`) that opens text without an encoding, as its docstring says.
**Findings.** F1, B1 (cousin: `exporter/notes.py` `Path.open("w")`).
**Change.** `_open_positions` returns the mode and encoding positions per form (function/`io.open`: 1, 3; method: 0, 2); `encoding="utf-8"` added in `csvout.py` and `notes.py`. `removes_cause` (the one place that decides what an open is).
**Layer.** One owner, `_open_positions`; no type applies.
**Cousins.** Searched `exporter/` for every `open(`: `report.py` ok, `readme.py` ok, `assets.py` binary, `csvout.py` and `notes.py` wrong. Outside reach: none.
**Axes.** Form (open, io.open, Path.open) x mode (text, binary, absent) x encoding (absent, keyword, positional).
**Tests.** `tests/test_encoding.py` one case per form; `tests/test_exporter.py` csv and notes written as UTF-8.
**Boundary.** Binary opens (`assets.py`, `rb`/`wb`) stay unreported; `Path.open('rb')` is the control.
**Check.** The check itself, over `exporter/` in `test_exporter_is_clean`; covers C1.
**Results.** Before (fixed check, unfixed exporter): csvout.py:7, notes.py:7. After: ok.

## C2: test passes without the check
**Rule.** A test of the check fails when the check reports nothing.
**Findings.** F2. **Change.** Assert exit status 1 and the exact reported line. Shown: with `_reported` returning False, the test fails (run), passes before only by the `ok` line.

## Proposal F3: getattr / functools.partial forms
Outside the stated domain (docstring reads calls of open, io.open, methods); no such form in `exporter/`. Held for the user; recommend decline.

## C4 (wording and tests): docstring of the check states its non-literal-mode rule; tests cover every case the docstring claims (write_text, non-literal mode). Places: checks/encoding.py docstring, tests/test_encoding.py. Searched the README: matches.
