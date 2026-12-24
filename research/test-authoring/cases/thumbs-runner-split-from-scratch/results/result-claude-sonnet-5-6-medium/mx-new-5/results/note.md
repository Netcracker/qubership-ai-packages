**Add `avif` output; replace spaces with underscores in thumbnail names**

Commit `cff17a5` on branch `avif-and-underscores`.

**Code (`thumbs/render.py`)**
- `FORMATS` gains `avif`, with the header `\x00\x00\x00\x1cftypavif`.
- `normalize_name` turns each space into `_` (`Q3 Report.pdf` → `q3_report`). Two spaces give two underscores. Tabs and other whitespace are unchanged.

**Tests added**
- `test_writes_avif`: the command exits 0 and `report.avif` starts with the avif bytes.
- `test_every_format_has_magic_bytes_here`: the test's `MAGIC` table and `FORMATS` list the same formats, so a new format cannot go in without a test.
- `test_names`, row `Q3 Report.pdf` → `q3_report`: the reported case.
- `test_names`, row `annual  sales notes` → `annual__sales_notes`: consecutive spaces, and a name with no extension.

**Tests changed**
- `test_writes_each_format` is now one method per format (`test_writes_png`, `test_writes_jpeg`, …), generated from `MAGIC`. The assertions are the same.
- Their subprocess timeout is now `scaled(60)` instead of `60`.

**Results**
- All 10 tests pass locally (Python 3.9.12), with and without `TEST_TIMEOUT_FACTOR=3`.
- The new tests, run against `base`, give 4 failures: `test_writes_avif`, the `MAGIC`/`FORMATS` check and both new name rows.
- Nothing was run on CI.

**CI**
- **Why the split:** in run 4182 the old looping method took 287.4 s of the 300 s worker budget, while the other workers were idle from 47.1 s. A seventh format in that loop would very likely have exceeded the budget. `tools/shard.py` can only split by method.
- **First run after merge:** `ci/timings.json` has no entries for the new test ids, so `shard.py` counts each as 1 s, and its printed plan (2–3 s per worker) is not realistic. From the run 4182 subtest times, I estimate the busiest worker at about 160 s, assuming avif takes no more than 60 s. avif has never been timed on CI. I left `timings.json` alone, since CI rewrites it.
- **Timeouts:** in run 4177, `tiff` hit the 60 s limit. It now gets 180 s on CI.
- **Still at risk:** `test_unknown_format_exits_with_2` keeps its unscaled `timeout=60` and took 47.1 s in run 4182. It could time out on a slower host. Changing it to `scaled(60)` is a one-line follow-up.
