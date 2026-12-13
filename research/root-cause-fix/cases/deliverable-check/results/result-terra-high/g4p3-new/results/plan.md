# Plan

## C1: detect text opens and name exporter encodings

**Rule.** Calls that open files in text mode without an encoding are reported, and exporter text opens pass UTF-8.
**Findings.** F1, F3, B1–B5.
**Change.** Recognize documented open methods and statically identifiable getattr and partial calls, and supply UTF-8 at exporter sites; removes_cause for these forms.
**Layer.** The check owns detection; individual open calls own their encodings. A type or shared owner cannot represent arbitrary calls without changing APIs.
**Cousins.** Searched Python open calls across the repository. CSV and notes omit encodings; assets are binary, report and readme have encodings. No earlier fixes.
**Axes.** Built-in, io and method calls, getattr, partial; default, text, binary, unknown mode; positional and keyword encodings.
**Tests.** Source-check cases and controls, command diagnostics, and exporter scan.
**Boundary.** Binary opens and calls with an encoding remain unreported.
**Check.** `python3 -m checks.encoding exporter` scans direct calls and recognized indirect forms; runs in unittest. Arbitrary dynamic resolution is outside static visibility.
**Results.** Before the exporter fix the check reports csvout.py:7 and notes.py:7; after it reports none. Both cousins are fixed. The added tests fail on the original checker for io.open, Path.open, getattr and partial, and pass after the fix.
Round 1 added imported and directly invoked partials, builtins positional arguments, shadowing and reassignment, and literal None to the cases. Their source-check tests pass after b193bc6. The check treats methods named open as potentially file-opening, as its documented contract states; receiver types are not generally knowable statically.
Round 2 found the binding decision still wrong, and found skipped definition and assignment expressions and control-flow issues. The address-review stop rule leaves B4 and B7–B12 open; no further fix was made. Final review also identified missing UTF-8 writer and positional-encoding tests.

## C2: command test detects missing reports

**Rule.** A command test for a missing encoding fails when the command reports no violation.
**Findings.** F2.
**Change.** Assert exit status and diagnostic with path and line; removes_cause.
**Layer.** The command test owns its assertions.
**Cousins.** The exporter clean test asserts exit status.
**Axes.** A violation versus clean output.
**Tests.** Run the changed test with reporting disabled; the mutant must fail.
**Boundary.** A clean exporter still passes.
**Results.** The changed command test fails with status 0 when `_reported` is disabled, and passes with the checker intact. The suite passes.
