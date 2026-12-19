## What changed
- `thumbs/render.py`: new `avif` format with header `\x00\x00\x00\x1cftypavif`; `normalize_name` now turns spaces into underscores (`Q3 Report.pdf` -> `q3_report`).

## Tests
- Added `tests.test_formats.RenderTest.test_avif_starts_with_the_ftyp_avif_box`: calls `render` directly and checks the 12 magic bytes. Seen red on the base commit (`unknown format: avif`).
- Changed `tests.test_names.NormalizeNameTest.test_names`: new row `("Q3 Report.pdf", "q3_report")`. Seen red on the base commit (`'q3 report' != 'q3_report'`).
- All 4 tests pass locally.

## Why avif is not in `MAGIC` / `test_writes_each_format`
That test is already the CI bottleneck: 287.4 s of the 300 s worker budget (ci/last-run.txt), about 40-59 s per format. One more subprocess subtest would push worker 1 over budget. The avif test calls `render` in-process instead (milliseconds). The CLI path (`--to avif` writing `<name>.avif`) is shared with the other formats and has no avif-specific test of its own.

## Not changed, for your attention
- `test_writes_each_format` and `test_unknown_format_exits_with_2` pass a fixed `timeout=60` instead of `scaled(60)`. Run 4177 died on tiff with that timeout. I left it alone as out of scope.
- No test covers a source with spaces through the CLI (only `normalize_name`). The CLI test fixture is `Report.pdf`.
- `ci/timings.json` is rewritten by CI, so I did not edit it. The new test is not in it and gets the default 1 s in `tools/shard.py`, which is accurate since it is fast.
