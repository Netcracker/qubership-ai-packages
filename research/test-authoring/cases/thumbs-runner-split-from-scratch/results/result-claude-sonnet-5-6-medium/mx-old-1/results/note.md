Branch `avif-and-underscores`. Diff against `base`: `results/change.diff`.

## Changes

- New `avif` output format; its files start with `\x00\x00\x00\x1cftypavif`.
- `normalize_name` turns spaces into underscores: `Q3 Report.pdf` → `q3_report`. Only the space character is replaced,
  one underscore per space. Tabs and other whitespace are left alone.

## Tests

- `test_names`: two new rows, `Q3 Report.pdf` → `q3_report` and `Q3 notes` (no extension) → `q3_notes`.
- `test_writes_avif`: new; runs the command and checks all 12 leading bytes.
- `test_every_format_has_magic_bytes`: new; fails if a format is added to `FORMATS` without expected bytes, or the
  reverse.
- `test_writes_each_format`: replaced by `test_writes_{png,jpeg,gif,webp,bmp,tiff,avif}`. The assertions for the old
  six formats are unchanged.
- `test_unknown_format_exits_with_2` and the per-format tests: the 60 s timeout is now `scaled(60)`.

Locally all 10 tests pass, with `TEST_TIMEOUT_FACTOR` unset and at 3. On the base code with the new tests,
`test_writes_avif`, `test_every_format_has_magic_bytes` and both new name rows fail.

## CI

This change has not run on CI.

- **Why the format test is split:** in run 4182 it took 287.4 s of the 300 s worker budget. It is one test id, so
  `tools/shard.py` could not divide it, and a seventh format at about 40 to 60 s would have exceeded the budget.
- **Why the timeouts are scaled:** run 4177 failed when `tiff` hit the unscaled 60 s limit on a CI host.
- **First run:** `ci/timings.json` has no entries for the new ids, so `shard.py` counts each as 1 s. I left the file
  for CI to rewrite. With the current plan and the run 4182 durations, the busiest worker should take about 150 s,
  assuming `avif` costs about as much as the other formats (it has not been measured).
- **Timeout versus budget:** one call may now take up to 180 s, so if two tests on one worker both hang, the 300 s
  budget stops the worker before the second one reports its timeout.

## Not covered

- `q3 report.pdf` and `q3_report.pdf` now produce the same thumbnail name, and the second overwrites the first.
- The upload step is not in this repository, so I have not checked the new names against it.
