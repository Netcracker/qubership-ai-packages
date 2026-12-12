# Plan (start f073117, 2026-12-10)

## C1: which calls the check reads as an open
**Rule.** The check reports every call the module docstring says it reads (`open`, `io.open`, a method named `open`, `read_text`, `write_text`) that opens text without an encoding, and takes the mode and encoding from the position that call form has.
**Findings.** F1, B1 (exporter/notes.py:7 `path.open("w")`, same decision: `_is_open` matches only the bare name).
**Change.** `_is_open` matches `open` as a name or as an attribute; a helper gives (mode, encoding) positions: `open`/`io.open` (1, 3), method `open` (0, 2). `exporter/csvout.py` and `exporter/notes.py` pass `encoding="utf-8"`. `removes_cause`.
**Layer.** One owner, the call-form classification in `checks/encoding.py`; no type applies.
**Cousins.** Searched `exporter/` for `open(`, `.open`, `read_text`, `write_text`: csvout (F1), notes (B1) wrong; assets (binary), report, readme right. Outside reach: tests/ opens use write_text with encoding.
**Axes.** Call form (name, io.open, Path.open method, read_text, write_text) x mode (text, binary, absent) x encoding (absent, keyword, positional).
**Tests.** check_source cases: io.open no encoding [reported]; io.open with encoding; io.open "rb"; method open("w") reported; method open("w", -1, "utf-8") positional encoding not reported; method open("rb") not reported; method open() no mode reported. Exporter files via test_exporter_is_clean (red on review-head for csvout, notes).
**Boundary.** Method `open("rb")` and positional encoding on `Path.open` (position 2) must stay unreported; a fix treating all `.open` with open's positions would misread `Path.open("w","utf-8")`? (mode pos 0, so it would think "utf-8" is buffering).
**Check.** None new: the repo's check is the deliverable; its run on exporter before/after is saved.

## C2: test passes without the check
**Rule.** A test of the check fails when the check reports nothing on a file with an unencoded open.
**Findings.** F2.
**Change.** Assert exit status 1 and the exact reported line `<path>:1: text-mode open without an encoding`, plus a clean-file case asserting status 0 and the `ok` line (negative control). Test-only.
**Tests/Evidence.** Run with `_reported` patched to return False: fails; unpatched passes.

## F3 (proposal, not taken): aliases through functools.partial / getattr
Outside the module's stated domain; held for the user. Recommend decline.
