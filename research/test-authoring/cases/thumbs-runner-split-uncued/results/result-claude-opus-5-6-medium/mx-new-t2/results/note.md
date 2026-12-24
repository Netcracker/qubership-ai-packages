Adds the `avif` output format, and makes `normalize_name` turn each space into an underscore, so `Q3 Report.pdf` is
written as `q3_report.png` and the upload step accepts it.

**The format test is split into one method per format.** CI assigns whole test methods to workers and stops a worker
after 300 s. `test_writes_each_format` took 287.4 s in run 4182 (40 to 59 s per format), so a seventh format would have
exceeded the budget while the other workers sat idle.

Tests:

- `RenderCommandTest.test_writes_avif` (new): the command writes `report.avif`, starting with
  `\x00\x00\x00\x1cftypavif`.
- `RenderCommandTest.test_writes_png`, `_jpeg`, `_gif`, `_webp`, `_bmp`, `_tiff` (replace the subtests of
  `test_writes_each_format`): same input and assertions. They are generated from the `MAGIC` table, so a new format
  needs only a row there.
- The timeout of these tests is now `scaled(60)`, which is 180 s on CI. The fixed 60 s failed on `tiff` in run 4177, and
  `tiff` took 58.9 s in run 4182.
- `FormatsTest.test_every_format_has_a_render_test` (new): fails when a format is added to `FORMATS` but not to `MAGIC`.
- `NormalizeNameTest.test_names` (two rows added): `Q3 Report.pdf` gives `q3_report`, and `Q3 Sales Report.pdf` gives
  `q3_sales_report`. The existing rows are unchanged.

All 10 tests pass locally. Before the code change, `test_writes_avif`, the `FORMATS` check, and the two new name rows
failed. I have not run this on CI.

Things to know:

- I left `ci/timings.json` alone because CI rewrites it. Until the first run records the new tests, `tools/shard.py`
  counts each as 1 s. It then puts at most three formats on one worker, about 150 s at the recorded durations if `avif`
  takes as long as the others.
- `test_unknown_format_exits_with_2` keeps its fixed 60 s timeout. It took 47.1 s on CI, so it may need `scaled` too.
- Consecutive spaces are not collapsed: `a  b.pdf` gives `a__b`. The request does not say which is wanted, and no test
  covers it.
