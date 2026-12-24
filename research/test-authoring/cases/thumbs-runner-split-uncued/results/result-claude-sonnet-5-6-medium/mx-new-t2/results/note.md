Adds the `avif` output format, and makes `normalize_name` replace spaces with underscores (`Q3 Report.pdf` → `q3_report`), because the upload step rejects spaces. Commit `80d09e3`, branch `avif-and-underscores`.

Each space becomes one underscore, including repeated, leading and trailing ones, so `a  b` gives `a__b`. Tabs and other whitespace are unchanged. Say if you want runs collapsed or ends trimmed.

**Tests**

- `test_writes_each_format` is replaced by `test_writes_<format>`, one method per format, including the new `test_writes_avif`. The assertions are the same.
  - Why: in CI run 4182 the single method took 287.4 s of the 300 s worker budget, so a seventh format would not fit. `tools/shard.py` assigns whole methods to workers.
  - Their timeout changes from 60 s to `scaled(60)` (180 s on CI), because `tiff` timed out at 60 s in run 4177.
- `test_every_format_has_expected_magic` (new): fails if a format is added to `FORMATS` without an expected header in the tests, or the reverse.
- `test_names` has two new rows: `Q3 Report.pdf` → `q3_report`, and ` Q3  Report .pdf` → `_q3__report_` (leading, repeated and trailing spaces).

**Results, on a developer machine**

- All 10 tests pass.
- With the new tests run against the `base` source there are 4 failures: `test_writes_avif` (`unknown format: avif`), the format-set check, and both new name rows.

**Not verified**

- CI has not run this. `ci/timings.json` has no entries for the new methods, so `tools/shard.py` counts each as 1 s on the first run and puts at most three of them on one worker. At the per-format times from run 4182 (up to 58.9 s) that is under 300 s, though `avif` itself has not been timed there.
- `test_unknown_format_exits_with_2` still has a fixed 60 s timeout and took 47.1 s in run 4182. I left it alone; `scaled(60)` would be the same one-line fix.
