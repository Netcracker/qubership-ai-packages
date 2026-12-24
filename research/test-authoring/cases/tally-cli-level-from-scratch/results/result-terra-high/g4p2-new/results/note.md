Accept hours-only durations as well as hours with minutes and minutes alone. Configure the command's standard output and error streams to emit UTF-8 regardless of `PYTHONIOENCODING`.

Tests added:

- `ParseDurationTest.test_duration_forms_return_minutes`: small, in-process cases for hours alone (including zero), hours and minutes, and minutes alone; the parser's return value is observable directly.
- `ParseDurationTest.test_empty_duration_is_rejected`: small, in-process check that making minutes optional does not accept an empty duration.
- `TallyCommandTest.test_hours_without_minutes_are_counted`: medium subprocess test verifying that a log containing hours alone reaches the parser and appears in the command's totals.
- `TallyCommandTest.test_output_is_utf8_when_python_io_encoding_is_ascii`: medium subprocess test because the interpreter's environment and actual output bytes cross a process boundary; it checks a non-ASCII task and summary.
- `TallyCommandTest.test_error_is_utf8_when_python_io_encoding_is_ascii`: medium subprocess test for the same encoding boundary on error output.

The new regression tests were run against the original code and exposed the reported failures. The full suite passes with `PYTHONIOENCODING=ascii python3 -m unittest discover -s tests -t .`.
