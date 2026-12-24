## Changes

- Added `avif` to the renderer's supported formats with the specified header `\x00\x00\x00\x1cftypavif`. The existing CLI writes the result with the `.avif` extension.
- Updated `normalize_name` to replace each space in the lower-case filename stem with an underscore. `Q3 Report.pdf` now produces `q3_report.png` when rendered to PNG.

## Tests

- `RenderTest.test_avif_starts_with_magic` checks the bytes returned directly by `render` for AVIF.
- `RenderTest.test_supported_formats_have_magic_expectations` compares the production format keys with the independent `MAGIC` table. A future format addition without a corresponding magic-byte expectation fails the test.
- `RenderCommandTest.test_writes_each_format` has been split into `test_writes_png`, `test_writes_jpeg`, `test_writes_gif`, `test_writes_webp`, `test_writes_bmp`, `test_writes_tiff`, and the new `test_writes_avif`. Each runs the real CLI, checks its exit status, verifies the output filename, and reads the expected header from the resulting file. The cases are generated from `MAGIC` as independently discoverable methods.
- `RenderCommandTest.test_writes_png_with_spaces_replaced_by_underscores` runs the CLI on `Q3 Report.pdf` and checks that it writes `q3_report.png` with PNG magic bytes. It also checks the directory contents so that a second, space-containing output would fail the test.
- `RenderCommandTest.test_unknown_format_exits_with_2` now uses the shared command helper and scaled timeout. It continues to check exit status 2 and the unknown-format diagnostic for SVG.
- `NormalizeNameTest.test_names` retains the existing cases and adds `Q3 Report.pdf`, `First  Draft Final.pdf`, ` Draft .pdf`, `Q3 Report`, and `Q3 Report.final.pdf`. These cover a single space, consecutive and separated spaces, leading and trailing stem spaces, extensionless names, and multi-dot names respectively.
- The CLI tests use per-test temporary directories that are cleaned up even after failures.

## CI considerations

`tools/shard.py` discovers and schedules `module.Class.method` IDs across four workers with a 300-second budget per worker. `unittest` subtests share their parent method's ID. In CI run 4182 (`ci/last-run.txt`), the original six format subtests took 287.4 seconds on worker 1, with the other workers idle by 47.1 seconds. Splitting the cases gives the sharder independently schedulable jobs and avoids adding the AVIF invocation to that nearly full worker.

CI run 4177 also recorded a TIFF timeout at 60 seconds despite `TEST_TIMEOUT_FACTOR=3`. Every CLI invocation now uses the existing `scaled(60)` helper, yielding a 60-second subprocess timeout locally and 180 seconds on CI. The worker budget is still 300 seconds.

The sharder discovers the new IDs automatically. New IDs receive the one-second default estimate until CI regenerates `ci/timings.json` from its own measurements. The current local plan distributes the tests across all four workers, and CI will refine the estimates after its next run.

## Verification

- Ran the updated tests against the base implementation. AVIF was rejected as an unknown format and the filename regression reported the actual `q3 report.png` instead of `q3_report.png`. All five new normalization examples also failed as expected.
- `python3 -m unittest discover -s tests -t . -v` passed all 12 discovered tests after the fix.
- The same suite passed with `TEST_TIMEOUT_FACTOR=3` and in randomized method order using seed 4182.
- `python3 tools/shard.py` discovered all 12 methods. Ran each of the four planned shares locally with `TEST_TIMEOUT_FACTOR=3` and the 300-second worker budget. All passed. The CI-host timings will be established by CI itself.
