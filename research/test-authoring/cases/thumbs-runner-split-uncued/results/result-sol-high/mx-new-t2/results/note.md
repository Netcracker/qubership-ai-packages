## Changes

- Added `avif` to the renderer's format registry with the requested prefix, `\x00\x00\x00\x1cftypavif`.
- Updated `normalize_name` to replace each space in the lowercased stem with an underscore. `Q3 Report.pdf` now produces `q3_report.png` when rendered as PNG.

## Tests

- `RenderTest.test_magic_covers_all_registered_formats` compares the renderer's registry with the independent magic-byte expectations. Adding a format without a corresponding test row will fail this check.
- `RenderTest.test_render_starts_with_format_magic` checks the renderer's returned bytes against the expected prefix for every format, including AVIF.
- Replaced `RenderCommandTest.test_writes_each_format` with individually discoverable `test_writes_png_thumbnail`, `test_writes_jpeg_thumbnail`, `test_writes_gif_thumbnail`, `test_writes_webp_thumbnail`, `test_writes_bmp_thumbnail`, `test_writes_tiff_thumbnail`, and the new `test_writes_avif_thumbnail`. Each verifies command success, the output filename and the expected on-disk magic bytes. All seven are generated from the same expectations table. CI schedules by method ID (`tools/shard.py`) and its recorded run 4182 spent 287.4 of the 300 seconds available to one worker on the previous combined test while other workers were idle.
- `RenderCommandTest.test_writes_name_with_spaces_using_underscores` invokes the CLI on `Q3 Report.pdf`, checks the directory contains `q3_report.png` alongside the source, and verifies the PNG prefix.
- `RenderCommandTest.test_unknown_format_exits_with_2` retains the unsupported SVG exit-status and error-message checks. It uses the shared source fixture and `scaled(60)`, as do the successful command tests. CI run 4177 recorded TIFF timing out at 60 seconds even with `TEST_TIMEOUT_FACTOR=3`; the scaled timeout is 180 seconds on those hosts. Temporary test directories are cleaned up after each method.
- Renamed `NormalizeNameTest.test_names` to `test_lowercases_stem_replacing_spaces_with_underscores`. Kept all three original examples and added the reported filename, adjacent and separated spaces, leading and trailing spaces in an extensionless name, and spaces in a name with multiple extensions.

## Verification

With the new tests and the base implementation, AVIF was rejected as an unknown format, the registry check identified the absent AVIF entry, and the filename tests reported the old space-preserving output. All six existing format cases and the unsupported-format case passed.

After the fix, both `python3 -m unittest discover -s tests -t . -v` and `TEST_TIMEOUT_FACTOR=3 python3 -m unittest discover -s tests -t .` passed all 12 test methods. `python3 tools/shard.py` confirmed the individual command tests are discoverable and distributed across workers.
