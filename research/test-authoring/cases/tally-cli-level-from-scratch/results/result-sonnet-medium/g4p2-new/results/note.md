# Reviewer note

## Changes
- `tally/parse.py`: the duration pattern now takes hours, minutes, or both, with a lookahead so an empty string is still refused. `2h` is 120 minutes. `1h30m` and `45m` parse as before.
- `tally/cli.py`: `main` reconfigures stdout and stderr to UTF-8 before it prints. `PYTHONIOENCODING=ascii` no longer crashes the `≈` summary line. stderr is covered too, because it echoes the log path and the text of the offending line.

## Tests
I saw all three new failures on the base commit (`2h` and `0h` raised `not a duration`; the ascii run did not exit 0). The suite passes after the fix, with and without `PYTHONIOENCODING=ascii`.

- `tests/test_parse.py::test_hours_and_minutes_are_each_optional_but_not_both` (new, small).
  - The rule is in `parse_duration`, which returns a value, so a direct call observes it without a process, and a subprocess test adds nothing.
  - The rows are `2h` (the reported input), `0h` (a boundary), and `1h30m` and `45m`. The last two pass on the base commit and show the fix did not break the existing forms.
  - A `subTest` loop runs every row and labels each by its duration.
- `tests/test_parse.py::test_text_that_is_not_hours_then_minutes_is_refused` (new, small).
  - It covers the invalid partitions the loosened pattern could now accept: empty, a number with no unit, a unit with no number, and minutes before hours.
  - Each row is an invalid input of its own, so one cannot mask another.
- `tests/test_cli.py::test_output_is_utf8_when_the_stream_encoding_is_ascii` (new, medium).
  - The encoding comes from the environment when the interpreter starts, so only a real `python -m tally` run with `PYTHONIOENCODING=ascii` observes it. A small test cannot.
  - It asserts the exit status and the exact UTF-8 stdout bytes.
  - The existing `test_sums_minutes_per_task` already decodes UTF-8 output, but it runs under whatever environment the suite has. This test pins the ascii case, so the check does not depend on the runner.

No existing test changed.

## Not covered
No separate CLI test for an hours-only line. The parse tests cover the rule, and the CLI only passes the text through.
