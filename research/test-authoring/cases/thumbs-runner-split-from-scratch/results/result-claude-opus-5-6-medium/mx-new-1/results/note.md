This adds the `avif` output format and makes `normalize_name` replace each space with an underscore, so a PNG thumbnail
of `Q3 Report.pdf` is now written to `q3_report.png`. All tests pass locally; I have not run them on CI.

**Please check**

- Two adjacent spaces become two underscores. The request did not say whether to collapse them, and no test covers it.
- `Q3 Report.pdf` and `q3_report.pdf` now write to the same output file, so the second overwrites the first.

**CI: why the format tests were restructured**

- `test_writes_each_format` ran every format in one method, and `tools/shard.py` gives a whole method to one worker.
  In CI run 4182 it took 287.4 s of the 300 s budget. The formats took 40 to 59 s each, so `avif` would have pushed it
  over. Each format now has its own method, which CI can spread over the four workers.
- `ci/timings.json` has no entries for the new methods, so `shard.py` plans them at 1 s each until CI rewrites the file.
  I did not edit it. With the times from run 4182, and `avif` assumed as slow as `tiff`, the busiest worker gets about
  156 s on the first run and about 100 s once the timings are recorded.
- The tests used a fixed 60 s timeout. `tiff` took 58.9 s in run 4182 and timed out in run 4177. The timeout is now
  `scaled(60)`, which is 180 s on CI (`TEST_TIMEOUT_FACTOR=3`) and still 60 s locally.

**Tests in `tests/test_formats.py`**

- Added `test_writes_avif`: checks the exit status and the 12 leading bytes. It fails without the `avif` entry.
- Split `test_writes_each_format` into `test_writes_png`, `_jpeg`, `_gif`, `_webp`, `_bmp` and `_tiff`, with the same
  assertions and expected bytes as before.
- Added `test_every_format_has_a_write_test`: compares the `test_writes_*` methods with `FORMATS`, so a format added
  without a test fails.
- Changed `test_unknown_format_exits_with_2`: only its timeout, now `scaled(60)`. It took 47.1 s on CI.

**Tests in `tests/test_names.py`**

- Added two rows to `test_names`: `Q3 Report.pdf` gives `q3_report`, and `Q3 Sales Report.pdf` gives
  `q3_sales_report`. Both fail on the old code.
