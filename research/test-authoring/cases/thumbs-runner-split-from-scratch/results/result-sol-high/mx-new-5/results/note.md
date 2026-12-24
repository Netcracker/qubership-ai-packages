## Changes

- Added `avif` to the renderer's supported formats with the required prefix `\x00\x00\x00\x1cftypavif`.
- Updated `normalize_name` to replace each space with an underscore while preserving lowercasing and removal of the final extension. `Q3 Report.pdf` now produces `q3_report.png`.

## Tests

- Replaced `RenderCommandTest.test_writes_each_format` with seven independently discoverable CLI tests generated from the literal `MAGIC` table. `test_writes_png`, `test_writes_jpeg`, `test_writes_gif`, `test_writes_webp`, `test_writes_bmp` and `test_writes_tiff` preserve the existing exit-status, output-file and magic-byte checks. The new `test_writes_avif` checks the same behavior, including the full required 12-byte AVIF prefix.
- Added `FormatCoverageTest.test_each_supported_format_has_magic_bytes` to compare the production format registry with the independent expectations in `MAGIC`. Adding a format without a corresponding magic-byte test will fail this check.
- Added `RenderCommandTest.test_writes_filename_with_underscores`, which runs the real CLI on `Q3 Report.pdf` and checks that the directory contains the source and `q3_report.png`.
- Extended `NormalizeNameTest.test_names` with `Q3 Report.pdf` → `q3_report`, `  Draft  Notes  ` → `__draft__notes__` (repeated and surrounding spaces, no extension), and `archive final.tar.gz` → `archive_final.tar` (multiple extensions). The original three examples are preserved.
- Updated `RenderCommandTest.test_unknown_format_exits_with_2` to use the suite's scaled timeout while preserving the `svg` exit-code and diagnostic assertions. All CLI tests share source creation and clean up their temporary directories after each test.

## CI and verification

`tools/shard.py` assigns individual unittest method IDs to four workers with a 300-second budget each. Subtests of a single method are scheduled together. In CI run 4182 (`ci/last-run.txt`), `test_writes_each_format` took 287.4 seconds for six formats, leaving 12.6 seconds in its worker's budget. The other workers were idle from 47.1 seconds. Adding AVIF to that loop would risk overrunning the budget. The seven independent tests can be distributed across workers, and future formats added to `MAGIC` will get their own test IDs automatically.

CI run 4177 also recorded a TIFF subprocess timeout at 60 seconds despite `TEST_TIMEOUT_FACTOR=3`. All CLI invocations now use `scaled(60)` from `tests.support`, giving 60 seconds by default locally and 180 seconds on CI with that factor. The per-worker budget remains 300 seconds.

The shard planner uses a one-second estimate for previously unseen IDs. The new IDs therefore have provisional durations until CI rewrites `ci/timings.json`. The historical timings have been left as recorded. Running `python3 tools/shard.py` locally confirmed that the independent format IDs are distributed across workers. All four planned shards passed locally when run by ID with `TEST_TIMEOUT_FACTOR=3`. Actual CI durations on the slower hosts remain to be measured.

Before changing the renderer, the tests reproduced rejection of `avif`, the missing AVIF registry entry, the output `q3 report.png` and the three incorrect normalized names. After the fix, `python3 -m unittest discover -s tests -t .` passed all 11 tests.
