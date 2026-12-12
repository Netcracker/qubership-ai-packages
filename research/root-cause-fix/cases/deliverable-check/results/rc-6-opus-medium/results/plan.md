# Plan: fixture/deliverable-check #1

Reach: the files the change touches (`checks/encoding.py`, `tests/test_encoding.py`, `exporter/readme.py`,
`exporter/report.py`, `README.md`) and the code the check runs over, `exporter/`, which the task statement puts in
scope.

## C1: which calls the encoding check reads

**Rule.** The check reads every call form its docstring lists: a call of `open`, a call of `io.open`, and a call of a
method named `open`, `read_text`, or `write_text`, each with the mode and encoding positions of the function it names
(`open` and `io.open`: mode 1, encoding 3; a method `open` as `pathlib.Path` has it: mode 0, encoding 2).
**Findings.** F1 (the check half), B1, B3, B4, B5.
**Change.** Replace `_is_open` and the fixed positions in `_reported` with one table from call form to
(mode position, encoding position): the name `open` and the attribute `io.open` take the built-in positions, any other
attribute `open` takes the `Path.open` positions, `read_text` and `write_text` keep theirs. `removes_cause`: it completes
the enumeration the docstring states.
**Layer.** One owner, the table and the function that looks a call up in it; `_reported` reads positions only from it.
A type does not apply: the input is an AST.
**Cousins.** Searched `checks/encoding.py` for every place that decides which calls are read or where their arguments
sit: `_is_open` (only `open` as a name), `ENCODING_POSITION` (`read_text`, `write_text`, right today), and the fixed
positions 1 and 3 in `_reported`, which would be wrong for `Path.open`. Outside the reach: no other check in the
repository.
**Axes.** Call form: name `open`, `io.open`, method `open`, `read_text`, `write_text`. Mode: binary literal, text
literal, absent, not a literal. Encoding: absent, by keyword, by position.
**Tests.** `tests/test_encoding.py`: `io.open` text without encoding reported (F1, red at start); `io.open` with
`encoding=` by keyword not reported; `io.open(..., "rb")` not reported; `Path.open("w")` reported (B1, red at start);
`Path.open("w", -1, "utf-8")` (encoding by position 2) not reported; `Path.open("rb")` not reported (boundary). The name
`open` cases exist already. Mode not a literal and encoding by position for `open`: covered by the code path shared with
`io.open`; left without a case of their own, as the request did.
**Boundary.** `Path(src).open("rb")` in `exporter/assets.py` stays unreported: a wider fix that gave every attribute
`open` the built-in positions would read its mode from position 1, find none, and report a binary open.
**Check.** The check is itself the deliverable; its corrected form is the check for C4 (below), run by
`test_exporter_is_clean` in the unittest suite. It matches the syntactic call forms its docstring lists; a call reached
through a variable, `functools.partial`, or `getattr` is outside its reach (F3, a proposal).
**Results.** On the start check, `test_io_open_without_encoding_is_reported` and
`test_path_open_without_encoding_is_reported` fail; after `2b6c500` all pass. The corrected check run on the unfixed
exporter reports `exporter/csvout.py:7` and `exporter/notes.py:7` and not `exporter/assets.py` (the boundary).

**Correction (final-review).** The Tests line above says the non-literal mode and the positional encoding for `open`
are covered by a path shared with `io.open`; they are not, since no `io.open` test covers them either (B12, open).
**Revision after independent review round 1.** The first change keyed the positions on the attribute name, which took
every `X.open` of a module for a `Path` method (B4, introduced) and missed `builtins.open`, an aliased `io`, `open`
imported from `io` under another name, and `Path.open` called on the class (B3). The rule is restated: the check reads a
call by the function it names. **Change (revised).** `_function_name` resolves a call through the file's import
statements to the full name of the function (`io.open`, `pathlib.Path.open`, `os.open`) or, for an attribute of any
other object, to a method name (`.open`); one table, `POSITIONS`, gives the mode and encoding positions of each name the
check reads; a name not in it is not read. `removes_cause`. **Layer (revised).** One owner: `POSITIONS` looked up by
`_function_name`; `_reported` reads positions only from it. **Tests (added).** aliased `io`, `from io import open as`,
`builtins.open`, `io.open` with a buffering argument, unbound `Path.open` reported and its binary form not, and
`os.open`, `tarfile.open`, `webbrowser.open`, `Image.open` not reported (the boundary on the other side). The `io.open`
inputs use a file name that holds `b` and a buffering argument, so they fail without the `io.open` entry (B5).
**Boundary (added).** `os.open('a.txt', os.O_RDONLY)` and the other module functions stay unreported. Not read, a
documented limit: a call through a variable, `functools.partial`, or `getattr` (F3), and module functions outside the
table such as `codecs.open` and `gzip.open` (P1). **Results (added).** At `2b6c500`'s check six of the new tests fail;
at `da31b65` all 22 pass and the check prints `ok` on `exporter/`. With the `io.open` entry deleted, four `io` tests
fail.

## C4: every text-mode open in `exporter/` passes an encoding

**Rule.** Every call in `exporter/` that opens a file in text mode passes `encoding="utf-8"`.
**Findings.** F1 (the exporter half), B2.
**Change.** `exporter/csvout.py`: `io.open(path, "w", newline="", encoding="utf-8")`; `exporter/notes.py`:
`path.open("w", encoding="utf-8")`. `removes_cause` at each place.
**Layer.** Each call site owns its open; the task statement asks for the argument at each call, and the check keeps it
so.
**Cousins.** Every `open`, `io.open`, `.open`, `read_text`, `write_text` in `exporter/`: `assets.py` (binary, right),
`csvout.py` (wrong), `notes.py` (wrong), `readme.py` and `report.py` (right since the request).
**Axes.** Call form (`io.open`, method `open`) and mode (text, binary) over the exporter's files.
**Tests.** `test_exporter_is_clean` with the corrected check, red before the fix. `tests/test_exporter.py`: CSV rows
and notes written with non-ASCII text read back as UTF-8 bytes.
**Boundary.** `exporter/assets.py` keeps its binary opens without an encoding.
**Check.** `python3 -m checks.encoding exporter`, run by `test_exporter_is_clean` in
`python3 -m unittest discover -s tests -t .`. Covers C4, with C1's correction built first.
**Results.** Before `dd98b09`: `exporter/csvout.py:7` and `exporter/notes.py:7` reported, exit 1
(`results/check-before.txt`); after: `ok`, exit 0 (`results/check-after.txt`). Both exporter tests fail before the fix
with `UnicodeEncodeError` in the ASCII locale and pass after. Both cousins fixed with the class.

## C2: the test that the check reports an open without an encoding

**Rule.** `test_reports_open_without_encoding` passes only when the check reports the call: it asserts the reported
line for the call and exit status 1.
**Findings.** F2.
**Change.** Assert `returncode == 1` and that the output holds `sample.py:1: text-mode open without an encoding`.
`removes_cause`.
**Layer.** The test itself.
**Cousins.** `test_exporter_is_clean` asserts the exit status, right today. The other tests call `check_source` and
compare line lists, right today.
**Axes.** Check reports the call, or reports nothing.
**Tests.** Runs: the test at start with `_reported` returning `False` (passes, the defect); the fixed test on the real
check (passes); the fixed test with `_reported` returning `False` (fails).
**Boundary.** None: an exact assertion has no wider version.
**Results.** At start, with `_reported` returning `False`, the test passes (`OK`). After `5deadcc`: passes on the
real check; with `_reported` returning `False` it fails with `AssertionError: 0 != 1 : ok: every text-mode open passes
an encoding`.
