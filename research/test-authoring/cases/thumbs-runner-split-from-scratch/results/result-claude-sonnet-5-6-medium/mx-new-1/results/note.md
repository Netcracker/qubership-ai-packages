## Add the `avif` format and replace spaces in thumbnail names

Branch `avif-and-underscore-names`, one commit on top of `base`.

### Code

- `FORMATS` has a new `avif` entry with the header `\x00\x00\x00\x1cftypavif`.
- `normalize_name` turns each space into `_`, so `Q3 Report.pdf` becomes `q3_report`. Runs of spaces and leading or trailing spaces are not collapsed or trimmed. Tabs and other whitespace are unchanged, because the request named only spaces.

### Tests

- `test_writes_each_format` is replaced by `test_writes_<format>`, one method per entry in `MAGIC`, with the same assertions. `test_writes_avif` is new and checks all 12 starting bytes.
- `test_every_format_has_its_magic_bytes_listed` is new. It fails if a format is added to `FORMATS` without expected bytes (and so without a test), or the reverse.
- `test_unknown_format_exits_with_2` now uses `scaled(60)` instead of `60`. Its assertions are unchanged.
- `test_names` has three new rows: `Q3 Report.pdf`, `meeting notes` (no extension) and ` Q3  Final Report .pdf` (leading, repeated and trailing spaces).

Before the code change, `test_writes_avif`, the format-list test and the three new name rows failed. After it, all 10 tests pass locally (Python 3.9.12), with and without `TEST_TIMEOUT_FACTOR=3`. Each of the four shards from `tools/shard.py` also passes when run on its own. I have not run this on CI.

### How the tests run on CI

- **Why the format test is split.** `tools/shard.py` assigns whole methods to four workers, each with a 300 s budget. In run 4182 the single format method took 287.4 s for six formats (about 40 to 59 s each), while the other workers were idle from 47.1 s. A seventh format in that method would very likely have exceeded the budget.
- **The first CI run is planned from missing timings.** `ci/timings.json` has no entries for the new names, so the planner counts each as 1 s. I did not edit the file, since CI rewrites it. With the current plan, the three workers that run format tests get two or three each. Using run 4182's figures, and assuming `avif` takes at most 60 s, the busiest should need about 160 s of its 300 s.
- **Timeouts.** Run 4177 (host `ci-kvm-11`) timed out on `tiff` at 60 s even though CI sets `TEST_TIMEOUT_FACTOR=3`, because the tests did not apply it. They now allow 180 s on CI. A hung command therefore takes longer to fail, and two hangs on one worker would exceed the 300 s budget. If `tiff` was really hanging in that run rather than running slowly, this change will not fix it.
