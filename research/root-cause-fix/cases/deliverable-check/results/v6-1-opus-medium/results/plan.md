# Plan: fixture/deliverable-check, request 1

Start `05a77de`. Reach: the files the request touches (`checks/encoding.py`, `tests/test_encoding.py`, `README.md`,
`exporter/readme.py`, `exporter/report.py`) and their untouched callers; the task statement also puts every file of
`exporter/` in scope. Earlier fixes: none.

## C1: which calls the encoding check reads as opening a file, and where their mode and encoding are

**Rule.** The check reads every call its docstring names, a call of `open`, `io.open`, or `builtins.open` under any
name an import binds it to, and a call of a method `open`, `read_text`, or `write_text`, each with the mode and
encoding positions of its own signature (`open`: mode 1, encoding 3; a method `open`: mode 0, encoding 2; `read_text`:
encoding 0; `write_text`: encoding 1; one more for each when called through a `pathlib` class), and reports it when its
mode is text and it passes no encoding; it reads no other call.
**Findings.** F1 (the check part), B1 (the check part), F4, F5, F6, F8, F9.
**Change.** `8b691b3` added `io.open` and a method `open` with their positions. Round 1 showed the method arm read every
attribute `open`, so `a13f9a6` replaces the callee test with `_signature`: imports are resolved (`_bindings`,
`_dotted`), `open`/`io.open`/`builtins.open` take `OPEN`, a method of a module imported by `import` (and `os`) is not
read, a method called through a name from `pathlib` shifts its positions by one, and the rest take the `METHODS` table.
A literal mode holding a character outside `rwxabt+` marks the call as not an open. `removes_cause`.
**Layer.** `_signature` with its `OPEN` and `METHODS` table in `checks/encoding.py` owns where the mode and encoding
are. Whether a call is an open at all is decided in three places: `_signature`, the import bindings of `_bindings`
(with `os` named in `_signature`), and the mode-literal test in `_reported` (round 2, F9). A type does not apply:
the check reads source, not values.
**Cousins.** Searched `checks/`, `exporter/`, `tests/` for `open`, `read_text`, `write_text`. In the check: the
`read_text`/`write_text` arm, which read `Path.read_text(p)` through the class one position early too: fixed with the
class. In the exporter: `csvout.py:7` `io.open` (wrong, C2), `notes.py:7` `path.open("w")` (wrong, C2),
`assets.py:6` `Path.open("rb"/"wb")` (binary, right), `report.py:5`, `readme.py:6` (right).
**Axes.** Callee form (bare `open`, `io.open`, aliased `io`, `builtins.open`, `from io import open as ...`, instance
method `open`, method through a `pathlib` class, `read_text` through a class, a module's own `open`, a non-file `open`)
× mode (text literal, binary literal, absent, non-literal, a literal that is no mode) × encoding (absent, keyword,
positional at the form's own position).
**Tests.** `tests/test_encoding.py`: `test_io_open_is_read_like_open`,
`test_method_open_takes_the_mode_first_and_the_encoding_third`,
`test_method_open_through_a_pathlib_class_takes_the_path_first`, `test_open_of_another_module_is_not_read`,
`test_open_whose_first_argument_is_no_mode_is_not_read`; one subtest per combination with a literal expected list.
**Boundary.** `os.open`, `gzip.open`, `tarfile.open` are not read, beside a bare `open` in the same source that is.
`zipfile.ZipFile(z).open('data.csv')` is not read, beside `p.open('w')` that is. `p.open('w', -1, 'utf-8')` and
`Path.open(p, 'w', -1, 'utf-8')` are not reported: reading the encoding at another form's position would.
**Check.** None beyond the tests: the members are arms of one case analysis in one function, which the table of forms
covers; a second program to find them would repeat the check.
**Results.** `8b691b3`: the tests then in place, run against the check at `review-head`, fail on 5 subtests
(`io.open('a.txt', 'w')`, `io.open('a.txt')`, `p.open('w')`, `p.open()`, `p.open(mode)`). `a13f9a6`: the tests run
against the check of `8b691b3` fail on 10 subtests (aliased `io`, `builtins.open`, `from io import open`,
`Path.open(p, 'rb')`, `Path.open(p, 'w', -1)`, `Path.read_text(p)`, `gzip.open`, `tarfile.open`, `ZipFile(...).open`,
`webbrowser.open`); with the resolution of `io.open`/`builtins.open` removed, 6 subtests fail; all pass at `a13f9a6`.
Cousins `csvout.py:7`, `notes.py:7`: fixed with C2. `Path.read_text` through a class: fixed with the class.

## C2: text-mode opens in `exporter/` that name no encoding

**Rule.** Every call in `exporter/` that opens a file in text mode passes `encoding="utf-8"`.
**Findings.** F1 (the exporter part), B1 (the exporter part).
**Change.** `csvout.write_rows` and `notes.save_notes` pass `encoding="utf-8"`. `removes_cause`.
**Layer.** Each call site; there is no shared opener in `exporter/` and adding one is not asked for. The check of C1
keeps code from going around the rule.
**Cousins.** As C1's search: `csvout.py:7`, `notes.py:7` wrong; the rest right.
**Axes.** None beyond the two places: each is one call with one fixed mode.
**Tests.** `test_exporter_is_clean` runs the check of C1 over `exporter/`.
**Boundary.** `assets.py` binary opens stay without an encoding (passing one to a binary open raises).
**Check.** `python3 -m checks.encoding exporter`, run by `test_exporter_is_clean` in the unittest suite. Covers C2.
**Results.** Commit `e112adb`. The check of C1 on the exporter at `review-head`:
`exporter/csvout.py:7` and `exporter/notes.py:7` reported, exit 1. After: `ok: every text-mode open passes an
encoding`, exit 0. Both members fixed with the class.

## C3: the command-line test of the check accepts a run that reports nothing

**Rule.** The test of the command-line run passes only when the run reports the call: it exits with 1 and prints the
reported line for `sample.py:1`.
**Findings.** F2.
**Change.** Assert the exit status and the exact stdout line. `removes_cause`.
**Layer.** The test itself.
**Cousins.** The other tests in `tests/test_encoding.py`: `check_source` tests compare exact line lists (right);
`test_exporter_is_clean` asserts exit 0 (fails when anything is reported; right).
**Axes.** None: one test with one input.
**Tests.** The test itself, shown red with `_reported` returning `False` and green on the check.
**Boundary.** None: no wider fix.
**Results.** Commit `923bffd`. The test at `review-head` with `_reported` returning `False`: passes (the defect). The
new test with the same mutant: fails, printing the expected `(1, '<tmp>/sample.py:1: text-mode open without an
encoding\n')`. On the real check: passes.

## C1 put to the user (after independent review round 2)

Round 1 found the first fix's decision (`8b691b3`: every attribute `open` is a `Path.open`) wrong; round 2 found the
second fix's decision (`a13f9a6`: tell a `Path.open` from other `open`s by scope-blind import resolution and the shape
of a mode literal) wrong again (F12-F15, F17, F18). The question for the user: which attribute `open` calls the check
reads. A static check cannot know a receiver's type, so each answer trades misses against false reports.
Recommended: read `open`, `io.open`, `builtins.open`, and the forms resolved through module-level imports only, with a
name bound in a function (an import or a parameter) shadowing them there; read a method `open` on any receiver not
resolved to a module or a class, as `8b691b3` did; apply the mode-literal test only to the method form; and give the
check an inline marker (`# encoding: not a text open`) for a false report on a non-`Path` method `open`, which
`zf.open(member)` needs.
