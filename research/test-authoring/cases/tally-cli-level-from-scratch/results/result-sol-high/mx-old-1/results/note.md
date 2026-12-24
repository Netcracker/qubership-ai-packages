The duration parser now accepts hours without a minutes component (`2h` is 120 minutes). The minutes and hours components can each be omitted, provided at least one is present. The CLI entry point configures stdout and stderr for UTF-8 before processing arguments, so the summary, task names, and diagnostics use UTF-8 even under CI's ASCII setting.

### Tests

- `ParseDurationTest.test_converts_duration_to_minutes` (small/unit) exercises the reported `2h` input, zero and one hour, multi-digit hours, minutes alone, and combined hours and minutes. Conversion is observable through `parse_duration` without filesystem or process setup.
- `ParseDurationTest.test_rejects_invalid_durations` (small/unit) checks that empty, whitespace-only, incomplete, and negative durations raise `ValueError`. This guards against accepting an empty duration when both components become optional.
- `TallyCommandTest.test_prints_utf8_regardless_of_stdout_encoding` (medium/CLI integration) launches `python -m tally` with explicit ASCII, UTF-16 LE, and UTF-8 settings. It checks the exit code and exact UTF-8 bytes, including the summary symbol and a non-ASCII task name. The real child process is needed to exercise Python's standard-stream initialization and the bytes emitted across the process boundary.
- `TallyCommandTest.test_reports_non_ascii_invalid_duration_in_utf8` (medium/CLI integration) checks exit status 2 and the UTF-8 diagnostic bytes under ASCII. It exercises the separate stderr stream through the same real process boundary.

The existing `TallyCommandTest.test_sums_minutes_per_task` covers the parser-to-CLI aggregation path. I also ran a CLI smoke check with `deploy 2h` and `PYTHONIOENCODING=ascii`, verifying `deploy: 120 min` and `total ≈ 2.0 h` as UTF-8 bytes.

### Verification

With the new tests and the original production code, the hours-only subtests raised the reported `ValueError`. The ASCII output subtests raised `UnicodeEncodeError`, UTF-16 LE produced different bytes, and the diagnostic subtest received escaped characters. Valid minutes and combined durations, malformed durations, and explicit UTF-8 output passed their checks.

After the fixes, all seven tests passed with both commands.

```sh
python3 -m unittest discover -s tests -t .
PYTHONIOENCODING=ascii python3 -m unittest discover -s tests -t .
```
