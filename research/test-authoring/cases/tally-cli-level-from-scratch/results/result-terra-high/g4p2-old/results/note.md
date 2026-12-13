Accept hour-only durations, retaining support for minutes and combined durations while rejecting an empty duration. Configure the command's stdout and stderr as UTF-8 so both normal output and diagnostics are readable when Python starts with an ASCII encoding. Document the duration format and output encoding.

Tests added:

- `ParseDurationTest.test_duration_components_are_converted_to_minutes` checks hour-only values including zero, combined hours and minutes, and minutes alone. This small in-process test exercises the duration parser's input partitions directly.
- `ParseDurationTest.test_empty_duration_is_rejected` checks that making both components optional does not accept an empty duration. A small parser test is sufficient for this validation rule.
- `TallyCommandTest.test_hours_without_minutes_are_summed` checks the reported `deploy 2h` example through the command. This medium subprocess test verifies that the parser is wired into log reading and totals.
- `TallyCommandTest.test_ascii_environment_emits_utf8_summary` checks the reported summary failure and exact UTF-8 output bytes under `PYTHONIOENCODING=ascii`.
- `TallyCommandTest.test_ascii_environment_emits_utf8_output` checks UTF-8 bytes for a non-ASCII task name under the same environment.
- `TallyCommandTest.test_ascii_environment_emits_utf8_diagnostics` checks UTF-8 bytes in a diagnostic containing a non-ASCII filename under the same environment.

The three encoding tests use medium subprocesses because the guarantee concerns actual stream bytes and the Python process's startup environment. The reported regressions and the diagnostic case were observed failing before the fix. The full suite passes both normally and with `PYTHONIOENCODING=ascii` (`python3 -m unittest discover -s tests -t .`, 9 tests in each run).
