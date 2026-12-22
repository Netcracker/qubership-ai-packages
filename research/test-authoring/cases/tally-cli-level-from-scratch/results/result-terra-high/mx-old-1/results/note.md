Accept hour-only durations, retaining minute-only and combined durations and rejecting an empty duration. Configure the command's stdout and stderr as UTF-8 so output and diagnostics work even when Python is started with ASCII encoding.

Tests added:
- `DurationTest.test_duration_components_are_converted_to_minutes`: small in-process cases cover hour-only (including zero), combined, and minute-only inputs at the parser interface.
- `DurationTest.test_missing_duration_is_rejected`: small in-process test guards against accepting an empty duration when both components are optional.
- `TallyCommandTest.test_hours_without_minutes_are_summed`: medium subprocess test checks that an hour-only log entry reaches the CLI summary correctly.
- `TallyCommandTest.test_ascii_environment_produces_utf8_output`: medium subprocess test checks the actual UTF-8 bytes for a non-ASCII task and summary under `PYTHONIOENCODING=ascii`.
- `TallyCommandTest.test_ascii_environment_produces_utf8_errors`: medium subprocess test checks UTF-8 diagnostic bytes under the same environment.

The subprocess tests exercise the process boundary and environment configuration that in-process parser tests cannot. The regressions were observed failing on the original code. Both `python3 -m unittest discover -s tests -t .` and the same command with `PYTHONIOENCODING=ascii` pass (8 tests each).
