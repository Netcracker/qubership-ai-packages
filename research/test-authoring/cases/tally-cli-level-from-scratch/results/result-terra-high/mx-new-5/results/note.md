Accept hours-only durations, converting them to minutes while continuing to reject empty or malformed durations. Configure the command's standard output and error streams as UTF-8 so non-ASCII task names, summaries, and errors work even when Python starts with ASCII I/O encoding. The README now includes hours-only input and the output encoding.

Tests added:

- `ParseDurationTest.test_hours_and_minutes_convert_to_minutes` is a small, in-process test of the parser's duration forms, including zero, multiple digits, whitespace, and existing minutes-only and combined forms. The parser interface is the smallest level that exposes these conversions.
- `ParseDurationTest.test_invalid_durations_are_rejected` is a small, in-process test that prevents the newly optional components from accepting empty or malformed input; the parser interface directly exposes rejection.
- `TallyCommandTest.test_hours_without_minutes_are_summed` is a medium subprocess test that checks an hours-only log reaches the printed task and total through the real command and file input. It covers command wiring that the parser test cannot.
- `TallyCommandTest.test_output_is_utf8_when_python_io_encoding_is_ascii` is a medium subprocess test that checks the actual bytes of a non-ASCII task and summary with the CI encoding setting. A process is needed to exercise Python's startup environment and output pipe.
- `TallyCommandTest.test_error_output_is_utf8_when_python_io_encoding_is_ascii` is a medium subprocess test of non-ASCII diagnostic bytes under the same startup setting, covering stderr separately.

The new regression tests were run against the original code and exposed the reported failures. The full suite passes normally, under `PYTHONIOENCODING=ascii`, and in shuffled order (seed 1729).
