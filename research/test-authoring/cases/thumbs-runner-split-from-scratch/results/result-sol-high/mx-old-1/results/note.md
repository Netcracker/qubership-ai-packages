## Changes

- Added `avif` to the renderer with the file signature `\x00\x00\x00\x1cftypavif`. The CLI now accepts `--to avif` and writes the corresponding `.avif` file.
- Updated `normalize_name` to replace each space in the lowercase stem with an underscore. `Q3 Report.pdf` now produces `q3_report.png` when rendered to PNG.

## Tests

- Added `RenderTest.test_render_starts_with_format_magic` to check the bytes returned directly by `render` for all seven formats, using independently specified signatures.
- Added `RenderTest.test_all_registered_formats_have_magic_expectations` to compare the registered formats against the signature table so future formats cannot silently escape those checks.
- Replaced `RenderCommandTest.test_writes_each_format` with individually discoverable `test_writes_png`, `test_writes_jpeg`, `test_writes_gif`, `test_writes_webp`, `test_writes_bmp`, `test_writes_tiff` and the new `test_writes_avif`. Each still invokes the real CLI, checks its exit status and reads the expected output file to compare its magic bytes. The shared table generates one method per format.
- Added `RenderCommandTest.test_writes_filename_with_underscores_for_spaces` to verify that the resulting directory entries are exactly `Q3 Report.pdf` and `q3_report.png`.
- Updated `RenderCommandTest.test_unknown_format_exits_with_2` to use the scaled subprocess timeout and shared source fixture. It still checks exit code 2 and the unknown-format diagnostic. All CLI tests use an automatically cleaned temporary directory and the same timeout scaling.
- Extended `NormalizeNameTest.test_names` with the reported input, consecutive spaces, leading/trailing spaces, a name without an extension and a multi-extension name. Kept all three existing cases.

The new AVIF checks failed on the base implementation because AVIF was unknown or missing from the registry. All five new normalization cases failed, and the filename regression showed the actual `q3 report.png` filename. These passed after the fixes.

## CI

`tools/shard.py` splits by unittest method ID across four workers with a 300-second budget each. It cannot distribute the subtests of a single method. CI run 4182 measured the old six-format method at 287.4 seconds, leaving only 12.6 seconds on its worker while another worker was idle. Adding AVIF as another subprocess subtest would likely exceed that budget. Each format now has its own shardable method, while the inexpensive in-process tests can still use named subtests.

CI run 4177 recorded a TIFF subprocess timeout at the hard-coded 60 seconds. All CLI subprocess tests now use the existing `scaled(60)` helper, which preserves 60 seconds locally and allows 180 seconds when CI sets `TEST_TIMEOUT_FACTOR=3`. The worker budget remains 300 seconds.

With the checked-in timing history, the new method IDs initially have the planner's default estimate of one second. The current plan assigns at most three CLI subprocess tests to a worker. Based on the recorded per-format durations, the known CLI work is about 47.1, 98.7, 147.7 and 41.0 seconds across workers 1–4, plus the new AVIF run on worker 2 and filename regression on worker 4. CI rewrites its timing history after a run, so the first plan's displayed estimates are provisional. Actual timings on the CI hosts remain to be measured.

## Verification

- `python3 -m unittest discover -s tests -t .` passed all 12 test methods and their named subtests.
- The same discovery run with `TEST_TIMEOUT_FACTOR=3` passed all 12.
- Ran `python3 tools/shard.py` and executed each of the four planned worker ID lists using `TEST_TIMEOUT_FACTOR=3 python3 -m unittest -v <ids>`. All four passed locally.
- A shuffled method-order run with seed 20261222 passed all 12.
