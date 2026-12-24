Both reported bugs are fixed: `deploy 2h` counts as 120 minutes, and `python -m tally` prints UTF-8 whatever encoding
the environment sets.

**What changed**

- `tally/parse.py`: the minutes are now optional when hours are given. An empty duration is still refused.
- `tally/__main__.py`: stdout and stderr are set to UTF-8 before anything is printed, including usage errors. I included
  stderr because error messages quote text from the log. It keeps its default `backslashreplace` handler, which
  `reconfigure(encoding=...)` alone would replace with `strict`; an error naming an argument that is not valid UTF-8
  would then crash.
- `README.md` describes both behaviors.

**Tests in `tests/test_parse.py` (new file)**

These call `parse_line` in process, because its return value or `ValueError` shows the whole behavior. The existing
command-line tests already cover how the command sums the minutes and reports a refused line.

- `test_duration_is_hours_minutes_or_both`: `2h`, `45m`, and `1h30m`. The `2h` row failed before the fix.
- `test_duration_without_a_number_and_unit_pair_is_refused`: no duration, `h`, `2`, and `1h30`. These passed before the
  fix. They guard against the pattern becoming too loose: with both parts simply optional, a line with no duration
  would count as 0 minutes.

**Tests in `tests/test_cli.py` (added)**

These run `python -m tally` in a subprocess, because Python picks the stream encoding at startup and the result is the
bytes on the pipe. An in-process call to `main()` would show neither. The first two set `PYTHONIOENCODING` themselves,
so they catch the bug on a UTF-8 machine too.

- `test_totals_are_utf_8_whatever_the_stream_encoding`: a non-ASCII task name and the summary line, under `ascii`
  (which crashed) and `utf-16` (which printed other bytes without an error). Both rows failed before the fix.
- `test_error_is_utf_8_when_the_stream_encoding_is_ascii`: the same for stderr. It failed before the fix, which printed
  `sp\xe4ter` for `später`.
- `test_error_escapes_an_argument_that_utf_8_cannot_encode`: passed before the fix, and fails if the `errors=` argument
  is dropped.

No existing test was changed. All 8 tests pass, both with the default environment and with `PYTHONIOENCODING=ascii`,
on Python 3.9 on macOS; I did not run them on the CI runners.
