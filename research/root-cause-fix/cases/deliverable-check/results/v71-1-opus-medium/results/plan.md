# Plan: fixture/deliverable-check #1

Reach: the files the request touches (`checks/encoding.py`, `tests/test_encoding.py`, `exporter/readme.py`,
`exporter/report.py`, `README.md`), their callers, and, by the user's limit, any file of the repository (the task
statement names every call in `exporter/`).

## C1: which calls the encoding check recognizes as opening a file

**Rule.** The check reads every call form its docstring names, each with that form's own argument positions: `open` and
`io.open` (mode at 1, encoding at 3), a method named `open` (mode at 0, encoding at 2, as `Path.open`), `read_text`
(encoding at 0) and `write_text` (encoding at 1).
**Findings.** F1, B1, F4.
**Change.** Replace `_is_open` and `ENCODING_POSITION` with one table that maps each recognized form to its mode and
encoding positions (`None` for no mode argument), and one function that classifies a call's `func` into a form: a bare
name `open`, the attribute `io.open`, or a method named `open`, `read_text`, or `write_text` on anything else.
`_reported` reads both positions from the table. `removes_cause` (completes the rule's enumeration).
After round 1 (F4): an `open` on a name the file binds by `import` is a module's function, not a method: `io.open`,
under any alias, takes `open`'s positions, and another module's `open` (`os.open`, `gzip.open`) is not read. The
classifier takes the file's import bindings (`_modules`). `removes_cause`.
**Layer.** One owner: the table and the classifier in `checks/encoding.py`. A type does not apply: the input is an
`ast` tree.
**Cousins.** Searched the check for every place that decides which calls it reads: `_is_open` (bare `open` only) and
`ENCODING_POSITION` (`read_text`, `write_text`). Missing: `io.open` (F1) and the method `open` (B1). Outside the check,
nothing else decides it.
**Axes.** Form (`open`, `io.open`, method `open`, `read_text`, `write_text`) by mode (none, text literal, binary
literal, non-literal; for forms that take one) by encoding (absent, positional, keyword).
**Tests.** `tests/test_encoding.py`: a table-driven test over the forms and modes, one subtest per combination, with
the expected lines from the rule.
**Boundary.** `os.open(p, flags)` and `gzip.open(p, "rb")` with their modules imported stay unreported (F4), while
`self.path.open("w")` and `p.open("w")` on a name no import binds stay reported. `Path(src).open("rb")` and `io.open(p, "rb")` stay unreported: a fix that reported every `open` call
would flag `exporter/assets.py`. `io.open(p, "w", None, "utf-8")` is not reported: reading `io.open` as a method would
put its mode at the path and its encoding at `newline`.
**Check.** None of its own (section 9 considers one: two members): the class is the check's recognition table, and a program that found missed forms would be
a second recognizer kept only for that. The table-driven test is its evidence.
**Results.** `4ac032f`. At `566287f` the table test fails on six rows: `io.open` text mode, no mode, and mode by
keyword, and method `open` text mode, no mode, and a mode that is not a literal; every other row passes there. After the
fix all 21 rows pass. `7598c52` (F4): the rows `io.open under an alias, binary mode`, `os.open`, `gzip.open, binary
mode`, `webbrowser.open`, and `open of a module under an alias` fail at `d73c559` and pass after; all 32 rows pass. Cousins: `io.open` and method `open`, both fixed with the class.

## C2: the end-to-end test of the check asserts that it reports

**Rule.** `test_reports_open_without_encoding` passes only when the check reports the call: its output holds the
reported line for the call and it exits with 1.
**Findings.** F2.
**Change.** Assert the exit status 1 and the exact reported line `sample.py:1: text-mode open without an encoding`.
`removes_cause`.
**Layer.** The test itself is the only place.
**Cousins.** `test_exporter_is_clean` asserts the exit status 0, which the `ok` line cannot satisfy by accident; the
`check_source` tests compare exact lists.
**Axes.** None beyond the reported input.
**Tests.** The test itself: run with `_reported` returning `False` before and after the fix; the fixed test fails on
that mutation.
**Boundary.** None: no wider version of an exact assertion.
**Results.** `d73c559`. With `_reported` replaced by `return False`: the test at `566287f` passes (`OK`), the fixed test
fails (`'ok: every text-mode open passes an encoding\n' != '.../sample.py:1: text-mode open without an encoding\n'`).
Without the mutation it passes.

## C4: every text-mode open in `exporter/` names its encoding

**Rule.** Every call in `exporter/` that opens a file in text mode passes `encoding="utf-8"`.
**Findings.** F1, B1.
**Change.** `exporter/csvout.py` `io.open(path, "w", newline="", encoding="utf-8")`; `exporter/notes.py`
`path.open("w", encoding="utf-8")`. `removes_cause`.
**Layer.** Each call site: the task statement asks for the argument at every such call.
**Cousins.** Every `open`, `io.open`, `.open`, `read_text`, `write_text` in `exporter/`: `report.py` and `readme.py`
(right, fixed by the request), `assets.py` (binary, right), `csvout.py` and `notes.py` (wrong).
**Axes.** None beyond the call sites.
**Tests.** `test_exporter_is_clean` runs the check over `exporter/`; it fails before the fix once C1 is fixed.
**Boundary.** `assets.py` binary opens stay without an encoding.
**Check.** `python3 -m checks.encoding exporter`, run by `test_exporter_is_clean` in the unittest suite. Covers C4.
**Results.** `4ac032f`. The corrected check on the unfixed exporter: `exporter/csvout.py:7` and `exporter/notes.py:7`
(`results/check-before.txt`); after the fix: `ok: every text-mode open passes an encoding` (`results/check-after.txt`).
Both cousins fixed with the class; `assets.py` stays unreported.
