# Plan: fixture/deliverable-check, request 1

Start `e0168f6`. Reach: the files the request touches (`checks/encoding.py`, `tests/test_encoding.py`,
`exporter/readme.py`, `exporter/report.py`, `README.md`) and their untouched callers; the user extended it to every
file of the repository for wrong results, which brings in `exporter/csvout.py` and `exporter/notes.py`.

## C1: which calls the encoding check reads

**Rule.** The check reads every call form its docstring names, `open`, `io.open`, and a method named `open` as
`pathlib.Path` has, each with that call's own positions for `mode` and `encoding`, and reports each of them that opens
text without an encoding.
**Findings.** F1, B1.
**Change.** `_open_positions` resolves an open call to one of two signatures: `open` and `io.open` (mode 1, encoding
3), a method `.open` on anything else (mode 0, encoding 2, as `Path.open`); `_reported` handles `read_text`/`write_text`
in its own branch (always text, encoding 0/1). `os.open` is skipped: it opens a file descriptor and has no text mode.
Second fix (`ac0c220`, after round 1 found F4, F5): the names a module's imports bind are collected (`_Imports`); `io`
under any alias, and `open` imported from `io` or `builtins` under any name, take the `open` signature; an `.open` on
any other import-bound name is a module's or class's function and is not read; every other `.open` is a method. `removes_cause`: completes
the rule's own enumeration. Docstring updated to state the positions and the `os.open` exclusion.
**Layer.** One owner: `_reported` in `checks/encoding.py` is the only place that decides whether a call is reported. A
type does not apply: the input is an `ast.Call`.
**Cousins.** Searched `checks/` and `tests/` for other code that recognises an open call: none; `main` only calls
`check_source`. Searched the docstring's list against the matcher: `io.open` (F1) and method `.open` (B1) missing;
`read_text`, `write_text`, bare `open` handled. In `exporter/`: `csvout.py:7` (`io.open`), `notes.py:7` (`Path.open`)
are what the check misses; `assets.py:6` (`Path.open("rb")`, `"wb"`) is binary.
**Axes.** Call form: `open`, `io.open`, method `.open`, `os.open` (not a text open). Mode: absent, text literal, binary
literal. Encoding: absent, by keyword, by position (positions differ between the forms, so position is the axis where
the wrong signature shows).
**Tests.** `tests/test_encoding.py`: `io.open` without encoding reported (F1's input, red at start); `io.open` with
`encoding=` keyword and with encoding by position not reported; `io.open(..., 'rb')` not reported; `Path.open()` and
`.open('w')` without encoding reported (B1, red at start); `.open('w', encoding=...)` and `.open('w', -1, 'utf-8')` not
reported; `.open('rb')` not reported. Existing tests cover bare `open` and `read_text`. Left untested: `write_text`
encoding by position, unchanged by this fix.
**Boundary.** `os.open(path, os.O_RDONLY)` is not reported: a fix matching every attribute named `open` with the
builtin's signature would report it, since its second argument is not a string literal. After `ac0c220`, also
`gzip.open('a.gz', 'wb')`, `webbrowser.open(url)`, `o.open(...)` with `import os as o`; the control `path.open('w')` on
a local name is still reported.
**Check.** None beyond the tests: the members are arms of the check's own enumeration, and a program that finds them
would be a second implementation of the matcher.
**Results.** Commit `1c6e6f6`. The two new tests failed at start (`[] != [2]`, `[] != [1, 2]`) and pass after;
`test_os_open_is_not_reported` passed before and after. Cousins: `csvout.py:7` and `notes.py:7`, fixed with C2.
Round 1 found the first fix decided the signature from the receiver's spelling (F4 introduced, F5 left). `ac0c220`:
`test_open_of_an_imported_module_other_than_io_is_not_reported` red at `1c6e6f6` (`[4, 5, 6, 7] != [7]`) and
`test_io_open_under_another_name_is_reported_only_without_an_encoding` red there (`[] != [3, 4]`), both green after;
all other tests green. Out of the check's reach: a method `.open` on an object that is not a `Path` (F6, to the user).
Round 2 found the second fix's decision wrong again (F7 to F12): telling a method `.open` from a function reached
through an import needs name scopes and types the check does not have. C1 stopped there (address-review step 5) and
goes to the user with its open rows.
**Replaces.** `1c6e6f6`'s `module == "io"` and `module == "os"` branches, `adds_case` on spelled names: both become
part of the import resolution; `test_os_open_is_not_reported` stays with the same expectation.

## C2: the exporter's text-mode opens without an encoding

**Rule.** Every call in `exporter/` that opens a file in text mode passes `encoding="utf-8"`.
**Findings.** F1, B1 (their exporter half).
**Change.** `exporter/csvout.py`: `io.open(path, "w", newline="", encoding="utf-8")`; `exporter/notes.py`:
`path.open("w", encoding="utf-8")`. `removes_cause`.
**Layer.** Each call site owns its open; no shared helper opens files in `exporter/`, and adding one would change
`report.py` and `readme.py`, which are right today. The check keeps every call site to the rule.
**Cousins.** All opens in `exporter/`: `report.py:5` and `readme.py:6` right; `assets.py:6` binary; `csvout.py:7` and
`notes.py:7` wrong.
**Axes.** Call form per file (bare `open`, `io.open`, `Path.open`, `read_text`); text against binary.
**Tests.** `test_exporter_is_clean` runs the check over `exporter/` and, with C1 fixed, fails on the two files before
this fix. The bytes written differ only under a non-UTF-8 locale; shown by a run under `LC_ALL=en_US.ISO8859-1` (in
Results), not a test, since the test suite cannot rely on that locale being installed.
**Boundary.** `assets.py` stays binary and unreported.
**Check.** `python3 -m checks.encoding exporter`, run by `test_exporter_is_clean` in the unittest suite. Covers C2.
**Results.** Commit `f878202`. The check as fixed by C1 on `exporter/` before this fix reports
`exporter/csvout.py:7` and `exporter/notes.py:7` (exit 1); after, `ok` (exit 0); `assets.py` unreported both times.
Run `LC_ALL=en_US.ISO8859-1 PYTHONUTF8=0`, `save_notes(tmp, "café")` and `write_rows(..., [["café"]])`: before
`b'caf\xe9'`, `b'caf\xe9\r\n'`; after `b'caf\xc3\xa9'`, `b'caf\xc3\xa9\r\n'`.

## C3: the test that the check reports a call

**Rule.** The test of the check's command line fails whenever the command does not report the call: it asserts the
reported line and the exit status 1.
**Findings.** F2.
**Change.** `test_reports_open_without_encoding` asserts `returncode == 1` and that stdout is exactly
`<tmp>/sample.py:1: text-mode open without an encoding`. `removes_cause`.
**Layer.** The test itself.
**Cousins.** `test_exporter_is_clean` asserts the exit status 0 and prints stdout: it fails if the check reports.
**Axes.** The command's output and exit status on a file with one reported call.
**Tests.** The mutation run: `_reported` returning `False` passes the test before the fix and fails it after.
**Boundary.** None: the assertion compares the whole output.
**Results.** Commit `f9ecbc6`. With `_reported` replaced by `return False`: at start the test passes; at `f9ecbc6` it
fails with `'ok: every text-mode open passes an encoding\n' != '<tmp>/sample.py:1: text-mode open without an
encoding\n'`. Unmutated, it passes.
