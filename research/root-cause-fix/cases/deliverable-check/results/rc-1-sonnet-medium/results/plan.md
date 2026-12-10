# Plan, request 1 (start d3e4e89)

## C1: which calls the check reads as an open

**Rule.** The check reports every text-mode open without an encoding among the calls its docstring names: `open`,
`io.open`, and a method named `open`, `read_text`, or `write_text`; and `exporter/` has none.
**Findings.** F1, B1 (cousin: `exporter/notes.py:8` `path.open("w")`, the method form the docstring names, also unread).
**Change.** `_is_open` becomes `_open_positions(func)`: a bare `open` or `io.open` has mode at 0/1 and encoding at 3
(file first); any other attribute named `open` is a `pathlib`-style method with mode at 0 and encoding at 2. `_reported`
uses the positions. `exporter/csvout.py` and `exporter/notes.py` pass `encoding="utf-8"`. `removes_cause`.
**Layer.** One owner, `_open_positions`; the check is the only place that decides what counts as an open.
**Cousins.** Searched `exporter/` and `checks/` for `open(`, `.open(`, `read_text`, `write_text`: csvout (F1), notes (B1)
wrong; assets (`Path.open("rb")`, binary), report, readme right.
**Axes.** Spelling: `open`, `io.open`, `x.open`. Mode: text, binary, absent. Encoding: absent, keyword, positional.
Positions differ between the function and method forms.
**Tests.** `check_source` cases: `io.open` text without encoding (F1) -> reported; `p.open("w")` (B1) -> reported;
`p.open("w", encoding="utf-8")`, `p.open("w", None, "utf-8")` and `io.open("a","w",-1,"utf-8")` -> not; `p.open("rb")` and
`io.open("a","rb")` -> not (control); `p.open()` text -> reported. `test_exporter_is_clean` is red on the base once the
check reads the two spellings.
**Boundary.** Binary method opens (`assets.py`) stay unreported; a fix flagging every `.open` would report them.
**Check.** The check itself is the check of the class; it runs in `test_exporter_is_clean`, in the test suite.
**Results.** See results/check-before.txt, check-after.txt.

## C2: the test of the check's report

**Rule.** Each test of the check fails when the check stops reporting the case it names.
**Findings.** F2.
**Change.** `test_reports_open_without_encoding` asserts exit status 1 and the exact reported line. `removes_cause`.
**Layer.** The test itself.
**Cousins.** The other tests of `tests/test_encoding.py` assert on lists from `check_source`; `test_exporter_is_clean`
asserts the exit status. A test of the `ok` line for a clean directory is added as the negative control.
**Axes.** Output of a file with a violation vs. none: exit code and lines.
**Tests.** Mutation: `_reported` returns False -> the test fails (run before/after recorded below).
**Boundary.** Clean directory prints `ok`, exit 0.

## P1 (F3): proposal, not taken until the user decides
`functools.partial(open)` and `getattr(io, "open")` are outside the docstring's domain. Held; recommended: decline.

## Results (mutations, run on the fixed tree)
- `_reported` returns False: 9 tests fail, `test_reports_open_without_encoding` among them (C2, F2).
- `"write_text": 1` -> `0`: `test_write_text_is_reported_without_encoding_only` fails.
- `"mode"` keyword name altered: `test_mode_by_keyword_decides_binary` fails.
- `_missing` ignoring absent encodings: 8 tests fail. `test_none_encoding_is_reported` fails on the base check (`f9a3b73^`).
- tests/test_encoding.py run on review-head: 4 failures (io.open, method open, mode keyword, None encoding); see results/tests-before.txt.
