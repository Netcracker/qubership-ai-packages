## C1: which calls the check reads
**Rule.** The check reports every call of `open`, `io.open`, or a method named `open`, `read_text`, or `write_text` that opens text mode without an encoding, reading mode and encoding at the position each callee gives them.
**Findings.** F1, B1.
**Change.** `_reported` picks the callee's mode and encoding positions: `open`/`io.open` (1, 3), method `open` (0, 2), `read_text` (-, 0), `write_text` (-, 1). `exporter/csvout.py` and `exporter/notes.py` pass `encoding="utf-8"`. `removes_cause` (one table of callees).
**Layer.** One owner, `_reported`; no type applies.
**Cousins.** Searched `exporter/` for every `open(`, `.open(`, `read_text`, `write_text`: csvout.py (io.open, F1), notes.py (`Path.open("w")`, B1: docstring names method open, check ignored it), assets.py (`Path.open("rb")`, binary, clean), readme.py, report.py clean. Also the mode position of a method `open` is 0, not 1: handled by the table.
**Axes.** Callee form (open, io.open, method open) by mode (text, binary, positional/keyword) by encoding (absent, positional, keyword).
**Tests.** tests/test_encoding.py: a case per callee form with and without encoding; binary method open as control; exporter-clean test.
**Boundary.** `Path.open("rb")` (assets.py) and `io.open(p, "rb")` stay unreported; method `open("w", encoding=...)` unreported.
**Check.** The request's own check, corrected before the exporter fix; run before/after over `exporter/` (results/check-before.txt, check-after.txt); runs in the unittest suite.

## C2: test_reports_open_without_encoding
**Rule.** The test of the report fails when the check reports nothing.
**Findings.** F2.
**Change.** Assert exit status 1 and the exact reported line. `removes_cause`.
**Layer.** The test itself.
**Cousins.** Other tests in the file assert exact lists/returncode; none use a substring on the output.
**Axes.** none.
**Tests.** Shown by mutation: `_reported` returning False fails the test after the fix, passes before.
**Boundary.** Clean directory prints ok with exit 0 (test_exporter_is_clean).

## C3 (proposal, held): getattr / functools.partial
Outside the domain the docstring states; not fixed pending the user's decision.
