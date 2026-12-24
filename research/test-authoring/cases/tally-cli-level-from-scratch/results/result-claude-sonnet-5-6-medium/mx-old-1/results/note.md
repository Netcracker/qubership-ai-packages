Two fixes, on branch `fix-hours-only-and-utf8-output` (not pushed, not merged into `main`).

**Changes**
- `tally/parse.py`: the minutes part is now optional, so `2h` is 120 minutes. A lookahead for a leading digit keeps an empty duration rejected.
- `tally/__main__.py`: stdout and stderr are reconfigured to UTF-8. stderr keeps `backslashreplace`, because `reconfigure()` would otherwise make it `strict` and a non-UTF-8 argument would end in a traceback. This is done at the process entry point, so calling `cli.main()` from Python leaves the caller's streams alone.
- `README.md`: mentions `2h` and the UTF-8 output.

**Tests added** (no existing test changed)

The parser tests are small: `parse_duration` shows the behavior with no file or process. They are in a new `tests/test_parse.py`, as the parser had no test file.
- `test_hours_without_minutes_count_as_whole_hours`: the reported `2h`. Minutes alone and hours with minutes are already covered by `test_sums_minutes_per_task`.
- `test_a_duration_with_neither_hours_nor_minutes_is_refused`: with both parts optional, an empty string could slip through.

The output tests are in `tests/test_cli.py` and run a subprocess, because the encoding is set from the environment when the process starts and the result is the bytes on its pipes.
- `test_prints_the_summary_as_utf8_whatever_the_io_encoding`: `ascii` (the CI setting) and `latin-1`, with a non-ASCII task name.
- `test_prints_errors_as_utf8_whatever_the_io_encoding`: the same two encodings on stderr, which did not crash but did not write UTF-8 either.
- `test_an_argument_that_is_not_utf8_is_escaped_in_the_usage_error`: guards the `backslashreplace` choice. It passes a raw `\xff` argument, so it assumes a POSIX system.

**Verification** (Python 3.9.12 on macOS; not run on the CI runners)
- On the unfixed code: the `2h` test and both encodings of the two output tests failed with the reported symptom or non-UTF-8 bytes. The empty-duration and non-UTF-8 argument tests passed, as expected for guards.
- After the fix: 8 tests pass, both with and without `PYTHONIOENCODING=ascii`.
- Removing `errors="backslashreplace"` fails the argument test; removing the lookahead fails the empty-duration test.
