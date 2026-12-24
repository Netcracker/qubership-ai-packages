Branch `fix/hours-only-and-utf8-output` (one commit on top of `main`) fixes two bugs.

**Changes**
- `tally/parse.py`: minutes are now optional, so `2h` is 120. A duration still needs at least one of hours or minutes.
- `tally/__main__.py`: stdout and stderr are reconfigured to UTF-8, overriding the locale and `PYTHONIOENCODING`.
  stderr keeps `backslashreplace`, so an unencodable character there is escaped rather than causing a second crash.
  This relies on `reconfigure`, available from Python 3.7.
- `README.md`: lists `2h` as a duration.

**Tests** (none of the existing ones changed)

In the new `tests/test_parse.py`, small (in-process), because the rule is fully visible in what `parse_duration` returns:
- `test_hours_without_minutes_count_as_minutes`: the reported input. Minutes only and hours with minutes are already
  covered by `test_sums_minutes_per_task`.
- `test_text_with_neither_hours_nor_minutes_is_refused`: guards against making both parts optional, which would read
  an empty duration as 0. It also passes on the old code.

In `tests/test_cli.py`, medium (runs `python -m tally` as a subprocess), because the bug is in the encoding of the
process's real streams, which an in-process replacement stream would not reproduce. Each runs with `ascii` (the
reported case) and `latin-1` (another encoding that cannot produce the right bytes):
- `test_prints_the_summary_as_utf8_whatever_the_stream_encoding`: exact stdout bytes, with a non-ASCII task name.
- `test_prints_errors_as_utf8_whatever_the_stream_encoding`: the error line on stderr. The old code did not crash
  here, but wrote escapes (`ascii`) or latin-1 bytes.

**Runs** (Python 3.9.12, macOS)
- Before the fix: the hours-only test and both encodings of both stream tests failed.
- After the fix: all 7 tests pass, both with and without `PYTHONIOENCODING=ascii`.
- On the untouched base with `PYTHONIOENCODING=ascii`, the existing `test_sums_minutes_per_task` already failed.
