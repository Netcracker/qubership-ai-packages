Two fixes: durations of whole hours, and UTF-8 output.

**What changed**

- `tally/parse.py`: the minutes are optional, so `deploy 2h` counts as 120 minutes. A line that ends in a space, and so
  has an empty duration, is still refused.
- `tally/__main__.py`: stdout and stderr are switched to UTF-8 before the command runs, so `PYTHONIOENCODING=ascii` no
  longer crashes it. Each stream keeps its error handler. This is in the entry point, not in `main()`, so code that calls
  `main()` keeps control of its own streams.
- stderr is included because it is output too: a rejected `café` was printed as `caf\xe9`.
- `README.md` describes both behaviors.

**Tests added** (no existing test changed)

- `tests/test_parse.py`, a new file, calls `parse_duration` directly. The result depends only on the text, so no process
  or file is needed; the existing command-line tests cover the path from a log line to the totals.
  - `test_counts_hours_and_minutes_with_either_left_out`: `2h`, `45m`, `1h30m`.
  - `test_refuses_text_without_a_complete_unit`: an empty string, `2`, `1h30`. It passed before the fix as well; it guards
    against making the pattern too loose, since with both parts optional an empty duration would count as 0.
- `tests/test_cli.py` runs `python -m tally` in a subprocess. Python reads `PYTHONIOENCODING` at startup and the fix is in
  the entry point, so a call to `main()` would show neither the crash nor the fix.
  - `test_prints_totals_as_utf8_whatever_the_stream_encoding`: `ascii`, and `latin-1`, which holds `é` but not `≈`. It
    compares the bytes of the task line and the summary line.
  - `test_prints_errors_as_utf8_whatever_the_stream_encoding`: the bytes of the error for a non-ASCII duration.

**Runs**

- Before the fix, `2h`, both stdout encodings, and the stderr test failed with the reported symptoms (stderr printed
  `caf\xe9`); the other cases passed.
- After it, all 7 tests pass, with the default environment and with `PYTHONIOENCODING=ascii` as on CI (Python 3.9, macOS).
- No test covers a closed stdout or stderr, where Python sets the stream to `None`. I ran the tool by hand with each one
  closed, and it exits with 0.
