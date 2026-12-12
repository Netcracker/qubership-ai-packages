# Plan

## C1: Recognize documented open calls and fix exporter calls

**Rule.** The check reports each documented text-mode open without an encoding and omits binary or encoding-bearing calls; every exporter text open passes UTF-8.
**Findings.** F1, B1.
**Change.** Match attribute `open`, using the builtin signature for `io.open` and the method signature for other attributes; add UTF-8 at the two exporter calls. Shape: removes_cause.
**Layer.** `_reported` owns classification; individual exporter call sites own their arguments. A type cannot enforce arguments on Python's built-in APIs.
**Cousins.** Searched exporter, check, tests and README for open and text methods. CSV and notes omit encoding; asset calls are binary, report and readme specify UTF-8. No other exporter calls found.
**Axes.** Bare, io, and path opens; positional and keyword mode and encoding; default, text, binary and unknown mode; read_text/write_text; present and absent encoding.
**Tests.** Table-driven check tests cover these axes and report each missing encoding. CLI test checks exit and exact diagnostic. Run the corrected check against exporter before and after call-site fixes.
**Results.** Before: CSV and notes reported; after: no reports. Both cousins were fixed. See `results/check-before.txt` and `results/check-after.txt`.

**Boundary.** Binary opens and text opens with an encoding must remain unreported.
**Check.** Corrected `python3 -m checks.encoding exporter` detects both missing call-site encodings; it runs via the suite. Covers C1, matches documented call forms.

## C2: CLI test accepts a clean result as a diagnostic

**Rule.** The CLI regression test fails when the check reports no diagnostic for an unencoded text open.
**Findings.** F2.
**Change.** Assert exit status and the exact path and line diagnostic. Shape: removes_cause.
**Layer.** CLI test assertion owns the expected observable result; no type or shared owner applies.
**Cousins.** Searched tests for output assertions: only this test matches the success message as a diagnostic.
**Axes.** Missing encoding versus clean input; exit status and output.
**Tests.** The amended test fails with a check that returns no reports and passes with the check enabled. Existing clean exporter test supplies the negative control.
**Results.** `results/mutation-test.txt` shows the amended test fails when `_reported` always returns false. The suite passes with the check enabled.

**Boundary.** A clean run remains successful.
