Adds AVIF output with the specified file header and replaces spaces in lower-case thumbnail stems with underscores. For example, `Q3 Report.pdf` now produces `q3_report.png`.

Tests:
- Added `test_writes_avif` to exercise the command and check the AVIF header.
- Added `test_source_with_spaces_writes_underscore_name` to check the output path and PNG header through the command.
- Expanded `test_names` with names containing a space, repeated and edge spaces, and a name without an extension.
- Split `test_writes_each_format` into independently scheduled PNG, JPEG, GIF, WebP, BMP, and TIFF tests, preserving their existing header checks. Updated the format and unknown-format command tests to use the existing scaled timeout.

The new regression tests were observed failing against the base implementation. `python3 -m unittest discover -s tests -t .` passes (10 tests); a shuffled run with seed 42 also passes.

CI uses four workers with a 300-second budget per worker. The former format test took 287.4 seconds on one worker in the last run, and an earlier TIFF subtest timed out at the unscaled 60-second limit. Splitting methods lets CI schedule formats separately, and `TEST_TIMEOUT_FACTOR=3` scales their 60-second subprocess limit to 180 seconds. The current shard plan uses the default one-second estimate for the new test IDs until CI records their timings, so its initial estimates are not representative of actual CI durations.
