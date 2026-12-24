## Add `avif` output; replace spaces with underscores in thumbnail names

Branch `avif-and-underscores`.

**Code (`thumbs/render.py`)**
- `FORMATS` has a new `avif` entry with the header `\x00\x00\x00\x1cftypavif`.
- `normalize_name` replaces each space with `_`, so `Q3 Report.pdf` gives `q3_report`. Two spaces give two underscores. Tabs and other whitespace are left as they are.

**Tests in `tests/test_formats.py`**
- Changed: `test_writes_each_format` is now one method per format (`test_writes_png`, `_jpeg`, `_gif`, `_webp`, `_bmp`, `_tiff`), generated from `MAGIC`. The assertions are the same.
  - Why: `tools/shard.py` gives a whole method to one worker. In CI run 4182 the single method took 287.4 s of the 300 s budget, so a seventh format as another `subTest` would not have fitted.
- Changed: those methods use `scaled(60)` instead of a literal 60 s timeout. In run 4177, `tiff` timed out at 60 s on a host with `TEST_TIMEOUT_FACTOR=3`.
- Added: `test_writes_avif` checks exit status 0 and all 12 header bytes of `report.avif`.
- Added: `test_every_format_has_a_write_test` fails if `FORMATS` and `MAGIC` differ, so a new format cannot go untested.

**Tests in `tests/test_names.py`**
- Changed: `test_names` has two new rows, `Q3 Report.pdf` → `q3_report` (the reported case) and `Meeting  notes` → `meeting__notes` (two spaces, no extension).
- There is no new command-level test for a name with a space. The `test_writes_*` methods already check that the command names its output with `normalize_name` (`Report.pdf` → `report.<format>`).

**Test runs**
- All 10 tests pass locally (Python 3.9.12), with and without `TEST_TIMEOUT_FACTOR=3`.
- With the new tests on the `base` source, four fail: `test_writes_avif`, the completeness check and both new name rows.

**Not verified on CI**
- `ci/timings.json` has no entries for the new test IDs, so the first run plans each at 1 s. `python3 tools/shard.py` puts at most three of the new tests on one worker. At the 40–59 s per format seen in run 4182, that should be well within 300 s.
- `test_unknown_format_exits_with_2` still has a literal 60 s timeout and took 47.1 s in run 4182. I did not change it; it is a candidate for `scaled(60)` too.
