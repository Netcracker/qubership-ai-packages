## C1: which calls the check reads as an open

**Rule.** The check reports every call of `open`, `io.open`, or a method named `open` (as `pathlib.Path` has) that opens text without an encoding, as its docstring states; `exporter/` has no such call.
**Findings.** F1 (`io.open` in `exporter/csvout.py`), B1 (cousin: `Path.open("w")` in `exporter/notes.py:7`, same decision: `_is_open` read only the bare name).
**Change.** `_is_open` becomes `_open_positions`: bare `open` and `io.open` take mode/encoding at positions 1/3, any other `.open` attribute takes them at 0/2 (`Path.open`). Both exporter calls pass `encoding="utf-8"`. `removes_cause` (the open recognition has one owner).
**Layer.** One function owns which calls are opens: `_open_positions`.
**Cousins.** Searched `exporter/` for every `open`/`read_text`/`write_text` call: `notes.py` is wrong (B1, fixed), `report.py`, `readme.py`, `assets.py` (binary) are right. Outside reach: `tests/` uses `write_text(..., encoding=)`.
**Axes.** Spelling (`open`, `io.open`, `Path.open`) x mode (text, binary) x encoding (given positionally, by keyword, missing).
**Tests.** io.open missing/given; Path.open missing (positional mode, no mode, keyword mode), given (keyword, positional), binary; `test_exporter_is_clean` fails on the unfixed exporter.
**Boundary.** Binary `Path.open("rb")` and calls with an encoding stay unreported.
**Check.** The check is the deliverable; corrected before the fix; `python3 -m checks.encoding exporter`, run by `test_exporter_is_clean`. Covers C1.
**Results.** Before: original check printed ok; corrected check on unfixed exporter flags csvout.py:7 and notes.py:7. After: ok.

## C2: a test of the check passes without it

**Rule.** `test_reports_open_without_encoding` fails when the check reports nothing.
**Findings.** F2.
**Change.** Asserts exit status 1 and the exact reported line. `removes_cause`.
**Layer.** The test itself.
**Cousins.** Other tests use `assertEqual` on lists or the return code; none can pass on a no-report check.
**Axes.** Output vs exit status. **Tests.** Mutation `_reported` -> False: test passed before, fails after.
**Boundary.** none (no wider version).

## C1 addendum (B2)
Change: `_open_positions` returns None for receivers `os` and `webbrowser` (`adds_case`, a closed list of known non-text openers). Boundary: `Path.open('w')` still reported. Remaining `z.open('a')` (ZipFile) false positive cannot be told from Path.open without receiver types: handed to user as P1.
