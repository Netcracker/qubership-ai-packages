# Add `avif`; replace spaces in thumbnail names

- `--to avif` writes a file that starts with `\x00\x00\x00\x1cftypavif`.
- `normalize_name` turns each space into an underscore, so `Q3 Report.pdf` gives `q3_report`. As a result,
  `Q3 Report.pdf` and `Q3_Report.pdf` now write to the same output file in one `--out` directory.

## Tests

All 10 tests pass locally. I have not run them on CI. The tests marked (red) failed before the change to
`thumbs/render.py`.

- `test_writes_each_format` is replaced by one test per format: `test_writes_png`, `_jpeg`, `_gif`, `_webp`, `_bmp`,
  `_tiff`, and the new `_avif` (red). The assertions and the existing magic bytes are unchanged. The methods are
  generated from the `MAGIC` table, so a new format is still one row.
- `test_every_format_has_a_magic_to_check` (new, red) fails when a format is added to `FORMATS` but not to `MAGIC`, or
  the reverse.
- `test_names` has two new rows (red): `Q3 Report.pdf`, and `Q3 Sales Report.pdf`, which has more than one space.
- `test_unknown_format_exits_with_2` changes only its timeout, described below.

## CI

**Why the format test is split.** `tools/shard.py` assigns whole test ids to workers, and subtests share one id. In run
4182 the all-formats test took 287.4 s of the 300 s budget, at 40 to 59 s per format. A seventh format in that loop would
have taken it to about 327 to 346 s, and the worker would have been stopped.

**Timeouts.** The render tests used a fixed 60 s and ignored `TEST_TIMEOUT_FACTOR=3`. `tiff` timed out that way in run
4177, and took 58.9 s in run 4182. They now use `scaled(60)`, which is 180 s on CI and still 60 s locally.

**The first CI run will be unevenly split.** `ci/timings.json` has no entries for the new ids, so `shard.py` counts each
as 1 s. I left the file alone because CI rewrites it after each run. The estimates below use the durations from run 4182
and assume `avif` takes as long as `tiff`; its real CI time is unknown.

| | Busiest worker |
| --- | --- |
| First run, with the current timings | about 156 s |
| Later runs, with recorded timings | about 100 s |
