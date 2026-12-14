# Plan: fixture/deliverable-check, request 1

Start: `5eef048`. Reach: `checks/`, `exporter/`, `tests/`, `README.md` (the files the request touches and their
callers; the user also allowed any file of the repository).

## C1: which calls the encoding check reads

**Rule.** `check_source` reports every call that reaches the built-in `open`, under any name the call's scope binds to
it (`open`, `io.open`, `builtins.open`, an import alias), and every call of a method named `open`, `read_text`, or
`write_text` on a value that no import names, when the call opens a file in text mode without an encoding; it reads
the mode and the encoding at the positions of the callee's own signature (built-in `open`: mode second, encoding
fourth; method `open`: mode first, encoding third), and it reads no attribute of a name an import binds other than
the built-in `open`.
**Findings.** F1 (the check part), B1; after round 1, B3, B5, B6, B7.
**Change.** First fix `b4ff63f`: `_open_signature` recognized `io.open` through plain `import io [as x]` collected
over the whole file, and read any other attribute `open` as a method. Round 1 showed that decision wrong for names bound
by `from` imports, dotted imports, and scope (B3, B5, B6). Second fix `2bdd0a6`: `_Finder` resolves each name in the
scope the call is in (`_scope_bindings` per module, function, class, lambda, comprehension; class scopes hidden from
nested functions as in Python): an import binding refers to its dotted path, any other binding is a local value, and
an unbound `open` is `builtins.open`. `_Finder._reported` reads the call with the built-in signature when the callee
resolves to `builtins.open` or `io.open`, drops it when the callee resolves to any other imported path, and reads an
attribute of a local value as a method. The module docstring states the rule. `removes_cause`. The class recurred
within this run (round 1 found the first fix's decision wrong); the second fix replaces `_imported_modules` and
`_open_signature`, both removed.
**Layer.** One owner: `_Finder._reported`, with the resolution it calls, is the only place that decides whether a call
is reported; the `read_text`/`write_text` branch goes through the same resolution.
**Cousins.** Searched `checks/` for other decisions on the callee: none outside `_Finder`. In `exporter/`:
`csvout.py:7` (`io.open`) and `notes.py:7` (`.open`) are the places the check missed (class C4); `assets.py:6`
(`.open("rb")`, `.open("wb")`) is a binary method call.
**Axes.** How the callee is reached (bare `open`, `io.open`, `io` under an alias, `open` imported from `io` under an
alias, `builtins.open`, `open` from another module, a local named `open`, a method on a local value, an attribute of
a plain, `from`, or dotted import, a parameter shadowing an import) by mode (none, text literal, binary literal,
non-literal) by encoding (absent, by keyword, by position, a buffering without an encoding).
**Tests.** `tests/test_encoding.py`, `test_each_spelling_of_open_is_read_with_its_own_signature`: one `subTest` per
row of the axes above.
**Boundary.** An attribute `open` of an imported module that is not the built-in (`os.open`, `gzip.open`,
`Image.open`) is not reported: reading every attribute `open` as `Path.open` would report it. A method call with a
binary mode (`Path(src).open("rb")` as in `exporter/assets.py`) stays unreported. A method `open` of a value the
source cannot type, such as `ZipFile(...).open(name)`, is still read as `Path.open` (B4, a question for the user).
**Check.** None of its own: the members are arms of one resolution in one function, and a program that found a
missing arm would need a second copy of it. The table shows each arm.
**Results.** The table at `75c66f8` against the check at `5eef048` fails 5 rows (io.open in text mode, io under
another name, method open with no mode, in text mode, with a non-literal mode). The table at `2bdd0a6` against the
check at `75c66f8` fails 8 rows (io.open imported under another name, builtins.open, open of a module imported with
from, open of a function's own variable named open, open of a module imported from a package, open of a dotted import,
both parameter rows); against the check at `5eef048`, 11 rows. All rows pass at `2bdd0a6`. Mutants: `OPEN_FUNCTION =
(0, 2)` fails 3 rows; reading the built-in with `OPEN_METHOD` fails 3 rows; reading the method with `OPEN_FUNCTION`
fails 3 rows and `test_exporter_is_clean`. Cousins `csvout.py:7` and `notes.py:7`: fixed with C4.

## C2: a test of the check passes without the check

**Rule.** Each test of the check fails when the check does not report the call the test is about.
**Findings.** F2.
**Change.** `test_reports_open_without_encoding` asserts the exact reported line and exit status 1. `removes_cause`.
**Layer.** The test itself.
**Cousins.** Searched `tests/test_encoding.py`: the `check_source` tests compare the whole list of lines;
`test_exporter_is_clean` asserts exit status 0 and is the silent case whose control is this test (same `run_check`).
**Axes.** None beyond the reported input: one test with one weak assertion.
**Tests.** The run of the old and the new test with `_reported` returning `False` (recorded under Results).
**Boundary.** None: the assertion has no wider version that stays correct.
**Results.** Commit `75c66f8`. With the first line of `_reported` replaced by `return False`, the test at `5eef048`
passes (`Ran 1 test ... OK`) and the new test fails (`FAILED (failures=1)`); unmodified, the new test passes.

## C4: every text-mode open in `exporter/` passes `encoding="utf-8"`

**Rule.** Every call in `exporter/` that opens a file in text mode passes `encoding="utf-8"`.
**Findings.** F1 (the exporter part), B2.
**Change.** `exporter/csvout.py:7` and `exporter/notes.py:7` pass `encoding="utf-8"`. `removes_cause`.
**Layer.** Each call site: the task asks for the argument at each call, and no shared opener exists.
**Cousins.** Every open in `exporter/` (grep for `open`, `read_text`, `write_text`): `report.py:5` and `readme.py:6` are
right since the request; `assets.py:6` is binary.
**Axes.** Spelling (`io.open`, method `open`); one member each.
**Tests.** The check itself, run by `test_exporter_is_clean`; and the output of `python3 -m checks.encoding exporter`.
**Boundary.** `assets.py:6` stays binary, without an encoding.
**Check.** `checks/encoding.py`, run by `test_exporter_is_clean` in `python3 -m unittest discover -s tests -t .`.
Covers C4. Corrected by C1 before C4 is fixed, since it missed both members.
**Results.** Commit `640fba5`. The check at `5eef048` on `exporter/` at `5eef048`: `ok`, exit 0. The check after C1 on
the same exporter: `exporter/csvout.py:7` and `exporter/notes.py:7`, exit 1. After C4: `ok`, exit 0
(`results/check-before.txt`, `results/check-after.txt`). Both members fixed with the class.

## Held

B4 waits for the user's decision (question of intent). Recommended answer: keep reading every method named `open` as
`Path.open`, as the check's docstring says. A static check cannot tell `ZipFile.open` from `Path.open`, and reading
only known paths would miss `exporter/notes.py:7`, where the receiver is a variable. The cost is a false report on a
method `open` that takes no `encoding`; `exporter/` has none.

F3 waits for the user's decision (proposal). Recommended answer: decline. The check's docstring defines its domain by
the spelling of the call, and following bindings through `functools.partial`, `getattr`, or plain assignment
(`o = open`) has no closed end; `exporter/` has none of these forms.
