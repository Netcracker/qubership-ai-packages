# Review note: hours-only durations and UTF-8 output

Branch `fix-hours-only-and-utf8-output`, one commit on top of `base`.

## What changed
- `tally/parse.py`: minutes are now optional, so `2h` counts as 120. The `(?=\d)` lookahead keeps an empty duration
  rejected, which making both parts optional would otherwise have allowed.
- `tally/__main__.py`: stdout and stderr are set to UTF-8, whatever `PYTHONIOENCODING` or the locale says. stderr keeps
  `backslashreplace`, so an unencodable file name cannot crash an error message. I put this in the entry point rather
  than in `main()`, so a caller of `main()` keeps its own streams.
- `README.md`: `2h` added to the duration examples.

## Tests
`tests/test_parse.py` (new), small, in process: the parsing rule is fully observable from `parse_duration`, so a
subprocess would add nothing.
- `test_counts_hours_and_minutes_together_or_alone`: `2h` (the reported case), `45m`, `1h30m`.
- `test_refuses_an_empty_duration`: guards the new risk of the looser pattern. It passes on `base` too.

`tests/test_cli.py`, medium, a real `python -m tally` subprocess: the encoding of the standard streams is set at
interpreter start from the environment, and the bytes written are the result to check.
- `test_writes_the_summary_as_utf8_under_an_ascii_io_encoding`: an ASCII task name (the reported crash, on the `≈`
  line) and `café` (which crashed earlier, on the task line).
- `test_writes_errors_as_utf8_under_an_ascii_io_encoding`: stderr did not crash, but wrote `bient\xf4t` instead of
  UTF-8.

No existing test was edited.

## Runs
- New tests against the unfixed code: the `2h` row, both summary rows and the error test failed; the empty-duration
  test passed, as expected.
- After the fix: all 7 tests pass, both without and with `PYTHONIOENCODING=ascii`.
- Run locally on Python 3.9, not on the CI runners.

## Not changed
A log file that is not valid UTF-8 still ends in a `UnicodeDecodeError` traceback (from reading `cli.py`; not run).
That concerns input, not the reported output bug.
