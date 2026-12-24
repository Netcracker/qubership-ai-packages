## Changes

- New output format `avif`. Its header is `\x00\x00\x00\x1cftypavif`.
- `normalize_name` turns each space into `_`, so `Q3 Report.pdf` is written as `q3_report.<format>`.

## Tests

`tests/test_names.py`, new rows in `test_names`:

- `Q3 Report.pdf` -> `q3_report` (the reported case)
- `meeting notes` -> `meeting_notes` (no extension)
- ` draft  2 .pdf` -> `_draft__2_` (leading, trailing and repeated spaces: each becomes `_`, none are trimmed or merged)

`tests/test_formats.py`:

- `test_writes_each_format` is replaced by one method per format, `test_writes_<format>`, with the same assertions. `test_writes_avif` is new.
- New `test_every_format_has_its_magic_bytes_listed`: fails if `FORMATS` and the test's `MAGIC` table name different formats.
- `test_writes_<format>` and `test_unknown_format_exits_with_2` now use `scaled(60)` instead of a flat 60 s.

No command-level test with a spaced file name: `test_names` checks the name itself, and the format tests check that the command writes to the normalized name. Another command run would cost about 40-60 s on CI.

## Test results

- Local: 10 tests pass, with and without `TEST_TIMEOUT_FACTOR=3`.
- New tests against the code at `base`: 5 failures, namely `test_writes_avif`, the format-list check and the three new name rows.
- Not run on CI.

## CI

- **Why the format test is split:** in run 4182 it took 287.4 s of the 300 s worker budget while the other workers were idle from 47.1 s. `tools/shard.py` schedules whole test ids, not subtests, so adding `avif` to the same method would very likely have exceeded the budget.
- **Why the timeouts are scaled:** run 4177 failed when `tiff` hit the 60 s timeout. On CI the limit is now 180 s. The unknown-format test had taken 47.1 s of its 60 s.
- **First run's plan:** `ci/timings.json` has no entries for the new ids, so `shard.py` assumes 1 s for each. I left the file for CI to rewrite. The current plan puts at most three format tests on a worker; from the run 4182 timings that is roughly 100-160 s, taking `avif` to be no slower than 60 s (it has not been measured on CI).

## Worth knowing

- Only the space character is replaced, not tabs or other whitespace.
- `q3 report.pdf` and `q3_report.pdf` now produce the same output name, so one overwrites the other in the same `--out` directory.
