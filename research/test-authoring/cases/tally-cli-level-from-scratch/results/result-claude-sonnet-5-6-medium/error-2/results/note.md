Branch `fix/hours-only-and-utf8-output`: hours-only durations are accepted, and output is always UTF-8.

**Changes**

- `tally/parse.py`: minutes are now optional, so `2h` is 120. At least one of hours or minutes is still required.
- `tally/__main__.py`: stdout and stderr are reconfigured to UTF-8, overriding the locale and `PYTHONIOENCODING`.
  stderr is included because error messages quote log text. It keeps `backslashreplace`.
- `README.md`: shows `2h` and says that the output is UTF-8.

**Tests added** (no existing test changed)

| Test | Level, and why |
| --- | --- |
| `test_parse.py`: `test_counts_hours_and_minutes_each_optional` (`2h`, `0h`, `45m`, `1h30m`) | Small, in process. `parse_duration` returns the minutes, so the result is visible there; the existing CLI test already covers the wiring to the totals. |
| `test_parse.py`: `test_refuses_a_missing_number_or_unit` (empty, `h`, `2`, `2h30`) | Small, same function. Guards against the looser pattern accepting too much; with both parts simply made optional, empty text would count as 0. |
| `test_cli.py`: `test_prints_the_summary_as_utf8_whatever_the_io_encoding` (`ascii`, `cp437`) | Medium, subprocess. The encoding comes from the process environment and applies to the real stdout, so an in-process call would not exercise it. |
| `test_cli.py`: `test_prints_errors_as_utf8_whatever_the_io_encoding` (`ascii`, `cp437`) | Medium, same reason, for stderr. |

`cp437` is there because it can encode `é` and `≈` without crashing, but not as UTF-8.

**Runs** (Python 3.9.12, macOS)

- New tests before the fix: `2h` and `0h` were rejected, the summary crashed under `ascii` and had the wrong bytes under
  `cp437`, and stderr had the wrong bytes under both. The invalid-duration test passed, as expected.
- Unchanged base under `PYTHONIOENCODING=ascii`: `test_sums_minutes_per_task` fails with `UnicodeEncodeError`.
- After the fix: all 7 tests pass, both with the default encoding and with `PYTHONIOENCODING=ascii`.

**Not changed:** a line with a trailing space, such as `deploy 2h `, is still rejected with `not a duration: ''`. This
comes from how `parse_line` splits the line and is separate from both reported bugs.
