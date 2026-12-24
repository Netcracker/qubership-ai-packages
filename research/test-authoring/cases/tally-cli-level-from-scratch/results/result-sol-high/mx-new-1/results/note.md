Allow hours-only durations by making the minutes component optional and requiring at least one component. `2h` now counts as 120 minutes. Configure stdout as UTF-8 at startup for `python -m tally`, so the task names and summary are encoded consistently regardless of the inherited stream encoding.

### Tests

- Added `ParseDurationTest.test_converts_durations_to_minutes` (small). It covers `2h`, zero and one hour, minutes-only durations, and mixed hours and minutes. The parser's return value is directly observable in-process without a log file or subprocess.
- Added `ParseDurationTest.test_rejects_invalid_durations` (small). It checks empty and whitespace-only durations, missing numbers or units, negative hours, and malformed or reversed components. These inputs must still raise `ValueError` after minutes become optional. The same parser interface exposes the rejection.
- Changed `TallyCommandTest.test_sums_minutes_per_task` (medium) to explicitly run with `PYTHONIOENCODING=ascii`, retaining its original log and output expectation. The subprocess and its actual inherited stdout encoding are needed to reproduce the summary-line crash.
- Added `TallyCommandTest.test_prints_utf8_for_non_ascii_task_names` (medium). It checks successful exit and exact UTF-8 stdout bytes for a non-ASCII task name and summary under ASCII, CP437, and UTF-8. CP437 can encode both characters in different bytes, so a successful exit alone would miss an encoding error. A real subprocess with captured stdout tests the encoding at the process boundary.

The existing aggregation test exercises the parser-to-command wiring. I also ran the reported `deploy 2h` log through the command with ASCII stdout inherited, and verified the output `deploy: 120 min` and `total ≈ 2.0 h` in UTF-8.

Before the fix, the hours-only parser cases raised `ValueError`, the ASCII subprocess cases raised `UnicodeEncodeError`, and the CP437 subprocess emitted CP437 bytes. After the fix, all six test methods pass with both `python3 -m unittest discover -s tests -t .` and `PYTHONIOENCODING=ascii python3 -m unittest discover -s tests -t .`.
