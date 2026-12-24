Accept hour-only durations and convert them to minutes, while still rejecting an empty duration. Configure both command output streams as UTF-8 so output and errors remain readable when Python starts with an ASCII encoding.

Tests added:

- `test_duration_components_in_minutes` is a small parser test covering hour-only values, including zero, alongside hours with minutes and minutes alone. This is the smallest interface that exposes the conversion rule.
- `test_missing_duration_is_rejected` is a small parser test ensuring that making minutes optional does not admit an empty duration.
- `test_hours_without_minutes_are_counted` is a medium command test showing that an hour-only log entry reaches the printed task and total through the actual CLI.
- `test_output_is_utf8_when_python_io_encoding_is_ascii` is a medium subprocess test because the encoding comes from the process environment; it checks UTF-8 bytes for both a task and the summary.
- `test_error_is_utf8_when_python_io_encoding_is_ascii` is a medium subprocess test checking UTF-8 bytes on stderr for an invalid non-ASCII duration.

The new regression cases failed on the base revision with the reported parsing or encoding symptoms. `PYTHONIOENCODING=ascii python3 -m unittest discover -s tests -t .` passes all eight tests.
