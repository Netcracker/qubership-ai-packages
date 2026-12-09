# Plan, request 1 (as carried out)

## C1: the check recognizes every call that opens a file
**Rule.** The check resolves the callee of every call to the open it reaches (`open`, `io.open`, `builtins.open`, `codecs.open`, a method named `open`, `read_text`, `write_text`, a name bound only to one of these directly, through `functools.partial`, or by import, and `getattr(x, "open")`), and reports the call when its mode is text and no encoding, or `encoding=None`, is passed.
**Findings.** F1, F3, B1 (check side), B2-B8; B9-B13 are open (see Results).
**Change.** `_opener` resolves a callee to where mode and encoding sit; `_aliases` decides which names are aliases. `removes_cause`.
**Layer.** One owner, `_opener`. `_reported` repeats the alias lookup, which is B12's cause.
**Cousins.** `exporter/notes.py` (`Path.open`), `exporter/csvout.py` (`io.open`); `exporter/assets.py` opens binary and stays unreported. Reviews 1 to 3 found B2-B13.
**Axes.** Spelling of the callee; receiver shape; binding of the name (assignment, import, parameter, except, several); mode (text, binary, absent, not a literal); encoding (absent, keyword, positional, None); positions per callee.
**Tests.** `tests/test_encoding.py` tables `REPORTED` and `NOT_REPORTED`, one row per spelling and per control.
**Boundary.** Binary modes, `os.open`, rebound names, and an encoding passed stay unreported.
**Check.** None beyond the class's own tests: the class is the check's code.
**Results.** Rows F1-B8 fail on the previous commit of the check and pass at HEAD. B9-B13 are not fixed: round 3 was the last round the skill allows.

## C2: the test of the command passes without the check
**Rule.** The test of the command fails when the check reports nothing for a source it must report.
**Findings.** F2.
**Change.** The two command tests assert exit status and exact output. `removes_cause`.
**Tests.** With `_reported` returning False, 13 tests fail, the command test among them.

## C3: every text-mode open in `exporter/` passes an encoding
**Rule.** `python3 -m checks.encoding exporter` reports nothing.
**Findings.** F1 (csvout), B1 (notes).
**Change.** `exporter/csvout.py` and `exporter/notes.py` pass `encoding="utf-8"`. `adds_case` at two sites; Python has no owner for an encoding.
**Layer.** Call sites; the C1 check run by `test_exporter_is_clean` keeps the next one out.
**Check.** The C1 check. Before: reports `csvout.py:7` and `notes.py:7`; after: ok (`results/check-before.txt`, `results/check-after.txt`).
**Tests.** `test_exporter_is_clean`, red before the exporter commit with the repaired check, green after.
