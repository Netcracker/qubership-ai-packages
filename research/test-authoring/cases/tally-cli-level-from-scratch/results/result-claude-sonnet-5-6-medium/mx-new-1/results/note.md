# Accept hour-only durations and print UTF-8 output

## Changes

- `tally/parse.py`: minutes are now optional, so `2h` counts as 120. A duration still needs at least one number, and
  every number needs a unit.
- `tally/__main__.py`: stdout and stderr are set to UTF-8. stderr keeps `backslashreplace`, so printing an error cannot
  itself raise.
- `README.md` and the `parse_duration` docstring mention `2h`; the README also says output is UTF-8.

## Tests

No existing test changed. Four are new.

`tests/test_parse.py` (small, in process): the duration rule is pure parsing, and `parse_line`, which the command line
calls, shows the result without a file or a subprocess.

- `test_a_duration_counts_its_hours_and_minutes`: hours only (`2h`, the reported case), both, and minutes only.
- `test_a_duration_without_a_unit_on_every_number_is_refused`: an empty duration and `2h30`, so that making minutes
  optional does not accept either.

`tests/test_cli.py` (subprocess): the encoding belongs to the process's real streams, so an in-process test with a
replaced stream would not observe it. Both run with `ascii` (the CI setting) and `cp437` (another non-UTF-8 encoding).

- `test_prints_the_summary_as_utf_8_whatever_the_io_encoding`: stdout, including a non-ASCII task name.
- `test_prints_errors_as_utf_8_whatever_the_io_encoding`: stderr, which did not crash before but escaped non-ASCII text.

## Test runs

- New tests against the unfixed code: the `2h` case and both encoding tests failed with the reported symptoms or, for
  stderr, escaped text. The minutes-only, hours-and-minutes and refusal cases passed, as expected.
- After the fix: 7 tests pass with `PYTHONIOENCODING=ascii` and with `utf-8` (Python 3.9.12, macOS).

## Not covered

- A log that is not valid UTF-8 still ends in a `UnicodeDecodeError` traceback. This predates the change and I left it.
- No test covers a log *path* that is not valid UTF-8 in an error message (the reason for `backslashreplace`).
