Added AVIF to the renderer's format registry with the specified `\x00\x00\x00\x1cftypavif` prefix. The existing CLI writes `.avif` files through the same rendering path as the other formats.

`normalize_name` now replaces each space in the lower-case filename stem with an underscore. A thumbnail of `Q3 Report.pdf` is written as `q3_report.png`. Consecutive spaces produce consecutive underscores.

## Tests added or changed

- `RenderTest.test_magic_covers_all_formats` compares the supported-format registry with the independent magic-byte examples, so adding or removing a format requires corresponding test coverage.
- `RenderTest.test_render_starts_with_format_magic` checks each format's expected byte prefix directly through `render`, including AVIF.
- `RenderCommandTest.test_writes_avif` checks that the public command accepts `--to avif`, exits successfully and writes `report.avif` with the specified prefix.
- `RenderCommandTest.test_writes_png`, `test_writes_jpeg`, `test_writes_gif`, `test_writes_webp`, `test_writes_bmp` and `test_writes_tiff` replace the previous `test_writes_each_format` subtests. Each retains its original CLI exit-code, output filename and magic-byte checks and is independently schedulable by CI. All seven format tests are generated from the same independent examples.
- `RenderCommandTest.test_writes_normalized_filename` runs the command on `Q3 Report.pdf` and checks that the generated file is `q3_report.png`.
- `RenderCommandTest.test_unknown_format_exits_with_2` retains the SVG rejection and error-message checks, using the shared source fixture and scaled timeout.
- `NormalizeNameTest.test_normalizes_filename_stems` extends the former `test_names` table with the reported filename, consecutive and separated spaces, leading and trailing spaces, a filename without an extension, and a filename with multiple extensions. All original cases are retained.

The CLI tests now clean up their temporary directories and use `scaled(60)` to respect CI's `TEST_TIMEOUT_FACTOR`. The previous combined format test took 287.4 seconds on a CI worker with a 300-second budget, and CI previously reported a TIFF timeout after 60 seconds. Splitting the tests gives the sharder independent work items. With durations from `ci/last-run.txt` and an estimate of 58.9 seconds for each new CLI case, the busiest worker is estimated at 139.7 seconds. Actual new CI durations are pending a CI run.

## Verification

- Ran the updated tests against the base implementation. AVIF was rejected with `unknown format: avif`. The filename regression expected `q3_report.png` and observed `q3 report.png`. Every new space-normalization subtest failed.
- `python3 -m unittest discover -s tests -t . -v` passed all 12 tests after the fix.
- All 12 tests also passed with `TEST_TIMEOUT_FACTOR=3` in randomized order using seed 4182. The shard planner discovered each format as a separate test ID.
