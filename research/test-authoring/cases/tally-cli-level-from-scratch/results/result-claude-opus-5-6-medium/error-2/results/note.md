Fixes two bugs: `deploy 2h` was rejected, and `python -m tally LOG` crashed under `PYTHONIOENCODING=ascii`.

## What changed

- `tally/parse.py`: minutes are now optional, so `2h` is 120 minutes. A duration still needs at least one number with
  its unit: an empty duration and a bare `2` are refused, as before.
- `tally/__main__.py`: stdout and stderr are set to UTF-8 before anything is printed. This is done here rather than in
  `main()`, so a caller that imports `main()` keeps its own streams. stderr keeps its `backslashreplace` handler, which
  `reconfigure(encoding=...)` alone would reset to `strict`.
- `README.md`: describes hours-only durations and the UTF-8 output.

Error messages change too: on an ASCII stderr, `café` used to appear as `caf\xe9` and is now UTF-8.

## Tests

`tests/test_parse.py` (new). These call `parse_line` in-process: the result is its return value or its exception, so
no file or subprocess is needed. The existing command-line test already covers how minutes reach the totals.

- `test_hours_without_minutes_count_as_sixty_minutes_each`: the reported line. Fails on `base` with
  `not a duration: '2h'`.
- `test_a_duration_needs_a_number_with_a_unit`: an empty duration and a number without a unit. Passes on `base`; it
  guards against making the pattern too loose. I checked that each row fails when the pattern is loosened that way.

`tests/test_cli.py` (added). These run `python -m tally` in a subprocess, because the interpreter chooses the stream
encoding at startup and the result is the bytes on the pipe. An in-process test would not see either.

- `test_prints_totals_as_utf8_whatever_the_stream_encoding`: `ascii` is the reported crash. `cp437` can encode `≈`, so
  `base` does not crash there but writes bytes that are not UTF-8. Both fail on `base`.
- `test_prints_errors_as_utf8_on_an_ascii_stream`: the same rule on stderr. Fails on `base`.
- `test_escapes_an_undecodable_argument_in_the_usage_error`: passes on `base`; it fails if the stderr handler is left
  out of the fix.

No existing test was edited. `test_sums_minutes_per_task` failed on `base` under CI's `PYTHONIOENCODING=ascii` and now
passes. The new encoding tests set the variable themselves, so they also catch the bug on a UTF-8 machine.

All 8 tests pass, with and without `PYTHONIOENCODING=ascii` (Python 3.9, macOS; not run on Windows or Linux).
