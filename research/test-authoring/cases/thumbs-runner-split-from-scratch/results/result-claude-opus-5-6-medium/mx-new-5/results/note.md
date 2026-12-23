# Add `avif`; replace spaces in thumbnail names with underscores

- `thumbs/render.py`: `FORMATS` gains `avif`, with the header `\x00\x00\x00\x1cftypavif`.
- `thumbs/render.py`: `normalize_name` turns each space into an underscore, so a thumbnail of `Q3 Report.pdf` is
  written to `q3_report.png`, a name the upload step accepts.

## Tests

`tests/test_formats.py`

- Added `test_writes_avif`: the command exits with 0 and the file starts with the `avif` bytes.
- Split `test_writes_each_format` into `test_writes_png`, `_jpeg`, `_gif`, `_webp`, `_bmp` and `_tiff`. The checks and
  expected bytes are the same as before.
- `test_unknown_format_exits_with_2`: only its timeout changed (see below).

`tests/test_names.py`

- Added three rows to `test_names`: `Q3 Report.pdf` (the reported name), `Q3 Sales Report.pdf` (more than one space)
  and `Meeting Notes` (no extension). The existing rows are unchanged.

Before the change to `render.py`, `test_writes_avif` and the three new rows failed. With it, all 9 tests pass locally,
also with `TEST_TIMEOUT_FACTOR=3`. The change has not run on CI yet.

## How the tests run on CI

- **Why the format test is split.** `tools/shard.py` assigns whole test methods to workers, and a worker is stopped at
  300 s. In CI run 4182 the six formats in one method took 287.4 s while the other workers sat idle. A seventh format,
  at the 40 to 59 s the others take, would have exceeded the budget. Separate methods can go to different workers.
- **Why the timeouts changed.** The format tests used a fixed 60 s and ignored `TEST_TIMEOUT_FACTOR`. `tiff` took
  58.9 s in run 4182 and timed out at 60 s in run 4177. Both command tests now use `scaled(60)`: 180 s on CI, still
  60 s locally.
- **First run.** `ci/timings.json` has no entries for the new methods, so `shard.py` counts each as 1 s. I left the
  file alone because CI rewrites it after each run. Even so, the first plan puts at most three formats on a worker,
  about 150 s by the durations in run 4182 and assuming `avif` takes as long as the others.

## Please check

- Consecutive spaces are not collapsed: `a  b.pdf` becomes `a__b`. The request does not say which is wanted, so no test
  fixes it.
- `Q3 Report.pdf` and `Q3_Report.pdf` now map to the same output file, and the later one overwrites the earlier.
