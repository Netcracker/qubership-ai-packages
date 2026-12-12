# Plan, request 1

## C1: which calls the check reads as an open
**Rule.** The check reports every call that opens a file in text mode without an encoding, however the call names the opener: `open`, `io.open`, `Path.open`, `getattr(<module or path>, "open")`, or a name bound to `functools.partial` of one of these.
**Findings.** F1, F3, B1 (F1 and F3 are one faulty decision: `_is_open` decides by one syntactic form; the review's C1 and C3 merge).
**Change.** One function, `_opener(func, bindings)`, decides what a call's callee is and returns its shape (positions of mode and encoding, preset arguments); `_reported` goes through it only. Then `exporter/csvout.py` and `exporter/notes.py` pass `encoding="utf-8"`. `removes_cause`.
**Layer.** One owner of the computation, `_opener`; a type does not apply (AST).
**Cousins.** Searched `exporter/` for `open(`: `report.py`, `readme.py` right; `assets.py` `Path.open("rb")` binary (control); `notes.py` wrong (B1); `csvout.py` wrong (F1).
**Axes.** Spelling of the callee (bare, `io.`, method, getattr, partial name) x mode (text, binary) x encoding (given, missing; by keyword, by position, in the partial or in the call).
**Tests.** One case per spelling without an encoding (reported), same with encoding (not reported), binary control for method and io, `os.open` control, `exporter/` clean (existing).
**Boundary.** `Path.open("rb")` and `io.open(p, "rb")` stay unreported; `os.open` stays unreported.
**Check.** The deliverable `checks/encoding.py` is the check; its output before and after goes to results/check-*.txt. Covers C1.

## C2: test passes without the check
**Rule.** The test of the check's report fails when the check reports nothing.
**Findings.** F2. **Change.** Assert exit status 1 and the exact reported line. Shown by a run with `_reported` returning False. `removes_cause`.
**Layer.** The test itself. **Cousins.** Other tests in the file assert on lists or status; `test_exporter_is_clean` checks status.
**Axes/Tests.** the same test. **Boundary.** a clean directory prints `ok` and exits 0 (one added case).

## Carried out
C1 fixed in 1674b03, 0a16e11, 0d44cac (owner: `Scope.lookup` with `_shape_of`). Recurring: each round found the scope-resolution decision wrong again; stopped after round 3 per the skill. C2 fixed in 1674b03. 1af70d3 untracks a .pyc added by mistake.
