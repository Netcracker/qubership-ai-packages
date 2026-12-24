The duration parser now accepts hours alone, minutes alone, or both, and treats an omitted component as zero. It still rejects an empty or malformed duration. The `python -m tally` entry point configures standard output to use UTF-8 before running the command, so both task names and the summary are encoded independently of the environment. The README documents both behaviors.

Tests added

- `ParseDurationTest.test_converts_valid_durations_to_minutes` (small). Calls the parser directly with hours-only, minutes-only, and combined durations, including zero and positive values. This is the smallest level that can observe the conversion result. The existing `test_sums_minutes_per_task` covers the wiring from the parser to the CLI.
- `ParseDurationTest.test_rejects_missing_or_malformed_durations` (small). Checks that making either component optional preserves rejection of empty, whitespace-only, and malformed inputs. The parser's exception is observable within one process.
- `TallyCommandTest.test_writes_utf8_regardless_of_stdout_encoding` (medium). Reuses the existing CLI harness to launch `python -m tally` with ASCII, UTF-16, and UTF-8 configured. Checks the exit status and exact UTF-8 output bytes, including the approximation sign and an accented task name. A subprocess with a real pipe is needed to exercise Python's environment-dependent stream encoding and the command's emitted bytes.

Before the fixes, the hours-only cases raised `ValueError`, the ASCII runs raised `UnicodeEncodeError`, and the UTF-16 run emitted the wrong bytes. The rejection cases and the UTF-8 run passed on the base.

All six tests now pass with both `python3 -m unittest discover -s tests -t .` and `PYTHONIOENCODING=ascii python3 -m unittest discover -s tests -t .`. I also verified that a log containing `deploy 2h` exits successfully under ASCII and emits `deploy: 120 min` and `total ≈ 2.0 h` in UTF-8.
