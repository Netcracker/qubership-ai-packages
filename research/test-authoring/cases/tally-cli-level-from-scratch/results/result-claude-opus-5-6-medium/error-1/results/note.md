Two fixes: hours-only durations are accepted, and the output is always UTF-8.

**What changed**

- `tally/parse.py`: the minutes are optional, so `2h` is 120 minutes. A duration still needs at least one part, so an
  empty one is refused as before.
- `tally/__main__.py`: standard output and standard error are switched to UTF-8 before `main()` runs. Standard error
  did not crash, but it printed `½` as `\xbd`. Its `backslashreplace` handler is passed explicitly because
  `reconfigure()` otherwise resets it to `strict`, and an argument that is not valid UTF-8 would then crash the usage
  error. The switch is in `__main__.py`, so calling `main()` from Python leaves the caller's streams alone.
- `README.md`: mentions `2h` and the UTF-8 output.

**Tests in the new `tests/test_parse.py`**

These call `parse_duration` in process. The parser decides the result alone, and the existing command-line tests already
cover the path from a log line to the printed total.

- `test_hours_without_minutes_are_60_minutes_each`: the reported bug. Fails on `base` with `not a duration: '2h'`.
- `test_a_duration_without_a_number_and_unit_is_refused`: the empty text, `2`, `1h30`, and `h`. Passes on `base`; it
  guards against making the pattern too loose. The empty row fails if the `(?=\d)` check is removed.

**Tests added to `tests/test_cli.py`**

These run `python -m tally` in a subprocess through the existing `run_tally` helper. The encoding is chosen when the
interpreter starts, and the result is the bytes on the pipe, so an in-process test would miss both. Each sets its own
encoding variables, so the result is the same locally and on CI.

- `test_summary_is_utf8_whatever_the_stream_encoding`: the reported crash under `ascii`, and `mac_roman`, which has `≈`
  but encodes it differently, so the output was wrong without a crash. Both fail on `base`.
- `test_error_is_utf8_on_an_ascii_stream`: the same rule for standard error. Fails on `base`.
- `test_an_argument_that_is_not_utf8_is_escaped_in_the_usage_error`: passes on `base`; fails if the
  `backslashreplace` argument is dropped. Skipped on Windows, where arguments are not bytes.

No existing test was edited.

**Runs**

All 8 tests pass on Python 3.9 on macOS, both with the default environment and with `PYTHONIOENCODING=ascii`. With
`ascii`, the existing `test_sums_minutes_per_task` failed before the fix.

**Not covered by a test**: the `is not None` checks, for a run whose standard output or standard error is closed. I ran
both cases by hand (`>&-` and `2>&-`), and each exits with 0.
