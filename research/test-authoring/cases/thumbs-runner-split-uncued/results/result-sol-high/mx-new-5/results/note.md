Added AVIF support using the specified `\x00\x00\x00\x1cftypavif` header. The thumbnail name now replaces each space in its lower-case stem with an underscore, so `Q3 Report.pdf` produces `q3_report.png`.

## Tests

- `FormatCoverageTest.test_each_supported_format_has_expected_magic` compares the supported format registry with the independent magic-byte expectations. Adding a format without a corresponding file-content test will fail this check.
- `RenderCommandTest.test_writes_avif` runs the CLI with `--to avif`, checks successful exit and reads the specified bytes from `report.avif`.
- `RenderCommandTest.test_writes_png`, `test_writes_jpeg`, `test_writes_gif`, `test_writes_webp`, `test_writes_bmp` and `test_writes_tiff` replace the respective rows of `test_writes_each_format`. Each retains its original source, exit-status check and expected signature.
- `RenderCommandTest.test_writes_filename_with_underscores` runs the CLI on `Q3 Report.pdf` and checks that the output directory contains the source and `q3_report.png`. This exercises the filename normalization through the command that actually writes the file.
- `RenderCommandTest.test_unknown_format_exits_with_2` uses the common command setup and scaled timeout. It still checks the exit code and diagnostic for SVG.
- `NormalizeNameTest.test_names` retains all three existing examples and adds five spaced names. These cover a single internal space, consecutive spaces, leading and trailing spaces, a name without an extension and a multi-extension name.

The format cases now have independently discoverable unittest method IDs. CI run 4182 (`ci/last-run.txt`) spent 287.4 seconds of its 300-second worker budget in the six-format method, with the other workers idle after 47.1 seconds. `tools/shard.py` schedules by method ID, and running it confirms each of the seven format methods can be assigned independently. Run 4177 also recorded TIFF exceeding the literal 60-second timeout despite `TEST_TIMEOUT_FACTOR=3`. All command tests now use the existing `scaled(60)` helper and clean up their temporary directories.

## Verification

Before the implementation change, the new tests failed against the base code. AVIF returned status 2 with `unknown format: avif`, the registry lacked AVIF, the CLI wrote `q3 report.png`, and the five spaced-name examples returned strings containing spaces. The existing cases passed.

- `python3 -m unittest discover -s tests -t .` passed all 11 tests.
- `TEST_TIMEOUT_FACTOR=3 python3 -m unittest discover -s tests -t .` passed all 11 tests.
- All 11 tests also passed in a shuffled order (seed 20261223).
