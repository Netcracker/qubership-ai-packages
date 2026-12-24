Two changes, both in `thumbs/render.py`:

- `--to avif` writes a file that starts with `\x00\x00\x00\x1cftypavif`.
- `normalize_name` turns each space into an underscore, so `Q3 Report.pdf` is written as `q3_report.png`.

**Tests in `tests/test_formats.py`**

- Added `test_writes_avif`: runs the command and checks the file's first bytes.
- Split `test_writes_each_format` into `test_writes_png`, `_jpeg`, `_gif`, `_webp`, `_bmp` and `_tiff`, with the same
  assertions and expected bytes. CI assigns a whole method to one worker. The six formats took 287.4 s of the 300 s
  budget in run 4182, so a seventh (39.8 s at the fastest) would have gone over. `tools/shard.py` now spreads them over
  the workers.
- These tests use `scaled(60)` instead of 60 s. In run 4182 tiff took 58.9 s, and in run 4177 it timed out at 60 s.
- Added `test_every_format_has_a_test_of_its_file`: fails when a format in `FORMATS` has no `test_writes_<format>`.

**Tests in `tests/test_names.py`**

- Added two rows to `test_names`: `Q3 Report.pdf` gives `q3_report`, and `Q3 Sales Report.pdf` gives `q3_sales_report`
  (every space, not only the first).

All 10 tests pass locally. Without the `render.py` change, `test_writes_avif`, the format-coverage test and the two new
name rows fail. I have not run this on CI.

**Worth knowing**

- `Q3 Report.pdf` and `Q3_Report.pdf` now produce the same output name, so in one output directory the later thumbnail
  overwrites the earlier one.
- Only the space character is replaced. Tabs and other whitespace are kept, and two spaces become two underscores.
- `ci/timings.json` is unchanged because CI rewrites it. Until then `shard.py` plans the new tests at 1 s each, with at
  most three format tests on a worker.
- `test_unknown_format_exits_with_2` still has the fixed 60 s timeout. It took 47.1 s in run 4182, so it may need
  `scaled` too.
