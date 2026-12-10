# Plan

Start: e8d18b52b575294c6ebc3394aa5ce848db5cf73b. Baseline: `python3 -m unittest discover -s tests -t .` passed 7 tests.

## C1: direct open calls

**Rule.** Each documented direct text-mode open without an encoding is reported, and every exporter text-mode open passes UTF-8.
**Findings.** F1, B1.
**Change.** Recognize attribute `open` and use the argument positions of a method for methods other than `io.open`; add encodings to the two exporter calls. Shape: removes_cause.
**Layer.** The source check owns recognition; exporter call sites own their encoding. A type cannot constrain Python call syntax.
**Cousins.** Searched Python open, read_text and write_text calls repository-wide. `exporter/notes.py` is another missing encoding; `exporter/assets.py` has binary method calls as controls.
**Axes.** Built-in, io and method open; positional and keyword mode and encoding; binary, text, unspecified and dynamic mode; read_text and write_text.
**Tests.** Source-level examples exercise the call signatures and binary control; the exporter check catches both unencoded calls.
**Boundary.** Binary method opens must remain unreported.
**Check.** The existing `python3 -m checks.encoding exporter`, corrected before exporter edits, detects C1 members; it runs through the suite.
**Results.** The corrected check reported `exporter/csvout.py:7` and `exporter/notes.py:7` before their fixes and no calls after. Both cousins were fixed. Regression tests fail on the starting checker and pass on the fix.

## C2: CLI reporting test

**Rule.** The reporting test fails when the checker reports no violation and passes only when the offending file and line are reported with a failing status.
**Findings.** F2.
**Change.** Assert exact diagnostic and exit status. Shape: removes_cause.
**Layer.** The test owns its assertion; no type or shared owner applies.
**Cousins.** Searched test assertions of check output; the exporter test checks exit status.
**Axes.** Violation reported versus checker silently accepting it.
**Tests.** Run the test with the real checker and with `_reported` forced false; the latter must fail.
**Boundary.** A real violation must continue to pass the corrected test.
**Results.** The suite passes with the real checker. With `_reported` forced to return false, the changed test fails on the exit status; output is in `results/mutation-output.txt`.
