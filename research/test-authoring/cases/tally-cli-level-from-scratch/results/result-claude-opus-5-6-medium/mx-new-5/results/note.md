Fixes two bugs: `deploy 2h` was rejected, and `python -m tally LOG` crashed on the summary line under
`PYTHONIOENCODING=ascii`.

## What changed

- `tally/parse.py`: a duration is hours, minutes, or both, so `2h` is 120 minutes. An empty duration is still refused.
- `tally/__main__.py`: stdout and stderr are set to UTF-8 before `main()` runs. This is done here rather than in `main()`,
  so a caller that imports `main()` keeps its own streams. stderr keeps its `backslashreplace` error handler, which
  `reconfigure(encoding=...)` alone would reset to `strict`.
- `README.md`: describes both behaviors.

Error messages change too: under an ASCII stream, `bientôt` was printed as `bient\xf4t` and is now UTF-8.

## Tests

No existing test was edited.

`tests/test_parse.py` (new) calls `parse_line` in process, because the result is a return value and needs no file or
subprocess. The existing command-line tests already cover how parsed minutes reach the output and how a refusal becomes
exit status 2.

- `test_hours_without_minutes_count_as_sixty_minutes_each`: the reported `deploy 2h`. Fails without the fix with
  `not a duration: '2h'`.
- `test_a_duration_without_a_number_and_unit_for_each_part_is_refused`: an empty duration, `h`, `2`, and `2h30`. These
  were refused before as well. The empty one fails if both parts are simply made optional, which would count it as 0.

`tests/test_cli.py` (three added) runs `python -m tally` in a subprocess, because Python chooses the stream encoding from
the environment at startup and the result is the bytes on the pipe.

- `test_summary_is_utf_8_whatever_the_stream_encoding`: ASCII, as on CI, and Latin-1, each set by the test, so it
  catches the bug on a UTF-8 machine too. Both fail without the fix with `UnicodeEncodeError`.
- `test_error_message_is_utf_8_whatever_the_stream_encoding`: the same two encodings on stderr. Both fail without the fix,
  because the message is escaped or encoded as Latin-1.
- `test_an_argument_that_is_not_utf_8_is_escaped_in_the_error_message`: passes without the fix. It fails with a traceback
  if `errors="backslashreplace"` is dropped from `tally/__main__.py`.

All 8 tests pass on macOS with Python 3.9, both with the default environment and with `PYTHONIOENCODING=ascii`. I have not
run them on the CI runners.
