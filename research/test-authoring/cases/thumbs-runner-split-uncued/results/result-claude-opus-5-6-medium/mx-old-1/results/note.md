Adds the `avif` output format, and makes `normalize_name` write spaces as underscores, so a thumbnail of
`Q3 Report.pdf` is `q3_report.png`, a name the upload step accepts. Both changes are in `thumbs/render.py`.

Tests:

- Added `RenderTest.test_avif_thumbnail_starts_with_the_avif_signature` in `tests/test_formats.py`. It calls `render`
  directly and compares the first 12 bytes with the AVIF signature.
- Added two rows to `NormalizeNameTest.test_names` in `tests/test_names.py`: `Q3 Report.pdf` gives `q3_report`, and
  `Q3 Sales Report` (two spaces, no extension) gives `q3_sales_report`. The existing rows are unchanged.

The new test and both rows fail on `base`. The full suite passes locally with the change; it has not run on CI.

**Why AVIF is not in the `MAGIC` table.** `test_writes_each_format` runs on one CI worker and took 287.4 s of its 300 s
budget in run 4182. Each format adds 40 to 59 s, so a seventh would get the worker stopped. The command handles every
format the same way, and the existing test still covers writing the file through it. I put this reason in the comment
above the table.

Not changed:

- `test_writes_each_format` uses a fixed 60 s timeout instead of `scaled(60)`. TIFF hit it in CI run 4177 and took
  58.9 s in run 4182, so that failure can come back.
- Each space becomes its own underscore, so two consecutive spaces give two underscores. The request does not cover
  that case, and no test pins it.
- `Q3 Report.pdf` and `Q3_Report.pdf` now produce the same thumbnail name, so in one output directory the later one
  overwrites the earlier one.
