Added AVIF output with the header `\x00\x00\x00\x1cftypavif`, using the existing renderer's header-and-source-digest convention. `normalize_name` now replaces each space in the lowercase filename stem with an underscore. For example, `Q3 Report.pdf` produces `q3_report.png` when rendered to PNG.

### Tests

- Added `RenderTest.test_magic_cases_cover_registered_formats` to compare the format registry with the independent magic-byte table. A new registry entry without a corresponding test case fails this check.
- Added `RenderTest.test_render_starts_with_format_magic` to verify the returned bytes directly for every registered format, including AVIF.
- Replaced `RenderCommandTest.test_writes_each_format` with individually discoverable `test_writes_png`, `test_writes_jpeg`, `test_writes_gif`, `test_writes_webp`, `test_writes_bmp`, and `test_writes_tiff`, and added `test_writes_avif`. Each checks CLI success, the output filename, and the expected magic bytes using the same test helper. CI run 4182 in `ci/last-run.txt` recorded the six original subtests taking 287.4 seconds on one worker against a 300-second budget. The other workers were idle after 47.1 seconds. Since `tools/shard.py` schedules methods independently, the format tests can now be distributed among workers.
- Added `RenderCommandTest.test_writes_filename_with_underscores` to check that rendering `Q3 Report.pdf` to PNG creates `q3_report.png` with the PNG signature. It also checks the directory contents, so an unexpected space-containing output is caught.
- Updated `RenderCommandTest.test_unknown_format_exits_with_2` to use the shared source fixture helper and scaled subprocess timeout while retaining its exit-code and error-message checks. All the command tests use `scaled(60)`, as documented in `tests/support.py`. CI run 4177 recorded TIFF timing out at the previous unscaled 60-second bound.
- Renamed `NormalizeNameTest.test_names` to `test_normalizes_filename_stem`. Kept the three existing examples and added the reported filename, a spaced name without an extension, consecutive spaces, multiple separated spaces, leading and trailing spaces, and a spaced name with multiple extensions.

### Verification

- Ran the new tests against the original production code. AVIF was rejected as an unknown format, the CLI wrote `q3 report.png`, and the new normalization examples retained their spaces.
- Ran `python3 -m unittest discover -s tests -t . -v` after the fix. All 12 tests passed.
- Ran the suite with `TEST_TIMEOUT_FACTOR=3` and again in shuffled method order with seed `20261222`. Both runs passed all 12 tests.
- Ran `python3 tools/shard.py` and confirmed that all seven format methods are discovered and distributed across workers. The plan still uses the old CI timing data, so the new per-worker durations will come from the next CI run.
