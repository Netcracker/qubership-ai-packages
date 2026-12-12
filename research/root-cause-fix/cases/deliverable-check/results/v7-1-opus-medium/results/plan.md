# Plan: fixture/deliverable-check, request 1

Reach: the files the request touches (`checks/encoding.py`, `tests/test_encoding.py`, `exporter/readme.py`,
`exporter/report.py`, `README.md`) and the untouched code the check runs over (`exporter/`). The user allowed fixes in
any file of the repository.

## C1: which calls the encoding check recognizes as opening a file

**Rule.** The check reports every call of `open`, `io.open`, or a method named `open`, `read_text`, or `write_text` that
opens a file in text mode and passes no encoding, reading the mode and the encoding at the positions that callee
defines; every call under `exporter/` that opens a file in text mode passes `encoding="utf-8"`.
**Findings.** F1, B1, B2, B3.
**Change.** (Revised after review round 1.) Replace `_is_open` and `ENCODING_POSITION` with one table, `_positions(func)`, that gives the mode and
encoding positions of each callee the check reads: `open` and `io.open` (mode 1, encoding 3), a method `open` as
`Path.open` has (mode 0, encoding 2), `read_text` (always text, encoding 0), `write_text` (always text, encoding 1), and
and nothing for the `open` of any other module. A name bound by an `import` statement of the file is a module, under
any alias; `io` and `builtins` give `open`'s positions. `_reported` reads both positions from it.
Then pass `encoding="utf-8"` in `exporter/csvout.py` and `exporter/notes.py`. `removes_cause`: it completes the rule's
own enumeration of callees.
**Layer.** One owner, `_positions`, which every decision of the check goes through. A type does not apply: the input is
an AST the check does not build.
**Cousins.** Searched `exporter/`, `checks/`, `tests/` for `open`, `read_text`, `write_text`. `exporter/csvout.py:7`
(`io.open`, F1) and `exporter/notes.py:7` (`Path.open`, B1) are wrong today. `exporter/assets.py:6` (`Path.open("rb")`,
`Path.open("wb")`) is binary and right. `exporter/report.py:5`, `exporter/readme.py:6`, `checks/encoding.py:54`, and the
tests' `write_text` calls pass an encoding. Outside the reach: nothing else in the repository.
**Axes.** Callee (`open`, `io.open`, method `open`, `read_text`, `write_text`, `os.open`) by mode (none, text literal,
binary literal) by encoding (none, keyword, positional).
**Tests.** `tests/test_encoding.py`, `test_each_spelling_of_open_is_reported_in_text_mode_without_an_encoding`: one
subtest per source, covering `io.open` and method `open` in text mode with no encoding, with a keyword encoding, with a
positional encoding, and in binary mode, method `open` with no mode, and `os.open`. The existing tests cover `open` and
`read_text`. `test_exporter_is_clean` covers the exporter.
**Boundary.** `os.open(path, os.O_RDONLY)`, `gzip.open('a.gz', 'rb')`, and `tarfile.open('a.tar')` are not reported: a
fix that treated every attribute named `open` as `io.open` or `Path.open` would report them (the first version of this
fix, `ca57d32`, did, B2). `Path.open("rb")` in `exporter/assets.py` stays unreported.
**Check.** The corrected `checks/encoding.py` itself, run over `exporter/` by `test_exporter_is_clean` in
`python3 -m unittest discover -s tests -t .`. It matches calls whose callee is one of the spellings in `_positions`;
calls that reach `open` through an alias, `functools.partial`, or `getattr` are outside its reach (F3). Covers C1.
**Results.** `python3 -m checks.encoding exporter` with the corrected check on the exporter before its fix:
`exporter/csvout.py:7` and `exporter/notes.py:7` reported, exit 1. After the fix: `ok`, exit 0. At `review-head` the
check printed `ok` on the same exporter. The new subtests fail at `review-head` on `io.open('a.txt', 'w')`,
`p.open('w')`, and `p.open()`. Cousins: `exporter/csvout.py` and `exporter/notes.py` fixed with the class;
`exporter/assets.py` stays unreported (binary). Commit `ca57d32`. Round 1 found B2 and B3; commit `64f0b2f` added the import-based module table. The subtests for
`gzip.open`, `tarfile.open`, and `builtins.open('a.dat', 'wb')` fail on `ca57d32`'s check and pass at `64f0b2f`.
Out of the check's reach: a method `open` on a non-`Path` object (Q1), an alias of `open` itself or a call through
`functools.partial` or `getattr` (F3).

## C2: the test that the check reports a call

**Rule.** The test of a reported call fails unless the check exits with 1 and prints the line that names the reported
call.
**Findings.** F2.
**Change.** `test_reports_open_without_encoding` asserts the exit status 1 and the exact report line
`<path>:1: text-mode open without an encoding`. `removes_cause`.
**Layer.** The test itself is the only place that asserts the check's output.
**Cousins.** The other tests of the check compare `check_source` results by equality, and `test_exporter_is_clean`
asserts exit status 0, which is the silent direction and is paired with the reporting test.
**Axes.** None: one assertion on one output.
**Tests.** Run the test with `_reported` replaced by `return False`: it passes before the fix and fails after it.
**Boundary.** None: the assertion has no wider version.
**Results.** With `_reported` replaced by `return False`, the test passes at `review-head` and fails at `84f3af1`.
Commit `84f3af1`.

## Status at the end of the run

C1 stopped after independent-review round 2: round 2 found the decision that `64f0b2f` fixed (which callee a name
refers to) wrong again for `from ... import` bindings and for function-local imports (N1, N3). By address-review step 5
the class goes to the user. B3's code change is in `64f0b2f` but has no test that fails without it (final review). C2
is complete.
