Branch `avif-and-underscore-names` (not pushed): adds `avif` output, and `normalize_name` now turns spaces into underscores (`Q3 Report.pdf` gives `q3_report`).

**Tests**
- `test_writes_<format>` (changed, plus new `test_writes_avif`): replaces the single `test_writes_each_format` loop with one test per format, same assertions. The AVIF case checks all 12 header bytes.
  - Why split: in CI run 4182 the single test took 287.4 s of the 300 s worker budget, and its six formats took 39.8 to 58.9 s each. A seventh would very likely have exceeded the budget, and `tools/shard.py` can only split by test id.
  - Timeout: now `scaled(60)` instead of a bare 60 s, which `tiff` exceeded in run 4177.
- `test_every_format_has_a_write_test` (new): fails if `FORMATS` and the test's `MAGIC` table list different formats.
- `test_names` (three rows added): `Q3 Report.pdf` (the reported case), `Meeting Notes` (no extension), ` Q3  Report .pdf` (leading, trailing and double spaces).

**Verification**
- Before the fix, the three new name rows, `test_writes_avif` and the format-list test failed.
- After it, all 10 tests pass locally, both with and without `TEST_TIMEOUT_FACTOR=3`. I have not run them on CI.

**Check**
- Each space becomes its own underscore (two spaces give `__`). Tabs and non-breaking spaces are left as they are.
- `Q3 Report.pdf` and `q3_report.pdf` now produce the same thumbnail name, so one overwrites the other in the same output directory.
- On the first CI run the new test ids have no recorded time, so the sharder assumes 1 s each. Its current plan puts at most three format tests on a worker, about 180 s at the slowest recorded time. AVIF itself has not been timed. I did not hand-edit `ci/timings.json`, which CI rewrites.
- Not changed: `test_unknown_format_exits_with_2` still has a bare 60 s timeout and took 47.1 s in run 4182. It should probably use `scaled(60)` too.
