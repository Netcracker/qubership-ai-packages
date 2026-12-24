Added AVIF support using the `\x00\x00\x00\x1cftypavif` file header. `normalize_name` now replaces each space in the lower-case filename stem with an underscore after dropping the final extension, so `Q3 Report.pdf` produces `q3_report.png` when rendered as PNG.

## Tests

- `RenderTest.test_render_starts_with_format_magic_bytes` checks the bytes returned by `render` directly for all seven formats, including the full requested AVIF prefix.
- `RenderTest.test_magic_bytes_cover_all_supported_formats` compares the supported-format registry against the independent expected magic-byte table. Adding a format without a corresponding test case will fail this check.
- Replaced `RenderCommandTest.test_writes_each_format` with independently discoverable `test_writes_png`, `test_writes_jpeg`, `test_writes_gif`, `test_writes_webp`, `test_writes_bmp`, `test_writes_tiff`, and `test_writes_avif` methods generated from the same expected-byte table. Each checks the exit status and the written file's header. All six original format cases are retained.
- `RenderCommandTest.test_writes_filename_with_underscores_for_spaces` runs the CLI on `Q3 Report.pdf` and checks the actual directory contents for `q3_report.png`.
- `RenderCommandTest.test_unknown_format_exits_with_2` retains the SVG rejection and error-message assertions and uses the shared timeout scaling helper.
- Extended `NormalizeNameTest.test_names` with the reported filename, a spaced name without an extension, a spaced name with multiple extensions, and leading, consecutive, and trailing spaces. The original three inputs are retained.

## CI

`tools/shard.py` distributes `module.Class.method` IDs among four workers, each with a 300-second budget. Subtests within a method share its worker. In `ci/last-run.txt`, run 4182 spent 287.4 seconds on the old format loop. The other three workers were idle by 47.1 seconds, and TIFF alone took 58.9 seconds. Giving each CLI format its own method lets the sharder distribute those subprocesses individually.

Run 4177 also recorded a TIFF `TimeoutExpired` at the old hard-coded 60-second timeout. All command tests now use `scaled(60)` from `tests.support`. The timeout is 60 seconds locally by default and 180 seconds with CI's `TEST_TIMEOUT_FACTOR=3`, within the 300-second worker budget per subprocess. The worker budget still applies to its entire share.

The current `python3 tools/shard.py` plan discovers all 12 methods and distributes them across all four workers. New method IDs receive the planner's default 1-second estimate until CI refreshes `ci/timings.json` with measurements from its hosts. The current plan's estimates are therefore provisional.

## Verification

- Ran the new tests against the original production code first. AVIF was rejected, the command wrote `q3 report.png`, and the spaced normalization cases returned spaces. The original format and naming cases passed.
- `python3 -m unittest discover -s tests -t .` passed all 12 tests after the fix.
- The same discovery run with `TEST_TIMEOUT_FACTOR=3` passed all 12 tests.
- Executed each of the four planned worker shares locally using its discovered IDs and `TEST_TIMEOUT_FACTOR=3`. All passed, as did a shuffled run with seed `20261222`. CI host timings will be established by the next CI run.
